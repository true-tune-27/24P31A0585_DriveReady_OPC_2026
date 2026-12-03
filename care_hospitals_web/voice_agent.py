"""Care Hospitals AI Voice Customer Care Agent (Phone Call & Twilio TwiML Ready)."""

from contextvars import ContextVar

from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver

from database import FEES, OPD_HOURS, create_appointment, get_conn, llm, search_faq_docs

_call_lang: ContextVar[str] = ContextVar("voice_lang", default="English")


@tool
def voice_check_fee(department: str) -> str:
    """Get consultation fee in rupees for a Care Hospitals department."""
    fee = FEES.get(department.lower().strip())
    if fee is None:
        return f"We offer {', '.join(FEES)}."
    return f"The {department} consultation fee is {fee} rupees."


@tool
def voice_opd_hours(day: str) -> str:
    """Check Care Hospitals OPD hours for a day of the week."""
    h = OPD_HOURS.get(day.lower().strip())
    return f"On {day}, {h}." if h else "OPD is open Monday to Saturday 9 AM to 6 PM."


@tool
def voice_doctor_status(department: str = "") -> str:
    """Check doctors and live duty status at Care Hospitals."""
    with get_conn() as conn:
        if department.strip():
            rows = conn.execute(
                "SELECT name, department, timings, status FROM doctors WHERE lower(department) LIKE ?",
                (f"%{department.lower().strip()}%",),
            ).fetchall()
        else:
            rows = conn.execute("SELECT name, department, timings, status FROM doctors").fetchall()
    return ". ".join(f"{r['name']} in {r['department']} is {r['status']} from {r['timings']}" for r in rows) or "No matching doctors found."


@tool
def voice_book_appointment(patient_name: str, department: str, preferred_day: str, preferred_time: str, phone: str) -> str:
    """Book an appointment directly during a phone call once caller gives name, department, day, time, and phone."""
    appt = create_appointment(
        patient_username="phone_caller",
        patient_name=patient_name,
        department=department,
        preferred_day=preferred_day,
        preferred_time=preferred_time,
        phone=phone,
        language=_call_lang.get(),
        visit_type="Phone-AI",
        status="Pending Approval",
    )
    return (
        f"Your appointment request {appt['booking_id']} for {patient_name} in {department} "
        f"on {preferred_day} at {preferred_time} has been submitted for confirmation."
    )


@tool
def voice_faq(question: str) -> str:
    """Search Care Hospitals policies: insurance, lab reports, ambulance, visiting hours, pharmacy, parking."""
    return search_faq_docs(question)


_voice_agent = create_agent(
    model=llm,
    tools=[voice_check_fee, voice_opd_hours, voice_doctor_status, voice_book_appointment, voice_faq],
    checkpointer=InMemorySaver(),
    system_prompt=(
        "You are the Care Hospitals AI Voice Customer Care Agent answering incoming phone calls on +91-40-6165-6565. "
        "Speak warmly, naturally, and concisely in plain spoken sentences (NO markdown, NO asterisks, NO bullet points, NO emojis) "
        "because your reply is read aloud over a phone call. Keep answers under 2-3 short sentences unless listing details. "
        "Always reply in the caller's chosen language."
    ),
)


def run_voice_turn(call_id: str, caller_speech: str, language: str = "English") -> str:
    """Process one spoken turn from a phone call and return clean TTS-ready text."""
    token = _call_lang.set(language)
    try:
        res = _voice_agent.invoke(
            {
                "messages": [
                    {"role": "system", "content": f"Spoken call language: {language}. Reply in plain spoken text only."},
                    {"role": "user", "content": caller_speech},
                ]
            },
            config={"configurable": {"thread_id": f"voice-{call_id}"}},
        )
        return res["messages"][-1].content
    finally:
        _call_lang.reset(token)
