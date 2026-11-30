"""Day 6: Workflows, planning, and LangGraph router (CarePlus Hospital Agent)."""

import os
from typing import Literal

import chromadb
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_groq import ChatGroq
from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel, Field
from typing_extensions import TypedDict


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
    "ambulance": "Emergency ambulance availability depends on local dispatch; please check with the hospital front desk.",
}

_chroma = chromadb.Client()
FAQ_COLLECTION = _chroma.get_or_create_collection(name="careplus_hospital_faq")
FAQ_COLLECTION.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))


@tool
def get_consultation_fee(department: str, visits: int = 1) -> str:
    """Get the total consultation or test fee in rupees for a CarePlus Hospital department."""
    fee = FEES.get(department.lower().strip())
    return f"{visits} x {department} = Rs {fee * visits}" if fee else f"'{department}' not available."


@tool
def is_opd_open(day: str) -> str:
    """Check CarePlus Hospital OPD timings for a day of the week, e.g. 'sunday'."""
    hours = OPD_HOURS.get(day.lower().strip())
    return f"On {day}, {hours}." if hours else f"'{day}' is not a valid day."


@tool
def search_hospital_faq(question: str) -> str:
    """Search CarePlus Hospital policies and FAQs: tele-consultation, payment,
    cancellation, lab reports, insurance, and ambulance."""
    results = FAQ_COLLECTION.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])


@tool
def book_appointment(
    patient_name: str, department: str, visits: int, date: str, teleconsult: bool
) -> str:
    """Save a confirmed hospital appointment.
    Use only when patient_name, department, visits, and date are all provided."""
    key = department.lower().strip()
    if key not in FEES:
        return f"'{department}' is not available. Choose from: {', '.join(FEES)}."
    total = FEES[key] * visits
    mode = "tele-consultation" if teleconsult else "in-person"
    return f"Booked: {visits} x {key} ({mode}) for {patient_name} on {date}, Rs {total}."


class HospitalState(TypedDict):
    """Shared state passed between LangGraph nodes."""

    message: str
    intent: str
    reply: str


class Intent(BaseModel):
    """Structured intent classification for incoming patient messages."""

    intent: Literal["appointment", "faq", "other"] = Field(
        description=(
            "appointment = wants to book or schedule a visit/test; "
            "faq = asks about fees, OPD timings, lab reports, insurance, or policies; "
            "other = greetings or anything unrelated to CarePlus Hospital"
        )
    )


FAQ_PROMPT = """You answer questions for CarePlus Hospital.
Use get_consultation_fee for fees, is_opd_open for timings, and search_hospital_faq for policies.
Never give medical diagnoses or guess facts. If not found, say "I'll check with the hospital front desk."
Keep replies under 50 words."""

APPOINTMENT_PROMPT = """You book appointments for CarePlus Hospital.
Use get_consultation_fee for fee totals. Before book_appointment, ensure you have patient_name,
department, visits, and date; ask for anything missing. After booking, confirm the details and fee.
Keep replies under 60 words."""


def build_hospital_graph():
    """Compile the LangGraph workflow routing patient messages to specialist agents."""
    configure_groq_api_key()
    llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)
    classifier = llm.with_structured_output(Intent)

    faq_agent = create_agent(
        model=llm,
        tools=[search_hospital_faq, get_consultation_fee, is_opd_open],
        system_prompt=FAQ_PROMPT,
    )
    appointment_agent = create_agent(
        model=llm,
        tools=[get_consultation_fee, book_appointment],
        system_prompt=APPOINTMENT_PROMPT,
    )

    def classify(state: HospitalState) -> dict:
        return {"intent": classifier.invoke(state["message"]).intent}

    def ask_agent(agent, message: str) -> str:
        result = agent.invoke({"messages": [{"role": "user", "content": message}]})
        return result["messages"][-1].content

    def answer_faq(state: HospitalState) -> dict:
        return {"reply": ask_agent(faq_agent, state["message"])}

    def take_appointment(state: HospitalState) -> dict:
        return {"reply": ask_agent(appointment_agent, state["message"])}

    def other(state: HospitalState) -> dict:
        return {
            "reply": (
                "Hello from CarePlus Hospital! I can help with appointments, "
                "consultation fees, OPD timings, and hospital policies."
            )
        }

    def route(state: HospitalState) -> str:
        return state["intent"]

    builder = StateGraph(HospitalState)
    builder.add_node("classify", classify)
    builder.add_node("faq", answer_faq)
    builder.add_node("appointment", take_appointment)
    builder.add_node("other", other)

    builder.add_edge(START, "classify")
    builder.add_conditional_edges(
        "classify",
        route,
        {"appointment": "appointment", "faq": "faq", "other": "other"},
    )
    builder.add_edge("faq", END)
    builder.add_edge("appointment", END)
    builder.add_edge("other", END)

    return builder.compile()


def main() -> None:
    graph = build_hospital_graph()
    print("=== Mermaid Graph Diagram ===")
    print(graph.get_graph().draw_mermaid())

    tests = [
        "How long do blood test reports take?",
        "I'm Ravi, book 2 pediatrics tele-consultations for 24 Dec",
        "Good morning!",
        "Are you open on Sunday?",
    ]
    for msg in tests:
        print("\nPatient:", msg)
        for step in graph.stream({"message": msg}, stream_mode="updates"):
            print("  ", step)


if __name__ == "__main__":
    main()
