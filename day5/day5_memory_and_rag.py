"""Day 5: Conversation memory (threads) and RAG with ChromaDB (CarePlus Hospital Agent)."""

import csv
import os
from pathlib import Path
from typing import Literal

import chromadb
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import InMemorySaver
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

FAQS: dict[str, str] = {
    "opd_hours": "OPD hours are Monday to Saturday 9 am to 6 pm. Emergency care is open 24/7.",
    "notice": "Regular appointments need 24 hours' notice. Same-day walk-ins are for emergencies only.",
    "teleconsult": "Online tele-consultation is available for General Checkup and Pediatrics.",
    "payment": "We accept UPI, cards, and cash at the billing counter. Tele-consultations are prepaid by UPI.",
    "cancellation": "Appointment cancellation or rescheduling is free up to 12 hours before the visit.",
    "lab_reports": "Routine blood test reports are ready within 6 hours and shared on WhatsApp or email.",
    "insurance": "Cashless insurance is available for inpatient admissions; OPD visits require direct payment.",
    "visiting_hours": "Inpatient visiting hours are 11 am to 1 pm and 5 pm to 7 pm daily.",
    "pharmacy": "Our in-house pharmacy is open 24/7 near the main reception.",
    "wheelchair": "Wheelchairs and stretcher assistance are available free at the main entrance.",
    "parking": "Free patient parking is available in the basement.",
    "ambulance": "Emergency ambulance availability depends on local dispatch; please check with the hospital front desk.",
}


def build_faq_collection():
    """Create and populate the ChromaDB vector collection for hospital FAQs."""
    chroma_client = chromadb.Client()
    collection = chroma_client.get_or_create_collection(name="careplus_hospital_faq")
    collection.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))
    return collection


FAQ_COLLECTION = build_faq_collection()


class Appointment(BaseModel):
    """A hospital appointment record."""

    patient_name: str = Field(description="Patient's first name")
    department: Literal["general checkup", "cardiology", "pediatrics", "blood test"] = Field(
        description="Hospital department or service"
    )
    visits: int = Field(description="Number of visits or tests", ge=1)
    date: str = Field(description="Appointment date as the patient said it")
    teleconsult: bool = Field(description="True if tele-consultation is requested")


@tool
def get_consultation_fee(department: str, visits: int = 1) -> str:
    """Get the total consultation or test fee in rupees for a CarePlus Hospital department."""
    fee = FEES.get(department.lower().strip())
    if fee is None:
        return f"'{department}' is not available. We offer: {', '.join(FEES)}."
    return f"{visits} x {department} = Rs {fee * visits}"


@tool
def is_opd_open(day: str) -> str:
    """Check CarePlus Hospital OPD timings for a day of the week, e.g. 'sunday'."""
    hours = OPD_HOURS.get(day.lower().strip())
    return f"On {day}, {hours}." if hours else f"'{day}' is not a valid day of the week."


@tool
def book_appointment(
    patient_name: str, department: str, visits: int, date: str, teleconsult: bool
) -> str:
    """Save a confirmed hospital appointment.
    Use only when the patient has given patient_name, department, visits, and date."""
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
    return (
        f"Booked: {appt.visits} x {appt.department} for {appt.patient_name} "
        f"on {appt.date}, Rs {total}."
    )


@tool
def search_hospital_faq(question: str) -> str:
    """Search CarePlus Hospital policies and FAQs: tele-consultation, payment,
    cancellation, lab reports, insurance, visiting hours, pharmacy, parking, and ambulance.
    Use for any policy or facility question, not for consultation fees."""
    results = FAQ_COLLECTION.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])


SYSTEM = """ROLE:   You are the helpful front-desk assistant for CarePlus Hospital.
RULES:  Use get_consultation_fee for fees and is_opd_open for timings; never guess them.
        For any policy or facility question, use search_hospital_faq and answer ONLY from what it returns.
        Never give medical diagnoses or prescribe medicines.
        If the answer isn't there, say "I'll check with the hospital front desk."
        Before book_appointment, make sure you have patient_name, department, visits, and date; ask if missing.
FORMAT: Under 60 words, empathetic and clear, English or Telugu matching the patient."""


def create_hospital_agent():
    """Create the complete single agent with tools, ChromaDB RAG, and thread memory."""
    configure_groq_api_key()
    llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)
    return create_agent(
        model=llm,
        tools=[get_consultation_fee, is_opd_open, book_appointment, search_hospital_faq],
        system_prompt=SYSTEM,
        checkpointer=InMemorySaver(),
    )


def run_tests(agent, path: str | Path = Path(__file__).with_name("tests.csv")) -> None:
    """Run regression tests using a fresh thread_id per question."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    passed = 0
    for idx, row in enumerate(rows):
        config = {"configurable": {"thread_id": f"test-{idx}"}}
        result = agent.invoke({"messages": [{"role": "user", "content": row["question"]}]}, config)
        answer = result["messages"][-1].content
        ok = row["must_include"].lower() in answer.lower()
        passed += int(ok)
        print("PASS" if ok else "FAIL", "|", row["question"], "->", answer[:70])

    print(f"\n{passed}/{len(rows)} passed ({passed / len(rows):.0%})")


def main() -> None:
    print("ChromaDB facts stored:", FAQ_COLLECTION.count())
    agent = create_hospital_agent()

    def chat(thread_id: str, text: str) -> str:
        config = {"configurable": {"thread_id": thread_id}}
        try:
            result = agent.invoke({"messages": [{"role": "user", "content": text}]}, config)
            return result["messages"][-1].content
        except Exception as e:
            print("Agent error:", e)
            return "Sorry, our desk is a little busy. Please try again in a minute."

    print("\n=== Multi-Thread Memory + RAG Demo ===")
    print("Ravi 1:", chat("ravi", "Hi, I'm Ravi. Do you accept UPI for tele-consultation?"))
    print("Ravi 2:", chat("ravi", "How long do blood test reports take?"))
    print("Sravani 1:", chat("sravani", "Can I cancel my appointment tomorrow morning?"))
    print("Ravi 3:", chat("ravi", "What's my name, and how can I pay?"))

    print("\n=== Regression Tests ===")
    run_tests(agent)


if __name__ == "__main__":
    main()
