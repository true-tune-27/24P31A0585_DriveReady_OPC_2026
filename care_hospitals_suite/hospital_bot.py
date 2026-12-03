"""Bot 2: Care Hospitals Receptionist & Operations Bot."""

import asyncio
import logging
import os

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
    create_appointment,
    get_conn,
    llm,
    update_appointment_status,
)

load_dotenv()
log = logging.getLogger("hospital_bot")

HOSPITAL_BOT_TOKEN = os.getenv("HOSPITAL_BOT_TOKEN", "").strip()
PATIENT_BOT_TOKEN = os.getenv("PATIENT_BOT_TOKEN", "").strip()
HOSPITAL_ADMIN_CHAT_ID = os.getenv("HOSPITAL_ADMIN_CHAT_ID", "").strip()


def _is_authorized(chat_id: str) -> bool:
    if not HOSPITAL_ADMIN_CHAT_ID:
        return True
    allowed = {x.strip() for x in HOSPITAL_ADMIN_CHAT_ID.split(",") if x.strip()}
    return chat_id in allowed


@tool
def list_pending_appointments() -> str:
    """List all patient appointments waiting for Receptionist approval."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT booking_id, patient_name, department, preferred_day, preferred_time, phone FROM appointments WHERE status = 'Pending Approval' ORDER BY created_at"
        ).fetchall()
    if not rows:
        return "No pending appointments right now."
    return "\n".join(
        f"{r['booking_id']} | {r['patient_name']} | {r['department'].title()} | {r['preferred_day']} {r['preferred_time']} | {r['phone']}"
        for r in rows
    )


@tool
def list_all_appointments(status_filter: str = "") -> str:
    """List appointments in Care Hospitals (optionally filtered by status: Confirmed, Checked-In, Completed, Cancelled)."""
    with get_conn() as conn:
        if status_filter.strip():
            rows = conn.execute(
                "SELECT booking_id, patient_name, department, preferred_day, preferred_time, visit_type, status FROM appointments WHERE lower(status) = ? ORDER BY created_at DESC LIMIT 20",
                (status_filter.lower().strip(),),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT booking_id, patient_name, department, preferred_day, preferred_time, visit_type, status FROM appointments ORDER BY created_at DESC LIMIT 20"
            ).fetchall()
    if not rows:
        return "No appointments found."
    return "\n".join(
        f"{r['booking_id']} | {r['patient_name']} ({r['visit_type']}) | {r['department'].title()} | {r['preferred_day']} {r['preferred_time']} | {r['status']}"
        for r in rows
    )


@tool
def register_walkin_patient(patient_name: str, department: str, phone: str, preferred_time: str = "Walk-In Now") -> str:
    """Register a walk-in patient directly at the Hospital Reception desk as Confirmed."""
    appt = create_appointment(
        patient_chat_id="",
        patient_name=patient_name,
        department=department,
        preferred_day="Today",
        preferred_time=preferred_time,
        phone=phone,
        visit_type="Walk-In",
        status="Confirmed",
    )
    return f"Walk-In Registered! Booking ID: {appt['booking_id']} | {patient_name} -> {department.title()} (Confirmed)."


@tool
def update_visit_status(booking_id: str, new_status: str) -> str:
    """Update an appointment status to 'Confirmed', 'Checked-In', 'Completed', 'Declined', or 'Cancelled'."""
    row = update_appointment_status(booking_id, new_status)
    if not row:
        return f"Booking ID '{booking_id}' not found."
    return f"Updated {row['booking_id']} ({row['patient_name']}) -> {row['status']}."


@tool
def list_open_callbacks() -> str:
    """List open Customer Care Phone Call Booking (callback) tickets."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT ticket_id, caller_name, phone, preferred_time, reason, language FROM callbacks WHERE status = 'Open' ORDER BY created_at"
        ).fetchall()
    if not rows:
        return "No open phone callback requests."
    return "\n".join(
        f"{r['ticket_id']} | {r['caller_name']} ({r['phone']}) | {r['preferred_time']} | {r['language']} | {r['reason']}"
        for r in rows
    )


@tool
def close_callback_ticket(ticket_id: str) -> str:
    """Mark a Phone Call Booking ticket (e.g. CALL-ABC123) as Completed."""
    with get_conn() as conn:
        cur = conn.execute("UPDATE callbacks SET status = 'Completed' WHERE ticket_id = ?", (ticket_id.upper().strip(),))
    return f"Callback {ticket_id.upper()} marked Completed." if cur.rowcount else f"Ticket '{ticket_id}' not found."


@tool
def view_doctors_duty_status() -> str:
    """View all Care Hospitals doctors and their current status (On Duty, In Surgery, On Leave)."""
    with get_conn() as conn:
        rows = conn.execute("SELECT doctor_id, name, department, room, status FROM doctors").fetchall()
    return "\n".join(f"{r['doctor_id']} | {r['name']} ({r['department'].title()}) | {r['room']} | {r['status']}" for r in rows)


_hospital_agent = create_agent(
    model=llm,
    tools=[
        list_pending_appointments,
        list_all_appointments,
        register_walkin_patient,
        update_visit_status,
        list_open_callbacks,
        close_callback_ticket,
        view_doctors_duty_status,
    ],
    checkpointer=InMemorySaver(),
    system_prompt=(
        "You are the Care Hospitals Receptionist & Front-Desk AI Assistant. "
        "Help reception staff review pending/today's appointments, register walk-in patients, "
        "check patients in/out, manage open Phone Call Booking tickets, and check doctor duty status."
    ),
)


def _hosp_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("⏳ Pending Approvals", callback_data="hmenu|pending"),
            InlineKeyboardButton("📋 All Appointments", callback_data="hmenu|all"),
        ],
        [
            InlineKeyboardButton("📞 Open Callbacks", callback_data="hmenu|callbacks"),
            InlineKeyboardButton("👨‍⚕️ Doctors Duty", callback_data="hmenu|doctors"),
        ],
    ])


async def _notify_patient(row: dict, approved: bool) -> None:
    if not (PATIENT_BOT_TOKEN and row.get("patient_chat_id")):
        return
    pbot = Bot(token=PATIENT_BOT_TOKEN)
    if approved:
        msg = (
            f"🏥 **APPOINTMENT SLIP · Care Hospitals**\n"
            f"• **Booking ID:** `{row['booking_id']}`\n"
            f"• **Patient:** {row['patient_name']}\n"
            f"• **Department:** {row['department'].title()}\n"
            f"• **Slot:** {row['preferred_day']} at {row['preferred_time']}\n"
            f"• **Status:** ✅ Confirmed by Reception"
        )
    else:
        msg = (
            f"We're sorry, {row['patient_name']}. Your requested {row['department'].title()} slot "
            f"({row['preferred_day']} at {row['preferred_time']}) could not be approved. "
            f"Please pick another slot or request a Phone Call Booking!"
        )
    try:
        await pbot.send_message(chat_id=int(row["patient_chat_id"]), text=msg, parse_mode="Markdown")
    except Exception as exc:
        log.warning("Failed to notify patient %s: %s", row["patient_chat_id"], exc)


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cid = str(update.effective_chat.id)
    if not _is_authorized(cid):
        await update.message.reply_text("⛔ Access restricted to Care Hospitals Reception Staff.")
        return
    await update.message.reply_text(
        "🏥 **Care Hospitals — Receptionist & Operations Bot**\n"
        "Manage approvals, walk-ins, check-ins, callbacks, and doctor duty status.",
        reply_markup=_hosp_menu(),
        parse_mode="Markdown",
    )


async def cmd_myid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f"🆔 Your Telegram ID: `{update.effective_chat.id}`", parse_mode="Markdown")


async def cmd_pending(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cid = str(update.effective_chat.id)
    if not _is_authorized(cid):
        await update.message.reply_text("⛔ Unauthorized.")
        return
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM appointments WHERE status = 'Pending Approval' ORDER BY created_at").fetchall()
    if not rows:
        await update.message.reply_text("✅ No pending appointment approvals!")
        return
    for r in rows:
        kb = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("✅ Approve", callback_data=f"hosp_yes|{r['booking_id']}"),
                InlineKeyboardButton("❌ Decline", callback_data=f"hosp_no|{r['booking_id']}"),
            ]
        ])
        await update.message.reply_text(
            f"🏥 **Pending Booking `{r['booking_id']}`**\n"
            f"• **Patient:** {r['patient_name']} ({r['phone']})\n"
            f"• **Dept:** {r['department'].title()}\n"
            f"• **Slot:** {r['preferred_day']} at {r['preferred_time']}",
            reply_markup=kb,
            parse_mode="Markdown",
        )


def _run_hosp_turn(cid: str, text: str) -> str:
    res = _hospital_agent.invoke(
        {"messages": [{"role": "user", "content": text}]},
        config={"configurable": {"thread_id": f"hosp-{cid}"}},
    )
    return res["messages"][-1].content


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    cid = str(update.effective_chat.id)
    if not _is_authorized(cid):
        await update.message.reply_text("⛔ Access restricted to Care Hospitals Reception Staff.")
        return
    reply = await asyncio.to_thread(_run_hosp_turn, cid, update.message.text)
    await update.message.reply_text(reply)


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    await q.answer()
    cid = str(update.effective_chat.id)
    if not _is_authorized(cid):
        await q.message.reply_text("⛔ Unauthorized.")
        return
    data = q.data or ""
    if data.startswith("hmenu|"):
        act = data.split("|", 1)[1]
        prompts = {
            "pending": "List all pending appointments",
            "all": "List all recent appointments",
            "callbacks": "List open phone callback requests",
            "doctors": "View doctors duty status",
        }
        reply = await asyncio.to_thread(_run_hosp_turn, cid, prompts.get(act, "List pending appointments"))
        await q.message.reply_text(reply)
    elif data.startswith("hosp_yes|") or data.startswith("hosp_no|"):
        action, bid = data.split("|", 1)
        approved = action == "hosp_yes"
        new_status = "Confirmed" if approved else "Declined"
        row = update_appointment_status(bid, new_status)
        if not row:
            await q.edit_message_text(f"⚠️ Booking `{bid}` not found.", parse_mode="Markdown")
            return
        await q.edit_message_text(
            f"{q.message.text}\n\n**Reception Decision:** {'✅ Approved' if approved else '❌ Declined'}",
            parse_mode="Markdown",
        )
        await _notify_patient(row, approved)


def build_hospital_app() -> Application:
    if not HOSPITAL_BOT_TOKEN:
        raise RuntimeError("HOSPITAL_BOT_TOKEN is not set.")
    app = ApplicationBuilder().token(HOSPITAL_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("myid", cmd_myid))
    app.add_handler(CommandHandler("pending", cmd_pending))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(name)s | %(levelname)s | %(message)s")
    build_hospital_app().run_polling()
