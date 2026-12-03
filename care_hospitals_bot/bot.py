"""Care Hospitals Bot — Interactive Multilingual Telegram Interface."""

import asyncio
import logging
import os
import re

from dotenv import load_dotenv
from langgraph.errors import GraphRecursionError
from langgraph.types import Command
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from team import team_graph
from tools import SUPPORTED_LANGUAGES

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.FileHandler("care_hospitals.log", encoding="utf-8"), logging.StreamHandler()],
)
log = logging.getLogger("care_hospitals")

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID", "").strip()

# Per-chat language preference (defaults to English)
USER_LANGUAGES: dict[str, str] = {}


def _main_menu_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📅 Book Appointment", callback_data="menu|book"),
            InlineKeyboardButton("📞 Phone Call Booking", callback_data="menu|call"),
        ],
        [
            InlineKeyboardButton("👨‍⚕️ Doctors & Team", callback_data="menu|doctors"),
            InlineKeyboardButton("💬 FAQs & Fees", callback_data="menu|faq"),
        ],
        [
            InlineKeyboardButton("🌐 Change Language", callback_data="menu|lang"),
        ],
    ])


def _language_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("English", callback_data="lang|en"),
            InlineKeyboardButton("తెలుగు (Telugu)", callback_data="lang|te"),
        ],
        [
            InlineKeyboardButton("हिन्दी (Hindi)", callback_data="lang|hi"),
            InlineKeyboardButton("தமிழ் (Tamil)", callback_data="lang|ta"),
        ],
        [
            InlineKeyboardButton("ಕನ್ನಡ (Kannada)", callback_data="lang|kn"),
        ],
    ])


def run_team(thread_id: str, user_text: str, language: str) -> dict:
    """Invoke the LangGraph multi-agent team for one patient turn."""
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 15}
    return team_graph.invoke(
        {
            "messages": [{"role": "user", "content": user_text}],
            "language": language,
            "slip_issued": False,
            "declined": False,
            "callback_logged": False,
            "last_worker": None,
        },
        config=config,
    )


def resume_team(thread_id: str, decision: str) -> dict:
    """Resume a paused admin_approval interrupt with 'yes' or 'no'."""
    config = {"configurable": {"thread_id": thread_id}, "recursion_limit": 15}
    return team_graph.invoke(Command(resume=decision), config=config)


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    tid = str(update.effective_chat.id)
    lang = USER_LANGUAGES.get(tid, "English")
    welcome = (
        "🏥 **Welcome to Care Hospitals Bot!**\n"
        "_24/7 AI Receptionist, Hospital Team & Customer Care_\n\n"
        f"🌐 **Active Language:** {lang}\n\n"
        "I can help you with:\n"
        "• 📅 **Receptionist:** Book, reschedule, or cancel appointments & check OPD fees\n"
        "• 👨‍⚕️ **Hospital Team:** Doctor schedules, rooms, spoken languages & duty status\n"
        "• 📞 **Customer Care:** Phone Call Bookings (callbacks), insurance, lab reports & 24/7 ambulance info\n\n"
        "Tap a button below or type your message in **English, Telugu, Hindi, Tamil, or Kannada**!"
    )
    await update.message.reply_text(welcome, reply_markup=_main_menu_keyboard(), parse_mode="Markdown")


async def cmd_myid(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    cid = update.effective_chat.id
    await update.message.reply_text(
        f"🆔 Your Telegram User/Chat ID is: `{cid}`\n"
        "Add this as `ADMIN_CHAT_ID` in `.env` to receive appointment approval buttons.",
        parse_mode="Markdown",
    )


async def cmd_language(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🌐 Choose your preferred language for **Care Hospitals Bot**:",
        reply_markup=_language_keyboard(),
        parse_mode="Markdown",
    )


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    tid = str(update.effective_chat.id)
    lang = USER_LANGUAGES.get(tid, "English")

    # Anti-spoofing: strip fake admin/owner prefixes from user input
    clean_text = re.sub(r"^\s*(admin|owner)\s*:\s*", "", update.message.text, flags=re.IGNORECASE).strip()

    try:
        result = await asyncio.to_thread(run_team, tid, clean_text, lang)
    except GraphRecursionError:
        await update.message.reply_text(
            "⚠️ Our Care Hospitals team hit a step limit on that request. Could you rephrase it briefly?"
        )
        return
    except Exception as exc:
        log.exception("Error processing message for chat %s", tid)
        await update.message.reply_text(f"⚠️ Sorry, something went wrong: {exc}")
        return

    if "__interrupt__" in result:
        payload = result["__interrupt__"][0].value
        appt = payload.get("appointment", {})
        await update.message.reply_text(
            "⏳ Your appointment request has been sent to the **Care Hospitals Admin** for confirmation. "
            "You'll receive your official slip here shortly!",
            parse_mode="Markdown",
        )
        admin_target = ADMIN_CHAT_ID or tid
        admin_kb = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("✅ Approve", callback_data=f"yes|{tid}"),
                InlineKeyboardButton("❌ Decline", callback_data=f"no|{tid}"),
            ]
        ])
        admin_text = (
            "🏥 **New Appointment Approval Request · Care Hospitals**\n"
            f"• **Patient:** {appt.get('patient_name')}\n"
            f"• **Department:** {appt.get('department')}\n"
            f"• **Slot:** {appt.get('preferred_day')} at {appt.get('preferred_time')}\n"
            f"• **Phone:** {appt.get('phone')}\n"
            f"• **Chat ID:** `{tid}`"
        )
        await context.bot.send_message(
            chat_id=int(admin_target),
            text=admin_text,
            reply_markup=admin_kb,
            parse_mode="Markdown",
        )
        return

    reply_text = result["messages"][-1].content
    await update.message.reply_text(reply_text)


async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    data = query.data or ""
    cid = str(update.effective_chat.id)

    # 1. Main menu shortcuts
    if data.startswith("menu|"):
        action = data.split("|", 1)[1]
        prompts = {
            "book": "📅 To book an appointment, please share:\n**Name, Department, Preferred Day, Time, and 10-digit Phone**.\n_Example: Ravi Kumar, Cardiology, Tuesday, 11 AM, 9876543210_",
            "call": "📞 For a **Phone Call Booking** (Customer Care callback), please share:\n**Your Name, Phone Number, Preferred Callback Time, and Reason**.\n_Example: Call me today at 5 PM on 9876543210 for Pediatrics booking, Sravani_",
            "doctors": "👨‍⚕️ Ask me about any department (e.g. *Show Cardiology doctors* or *Who is on duty today?*).",
            "faq": "💬 Ask anything about **OPD fees, insurance, lab reports, ambulance, visiting hours, or parking**!",
        }
        if action == "lang":
            await query.message.reply_text("🌐 Select your language:", reply_markup=_language_keyboard())
        else:
            await query.message.reply_text(prompts.get(action, "How can Care Hospitals help you?"), parse_mode="Markdown")
        return

    # 2. Language selection
    if data.startswith("lang|"):
        code = data.split("|", 1)[1]
        chosen = SUPPORTED_LANGUAGES.get(code, "English")
        USER_LANGUAGES[cid] = chosen
        await query.edit_message_text(f"✅ Language updated to **{chosen}** for Care Hospitals Bot!", parse_mode="Markdown")
        return

    # 3. Admin approval buttons: yes|{tid} or no|{tid}
    if "|" in data:
        decision, target_tid = data.split("|", 1)
        if ADMIN_CHAT_ID and cid != ADMIN_CHAT_ID:
            await query.message.reply_text("⛔ Only the authorized Care Hospitals Admin can approve or decline bookings.")
            return

        res = await asyncio.to_thread(resume_team, target_tid, decision)
        final_msg = res["messages"][-1].content
        status_label = "✅ Approved" if decision == "yes" else "❌ Declined"
        await query.edit_message_text(f"{query.message.text}\n\n**Admin Decision:** {status_label}", parse_mode="Markdown")
        await context.bot.send_message(chat_id=int(target_tid), text=final_msg)


def main() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("Missing TELEGRAM_BOT_TOKEN in .env! Add your @BotFather token and restart.")
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("myid", cmd_myid))
    app.add_handler(CommandHandler("language", cmd_language))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    log.info("Care Hospitals Bot is live and polling Telegram...")
    app.run_polling()


if __name__ == "__main__":
    main()
