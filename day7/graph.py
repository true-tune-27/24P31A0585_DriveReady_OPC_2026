"""Day 7 graph: Reception extraction -> Admin approval (interrupt) -> Operations."""

from typing import Literal

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import interrupt
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

from tools import FEES, llm, save_appointment


class Appointment(BaseModel):
    """A hospital appointment extracted from a patient's message."""

    patient_name: str = Field(description="Patient's first name")
    department: Literal["general checkup", "cardiology", "pediatrics", "blood test"] = Field(
        description="Hospital department or service"
    )
    visits: int = Field(description="Number of visits or tests", ge=1)
    date: str = Field(description="Preferred date as the patient said it")
    teleconsult: bool = Field(description="True if the patient asked for online tele-consultation")


class HospitalState(TypedDict, total=False):
    """Shared state passed across nodes in the approval graph."""

    message: str
    appointment: dict
    approved: bool
    reply: str


extractor = llm.with_structured_output(Appointment)


def reception(state: HospitalState) -> dict:
    """Extract and validate the appointment draft (no saving yet)."""
    appt = extractor.invoke(state["message"])
    total = FEES[appt.department] * appt.visits
    return {"appointment": {**appt.model_dump(), "total": total}}


def admin_approval(state: HospitalState) -> dict:
    """Pause the graph and wait for the hospital admin / duty doctor to approve."""
    decision = interrupt({"question": "Approve this appointment?", "appointment": state["appointment"]})
    return {"approved": str(decision).strip().lower() in ("yes", "y")}


def operations(state: HospitalState) -> dict:
    """Save the appointment only after admin approval."""
    a = state["appointment"]
    save_appointment(a)
    mode = "tele-consultation" if a["teleconsult"] else "in-person"
    return {
        "reply": (
            f"Confirmed, {a['patient_name']}! {a['visits']} x {a['department']} ({mode}) "
            f"for {a['date']}, Rs {a['total']}."
        )
    }


def decline(state: HospitalState) -> dict:
    """Send a polite reply when the appointment is not approved."""
    return {
        "reply": (
            "Sorry, we cannot confirm this appointment slot right now. "
            "The hospital front desk will contact you shortly."
        )
    }


def after_approval(state: HospitalState) -> str:
    """Route to operations if approved, otherwise to decline."""
    return "operations" if state["approved"] else "decline"


builder = StateGraph(HospitalState)
builder.add_node("reception", reception)
builder.add_node("admin_approval", admin_approval)
builder.add_node("operations", operations)
builder.add_node("decline", decline)

builder.add_edge(START, "reception")
builder.add_edge("reception", "admin_approval")
builder.add_conditional_edges(
    "admin_approval",
    after_approval,
    {"operations": "operations", "decline": "decline"},
)
builder.add_edge("operations", END)
builder.add_edge("decline", END)

graph = builder.compile(checkpointer=InMemorySaver())
