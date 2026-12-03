"""Shared SQLite Database & ChromaDB FAQ Store for Care Hospitals 3-Bot Suite."""

import os
import sqlite3
from datetime import datetime
from typing import Optional
from uuid import uuid4

import chromadb
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

os.makedirs("data", exist_ok=True)
DB_PATH = os.path.join("data", "care_hospitals.db")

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

FAQS: dict[str, str] = {
    "opd_hours": "Care Hospitals OPD hours are Monday to Saturday 9:00 AM to 6:00 PM. Emergency & Trauma Care is open 24/7.",
    "phone_booking": "Patients can request a Phone Call Booking in English, Telugu, Hindi, Tamil, or Kannada via Customer Care (+91-40-6165-6565) or Patient Bot.",
    "languages": "Care Hospitals supports English, Telugu, Hindi, Tamil, and Kannada.",
    "teleconsult": "Online video tele-consultation is available for General Checkup, Pediatrics, and Dermatology.",
    "payment": "We accept UPI, credit/debit cards, net banking, and cash at Billing Counter 1.",
    "cancellation": "Appointment cancellation or rescheduling is free up to 6 hours before the scheduled slot.",
    "lab_reports": "Routine blood test reports are ready within 6 hours and shared via Telegram or email.",
    "insurance": "Cashless insurance is supported for inpatient admissions (Star Health, HDFC Ergo, ICICI Lombard, Niva Bupa).",
    "visiting_hours": "Inpatient visiting hours are 11:00 AM to 1:00 PM and 5:00 PM to 7:00 PM daily.",
    "pharmacy": "Our 24/7 Care Pharmacy is on the Ground Floor near Main Reception.",
    "ambulance": "24/7 ALS Ambulance dispatch is available via the Emergency Desk (+91-40-6165-9999).",
    "parking": "Free basement parking and wheelchair assistance are available at Gate 1.",
}

_chroma = chromadb.PersistentClient(path=os.path.join("data", "chroma"))
_faq_collection = _chroma.get_or_create_collection(name="care_hospitals_suite_faq")
_faq_collection.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create tables and seed initial Care Hospitals doctors & sample operations if empty."""
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS doctors (
                doctor_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                department TEXT NOT NULL,
                qualification TEXT NOT NULL,
                days TEXT NOT NULL,
                timings TEXT NOT NULL,
                room TEXT NOT NULL,
                languages TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'On Duty',
                pin TEXT NOT NULL,
                telegram_id TEXT
            );

            CREATE TABLE IF NOT EXISTS appointments (
                booking_id TEXT PRIMARY KEY,
                patient_chat_id TEXT,
                patient_name TEXT NOT NULL,
                department TEXT NOT NULL,
                doctor_id TEXT,
                preferred_day TEXT NOT NULL,
                preferred_time TEXT NOT NULL,
                phone TEXT NOT NULL,
                language TEXT NOT NULL DEFAULT 'English',
                visit_type TEXT NOT NULL DEFAULT 'OPD',
                status TEXT NOT NULL DEFAULT 'Pending Approval',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS callbacks (
                ticket_id TEXT PRIMARY KEY,
                patient_chat_id TEXT,
                caller_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                preferred_time TEXT NOT NULL,
                reason TEXT NOT NULL,
                language TEXT NOT NULL DEFAULT 'English',
                status TEXT NOT NULL DEFAULT 'Open',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS operations (
                op_id TEXT PRIMARY KEY,
                doctor_id TEXT NOT NULL,
                patient_name TEXT NOT NULL,
                procedure_name TEXT NOT NULL,
                scheduled_date TEXT NOT NULL,
                scheduled_time TEXT NOT NULL,
                ot_room TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Scheduled',
                notes TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS leave_requests (
                leave_id TEXT PRIMARY KEY,
                doctor_id TEXT NOT NULL,
                doctor_chat_id TEXT NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                reason TEXT NOT NULL,
                cover_doctor TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending Chairman',
                created_at TEXT NOT NULL
            );
            """
        )

        count = conn.execute("SELECT COUNT(*) FROM doctors").fetchone()[0]
        if count == 0:
            doctors_seed = [
                ("DOC-101", "Dr. Kavitha Rao", "general checkup", "MBBS, MD (Gen Med)", "Mon - Sat", "9:00 AM - 2:00 PM", "OPD 101", "English, Telugu, Hindi", "On Duty", "1011", None),
                ("DOC-102", "Dr. Priya Nair", "cardiology", "MBBS, DM (Cardiology)", "Mon, Tue, Thu, Sat", "10:00 AM - 4:00 PM", "Heart Wing 204", "English, Hindi, Tamil", "On Duty", "1022", None),
                ("DOC-103", "Dr. Arjun Reddy", "pediatrics", "MBBS, MD (Pediatrics)", "Mon - Sat", "10:00 AM - 6:00 PM", "Child Care 108", "English, Telugu, Kannada", "On Duty", "1033", None),
                ("DOC-104", "Dr. Vikram Singh", "orthopedics", "MBBS, MS (Ortho)", "Tue, Wed, Fri, Sat", "11:00 AM - 5:00 PM", "Ortho Block 302", "English, Hindi", "In Surgery", "1044", None),
                ("DOC-105", "Dr. Ananya Sharma", "dermatology", "MBBS, MD (Derm)", "Mon, Wed, Fri", "2:00 PM - 6:00 PM", "Skin Clinic 210", "English, Hindi, Telugu", "On Duty", "1055", None),
                ("DOC-106", "Dr. Meera Iyer", "blood test", "MBBS, MD (Pathology)", "Mon - Sun", "7:00 AM - 7:00 PM", "Lab G-02", "English, Tamil, Kannada", "On Duty", "1066", None),
            ]
            conn.executemany(
                "INSERT INTO doctors VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                doctors_seed,
            )

        op_count = conn.execute("SELECT COUNT(*) FROM operations").fetchone()[0]
        if op_count == 0:
            ops_seed = [
                ("OP-201", "DOC-102", "Ramesh Babu", "Coronary Angioplasty", "2026-12-03", "02:30 PM", "OT-1", "Scheduled", "Pre-op ECG clear"),
                ("OP-202", "DOC-102", "Lakshmi Devi", "Pacemaker Implant", "2026-12-04", "10:00 AM", "OT-1", "Scheduled", "Fasting from 10 PM"),
                ("OP-203", "DOC-102", "Ramesh Babu", "Diagnostic Angiogram", "2026-11-20", "11:00 AM", "OT-2", "Completed", "Discharged stable"),
                ("OP-204", "DOC-104", "Karthik Varma", "ACL Knee Reconstruction", "2026-12-03", "11:30 AM", "OT-3", "In-OT", "Anesthesia active"),
                ("OP-205", "DOC-104", "Sita Ram", "Hip Replacement", "2026-12-05", "09:00 AM", "OT-3", "Scheduled", "Blood units reserved"),
            ]
            conn.executemany(
                "INSERT INTO operations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                ops_seed,
            )


def search_faq_docs(question: str) -> str:
    results = _faq_collection.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])


def create_appointment(
    patient_chat_id: str,
    patient_name: str,
    department: str,
    preferred_day: str,
    preferred_time: str,
    phone: str,
    language: str = "English",
    visit_type: str = "OPD",
    status: str = "Pending Approval",
) -> dict:
    booking_id = f"CARE-{str(uuid4())[:6].upper()}"
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with get_conn() as conn:
        doc = conn.execute(
            "SELECT doctor_id FROM doctors WHERE lower(department) = ? LIMIT 1",
            (department.lower().strip(),),
        ).fetchone()
        doctor_id = doc["doctor_id"] if doc else None
        conn.execute(
            """INSERT INTO appointments
               (booking_id, patient_chat_id, patient_name, department, doctor_id, preferred_day, preferred_time, phone, language, visit_type, status, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (booking_id, patient_chat_id, patient_name, department.lower().strip(), doctor_id, preferred_day, preferred_time, phone, language, visit_type, status, now),
        )
    return {
        "booking_id": booking_id,
        "patient_chat_id": patient_chat_id,
        "patient_name": patient_name,
        "department": department.lower().strip(),
        "doctor_id": doctor_id,
        "preferred_day": preferred_day,
        "preferred_time": preferred_time,
        "phone": phone,
        "language": language,
        "visit_type": visit_type,
        "status": status,
    }


def get_appointment(booking_id: str) -> Optional[dict]:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM appointments WHERE booking_id = ?", (booking_id.upper().strip(),)).fetchone()
        return dict(row) if row else None


def update_appointment_status(booking_id: str, new_status: str) -> Optional[dict]:
    with get_conn() as conn:
        conn.execute("UPDATE appointments SET status = ? WHERE booking_id = ?", (new_status, booking_id.upper().strip()))
        row = conn.execute("SELECT * FROM appointments WHERE booking_id = ?", (booking_id.upper().strip(),)).fetchone()
        return dict(row) if row else None


def create_callback(
    patient_chat_id: str,
    caller_name: str,
    phone: str,
    preferred_time: str,
    reason: str,
    language: str = "English",
) -> str:
    ticket_id = f"CALL-{str(uuid4())[:6].upper()}"
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO callbacks VALUES (?, ?, ?, ?, ?, ?, ?, 'Open', ?)",
            (ticket_id, patient_chat_id, caller_name, phone, preferred_time, reason, language, now),
        )
    return ticket_id


def login_doctor(doctor_id: str, pin: str, telegram_id: str) -> tuple[bool, str]:
    """Bind a Telegram User ID to a doctor profile after verifying PIN."""
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM doctors WHERE upper(doctor_id) = ?", (doctor_id.upper().strip(),)).fetchone()
        if not row:
            return False, f"Doctor ID '{doctor_id}' not found."
        if row["pin"] != pin.strip():
            return False, "Invalid PIN. Access denied."
        # Clear previous binding for this telegram_id if switching accounts
        conn.execute("UPDATE doctors SET telegram_id = NULL WHERE telegram_id = ?", (telegram_id,))
        conn.execute("UPDATE doctors SET telegram_id = ? WHERE doctor_id = ?", (telegram_id, row["doctor_id"]))
        return True, f"Welcome, {row['name']} ({row['doctor_id']} · {row['department'].title()}). Your private session is now active."


def logout_doctor(telegram_id: str) -> str:
    with get_conn() as conn:
        conn.execute("UPDATE doctors SET telegram_id = NULL WHERE telegram_id = ?", (telegram_id,))
    return "You have been logged out securely."


def get_doctor_by_telegram(telegram_id: str) -> Optional[dict]:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM doctors WHERE telegram_id = ?", (telegram_id,)).fetchone()
        return dict(row) if row else None


def create_leave_request(
    doctor_id: str,
    doctor_chat_id: str,
    start_date: str,
    end_date: str,
    reason: str,
    cover_doctor: str,
) -> str:
    leave_id = f"LVE-{str(uuid4())[:5].upper()}"
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO leave_requests VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending Chairman', ?)",
            (leave_id, doctor_id, doctor_chat_id, start_date, end_date, reason, cover_doctor, now),
        )
    return leave_id


def update_leave_status(leave_id: str, approved: bool) -> Optional[dict]:
    new_status = "Approved" if approved else "Declined"
    with get_conn() as conn:
        conn.execute("UPDATE leave_requests SET status = ? WHERE leave_id = ?", (new_status, leave_id.upper().strip()))
        row = conn.execute("SELECT * FROM leave_requests WHERE leave_id = ?", (leave_id.upper().strip(),)).fetchone()
        if row and approved:
            conn.execute("UPDATE doctors SET status = 'On Leave' WHERE doctor_id = ?", (row["doctor_id"],))
        return dict(row) if row else None


init_db()
