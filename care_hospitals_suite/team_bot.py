"""Bot 3: Care Hospitals Doctor Team & Chairman Bot (Private Per-Doctor Sessions)."""

import asyncio
import logging
import os
from contextvars import ContextVar
from uuid import uuid4

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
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
    create_leave_request,
    get_conn,
    get_doctor_by_telegram,
    llm,
    login_doctor,
    logout_doctor,
    update_leave_status,
)

load_dotenv()
log = logging.getLogger("team_bot")

TEAM_BOT_TOKEN = os.getenv("TEAM_BOT_TOKEN", "").strip()
CHAIRMAN_CHAT_ID = os.getenv("CHAIRMAN_CHAT_ID", "").strip()

_current_doc_id: ContextVar[str] = ContextVar("team_doc_id", default="")
_current_doc_chat: ContextVar[str] = ContextVar("team_doc_chat", default="")


@tool
def my_operations_summary(patient_name: str = "") -> str:
    """Count and list operations/surgeries ONLY for the currently logged-in doctor.
    Optionally pass patient_name to count operations for a specific person."""
    doc_id = _current_doc_id.get()
    with get_conn() as conn:
        if patient_name.strip():
            rows = conn.execute(
                "SELECT * FROM operations WHERE doctor_id = ? AND lower(patient_name) LIKE ? ORDER BY scheduled_date DESC",
                (doc_id, f"%{patient_name.lower().strip()}%"),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM operations WHERE doctor_id = ? ORDER BY scheduled_date DESC",
                (doc_id,),
            ).fetchall()
    if not rows:
        target = f" for '{patient_name}'" if patient_name.strip() else ""
        return f"No operations found{target} under your Doctor ID ({doc_id})."
    total = len(rows)
    completed = sum(1 for r in rows if r["status"] == "Completed")
    scheduled = sum(1 for r in rows if r["status"] in {"Scheduled", "In-OT"})
    details = "\n".join(
        f"• {r['op_id']} | {r['patient_name']} | {r['procedure_name']} | {r['scheduled_date']} {r['scheduled_time']} ({r['ot_room']}) — {r['status']}"
        for r in rows
    )
    return f"Total: {total} (Scheduled/In-OT: {scheduled}, Completed: {completed})\n{details}"


@tool
def my_scheduled_operations() -> str:
    """List upcoming Scheduled or In-OT operations for the currently logged-in doctor."""
    doc_id = _current_doc_id.get()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM operations WHERE doctor_id = ? AND status IN ('Scheduled', 'In-OT') ORDER BY scheduled_date, scheduled_time",
            (doc_id,),
        ).fetchall()
    if not rows:
        return "You have no upcoming scheduled operations."
    return "\n".join(
        f"• {r['op_id']} | {r['patient_name']} | {r['procedure_name']} | {r['scheduled_date']} {r['scheduled_time']} | {r['ot_room']} | {r['status']}"
        for r in rows
    )


@tool
def schedule_operation(patient_name: str, procedure_name: str, scheduled_date: str, scheduled_time: str, ot_room: str, notes: str = "") -> str:
    """Schedule a new surgery/operation under the currently logged-in doctor."""
    doc_id = _current_doc_id.get()
    op_id = f"OP-{str(uuid4())[:4].upper()}"
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO operations VALUES (?, ?, ?, ?, ?, ?, ?, 'Scheduled', ?)",
            (op_id, doc_id, patient_name, procedure_name, scheduled_date, scheduled_time, ot_room, notes),
        )
    return f"Operation Scheduled: {op_id} | {patient_name} ({procedure_name}) on {scheduled_date} at {scheduled_time} in {ot_room}."


@tool
def update_operation_status(op_id: str, new_status: str) -> str:
    """Update one of your own operations (Scheduled, In-OT, Completed, Cancelled)."""
    doc_id = _current_doc_id.get()
    with get_conn() as conn:
        cur = conn.execute(
            "UPDATE operations SET status = ? WHERE upper(op_id) = ? AND doctor_id = ?",
            (new_status, op_id.upper().strip(), doc_id),
        )
    return f"Operation {op_id.upper()} updated to {new_status}." if cur.rowcount else f"Operation '{op_id}' not found under your ID."


@tool
def my_opd_appointments() -> str:
    """View OPD patients currently booked with the logged-in doctor."""
    doc_id = _current_doc_id.get()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT booking_id, patient_name, preferred_day, preferred_time, visit_type, status FROM appointments WHERE doctor_id = ? ORDER BY created_at DESC LIMIT 15",
            (doc_id,),
        ).fetchall()
    if not rows:
        return "No OPD appointments assigned to you yet."
    return "\n".join(
        f"• {r['booking_id']} | {r['patient_name']} ({r['visit_type']}) | {r['preferred_day']} {r['preferred_time']} | {r['status']}"
        for r in rows
    )


@tool
def update_my_duty_status(new_status: str) -> str:
    """Update your own live duty status ('On Duty', 'In Surgery', or 'On Leave')."""
    doc_id = _current_doc_id.get()
    with get_conn() as conn:
        conn.execute("UPDATE doctors SET status = ? WHERE doctor_id = ?", (new_status, doc_id))
    return f"Your duty status is now '{new_status}'."


@tool
def submit_leave_to_chairman(start_date: str, end_date: str, reason: str, cover_doctor: str) -> str:
    """Submit a formal leave permission request to the Care Hospitals Chairman for approval."""
    doc_id = _current_doc_id.get()
    chat_id = _current_doc_chat.get()
    leave_id = create_leave_request(doc_id, chat_id, start_date, end_date, reason, cover_doctor)
    return (
        f"Leave Request {leave_id} submitted to Chairman for {start_date} to {end_date} "
        f"(Cover: {cover_doctor}). Status: Pending Chairman Approval."
    )


@tool
def my_leave_history() -> str:
    """View the logged-in doctor's own leave requests and Chairman decisions."""
    doc_id = _current_doc_id.get()
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT leave_id, start_date, end_date, reason, cover_doctor, status FROM leave_requests WHERE doctor_id = ? ORDER BY created_at DESC",
            (doc_id,),
        ).fetchall()
    if not rows:
        return "You have no leave requests on record."
    return "\n".join(
        f"• {r['leave_id']} | {r['start_date']} to {r['end_date']} | Cover: {r['cover_doctor']} | {r['status']}"
        for r in rows
    )


_team_agent = create_agent(
    model=llm,
    tools=[
        my_operations_summary,
        my_scheduled_operations,
        schedule_operation,
        update_operation_status,
        my_opd_appointments,
        update_my_duty_status,
        submit_leave_to_chairman,
        my_leave_history,
    ],
    checkpointer=InMemorySaver(),
    system_prompt=(
        "You are the Care Hospitals Private Doctor Team Assistant. "
        "You serve ONLY the currently authenticated doctor—never mention or guess data for other doctors. "
        "Help the doctor track operations/surgeries (including counts per patient), manage OT schedules, "
        "view their OPD patients, update duty status, and submit leave requests to the Chairman."
    ),
)


def _doctor_menu() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔪 My Operations", callback_data="tmenu|ops"),
            InlineKeyboardButton("📅 Scheduled OTs", callback_data="tmenu|sched"),
        ],
        [
            InlineKeyboardButton("🧑 My OPD Patients", callback_data="tmenu|opd"),
            InlineKeyboardButton("📝 Request Leave", callback_data="tmenu|leave"),
        ],
    ])


def _run_doctor_turn(doc: dict, chat_id: str, text: str) -> tuple[str, list[str]]:
    t1 = _current_doc_id.set(doc["doctor_id"])
    t2 = _current_doc_chat.set(chat_id)
    try:
        with get_conn() as conn:
            before_leaves = {
                r[0] for r in conn.execute("SELECT leave_id FROM leave_requests WHERE doctor_id = ?", (doc["doctor_id"],)).fetchall()
            }
        res = _team_agent.invoke(
            {
                "messages": [
                    {
                        "role": "system",
                        "content": f"Authenticated Doctor: {doc['name']} ({doc['doctor_id']}, {doc['department'].title()}, Status: {doc['status']}).",
                    },
                    {"role": "user", "content": text},
                ]
            },
            config={"configurable": {"thread_id": f"doc-{doc['doctor_id']}"}},
        )
        with get_conn() as conn:
            after_leaves = {
                r[0] for r in conn.execute("SELECT leave_id FROM leave_requests WHERE doctor_id = ?", (doc["doctor_id"],)).fetchall()
            }
        new_leaves = list(after_leaves - before_leaves)
        return res["messages"][-1].content, new_leaves
    finally:
        _current_doc_id.reset(t1)
        _current_doc_chat.reset(t2)


async def _notify_chairman(context: ContextTypes.DEFAULT_TYPE, doc: dict, leave_id: str) -> None:
    if not CHAIRMAN_CHAT_ID:
        return
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM leave_requests WHERE leave_id = ?", (leave_id,)).fetchone()
    if not row:
        return
    kb = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Approve Leave", callback_data=f"leave_yes|{leave_id}"),
            InlineKeyboardButton("❌ Decline Leave", callback_data=f"leave_no|{leave_id}"),
        ]
    ])
    msg = (
        f"📋 **Doctor Leave Request for Chairman Approval**\n"
        f"• **Leave ID:** `{leave_id}`\n"
        f"• **Doctor:** {doc['name']} ({doc['doctor_id']} · {doc['department'].title()})\n"
        f"• **Dates:** {row['start_date']} to {row['end_date']}\n"
        f"• **Cover Doctor:** {row['cover_doctor']}\n"
        f"• **Reason:** {row['reason']}"
    )
    await context.bot.send_message(chat_id=int(CHAIRMAN_CHAT_ID), text=msg, reply_markup=kb, parse_mode="Markdown")


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cid = str(update.effective_chat.id)
    doc = get_doctor_by_telegram(cid)
    if doc:
        await update.message.reply_text(
            f"👨‍⚕️ **Care Hospitals Private Doctor Workspace**\n"
            f"Logged in as: **{doc['name']}** (`{doc['doctor_id']}` · {doc['department'].title()})\n"
            f"All chats and records here are strictly private to your account.",
            reply_markup=_doctor_menu(),
            parse_mode="Markdown",
        )
    else:
        await update.message.reply_text(
            "🔐 **Care Hospitals — Private Doctor Team Bot**\n\n"
            "To protect patient & surgery privacy, please log in with your Doctor ID and PIN:\n"
            "`/login DOC-102 1022`\n\n"
            "*(Use `/myid` to view your Telegram ID if you are the Chairman.)*",
            parse_mode="Markdown",
        )


async def cmd_login(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cid = str(update.effective_chat.id)
    if len(context.args) != 2:
        await update.message.reply_text("Usage: `/login <DOCTOR_ID> <PIN>` (example: `/login DOC-102 1022`)", parse_mode="Markdown")
        return
    ok, msg = login_doctor(context.args[0], context.args[1], cid)
    if ok:
        await update.message.reply_text(f"✅ {msg}", reply_markup=_doctor_menu())
    else:
        await update.message.reply_text(f"⛔ {msg}")


async def cmd_logout(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = logout_doctor(str(update.effective_chat.id))
    await update.message.reply_text(f"🔒 {msg}")


async def cmd_myid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f"🆔 Your Telegram ID: `{update.effective_chat.id}`", parse_mode="Markdown")


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    cid = str(update.effective_chat.id)
    doc = get_doctor_by_telegram(cid)
    if not doc:
        await update.message.reply_text("🔒 Please log in first using `/login <DOCTOR_ID> <PIN>`.", parse_mode="Markdown")
        return
    reply, new_leaves = await asyncio.to_thread(_run_doctor_turn, doc, cid, update.message.text)
    await update.message.reply_text(reply)
    for lid in new_leaves:
        await _notify_chairman(context, doc, lid)


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    q = update.callback_query
    await q.answer()
    cid = str(update.effective_chat.id)
    data = q.data or ""

    if data.startswith("tmenu|"):
        doc = get_doctor_by_telegram(cid)
        if not doc:
            await q.message.reply_text("🔒 Please log in first with `/login <DOCTOR_ID> <PIN>`.", parse_mode="Markdown")
            return
        act = data.split("|", 1)[1]
        if act == "leave":
            await q.message.reply_text(
                "📝 To request leave from the Chairman, send:\n**Start Date, End Date, Reason, and Cover Doctor**.",
                parse_mode="Markdown",
            )
            return
        prompts = {
            "ops": "Show my complete operations summary",
            "sched": "Show my scheduled operations",
            "opd": "Show my OPD appointments",
        }
        reply, _ = await asyncio.to_thread(_run_doctor_turn, doc, cid, prompts.get(act, "Show my operations"))
        await q.message.reply_text(reply)

    elif data.startswith("leave_yes|") or data.startswith("leave_no|"):
        if CHAIRMAN_CHAT_ID and cid != CHAIRMAN_CHAT_ID:
            await q.message.reply_text("⛔ Only the Care Hospitals Chairman can approve or decline doctor leave.")
            return
        action, leave_id = data.split("|", 1)
        approved = action == "leave_yes"
        row = update_leave_status(leave_id, approved)
        if not row:
            await q.edit_message_text(f"⚠️ Leave ID `{leave_id}` not found.", parse_mode="Markdown")
            return
        decision_txt = "✅ Approved by Chairman" if approved else "❌ Declined by Chairman"
        await q.edit_message_text(f"{q.message.text}\n\n**Chairman Decision:** {decision_txt}", parse_mode="Markdown")
        await context.bot.send_message(
            chat_id=int(row["doctor_chat_id"]),
            text=f"📋 **Leave Update (`{leave_id}`):** {decision_txt} ({row['start_date']} to {row['end_date']}).",
            parse_mode="Markdown",
        )


def build_team_app() -> Application:
    if not TEAM_BOT_TOKEN:
        raise RuntimeError("TEAM_BOT_TOKEN is not set.")
    app = ApplicationBuilder().token(TEAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("login", cmd_login))
    app.add_handler(CommandHandler("logout", cmd_logout))
    app.add_handler(CommandHandler("myid", cmd_myid))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(name)s | %(levelname)s | %(message)s")
    build_team_app().run_polling()
