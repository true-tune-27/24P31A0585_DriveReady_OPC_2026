"""Embedded Website AI Bots for Patient, Receptionist, and Private Doctor Portals."""

from contextvars import ContextVar
from uuid import uuid4

from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver

from database import (
    FEES,
    OPD_HOURS,
    create_appointment,
    get_conn,
    llm,
    search_faq_docs,
)

_ctx_username: ContextVar[str] = ContextVar("web_username", default="")
_ctx_full_name: ContextVar[str] = ContextVar("web_full_name", default="")
_ctx_phone: ContextVar[str] = ContextVar("web_phone", default="")
_ctx_doc_id: ContextVar[str] = ContextVar("web_doc_id", default="")
_ctx_lang: ContextVar[str] = ContextVar("web_lang", default="English")


# ---------- Patient Bot Tools ----------
@tool
def p_get_fee(department: str) -> str:
    """Get consultation fee in INR for a Care Hospitals department."""
    fee = FEES.get(department.lower().strip())
    return f"{department.title()} consultation fee is Rs {fee}." if fee else f"Available: {', '.join(FEES)}."


@tool
def p_opd_hours(day: str) -> str:
    """Check Care Hospitals OPD hours for a day of the week."""
    h = OPD_HOURS.get(day.lower().strip())
    return f"On {day.title()}, {h}." if h else "Please specify a valid day (Monday-Sunday)."


@tool
def p_doctors(department: str = "") -> str:
    """List Care Hospitals doctors, timings, rooms, languages, and live duty status."""
    with get_conn() as conn:
        if department.strip():
            rows = conn.execute(
                "SELECT name, department, timings, room, languages, status, fee FROM doctors WHERE lower(department) LIKE ?",
                (f"%{department.lower().strip()}%",),
            ).fetchall()
        else:
            rows = conn.execute("SELECT name, department, timings, room, languages, status, fee FROM doctors").fetchall()
    return "\n".join(
        f"{r['name']} ({r['department'].title()}, Rs {r['fee']}) | {r['timings']} | {r['room']} | Lang: {r['languages']} | {r['status']}"
        for r in rows
    ) or "No matching doctors found."


@tool
def p_faq(question: str) -> str:
    """Search Care Hospitals FAQs: insurance, lab reports, ambulance, visiting hours, pharmacy, parking."""
    return search_faq_docs(question)


@tool
def p_book_appointment(department: str, preferred_day: str, preferred_time: str) -> str:
    """Book a new OPD appointment for the currently logged-in patient."""
    appt = create_appointment(
        patient_username=_ctx_username.get(),
        patient_name=_ctx_full_name.get(),
        department=department,
        preferred_day=preferred_day,
        preferred_time=preferred_time,
        phone=_ctx_phone.get() or "9876543210",
        language=_ctx_lang.get(),
    )
    return f"Booked {appt['booking_id']} for {appt['department'].title()} ({preferred_day} {preferred_time}). Status: Pending Approval."


@tool
def p_phone_callback(preferred_time: str, reason: str) -> str:
    """Request a Customer Care Phone Call Booking (callback) for the logged-in patient."""
    tid = f"CALL-{str(uuid4())[:4].upper()}"
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO callbacks VALUES (?, ?, ?, ?, ?, ?, ?, 'Open', datetime('now','localtime'))",
            (tid, _ctx_username.get(), _ctx_full_name.get(), _ctx_phone.get() or "9876543210", preferred_time, reason, _ctx_lang.get()),
        )
    return f"Phone Call Booking {tid} scheduled for {preferred_time}."


@tool
def p_my_summary() -> str:
    """Check the logged-in patient's own appointments and bills."""
    u = _ctx_username.get()
    with get_conn() as conn:
        appts = conn.execute("SELECT booking_id, department, preferred_day, preferred_time, status FROM appointments WHERE patient_username = ?", (u,)).fetchall()
        bills = conn.execute("SELECT bill_id, department, total_amount, status FROM bills WHERE patient_username = ?", (u,)).fetchall()
    a_txt = "\n".join(f"• {a['booking_id']} | {a['department'].title()} | {a['preferred_day']} {a['preferred_time']} | {a['status']}" for a in appts) or "None"
    b_txt = "\n".join(f"• {b['bill_id']} | {b['department']} | Rs {b['total_amount']:.2f} | {b['status']}" for b in bills) or "None"
    return f"Appointments:\n{a_txt}\n\nBills:\n{b_txt}"


@tool
def p_my_reports_and_rx() -> str:
    """Check the logged-in patient's lab/X-ray reports, bedside doctor suggestions, and prescribed medicines."""
    u = _ctx_username.get()
    with get_conn() as conn:
        reps = conn.execute("SELECT report_id, test_name, status, doctor_suggestion, visit_required FROM diagnostic_reports WHERE patient_username = ?", (u,)).fetchall()
        rxs = conn.execute("SELECT rx_id, report_id, doctor_name, pharmacy_status, advice FROM prescriptions WHERE patient_username = ?", (u,)).fetchall()
    r_txt = "\n".join(f"• {r['report_id']} ({r['test_name']}): {r['status']} | Visit: {r['visit_required']} | Suggestion: {r['doctor_suggestion'] or 'Pending'}" for r in reps) or "No reports."
    p_txt = "\n".join(f"• {x['rx_id']} (for {x['report_id']} by {x['doctor_name']}): {x['pharmacy_status']} | {x['advice']}" for x in rxs) or "No prescriptions."
    return f"Diagnostic Reports:\n{r_txt}\n\nPrescriptions:\n{p_txt}"


_patient_bot = create_agent(
    model=llm,
    tools=[p_get_fee, p_opd_hours, p_doctors, p_faq, p_book_appointment, p_phone_callback, p_my_summary, p_my_reports_and_rx],
    checkpointer=InMemorySaver(),
    system_prompt=(
        "You are Care Hospitals Patient AI Bot inside the web portal. "
        "Help the logged-in patient book appointments, schedule Phone Call Bookings, check their bills/appointments, "
        "and answer FAQs/fees. Always reply concisely in the requested language."
    ),
)


# ---------- Receptionist Bot Tools ----------
@tool
def r_pending() -> str:
    """List pending appointment approvals."""
    with get_conn() as conn:
        rows = conn.execute("SELECT booking_id, patient_name, department, preferred_day, preferred_time FROM appointments WHERE status = 'Pending Approval'").fetchall()
    return "\n".join(f"• {r['booking_id']} | {r['patient_name']} | {r['department'].title()} | {r['preferred_day']} {r['preferred_time']}" for r in rows) or "No pending approvals."


@tool
def r_approve_or_decline(booking_id: str, decision: str) -> str:
    """Approve or Decline an appointment ('Confirmed' or 'Declined')."""
    status = "Confirmed" if decision.lower().startswith(("app", "conf", "y")) else "Declined"
    with get_conn() as conn:
        cur = conn.execute("UPDATE appointments SET status = ? WHERE upper(booking_id) = ?", (status, booking_id.upper().strip()))
    return f"{booking_id.upper()} updated to {status}." if cur.rowcount else f"Booking {booking_id} not found."


@tool
def r_callbacks() -> str:
    """List open Customer Care phone callbacks."""
    with get_conn() as conn:
        rows = conn.execute("SELECT ticket_id, caller_name, phone, preferred_time, reason FROM callbacks WHERE status = 'Open'").fetchall()
    return "\n".join(f"• {r['ticket_id']} | {r['caller_name']} ({r['phone']}) | {r['preferred_time']} | {r['reason']}" for r in rows) or "No open callbacks."


_reception_bot = create_agent(
    model=llm,
    tools=[r_pending, r_approve_or_decline, r_callbacks, p_doctors],
    checkpointer=InMemorySaver(),
    system_prompt="You are Care Hospitals Front-Desk Receptionist AI Assistant. Help staff check pending approvals, approve/decline bookings, view callbacks, and check doctor duty.",
)


# ---------- Private Doctor Bot Tools ----------
@tool
def d_my_operations(patient_name: str = "") -> str:
    """Count & list operations ONLY for the logged-in doctor. Optionally filter by patient_name."""
    doc_id = _ctx_doc_id.get()
    with get_conn() as conn:
        if patient_name.strip():
            rows = conn.execute(
                "SELECT * FROM operations WHERE doctor_id = ? AND lower(patient_name) LIKE ?",
                (doc_id, f"%{patient_name.lower().strip()}%"),
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM operations WHERE doctor_id = ?", (doc_id,)).fetchall()
    if not rows:
        return "No matching operations found under your Doctor ID."
    return f"Total: {len(rows)}\n" + "\n".join(
        f"• {r['op_id']} | {r['patient_name']} | {r['procedure_name']} | {r['scheduled_date']} {r['scheduled_time']} ({r['ot_room']}) — {r['status']}"
        for r in rows
    )


@tool
def d_my_appointments() -> str:
    """List OPD patients booked with the logged-in doctor."""
    doc_id = _ctx_doc_id.get()
    with get_conn() as conn:
        rows = conn.execute("SELECT booking_id, patient_name, preferred_day, preferred_time, status FROM appointments WHERE doctor_id = ?", (doc_id,)).fetchall()
    return "\n".join(f"• {r['booking_id']} | {r['patient_name']} | {r['preferred_day']} {r['preferred_time']} | {r['status']}" for r in rows) or "No OPD appointments assigned."


@tool
def d_request_leave(start_date: str, end_date: str, reason: str, cover_doctor: str) -> str:
    """Submit a leave permission request to the Chairman."""
    lid = f"LVE-{str(uuid4())[:4].upper()}"
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO leave_requests VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending Chairman', datetime('now','localtime'))",
            (lid, _ctx_doc_id.get(), _ctx_full_name.get(), start_date, end_date, reason, cover_doctor),
        )
    return f"Leave Request {lid} sent to Chairman for approval ({start_date} to {end_date})."


@tool
def d_pending_reports() -> str:
    """List lab, X-ray, and diagnostic reports routed directly to the logged-in doctor."""
    doc_id = _ctx_doc_id.get()
    with get_conn() as conn:
        rows = conn.execute("SELECT report_id, patient_name, bed_ward, test_name, result_summary, status FROM diagnostic_reports WHERE doctor_id = ?", (doc_id,)).fetchall()
    return "\n".join(f"• {r['report_id']} | {r['patient_name']} ({r['bed_ward']}) | {r['test_name']}: {r['result_summary']} [{r['status']}]" for r in rows) or "No diagnostic reports assigned."


_doctor_bot = create_agent(
    model=llm,
    tools=[d_my_operations, d_my_appointments, d_request_leave, d_pending_reports],
    checkpointer=InMemorySaver(),
    system_prompt="You are Care Hospitals Private Doctor AI Assistant. Serve ONLY the logged-in doctor's surgeries, OPD queue, and Chairman leave requests.",
)


def run_web_bot(user: dict, message: str, language: str = "English") -> str:
    """Execute the role-appropriate embedded website AI bot."""
    t1 = _ctx_username.set(user["username"])
    t2 = _ctx_full_name.set(user["full_name"])
    t3 = _ctx_phone.set(user.get("phone", ""))
    t4 = _ctx_doc_id.set(user.get("doctor_id", ""))
    t5 = _ctx_lang.set(language)
    try:
        role = user["role"]
        thread_id = f"web-{role}-{user['username']}"
        prompt_prefix = f"[User: {user['full_name']} | Role: {role} | Language: {language}]"
        if role == "patient":
            agent = _patient_bot
        elif role == "doctor":
            agent = _doctor_bot
        else:
            agent = _reception_bot

        res = agent.invoke(
            {"messages": [{"role": "system", "content": prompt_prefix}, {"role": "user", "content": message}]},
            config={"configurable": {"thread_id": thread_id}},
        )
        return res["messages"][-1].content
    finally:
        _ctx_username.reset(t1)
        _ctx_full_name.reset(t2)
        _ctx_phone.reset(t3)
        _ctx_doc_id.reset(t4)
        _ctx_lang.reset(t5)
