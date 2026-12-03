"""Day 9 tools: Hospital tools + Google Sheets (with CSV backup) and Gmail SMTP adapters."""

import csv
import logging
import os
import smtplib
from email.message import EmailMessage

import chromadb
import gspread
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_groq import ChatGroq

load_dotenv()
log = logging.getLogger("team")
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)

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

os.makedirs("data", exist_ok=True)
_chroma = chromadb.PersistentClient(path="data/chroma")
faq = _chroma.get_or_create_collection(name="careplus_hospital_faq")
faq.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))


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
def search_hospital_faq(question: str) -> str:
    """Search CarePlus Hospital policies and FAQs: tele-consultation, payment,
    cancellation, lab reports, insurance, visiting hours, pharmacy, parking, and ambulance."""
    results = faq.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])


def save_appointment_csv(appointment: dict, path: str = "data/appointments.csv") -> None:
    """Backup persistence: append one approved appointment to local CSV."""
    os.makedirs("data", exist_ok=True)
    is_new = not os.path.exists(path)
    with open(path, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["patient_name", "department", "visits", "date", "teleconsult", "total"],
        )
        if is_new:
            writer.writeheader()
        writer.writerow(appointment)


def _get_sheet():
    """Authorize Google Sheets service account lazily when credentials.json exists."""
    gc = gspread.service_account(filename="credentials.json")
    return gc.open_by_key(os.environ["SHEET_ID"]).sheet1


def save_appointment(appointment: dict) -> None:
    """Save approved appointment to Google Sheets, falling back to CSV on any error."""
    row = [
        appointment["patient_name"],
        appointment["department"],
        appointment["visits"],
        appointment["date"],
        appointment["teleconsult"],
        appointment["total"],
    ]
    try:
        sheet = _get_sheet()
        sheet.append_row(row)
        log.info("sheets: row added for %s", appointment["patient_name"])
    except Exception:
        log.exception("Sheets failed; saved to CSV instead")
        save_appointment_csv(appointment)


def send_email(to: str, subject: str, body: str) -> None:
    """Send an appointment slip copy via Gmail SMTP_SSL using an App Password."""
    msg = EmailMessage()
    msg["From"] = os.environ["GMAIL_ADDRESS"]
    msg["To"] = to
    msg["Subject"] = subject
    msg.set_content(body)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
            server.login(os.environ["GMAIL_ADDRESS"], os.environ["GMAIL_APP_PASSWORD"])
            server.send_message(msg)
        log.info("gmail: sent '%s'", subject)
    except Exception:
        log.exception("Email failed")  # Appointment is already saved; do not stop the team
