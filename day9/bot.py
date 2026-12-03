"""Day 9 bot.py: Async Telegram adapter with inline approval buttons for CarePlus Hospital."""

import asyncio
import logging
import os
import uuid

from langgraph.errors import GraphRecursionError
from langgraph.types import Command
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[logging.FileHandler("team.log"), logging.StreamHandler()],
)
logging.getLogger("httpx").setLevel(logging.WARNING)  # Hide Telegram polling HTTP noise

from team import graph  # noqa: E402  (tools.py loads .env)

log = logging.getLogger("team")
ADMIN_CHAT_ID = int(os.environ["ADMIN_CHAT_ID"])
pending: dict[str, int] = {}  # thread_id -> patient chat_id


def run_team(payload, tid: str) -> dict:
    """Run the synchronous LangGraph team in a worker thread."""
    config = {"configurable": {"thread_id": tid}, "recursion_limit": 15}
    return graph.invoke(payload, config)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command."""
    await update.message.reply_text(
        "Hello! I'm the CarePlus Hospital assistant. Ask about fees, timings, policies, or book an appointment."
    )


async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /myid command so the admin can retrieve their Telegram chat ID."""
    await update.message.reply_text(f"Your chat id is {update.effective_chat.id}")


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle incoming text messages from patients or the hospital admin."""
    chat_id = update.effective_chat.id
    text = update.message.text.strip()

    # Prevent patients from spoofing Admin/Owner commands by typing "Admin:" or "Owner:"
    for prefix in ("admin:", "owner:"):
        if text.lower().startswith(prefix):
            text = text[len(prefix):].strip()

    if chat_id == ADMIN_CHAT_ID:
        text = "Admin: " + text

    tid = str(uuid.uuid4())
    log.info("telegram: new request from %s", "admin" if chat_id == ADMIN_CHAT_ID else "patient")

    try:
        result = await asyncio.to_thread(run_team, {"message": text, "done": []}, tid)
    except GraphRecursionError:
        await update.message.reply_text(
            "Sorry, that took longer than expected. The hospital front desk will reply personally."
        )
        return
    except Exception:
        log.exception("team error")
        await update.message.reply_text("Sorry, something went wrong. Please try again in a minute.")
        return

    if "__interrupt__" in result:
        a = result["__interrupt__"][0].value["appointment"]
        pending[tid] = chat_id
        buttons = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("Approve", callback_data=f"yes|{tid}"),
                    InlineKeyboardButton("Decline", callback_data=f"no|{tid}"),
                ]
            ]
        )
        mode = "tele-consultation" if a["teleconsult"] else "in-person"
        await context.bot.send_message(
            ADMIN_CHAT_ID,
            f"New appointment: {a['patient_name']} · {a['visits']} x {a['department']} ({mode}) "
            f"· {a['date']} · Rs {a['total']}",
            reply_markup=buttons,
        )

    await update.message.reply_text(result.get("reply", "Thanks! We'll get back to you."))


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle Approve / Decline inline button taps from the hospital admin."""
    query = update.callback_query
    await query.answer()

    if query.from_user.id != ADMIN_CHAT_ID:
        return  # Only the verified admin can approve or decline

    answer, tid = query.data.split("|")
    patient_chat_id = pending.pop(tid, None)
    if patient_chat_id is None:
        await query.edit_message_text("Already handled.")
        return

    result = await asyncio.to_thread(run_team, Command(resume=answer), tid)
    status_label = "\nApproved" if answer == "yes" else "\nDeclined"
    await query.edit_message_text(query.message.text + status_label)
    await context.bot.send_message(patient_chat_id, result["reply"])


def main() -> None:
    """Start the Telegram polling bot."""
    app = Application.builder().token(os.environ["TELEGRAM_BOT_TOKEN"]).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
