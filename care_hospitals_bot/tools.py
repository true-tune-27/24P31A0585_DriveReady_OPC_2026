"""Care Hospitals Bot — Tools, Doctors Directory, Multilingual FAQs, and Storage Adapters."""

import csv
import logging
import os
import smtplib
from datetime import datetime
from email.message import EmailMessage
from uuid import uuid4

import chromadb
import gspread
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_groq import ChatGroq

load_dotenv()
log = logging.getLogger("care_hospitals")
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)

SUPPORTED_LANGUAGES: dict[str, str] = {
    "en": "English",
    "te": "Telugu (తెలుగు)",
    "hi": "Hindi (हिन्दी)",
    "ta": "Tamil (தமிழ்)",
    "kn": "Kannada (ಕನ್ನಡ)",
}

FEES: dict[str, int] = {
    "general checkup": 500,
    "cardiology": 1200,
    "pediatrics": 700,
    "orthopedics": 900,
    "dermatology": 800,
    "blood test": 400,
}

OPD_HOURS: dict[str, str] = {
    "monday": "9:00 AM to 6:00 PM",
    "tuesday": "9:00 AM to 6:00 PM",
    "wednesday": "9:00 AM to 6:00 PM",
    "thursday": "9:00 AM to 6:00 PM",
    "friday": "9:00 AM to 6:00 PM",
    "saturday": "9:00 AM to 6:00 PM",
    "sunday": "OPD closed (24/7 Emergency & Trauma Care open)",
}

DOCTORS: list[dict[str, str]] = [
    {
        "id": "DOC-101",
        "name": "Dr. Kavitha Rao",
        "department": "general checkup",
        "qualification": "MBBS, MD (General Medicine)",
        "days": "Mon - Sat",
        "timings": "9:00 AM - 2:00 PM",
        "room": "OPD Room 101",
        "languages": "English, Telugu, Hindi",
        "status": "On Duty",
    },
    {
        "id": "DOC-102",
        "name": "Dr. Priya Nair",
        "department": "cardiology",
        "qualification": "MBBS, DM (Cardiology)",
        "days": "Mon, Tue, Thu, Sat",
        "timings": "10:00 AM - 4:00 PM",
        "room": "Heart Wing 204",
        "languages": "English, Hindi, Tamil",
        "status": "On Duty",
    },
    {
        "id": "DOC-103",
        "name": "Dr. Arjun Reddy",
        "department": "pediatrics",
        "qualification": "MBBS, MD (Pediatrics)",
        "days": "Mon - Sat",
        "timings": "10:00 AM - 6:00 PM",
        "room": "Child Care 108",
        "languages": "English, Telugu, Kannada",
        "status": "On Duty",
    },
    {
        "id": "DOC-104",
        "name": "Dr. Vikram Singh",
        "department": "orthopedics",
        "qualification": "MBBS, MS (Orthopedics)",
        "days": "Tue, Wed, Fri, Sat",
        "timings": "11:00 AM - 5:00 PM",
        "room": "Ortho Block 302",
        "languages": "English, Hindi",
        "status": "In Surgery until 1:00 PM",
    },
    {
        "id": "DOC-105",
        "name": "Dr. Ananya Sharma",
        "department": "dermatology",
        "qualification": "MBBS, MD (Dermatology)",
        "days": "Mon, Wed, Fri",
        "timings": "2:00 PM - 6:00 PM",
        "room": "Skin Clinic 210",
        "languages": "English, Hindi, Telugu",
        "status": "On Duty",
    },
    {
        "id": "DOC-106",
        "name": "Dr. Meera Iyer",
        "department": "blood test",
        "qualification": "MBBS, MD (Pathology)",
        "days": "Mon - Sun",
        "timings": "7:00 AM - 7:00 PM",
        "room": "Diagnostics Lab G-02",
        "languages": "English, Tamil, Kannada",
        "status": "On Duty",
    },
]

FAQS: dict[str, str] = {
    "opd_hours": "Care Hospitals OPD hours are Monday to Saturday 9:00 AM to 6:00 PM. Emergency & Trauma Care is open 24/7.",
    "phone_booking": "Patients can book appointments or request a Phone Call Booking in English, Telugu, Hindi, Tamil, or Kannada via our Customer Care helpline (+91-40-6165-6565) or right here on Telegram.",
    "languages": "Care Hospitals supports English, Telugu, Hindi, Tamil, and Kannada across Reception, Customer Care, and our Doctors.",
    "teleconsult": "Online video tele-consultation is available for General Checkup, Pediatrics, and Dermatology.",
    "payment": "We accept UPI, credit/debit cards, net banking, and cash at Billing Counter 1. Tele-consultations are prepaid via UPI.",
    "cancellation": "Appointment cancellation or rescheduling is free up to 6 hours before the scheduled slot.",
    "lab_reports": "Routine blood test reports are ready within 6 hours and sent via Telegram, WhatsApp, or email.",
    "insurance": "Cashless insurance is supported for inpatient admissions (Star Health, HDFC Ergo, ICICI Lombard, Niva Bupa). OPD visits require direct payment.",
    "visiting_hours": "Inpatient visiting hours are 11:00 AM to 1:00 PM and 5:00 PM to 7:00 PM daily. ICU visits are restricted to 15 minutes per pass.",
    "pharmacy": "Our 24/7 Care Pharmacy is located on the Ground Floor near Main Reception.",
    "ambulance": "24/7 Advanced Life Support (ALS) Ambulance dispatch is available via the Emergency Desk (+91-40-6165-9999).",
    "parking": "Free basement parking and wheelchair assistance are available at Gate 1.",
}

os.makedirs("data", exist_ok=True)
_chroma = chromadb.PersistentClient(path="data/chroma")
_faq_collection = _chroma.get_or_create_collection(name="care_hospitals_faq")
_faq_collection.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))

APPOINTMENTS_CSV = os.path.join("data", "appointments.csv")
CALLBACKS_CSV = os.path.join("data", "callbacks.csv")


@tool
def get_consultation_fee(department: str, visits: int = 1) -> str:
    """Get the consultation or test fee in INR for a Care Hospitals department."""
    fee = FEES.get(department.lower().strip())
    if fee is None:
        return f"'{department}' is not listed. Available departments: {', '.join(FEES)}."
    return f"{visits} x {department.title()} = Rs {fee * visits}"


@tool
def is_opd_open(day: str) -> str:
    """Check Care Hospitals OPD timings for a day of the week (e.g., 'monday', 'sunday')."""
    hours = OPD_HOURS.get(day.lower().strip())
    if not hours:
        return f"'{day}' is not a valid day of the week."
    return f"On {day.title()}, {hours}."


@tool
def search_hospital_faq(question: str) -> str:
    """Search Care Hospitals policies, phone booking, languages, insurance, lab reports, ambulance, and visiting hours."""
    results = _faq_collection.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])


@tool
def lookup_doctors(department: str = "") -> str:
    """Look up Care Hospitals doctors, qualifications, schedules, rooms, spoken languages, and live duty status.
    Pass a department name (e.g. 'cardiology') or leave empty to list all doctors."""
    dept = department.lower().strip()
    matches = [d for d in DOCTORS if not dept or dept in d["department"] or dept in d["name"].lower()]
    if not matches:
        return f"No doctors found for '{department}'. Departments: {', '.join(FEES)}."
    lines = []
    for d in matches:
        lines.append(
            f"{d['id']} | {d['name']} ({d['department'].title()}) - {d['qualification']} | "
            f"{d['days']} {d['timings']} | {d['room']} | Languages: {d['languages']} | Status: {d['status']}"
        )
    return "\n".join(lines)


@tool
def get_team_roster_summary() -> str:
    """Get internal Hospital Team summary: on-duty doctors, emergency wing status, ICU beds, and staff shift info."""
    on_duty = [f"{d['name']} ({d['department'].title()} - {d['status']})" for d in DOCTORS]
    return (
        "Care Hospitals Team Live Roster:\n"
        + "\n".join(f"- {item}" for item in on_duty)
        + "\n- Emergency & Trauma Bay: 24/7 Active (2 ALS Ambulances on standby)"
        + "\n- ICU / Ward Coordinator Desk: Ext. 402"
    )


@tool
def list_supported_languages() -> str:
    """List all languages supported by Care Hospitals Bot and Customer Care."""
    return "Care Hospitals supports: " + ", ".join(SUPPORTED_LANGUAGES.values())


@tool
def cancel_or_reschedule_appointment(patient_name: str, phone: str, action: str, new_slot: str = "") -> str:
    """Cancel or reschedule an existing appointment in local records by patient name and phone number."""
    if not os.path.exists(APPOINTMENTS_CSV):
        return "No existing appointments found in the system yet."
    rows = []
    updated = False
    with open(APPOINTMENTS_CSV, newline="", encoding="utf-8") as f:
        reader = list(csv.reader(f))
    if not reader:
        return "No existing appointments found."
    header, body = reader[0], reader[1:]
    for row in body:
        if len(row) >= 5 and patient_name.lower() in row[1].lower() and phone.strip() in row[5]:
            if action.lower() == "cancel":
                row[6] = "Cancelled"
            else:
                row[3] = new_slot or row[3]
                row[6] = f"Rescheduled ({new_slot})"
            updated = True
        rows.append(row)
    if not updated:
        return f"Could not find an active appointment for {patient_name} ({phone})."
    with open(APPOINTMENTS_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    return f"Appointment {action.lower()}led for {patient_name} ({phone})."


def save_appointment_csv(
    booking_id: str,
    patient_name: str,
    department: str,
    preferred_day: str,
    preferred_time: str,
    phone: str,
    language: str = "English",
    status: str = "Confirmed",
) -> str:
    """Save an approved appointment to local data/appointments.csv."""
    exists = os.path.exists(APPOINTMENTS_CSV)
    with open(APPOINTMENTS_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not exists:
            writer.writerow(
                ["Booking ID", "Patient Name", "Department", "Day", "Time", "Phone", "Status", "Language", "Created At"]
            )
        writer.writerow([
            booking_id,
            patient_name,
            department,
            preferred_day,
            preferred_time,
            phone,
            status,
            language,
            datetime.now().strftime("%Y-%m-%d %H:%M"),
        ])
    return f"Saved to {APPOINTMENTS_CSV} (ID: {booking_id})"


def save_appointment(
    patient_name: str,
    department: str,
    preferred_day: str,
    preferred_time: str,
    phone: str,
    language: str = "English",
) -> tuple[str, str]:
    """Save appointment to Google Sheets if configured, otherwise fall back to CSV. Returns (booking_id, storage_msg)."""
    booking_id = f"CARE-{str(uuid4())[:6].upper()}"
    sheet_id = os.getenv("SHEET_ID", "").strip()
    creds_path = os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json").strip()

    if sheet_id and os.path.exists(creds_path):
        try:
            gc = gspread.service_account(filename=creds_path)
            ws = gc.open_by_key(sheet_id).sheet1
            if not ws.get_all_values():
                ws.append_row(
                    ["Booking ID", "Patient Name", "Department", "Day", "Time", "Phone", "Status", "Language", "Created At"]
                )
            ws.append_row([
                booking_id,
                patient_name,
                department,
                preferred_day,
                preferred_time,
                phone,
                "Confirmed",
                language,
                datetime.now().strftime("%Y-%m-%d %H:%M"),
            ])
            save_appointment_csv(booking_id, patient_name, department, preferred_day, preferred_time, phone, language)
            return booking_id, f"Saved to Google Sheet & CSV (ID: {booking_id})"
        except Exception as exc:
            log.warning("Google Sheets write failed (%s); falling back to CSV.", exc)

    msg = save_appointment_csv(booking_id, patient_name, department, preferred_day, preferred_time, phone, language)
    return booking_id, msg


def save_callback_request(
    caller_name: str,
    phone: str,
    preferred_callback_time: str,
    reason: str,
    language: str = "English",
) -> str:
    """Save a Customer Care Phone Call Booking / Callback request to data/callbacks.csv."""
    ticket_id = f"CALL-{str(uuid4())[:6].upper()}"
    exists = os.path.exists(CALLBACKS_CSV)
    with open(CALLBACKS_CSV, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not exists:
            writer.writerow(["Ticket ID", "Caller Name", "Phone", "Preferred Time", "Reason", "Language", "Created At"])
        writer.writerow([
            ticket_id,
            caller_name,
            phone,
            preferred_callback_time,
            reason,
            language,
            datetime.now().strftime("%Y-%m-%d %H:%M"),
        ])
    return ticket_id


def send_email(to_email: str, subject: str, body: str) -> str:
    """Send email notification via Gmail SMTP_SSL when configured."""
    gmail_user = os.getenv("GMAIL_USER", "").strip()
    gmail_pass = os.getenv("GMAIL_APP_PASSWORD", "").strip()
    if not (to_email and gmail_user and gmail_pass):
        return "Email skipped (Gmail credentials not configured)."
    msg = EmailMessage()
    msg["From"] = gmail_user
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(gmail_user, gmail_pass)
        smtp.send_message(msg)
    return f"Email sent to {to_email}"
