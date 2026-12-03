"""Day 9 agents: Same as Day 8, with one email line added in operations."""

import logging
import os
from typing import Literal, Optional

from langchain.agents import create_agent
from langgraph.types import interrupt
from pydantic import BaseModel, Field

from tools import (
    FEES,
    get_consultation_fee,
    is_opd_open,
    llm,
    save_appointment,
    search_hospital_faq,
    send_email,
)

log = logging.getLogger("team")


class Appointment(BaseModel):
    """Validated hospital appointment details."""

    patient_name: str = Field(description="Patient's first name")
    department: Literal["general checkup", "cardiology", "pediatrics", "blood test"] = Field(
        description="Hospital department or service"
    )
    visits: int = Field(description="Number of visits or tests", ge=1)
    date: str = Field(description="Preferred date as the patient said it")
    teleconsult: bool = Field(description="True if the patient asked for online tele-consultation")


class AppointmentCheck(BaseModel):
    """Checks whether a patient message contains a complete appointment request."""

    complete: bool = Field(
        description="True only if patient_name, department, visits, and date are ALL given"
    )
    appointment: Optional[Appointment] = Field(
        default=None, description="Fill only when complete is true"
    )


RECEPTION_PROMPT = """You are Reception & Triage for CarePlus Hospital.
Use get_consultation_fee, is_opd_open, and search_hospital_faq; never guess.
Never give medical diagnoses or prescribe medicines.
If the patient wants to book an appointment, make sure you have patient_name, department,
visits, date, and teleconsult preference; ask for anything missing.
When complete, tell them the total fee and that the hospital admin will confirm it. Under 60 words."""

reception_agent = create_agent(
    model=llm,
    tools=[get_consultation_fee, is_opd_open, search_hospital_faq],
    system_prompt=RECEPTION_PROMPT,
)
checker = llm.with_structured_output(AppointmentCheck)


def reception(state: dict) -> dict:
    """Handle patient FAQs or prepare a validated appointment draft."""
    result = reception_agent.invoke({"messages": [{"role": "user", "content": state["message"]}]})
    update = {
        "reply": result["messages"][-1].content,
        "done": state.get("done", []) + ["reception"],
    }
    check = checker.invoke(state["message"])
    if check.complete and check.appointment:
        a = check.appointment.model_dump()
        a["total"] = FEES[a["department"]] * a["visits"]
        update["appointment"] = a
    log.info("reception: appointment=%s", update.get("appointment"))
    return update


def awareness(state: dict) -> dict:
    """Draft short, warm health awareness or camp announcements for the Hospital Admin."""
    post = llm.invoke(
        [
            (
                "system",
                "You write short, warm health awareness and camp announcement posts for "
                "CarePlus Hospital. Under 40 words. Never invent prices or offers not given.",
            ),
            ("human", state["message"]),
        ]
    ).content
    log.info("awareness: draft post written")
    return {
        "post": post,
        "reply": "Draft health post for you to review:\n" + post,
        "done": state.get("done", []) + ["awareness"],
    }


def admin_approval(state: dict) -> dict:
    """Pause and ask the hospital admin to approve the appointment."""
    decision = interrupt(
        {"question": "Approve this appointment?", "appointment": state["appointment"]}
    )
    approved = str(decision).strip().lower() in ("yes", "y")
    log.info("admin_approval: approved=%s", approved)
    return {"approved": approved}


def operations(state: dict) -> dict:
    """Save the approved appointment, email the slip to the admin, and confirm to the patient."""
    a = state["appointment"]
    save_appointment(a)
    mode = "tele-consultation" if a["teleconsult"] else "in-person"
    slip = (
        f"APPOINTMENT SLIP · CarePlus Hospital\n"
        f"{a['patient_name']} · {a['visits']} x {a['department']} ({mode}) · {a['date']}\n"
        f"Total Fee: Rs {a['total']}"
    )
    admin_email = os.environ.get("ADMIN_EMAIL")
    if admin_email:
        send_email(admin_email, f"Appointment Slip: {a['patient_name']} · Rs {a['total']}", slip)
    log.info("operations: saved and issued slip Rs %s", a["total"])
    return {
        "slip": slip,
        "reply": f"Confirmed, {a['patient_name']}!\n{slip}",
        "done": state.get("done", []) + ["operations"],
    }


def decline(state: dict) -> dict:
    """Send a polite reply when the admin declines the appointment."""
    log.info("decline: admin said no")
    return {
        "reply": (
            "Sorry, we cannot confirm this appointment slot right now. "
            "The hospital front desk will contact you shortly."
        )
    }
