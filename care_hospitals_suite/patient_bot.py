"""Bot 1: Care Hospitals Patient Bot — All Patient Operations (Multilingual)."""

import asyncio
import logging
import os
import re
from contextvars import ContextVar

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from db import (
    FEES,
    OPD_HOURS,
    SUPPORTED_LANGUAGES,
    create_appointment,
    create_callback,
    get_conn,
    llm,
    search_faq_docs,
)

load_dotenv()
log = logging.getLogger("patient_bot")

PATIENT_BOT_TOKEN = os.getenv("PATIENT_BOT_TOKEN", "").strip()
HOSPITAL_BOT_TOKEN = os.getenv("HOSPITAL_BOT_TOKEN", "").strip()
HOSPITAL_ADMIN_CHAT_ID = os.getenv("HOSPITAL_ADMIN_CHAT_ID", "").strip()

USER_LANGUAGES: dict[str, str] = {}
_current_chat_id: ContextVar[str] = ContextVar("patient_chat_id", default="")
_current_lang: ContextVar[str] = ContextVar("patient_lang", default="English")


@tool
def get_consultation_fee(department: str, visits: int = 1) -> str:
    """Get consultation or lab test fee in INR for a Care Hospitals department."""
    fee = FEES.get(department.lower().strip())
    if fee is None:
        return f"'{department}' not found. Available: {', '.join(FEES)}."
    return f"{visits} x {department.title()} = Rs {fee * visits}"


@tool
def is_opd_open(day: str) -> str:
    """Check Care Hospitals OPD timings for a day of the week."""
    hours = OPD_HOURS.get(day.lower().strip())
    return f"On {day.title()}, {hours}." if hours else f"'{day}' is not a valid day."


@tool
def lookup_available_doctors(department: str = "") -> str:
    """Check Care Hospitals doctors, timings, rooms, languages, and whether they are On Duty or On Leave."""
    with get_conn() as conn:
        if department.strip():
            rows = conn.execute(
                "SELECT doctor_id, name, department, days, timings, room, languages, status FROM doctors WHERE lower(department) LIKE ?",
                (f"%{department.lower().strip()}%",),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT doctor_id, name, department, days, timings, room, languages, status FROM doctors"
            ).fetchall()
    if not rows:
        return f"No doctors found for '{department}'."
    return "\n".join(
        f"{r['name']} ({r['department'].title()}) | {r['days']} {r['timings']} | {r['room']} | Lang: {r['languages']} | Status: {r['status']}"
        for r in rows
    )


@tool
def search_hospital_faq(question: str) -> str:
    """Search Care Hospitals FAQs: insurance, lab reports, ambulance, visiting hours, pharmacy, parking, and languages."""
    return search_faq_docs(question)


@tool
def submit_appointment_request(
    patient_name: str,
    department: str,
    preferred_day: str,
    preferred_time: str,
    phone: str,
) -> str:
    """Submit a new OPD appointment request for Hospital Reception approval.
    Only call this once the patient has provided all 5 fields."""
    chat_id = _current_chat_id.get()
    lang = _current_lang.get()
    appt = create_appointment(
        patient_chat_id=chat_id,
        patient_name=patient_name,
        department=department,
        preferred_day=preferred_day,
        preferred_time=preferred_time,
        phone=phone,
        language=lang,
    )
    return (
        f"Appointment Request Submitted! Booking ID: {appt['booking_id']}. "
        f"Status: Pending Approval by Care Hospitals Reception."
    )


@tool
def submit_phone_call_booking(caller_name: str, phone: str, preferred_time: str, reason: str) -> str:
    """Schedule a Customer Care Phone Call Booking (callback) for a patient."""
    chat_id = _current_chat_id.get()
    lang = _current_lang.get()
    ticket_id = create_callback(
        patient_chat_id=chat_id,
        caller_name=caller_name,
        phone=phone,
        preferred_time=preferred_time,
        reason=reason,
        language=lang,
    )
    return f"Phone Call Booking Confirmed! Ticket ID: {ticket_id}. Customer Care will call {phone} at {preferred_time}."


@tool
def check_my_appointments() -> str:
    """Check the current patient's own appointment statuses (isolated to their Telegram chat)."""
    chat_id = _current_chat_id.get()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT booking_id, patient_name, department, preferred_day, preferred_time, status FROM appointments WHERE patient_chat_id = ? ORDER BY created_at DESC LIMIT 10",
            (chat_id,),
        ).fetchall()
    if not rows:
        return "You have no appointments on record yet."
    return "\n".join(
        f"{r['booking_id']} | {r['patient_name']} | {r['department'].title()} | {r['preferred_day']} {r['preferred_time']} | Status: {r['status']}"
        for r in rows
    )


@tool
def cancel_my_appointment(booking_id: str) -> str:
    """Cancel one of the current patient's own appointments using its Booking ID (e.g. CARE-ABC123)."""
    chat_id = _current_chat_id.get()
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE appointments SET status = 'Cancelled' WHERE booking_id = ? AND patient_chat_id = ?",
            (booking_id.upper().strip(), chat_id),
        )
    if cur.rowcount == 0:
        return f"No matching active appointment '{booking_id}' found under your account."
    return f"Appointment {booking_id.upper().strip()} has been cancelled."


_patient_agent = create_agent(
    model=llm,
    tools=[
        get_consultation_fee,
        is_opd_open,
        lookup_available_doctors,
        search_hospital_faq,
        submit_appointment_request,
        submit_phone_call_booking,
        check_my_appointments,
        cancel_my_appointment,
    ],
    checkpointer=InMemorySaver(),
    system_prompt=(
        "You are the Care Hospitals Patient Bot—friendly, accurate, and multilingual. "
        "Help patients book/check/cancel appointments, check doctor availability (never book a doctor marked 'On Leave' without informing them), "
        "schedule Phone Call Bookings (callbacks), and answer FAQs/fees. "
        "Only call submit_appointment_request after collecting all 5 fields: patient name, department, preferred day, time, and phone. "
        "Always reply in the patient's preferred language."
    ),
)


def _menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📅 Book Appointment", callback_data="pmenu|book"),
            InlineKeyboardButton("📞 Phone Call Booking", callback_data="pmenu|call"),
        ],
        [
            InlineKeyboardButton("📋 My Appointments", callback_data="pmenu|myappts"),
            InlineKeyboardButton("👨‍⚕️ Doctors & Fees", callback_data="pmenu|doctors"),
        ],
        [
            InlineKeyboardButton("🌐 Language", callback_data="pmenu|lang"),
        ],
    ])


def _lang_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("English", callback_data="plang|en"),
            InlineKeyboardButton("తెలుగు", callback_data="plang|te"),
        ],
        [
            InlineKeyboardButton("हिन्दी", callback_data="plang|hi"),
            InlineKeyboardButton("தமிழ்", callback_data="plang|ta"),
        ],
        [
            InlineKeyboardButton("ಕನ್ನಡ", callback_data="plang|kn"),
        ],
    ])


def _run_patient_turn(chat_id: str, text: str, lang: str) -> tuple[str, list[str]]:
    """Run one turn and return (reply_text, newly_created_booking_ids)."""
    t1 = _current_chat_id.set(chat_id)
    t2 = _current_lang.set(lang)
    try:
        with get_conn() as conn:
            before_ids = {
                r[0] for r in conn.execute("SELECT booking_id FROM appointments WHERE patient_chat_id = ?", (chat_id,)).fetchall()
            }
        res = _patient_agent.invoke(
            {
                "messages": [
                    {"role": "system", "content": f"Preferred Language: {lang}. If the user writes in another language, match it."},
                    {"role": "user", "content": text},
                ]
            },
            config={"configurable": {"thread_id": f"patient-{chat_id}"}},
        )
        with get_conn() as conn:
            after_ids = {
                r[0] for r in conn.execute("SELECT booking_id FROM appointments WHERE patient_chat_id = ?", (chat_id,)).fetchall()
            }
        new_ids = list(after_ids - before_ids)
        return res["messages"][-1].content, new_ids
    finally:
        _current_chat_id.reset(t1)
        _current_lang.reset(t2)


async def _notify_hospital_bot(booking_id: str) -> None:
    """Push new booking approval card to Hospital Receptionist Bot if configured."""
    if not (HOSPITAL_BOT_TOKEN and HOSPITAL_ADMIN_CHAT_ID):
        return
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM appointments WHERE booking_id = ?", (booking_id,)).fetchone()
    if not row:
        return
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Approve", callback_data=f"hosp_yes|{booking_id}"),
            InlineKeyboardButton("❌ Decline", callback_data=f"hosp_no|{booking_id}"),
        ]
    ])
    msg = (
        f"🏥 **New Patient Booking Request**\n"
        f"• **ID:** `{row['booking_id']}`\n"
        f"• **Patient:** {row['patient_name']}\n"
        f"• **Department:** {row['department'].title()}\n"
        f"• **Slot:** {row['preferred_day']} at {row['preferred_time']}\n"
        f"• **Phone:** {row['phone']}\n"
        f"• **Language:** {row['language']}"
    )
    hosp_bot = Bot(token=HOSPITAL_BOT_TOKEN)
    for admin_id in [x.strip() for x in HOSPITAL_ADMIN_CHAT_ID.split(",") if x.strip()]:
        try:
            await hosp_bot.send_message(chat_id=int(admin_id), text=msg, reply_markup=kb, parse_mode="Markdown")
        except Exception as exc:
            log.warning("Could not notify Hospital Admin %s: %s", admin_id, exc)


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cid = str(update.effective_chat.id)
    lang = USER_LANGUAGES.get(cid, "English")
    await update.message.reply_text(
        f"🏥 **Welcome to Care Hospitals Patient Bot!**\n"
        f"🌐 **Language:** {lang}\n\n"
        f"Book appointments, request a Phone Call Booking, check doctor availability, or view your bookings.",
        reply_markup=_menu_kb(),
        parse_mode="Markdown",
    )


async def cmd_myid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f"🆔 Your Telegram ID: `{update.effective_chat.id}`", parse_mode="Markdown")


async def cmd_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("🌐 Choose your preferred language:", reply_markup=_lang_kb())


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    cid = str(update.effective_chat.id)
    lang = USER_LANGUAGES.get(cid, "English")
    clean = re.sub(r"^\s*(admin|owner)\s*:\s*", "", update.message.text, flags=re.IGNORECASE).strip()
    reply, new_ids = await asyncio.to_thread(_run_patient_turn, cid, clean, lang)
    await update.message.reply_text(reply)
    for bid in new_ids:
        await _notify_hospital_bot(bid)


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    await q.answer()
    cid = str(update.effective_chat.id)
    data = q.data or ""
    if data.startswith("pmenu|"):
        act = data.split("|", 1)[1]
        if act == "lang":
            await q.message.reply_text("🌐 Select your language:", reply_markup=_lang_kb())
        elif act == "myappts":
            reply, _ = await asyncio.to_thread(_run_patient_turn, cid, "Show my appointments", USER_LANGUAGES.get(cid, "English"))
            await q.message.reply_text(reply)
        elif act == "book":
            await q.message.reply_text("📅 Please share: **Name, Department, Day, Time, and 10-digit Phone**.", parse_mode="Markdown")
        elif act == "call":
            await q.message.reply_text("📞 Share **Name, Phone, Preferred Callback Time, and Reason**.", parse_mode="Markdown")
        elif act == "doctors":
            reply, _ = await asyncio.to_thread(_run_patient_turn, cid, "List available doctors and consultation fees", USER_LANGUAGES.get(cid, "English"))
            await q.message.reply_text(reply)
    elif data.startswith("plang|"):
        code = data.split("|", 1)[1]
        USER_LANGUAGES[cid] = SUPPORTED_LANGUAGES.get(code, "English")
        await q.edit_message_text(f"✅ Language set to **{USER_LANGUAGES[cid]}**!", parse_mode="Markdown")


def build_patient_app() -> Application:
    if not PATIENT_BOT_TOKEN:
        raise RuntimeError("PATIENT_BOT_TOKEN is not set.")
    app = ApplicationBuilder().token(PATIENT_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("myid", cmd_myid))
    app.add_handler(CommandHandler("language", cmd_language))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(name)s | %(levelname)s | %(message)s")
    build_patient_app().run_polling()
