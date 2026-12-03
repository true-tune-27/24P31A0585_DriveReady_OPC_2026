"""Day 8 team: Shared-state contract, supervisor (rules + LLM), and LangGraph wiring."""

import json
import logging
from typing import Literal

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

from agents import admin_approval, awareness, decline, operations, reception
from tools import llm

log = logging.getLogger("team")


class TeamState(TypedDict, total=False):
    """Shared-state contract across the CarePlus Hospital workforce."""

    message: str       # written by: app           | read by: supervisor, reception, awareness
    reply: str         # written by: each agent    | read by: app
    appointment: dict  # written by: reception     | read by: admin_approval, operations
    approved: bool     # written by: admin_approval| read by: supervisor
    slip: str          # written by: operations    | read by: app
    post: str          # written by: awareness     | read by: admin
    done: list         # written by: each agent    | read by: supervisor
    next: str          # written by: supervisor    | read by: route


class Decision(BaseModel):
    """Structured routing decision from the supervisor."""

    next: Literal["awareness", "reception", "operations", "FINISH"]
    reason: str = Field(description="One short reason")


SUPERVISOR_PROMPT = """You manage the CarePlus Hospital team. Choose who works next.
- awareness: the ADMIN asks for a health awareness post, camp notice, or announcement (messages starting "Admin:").
- reception: a PATIENT asks a question or wants to book an appointment.
- operations: a complete appointment exists (has_appointment is true) and hasn't been processed.
- FINISH: the request has been fully handled.
Each worker acts at most once per request."""

decider = llm.with_structured_output(Decision)


def supervisor(state: TeamState) -> dict:
    """Apply deterministic code rules first, then ask the LLM only when judgement is needed."""
    done = state.get("done", [])
    if "approved" in state:
        nxt, why = "FINISH", "appointment handled"
    elif "awareness" in done:
        nxt, why = "FINISH", "health post drafted"
    elif "reception" in done and not state.get("appointment"):
        nxt, why = "FINISH", "patient answered"
    else:
        summary = {
            "message": state["message"],
            "done": done,
            "has_appointment": "appointment" in state,
        }
        d = decider.invoke([("system", SUPERVISOR_PROMPT), ("human", json.dumps(summary))])
        nxt, why = d.next, d.reason

    log.info("supervisor -> %s (%s)", nxt, why)
    return {"next": nxt}


def route(state: TeamState) -> str:
    """Return the next node chosen by the supervisor."""
    return state["next"]


def after_approval(state: TeamState) -> str:
    """Route to operations if approved, else decline."""
    return "operations" if state["approved"] else "decline"


builder = StateGraph(TeamState)
for name, fn in [
    ("supervisor", supervisor),
    ("reception", reception),
    ("awareness", awareness),
    ("admin_approval", admin_approval),
    ("operations", operations),
    ("decline", decline),
]:
    builder.add_node(name, fn)

builder.add_edge(START, "supervisor")
builder.add_conditional_edges(
    "supervisor",
    route,
    {
        "reception": "reception",
        "awareness": "awareness",
        "operations": "admin_approval",  # operations ALWAYS goes through admin approval
        "FINISH": END,
    },
)
builder.add_conditional_edges(
    "admin_approval",
    after_approval,
    {"operations": "operations", "decline": "decline"},
)
for name in ["reception", "awareness", "operations", "decline"]:
    builder.add_edge(name, "supervisor")  # Every worker reports back to the supervisor

graph = builder.compile(checkpointer=InMemorySaver())
