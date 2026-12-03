"""Care Hospitals Bot — Specialist Agents (Receptionist, Hospital Team, Customer Care) & Admin Gate."""

import logging
import os
from typing import Optional

from langchain.agents import create_agent
from langchain_core.messages import AIMessage
from langgraph.types import interrupt
from pydantic import BaseModel, Field

from tools import (
    cancel_or_reschedule_appointment,
    get_consultation_fee,
    get_team_roster_summary,
    is_opd_open,
    list_supported_languages,
    llm,
    lookup_doctors,
    save_appointment,
    save_callback_request,
    search_hospital_faq,
    send_email,
)

log = logging.getLogger("care_hospitals")


class Appointment(BaseModel):
    patient_name: str = Field(description="Full name of the patient")
    department: str = Field(
        description="Department: general checkup, cardiology, pediatrics, orthopedics, dermatology, or blood test"
    )
    preferred_day: str = Field(description="Preferred day of the week, e.g. Monday, Tuesday")
    preferred_time: str = Field(description="Preferred time slot, e.g. 11:00 AM")
    phone: str = Field(description="Patient 10-digit contact phone number")


class AppointmentCheck(BaseModel):
    ready: bool = Field(
        description="True ONLY if the patient explicitly provided ALL 5 fields: name, department, day, time, and phone."
    )
    appointment: Optional[Appointment] = None


class CallbackRequest(BaseModel):
    caller_name: str = Field(description="Name of the caller requesting a phone call booking")
    phone: str = Field(description="10-digit phone number to call back")
    preferred_callback_time: str = Field(description="When Care Hospitals Customer Care should call, e.g. 'Today 4 PM'")
    reason: str = Field(description="Purpose of the phone call, e.g. 'Book Cardiology' or 'Insurance inquiry'")


class CallbackCheck(BaseModel):
    ready: bool = Field(
        description="True ONLY if the user explicitly requested a phone call / callback AND gave name, phone, preferred time, and reason."
    )
    callback: Optional[CallbackRequest] = None


_reception_agent = create_agent(
    model=llm,
    tools=[get_consultation_fee, is_opd_open, lookup_doctors, cancel_or_reschedule_appointment],
    system_prompt=(
        "You are the Care Hospitals Receptionist Agent. Help patients check consultation fees, OPD hours, "
        "doctor availability, cancel/reschedule bookings, and collect all 5 details needed for a new appointment: "
        "patient name, department, preferred day, preferred time, and 10-digit phone number. "
        "Ask politely for any missing fields. Always reply in the user's preferred language."
    ),
)

_hospital_team_agent = create_agent(
    model=llm,
    tools=[lookup_doctors, get_team_roster_summary, is_opd_open],
    system_prompt=(
        "You are the Care Hospitals Team & Doctors Coordinator Agent. Help patients and hospital staff "
        "check doctor profiles, qualifications, OPD room numbers, spoken languages, live duty status, "
        "and Emergency/ICU desk details. Never invent doctor names—always use lookup_doctors or "
        "get_team_roster_summary. Always reply in the user's preferred language."
    ),
)

_customer_care_agent = create_agent(
    model=llm,
    tools=[search_hospital_faq, list_supported_languages, get_consultation_fee, is_opd_open],
    system_prompt=(
        "You are the Care Hospitals Customer Care & Phone Call Booking Agent. Help patients with hospital policies, "
        "insurance, lab reports, ambulance/emergency info, language availability, and Phone Call Bookings (callbacks). "
        "If a patient wants a Phone Call Booking / callback, collect their name, phone number, preferred callback time, "
        "and reason. Always reply in the user's preferred language."
    ),
)

_appt_extractor = llm.with_structured_output(AppointmentCheck)
_callback_extractor = llm.with_structured_output(CallbackCheck)


def _language_instruction(state: dict) -> str:
    lang = state.get("language", "English")
    return (
        f"[Preferred Language: {lang}. If the user writes in another language like Telugu, Hindi, Tamil, or Kannada, "
        f"reply naturally in that language; otherwise reply in {lang}.]"
    )


def reception(state: dict) -> dict:
    """Receptionist node: handles fees, rescheduling, and collects all 5 appointment fields."""
    log.info("NODE reception | lang=%s", state.get("language", "English"))
    messages = [{"role": "system", "content": _language_instruction(state)}] + list(state["messages"])
    res = _reception_agent.invoke({"messages": messages})
    reply = res["messages"][-1]

    check = _appt_extractor.invoke(
        [
            {
                "role": "system",
                "content": (
                    "Check the conversation. Set ready=True ONLY if the user clearly provided all 5 fields for a NEW "
                    "appointment (patient_name, department, preferred_day, preferred_time, phone) and it was not cancelled."
                ),
            },
            *state["messages"],
        ]
    )

    if check.ready and check.appointment is not None:
        appt = check.appointment.model_dump()
        log.info("reception extracted complete appointment: %s", appt)
        return {
            "messages": [reply],
            "pending_appointment": appt,
            "slip_issued": False,
            "declined": False,
            "last_worker": "reception",
        }

    return {"messages": [reply], "last_worker": "reception"}


def hospital_team(state: dict) -> dict:
    """Hospital Team node: handles doctors directory, schedules, languages spoken, and internal team roster."""
    log.info("NODE hospital_team | lang=%s", state.get("language", "English"))
    messages = [{"role": "system", "content": _language_instruction(state)}] + list(state["messages"])
    res = _hospital_team_agent.invoke({"messages": messages})
    return {"messages": [res["messages"][-1]], "last_worker": "hospital_team"}


def customer_care(state: dict) -> dict:
    """Customer Care node: handles FAQs, multilingual support, and Phone Call Booking (callback) tickets."""
    log.info("NODE customer_care | lang=%s", state.get("language", "English"))
    lang = state.get("language", "English")

    cb_check = _callback_extractor.invoke(
        [
            {
                "role": "system",
                "content": (
                    "Check if the user requested a Phone Call Booking / callback AND gave caller_name, phone, "
                    "preferred_callback_time, and reason."
                ),
            },
            *state["messages"],
        ]
    )

    if cb_check.ready and cb_check.callback is not None and not state.get("callback_logged"):
        cb = cb_check.callback
        ticket_id = save_callback_request(
            caller_name=cb.caller_name,
            phone=cb.phone,
            preferred_callback_time=cb.preferred_callback_time,
            reason=cb.reason,
            language=lang,
        )
        msg_text = (
            f"📞 **Phone Call Booking Confirmed · Care Hospitals**\n"
            f"• **Ticket ID:** `{ticket_id}`\n"
            f"• **Caller:** {cb.caller_name}\n"
            f"• **Phone:** {cb.phone}\n"
            f"• **Callback Window:** {cb.preferred_callback_time}\n"
            f"• **Language:** {lang}\n"
            f"• **Reason:** {cb.reason}\n\n"
            f"Our Customer Care specialist will call you during your chosen window."
        )
        if lang != "English":
            translated = llm.invoke(
                f"Translate this hospital callback confirmation clearly into {lang}, keeping IDs/numbers exact:\n\n{msg_text}"
            )
            msg_text = translated.content
        return {
            "messages": [AIMessage(content=msg_text)],
            "callback_logged": True,
            "last_worker": "customer_care",
        }

    messages = [{"role": "system", "content": _language_instruction(state)}] + list(state["messages"])
    res = _customer_care_agent.invoke({"messages": messages})
    return {"messages": [res["messages"][-1]], "last_worker": "customer_care"}


def admin_approval(state: dict) -> dict:
    """Human-in-the-Loop gate: pauses graph until Hospital Admin approves or declines via Telegram."""
    appt = state["pending_appointment"]
    log.info("NODE admin_approval | pausing for %s", appt)
    decision = interrupt({"question": "Approve this Care Hospitals appointment?", "appointment": appt})
    approved = str(decision).strip().lower() in {"yes", "y", "approve", "approved", "true"}
    return {"approved": approved}


def operations(state: dict) -> dict:
    """Operations node: saves approved appointment, sends email alert, and issues official slip."""
    appt = state["pending_appointment"]
    lang = state.get("language", "English")
    booking_id, storage_msg = save_appointment(
        patient_name=appt["patient_name"],
        department=appt["department"],
        preferred_day=appt["preferred_day"],
        preferred_time=appt["preferred_time"],
        phone=appt["phone"],
        language=lang,
    )
    admin_email = os.getenv("ADMIN_EMAIL", "").strip()
    if admin_email:
        send_email(
            admin_email,
            f"Care Hospitals Booking Confirmed: {booking_id}",
            f"Patient: {appt['patient_name']}\nDepartment: {appt['department']}\n"
            f"Slot: {appt['preferred_day']} at {appt['preferred_time']}\nPhone: {appt['phone']}\nLanguage: {lang}",
        )

    slip = (
        f"🏥 **APPOINTMENT SLIP · Care Hospitals**\n"
        f"• **Booking ID:** `{booking_id}`\n"
        f"• **Patient:** {appt['patient_name']}\n"
        f"• **Department:** {appt['department'].title()}\n"
        f"• **Slot:** {appt['preferred_day']} at {appt['preferred_time']}\n"
        f"• **Phone:** {appt['phone']}\n"
        f"• **Language:** {lang}\n"
        f"• **Status:** Confirmed ({storage_msg})"
    )
    if lang != "English":
        translated = llm.invoke(
            f"Translate this hospital appointment slip clearly into {lang}, keeping IDs and numbers exact:\n\n{slip}"
        )
        slip = translated.content

    return {
        "messages": [AIMessage(content=slip)],
        "pending_appointment": None,
        "slip_issued": True,
        "last_worker": "operations",
    }


def decline(state: dict) -> dict:
    """Decline node: informs the patient politely if Admin declines the slot."""
    appt = state["pending_appointment"]
    lang = state.get("language", "English")
    msg = (
        f"We're sorry, {appt['patient_name']}. Your requested {appt['department']} slot on "
        f"{appt['preferred_day']} at {appt['preferred_time']} could not be approved by our Hospital Admin. "
        f"Please suggest another day/time or request a Phone Call Booking!"
    )
    if lang != "English":
        msg = llm.invoke(f"Translate politely into {lang}:\n\n{msg}").content
    return {
        "messages": [AIMessage(content=msg)],
        "pending_appointment": None,
        "declined": True,
        "last_worker": "decline",
    }
