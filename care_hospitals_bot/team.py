"""Care Hospitals Bot — LangGraph Supervisor & Multi-Agent Team Workflow."""

import logging
from typing import Annotated, Literal, Optional, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from pydantic import BaseModel

from agents import admin_approval, customer_care, decline, hospital_team, operations, reception
from tools import llm

log = logging.getLogger("care_hospitals")


class TeamState(TypedDict):
    messages: Annotated[list, add_messages]
    language: str
    pending_appointment: Optional[dict]
    approved: Optional[bool]
    slip_issued: bool
    declined: bool
    callback_logged: bool
    last_worker: Optional[str]


class Decision(BaseModel):
    next_step: Literal["reception", "hospital_team", "customer_care", "operations", "FINISH"]


_decider = llm.with_structured_output(Decision)


def supervisor(state: TeamState) -> dict:
    """Deterministic safety rules first, then LLM routing between Reception, Hospital Team, and Customer Care."""
    # Rule 1: If booking just completed/declined on this turn, stop.
    if state.get("slip_issued") or state.get("declined"):
        return {"next_step": "FINISH"}  # handled via _next_step helper below

    # Rule 2: If reception prepared a complete appointment, ALWAYS gate through admin_approval -> operations.
    if state.get("pending_appointment"):
        return {"last_worker": state.get("last_worker")}

    return {}


def route_from_supervisor(state: TeamState) -> str:
    """Choose the next agent or FINISH."""
    if state.get("slip_issued") or state.get("declined"):
        return "FINISH"

    if state.get("pending_appointment"):
        return "operations"

    # Avoid bouncing twice to the same worker in one turn unless pending_appointment appeared
    if state.get("last_worker") in {"reception", "hospital_team", "customer_care"}:
        return "FINISH"

    decision = _decider.invoke(
        [
            {
                "role": "system",
                "content": (
                    "You are the Care Hospitals Floor Supervisor. Route the user's latest message to ONE specialist:\n"
                    "- 'reception': booking/cancelling/rescheduling an appointment, checking consultation fees, OPD hours.\n"
                    "- 'hospital_team': doctor directory, doctor schedules/rooms/spoken languages, on-duty team/ICU/ward roster.\n"
                    "- 'customer_care': Phone Call Booking / callback requests, hospital FAQs (insurance, lab reports, "
                    "visiting hours, pharmacy, ambulance, parking), supported languages, or general support.\n"
                    "- 'FINISH': only if the conversation is already answered and no worker is needed."
                ),
            },
            *state["messages"],
        ]
    )
    log.info("SUPERVISOR routed -> %s", decision.next_step)
    return decision.next_step


def after_approval(state: TeamState) -> str:
    return "operations" if state.get("approved") else "decline"


def build_team():
    builder = StateGraph(TeamState)
    builder.add_node("supervisor", supervisor)
    builder.add_node("reception", reception)
    builder.add_node("hospital_team", hospital_team)
    builder.add_node("customer_care", customer_care)
    builder.add_node("admin_approval", admin_approval)
    builder.add_node("operations", operations)
    builder.add_node("decline", decline)

    builder.add_edge(START, "supervisor")
    builder.add_conditional_edges(
        "supervisor",
        route_from_supervisor,
        {
            "reception": "reception",
            "hospital_team": "hospital_team",
            "customer_care": "customer_care",
            "operations": "admin_approval",
            "FINISH": END,
        },
    )
    builder.add_edge("reception", "supervisor")
    builder.add_edge("hospital_team", "supervisor")
    builder.add_edge("customer_care", "supervisor")
    builder.add_conditional_edges(
        "admin_approval",
        after_approval,
        {"operations": "operations", "decline": "decline"},
    )
    builder.add_edge("operations", END)
    builder.add_edge("decline", END)

    return builder.compile(checkpointer=InMemorySaver())


team_graph = build_team()
