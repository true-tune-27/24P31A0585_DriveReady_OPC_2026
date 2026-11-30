"""Day 4: Tools, Pydantic structured output, and Google Sheets (CarePlus Hospital Agent)."""

import csv
import os
from pathlib import Path
from typing import Literal

from langchain.agents import create_agent
from langchain.tools import tool
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field


def configure_groq_api_key() -> None:
    """Ensure GROQ_API_KEY is set in os.environ for LangChain."""
    if os.environ.get("GROQ_API_KEY"):
        return
    try:
        from google.colab import userdata  # type: ignore

        key = userdata.get("GROQ_API_KEY")
        if key:
            os.environ["GROQ_API_KEY"] = key
            return
    except ImportError:
        pass
    raise RuntimeError(
        "GROQ_API_KEY not found. Set it in Colab Secrets or as an environment variable."
    )


FEES: dict[str, int] = {
    "general checkup": 500,
    "cardiology": 1200,
    "pediatrics": 700,
    "blood test": 400,
}

OPD_HOURS: dict[str, str] = {
    "monday": "9 am to 6 pm",
    "tuesday": "9 am to 6 pm",
    "wednesday": "9 am to 6 pm",
    "thursday": "9 am to 6 pm",
    "friday": "9 am to 6 pm",
    "saturday": "9 am to 6 pm",
    "sunday": "OPD closed (Emergency care open 24/7)",
}

LOCAL_SHEET_PATH = Path(__file__).with_name("appointments.csv")


class Appointment(BaseModel):
    """A hospital appointment record extracted from a patient's message."""

    patient_name: str = Field(description="Patient's first name")
    department: Literal["general checkup", "cardiology", "pediatrics", "blood test"] = Field(
        description="Hospital department or service"
    )
    visits: int = Field(description="Number of visits or tests", ge=1)
    date: str = Field(description="Appointment date as the patient said it")
    teleconsult: bool = Field(description="True if the patient asked for online tele-consultation")


def _append_appointment_row(row: list) -> None:
    """Append an appointment row to local CSV (Colab version uses gspread ws.append_row)."""
    file_exists = LOCAL_SHEET_PATH.exists()
    with open(LOCAL_SHEET_PATH, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["patient_name", "department", "visits", "date", "teleconsult", "total"])
        writer.writerow(row)


@tool
def get_consultation_fee(department: str, visits: int = 1) -> str:
    """Get the total consultation or test fee in rupees for a CarePlus Hospital department.

    Args:
        department: Service name, e.g. "general checkup", "cardiology", "pediatrics", or "blood test"
        visits: Number of visits or tests
    """
    fee = FEES.get(department.lower().strip())
    if fee is None:
        return f"'{department}' is not available. We offer: {', '.join(FEES)}."
    return f"{visits} x {department} = Rs {fee * visits}"


@tool
def is_opd_open(day: str) -> str:
    """Check CarePlus Hospital OPD timings for a day of the week, e.g. 'sunday'."""
    hours = OPD_HOURS.get(day.lower().strip())
    if not hours:
        return f"'{day}' is not a valid day of the week."
    return f"On {day}, {hours}."


@tool
def book_appointment(
    patient_name: str, department: str, visits: int, date: str, teleconsult: bool
) -> str:
    """Save a confirmed hospital appointment to the Appointments sheet.
    Use only when the patient has given their name, department, visits, and preferred date."""
    try:
        appt = Appointment(
            patient_name=patient_name,
            department=department.lower().strip(),
            visits=visits,
            date=date,
            teleconsult=teleconsult,
        )
    except Exception as e:
        return f"Could not save the appointment: {e}. Ask the patient to correct it."

    total = FEES[appt.department] * appt.visits
    _append_appointment_row(
        [
            appt.patient_name,
            appt.department,
            appt.visits,
            appt.date,
            "yes" if appt.teleconsult else "no",
            total,
        ]
    )
    mode = "tele-consultation" if appt.teleconsult else "in-person"
    return (
        f"Saved: {appt.visits} x {appt.department} ({mode}) for {appt.patient_name} "
        f"on {appt.date}, Rs {total}."
    )


SYSTEM = """ROLE:   You are the helpful appointment assistant for CarePlus Hospital.
FACTS:  Appointments need 24 hours' notice. Tele-consultation is available for General Checkup and Pediatrics.
RULES:  Always use get_consultation_fee for fees and is_opd_open for timings; never guess them.
        Never give medical diagnoses or prescribe medicines.
        Before book_appointment, make sure you have patient_name, department, visits, and date; ask if missing.
        After saving, read the appointment back with the total fee.
FORMAT: Under 60 words, empathetic and clear, English or Telugu matching the patient."""


def main() -> None:
    configure_groq_api_key()
    llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)
    agent = create_agent(
        model=llm,
        tools=[get_consultation_fee, is_opd_open, book_appointment],
        system_prompt=SYSTEM,
    )

    history = []

    def chat(text: str) -> str:
        nonlocal history
        try:
            result = agent.invoke({"messages": history + [{"role": "user", "content": text}]})
            history = result["messages"]
            return history[-1].content
        except Exception as e:
            print("Agent error:", e)
            return "Sorry, our desk is a little busy. Please try again in a minute."

    print(chat("Are you open on Sunday? How much are 2 pediatrics visits?"))
    print(chat("I'm Ravi. Please book 2 pediatrics tele-consultations for 24 Dec."))
    print("\n--- Agent Trace ---")
    for msg in history:
        msg.pretty_print()


if __name__ == "__main__":
    main()
