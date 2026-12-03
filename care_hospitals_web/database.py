"""Care Hospitals Management System — Detailed Clinical SQLite Database & Realistic Mock Data."""

import json
import os
import sqlite3
from datetime import datetime
from uuid import uuid4

import chromadb
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

os.makedirs("data", exist_ok=True)
DB_PATH = os.path.join("data", "hms.db")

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
    "phone_booking": "Patients can request a Phone Call Booking in English, Telugu, Hindi, Tamil, or Kannada via Customer Care (+91-40-6165-6565) or the Patient AI Bot.",
    "languages": "Care Hospitals supports English, Telugu, Hindi, Tamil, and Kannada.",
    "teleconsult": "Online video tele-consultation is available for General Checkup, Pediatrics, and Dermatology.",
    "payment": "We accept UPI, credit/debit cards, net banking, and cash at Billing Counter 1.",
    "cancellation": "Appointment cancellation or rescheduling is free up to 6 hours before the scheduled slot.",
    "lab_reports": "Routine blood test reports are ready within 6 hours and shared via the Patient Portal or email.",
    "insurance": "Cashless insurance is supported for inpatient admissions (Star Health, HDFC Ergo, ICICI Lombard, Niva Bupa).",
    "visiting_hours": "Inpatient visiting hours are 11:00 AM to 1:00 PM and 5:00 PM to 7:00 PM daily.",
    "pharmacy": "Our 24/7 Care Pharmacy is on the Ground Floor near Main Reception.",
    "ambulance": "24/7 ALS Ambulance dispatch is available via the Emergency Desk (+91-40-6165-9999).",
    "parking": "Free basement parking and wheelchair assistance are available at Gate 1.",
}

_chroma = chromadb.PersistentClient(path=os.path.join("data", "chroma"))
_faq_collection = _chroma.get_or_create_collection(name="care_hospitals_web_faq")
_faq_collection.upsert(ids=list(FAQS.keys()), documents=list(FAQS.values()))


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, val TEXT);

            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                full_name TEXT NOT NULL,
                phone TEXT DEFAULT '',
                doctor_id TEXT DEFAULT '',
                mrn TEXT DEFAULT '',
                age_gender TEXT DEFAULT '',
                blood_group TEXT DEFAULT ''
            );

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
                fee INTEGER NOT NULL,
                reg_no TEXT DEFAULT 'TSMC-44821'
            );

            CREATE TABLE IF NOT EXISTS appointments (
                booking_id TEXT PRIMARY KEY,
                patient_username TEXT NOT NULL,
                patient_name TEXT NOT NULL,
                department TEXT NOT NULL,
                doctor_id TEXT,
                doctor_name TEXT,
                preferred_day TEXT NOT NULL,
                preferred_time TEXT NOT NULL,
                phone TEXT NOT NULL,
                language TEXT NOT NULL DEFAULT 'English',
                visit_type TEXT NOT NULL DEFAULT 'OPD',
                status TEXT NOT NULL DEFAULT 'Pending Approval',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS bills (
                bill_id TEXT PRIMARY KEY,
                booking_id TEXT DEFAULT '',
                patient_username TEXT DEFAULT '',
                patient_name TEXT NOT NULL,
                phone TEXT NOT NULL,
                department TEXT NOT NULL,
                doctor_name TEXT NOT NULL,
                items_json TEXT NOT NULL,
                subtotal REAL NOT NULL,
                gst_amount REAL NOT NULL,
                discount REAL NOT NULL DEFAULT 0,
                total_amount REAL NOT NULL,
                payment_method TEXT NOT NULL DEFAULT 'UPI',
                status TEXT NOT NULL DEFAULT 'Paid',
                created_at TEXT NOT NULL,
                mrn TEXT DEFAULT 'MRN-2026-0412',
                txn_ref TEXT DEFAULT 'UPI-TXN-884120'
            );

            CREATE TABLE IF NOT EXISTS callbacks (
                ticket_id TEXT PRIMARY KEY,
                patient_username TEXT DEFAULT '',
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
                doctor_name TEXT NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                reason TEXT NOT NULL,
                cover_doctor TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending Chairman',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS diagnostic_reports (
                report_id TEXT PRIMARY KEY,
                patient_username TEXT NOT NULL,
                patient_name TEXT NOT NULL,
                bed_ward TEXT NOT NULL,
                doctor_id TEXT NOT NULL,
                doctor_name TEXT NOT NULL,
                category TEXT NOT NULL,
                test_name TEXT NOT NULL,
                result_summary TEXT NOT NULL,
                collection_mode TEXT NOT NULL DEFAULT 'Bedside Sample Collection',
                status TEXT NOT NULL DEFAULT 'Ready for Doctor Review',
                doctor_suggestion TEXT DEFAULT '',
                visit_required TEXT DEFAULT 'Pending Review',
                created_at TEXT NOT NULL,
                parameters_json TEXT DEFAULT '[]',
                billed_id TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS prescriptions (
                rx_id TEXT PRIMARY KEY,
                report_id TEXT DEFAULT '',
                patient_username TEXT NOT NULL,
                patient_name TEXT NOT NULL,
                doctor_id TEXT NOT NULL,
                doctor_name TEXT NOT NULL,
                medicines_json TEXT NOT NULL,
                advice TEXT DEFAULT '',
                pharmacy_status TEXT NOT NULL DEFAULT 'Sent to Care Pharmacy',
                created_at TEXT NOT NULL,
                billed_id TEXT DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS medicine_stock (
                med_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                batch_no TEXT NOT NULL,
                placement TEXT NOT NULL,
                expiry_date TEXT NOT NULL,
                stock_qty INTEGER NOT NULL,
                unit_price REAL NOT NULL
            );
            """
        )

        # Migrate older schema columns cleanly if needed
        for stmt in [
            "ALTER TABLE users ADD COLUMN mrn TEXT DEFAULT ''",
            "ALTER TABLE users ADD COLUMN age_gender TEXT DEFAULT ''",
            "ALTER TABLE users ADD COLUMN blood_group TEXT DEFAULT ''",
            "ALTER TABLE doctors ADD COLUMN reg_no TEXT DEFAULT 'TSMC-44821'",
            "ALTER TABLE bills ADD COLUMN mrn TEXT DEFAULT 'MRN-2026-0412'",
            "ALTER TABLE bills ADD COLUMN txn_ref TEXT DEFAULT 'UPI-TXN-884120'",
            "ALTER TABLE diagnostic_reports ADD COLUMN parameters_json TEXT DEFAULT '[]'",
            "ALTER TABLE diagnostic_reports ADD COLUMN billed_id TEXT DEFAULT ''",
            "ALTER TABLE prescriptions ADD COLUMN billed_id TEXT DEFAULT ''",
        ]:
            try:
                conn.execute(stmt)
            except sqlite3.OperationalError:
                pass

        ver = conn.execute("SELECT val FROM meta WHERE key = 'seed_version'").fetchone()
        if ver and ver["val"] == "v3_dispensary":
            return

        # Re-seed rich clinical v3_dispensary mock data cleanly
        for tbl in ["users", "doctors", "appointments", "bills", "callbacks", "operations", "leave_requests", "diagnostic_reports", "prescriptions", "medicine_stock"]:
            conn.execute(f"DELETE FROM {tbl}")

        conn.executemany(
            "INSERT INTO users VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ("patient1", "care123", "patient", "Ravi Kumar", "9876543210", "", "MRN-2026-0412", "48Y / Male", "O+"),
                ("patient2", "care123", "patient", "Sravani Devi", "9123456789", "", "MRN-2026-0418", "34Y / Female", "B+"),
                ("reception", "care123", "reception", "Anitha Sharma (Front Desk)", "040-6165-1000", "", "", "", ""),
                ("pharmacy", "care123", "dispensary", "Suresh Babu (Chief Pharmacist)", "040-6165-2040", "", "", "", ""),
                ("labdesk", "care123", "lab", "Lakshmi Menon (Lab & Radiology Lead)", "040-6165-3050", "", "", "", ""),
                ("DOC-101", "1011", "doctor", "Dr. Kavitha Rao", "9848010101", "DOC-101", "", "", ""),
                ("DOC-102", "1022", "doctor", "Dr. Priya Nair", "9848010202", "DOC-102", "", "", ""),
                ("DOC-104", "1044", "doctor", "Dr. Vikram Singh", "9848010404", "DOC-104", "", "", ""),
                ("chairman", "care123", "chairman", "Dr. M. K. Dannina (Chairman)", "040-6165-0001", "", "", "", ""),
            ],
        )

        conn.executemany(
            "INSERT INTO doctors VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ("DOC-101", "Dr. Kavitha Rao", "general checkup", "MBBS, MD (Internal Medicine)", "Mon - Sat", "9:00 AM - 2:00 PM", "OPD Suite 101", "English, Telugu, Hindi", "On Duty", 500, "TSMC-39104"),
                ("DOC-102", "Dr. Priya Nair", "cardiology", "MBBS, DM (Cardiology), FACC", "Mon, Tue, Thu, Sat", "10:00 AM - 4:00 PM", "Heart Wing · Suite 204", "English, Hindi, Tamil", "On Duty", 1200, "TSMC-44821"),
                ("DOC-103", "Dr. Arjun Reddy", "pediatrics", "MBBS, MD (Pediatrics)", "Mon - Sat", "10:00 AM - 6:00 PM", "Child Care · Suite 108", "English, Telugu, Kannada", "On Duty", 700, "TSMC-51209"),
                ("DOC-104", "Dr. Vikram Singh", "orthopedics", "MBBS, MS (Orthopedics)", "Tue, Wed, Fri, Sat", "11:00 AM - 5:00 PM", "Ortho Block · Suite 302", "English, Hindi", "In Surgery", 900, "TSMC-40912"),
                ("DOC-105", "Dr. Ananya Sharma", "dermatology", "MBBS, MD (Dermatology)", "Mon, Wed, Fri", "2:00 PM - 6:00 PM", "Skin Clinic · Suite 210", "English, Hindi, Telugu", "On Duty", 800, "TSMC-55381"),
                ("DOC-106", "Dr. Meera Iyer", "blood test", "MBBS, MD (Pathology)", "Mon - Sun", "7:00 AM - 7:00 PM", "Diagnostics Lab G-02", "English, Tamil, Kannada", "On Duty", 400, "TSMC-37819"),
            ],
        )

        conn.executemany(
            "INSERT INTO appointments VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ("CARE-901A", "patient1", "Ravi Kumar", "cardiology", "DOC-102", "Dr. Priya Nair", "2026-12-03", "11:00 AM", "9876543210", "English", "OPD", "Confirmed", "2026-12-02 10:15"),
                ("CARE-902B", "patient1", "Ravi Kumar", "blood test", "DOC-106", "Dr. Meera Iyer", "2026-12-04", "08:30 AM", "9876543210", "English", "OPD", "Pending Approval", "2026-12-03 09:30"),
                ("CARE-903C", "patient2", "Sravani Devi", "pediatrics", "DOC-103", "Dr. Arjun Reddy", "2026-12-03", "04:00 PM", "9123456789", "Telugu (తెలుగు)", "OPD", "Checked-In", "2026-12-03 11:05"),
                ("CARE-904D", "walkin", "Kiran Verma", "orthopedics", "DOC-104", "Dr. Vikram Singh", "2026-12-03", "01:30 PM", "9988776655", "Hindi (हिन्दी)", "Walk-In", "Pending Approval", "2026-12-03 13:10"),
                ("CARE-905E", "patient2", "Sravani Devi", "general checkup", "DOC-101", "Dr. Kavitha Rao", "2026-12-05", "10:15 AM", "9123456789", "Telugu (తెలుగు)", "OPD", "Confirmed", "2026-12-03 14:20"),
            ],
        )

        b1 = json.dumps([
            {"desc": "Senior Cardiology Consultation (Dr. Priya Nair)", "qty": 1, "unit_price": 1200},
            {"desc": "12-Lead ECG & 2D Echocardiography", "qty": 1, "unit_price": 1800},
            {"desc": "Lipid Profile & Troponin-I Assay", "qty": 1, "unit_price": 950},
            {"desc": "Cardiac Ward Bedside Pharmacy Pack", "qty": 1, "unit_price": 450},
        ])
        b2 = json.dumps([
            {"desc": "Pediatrics Consultation (Dr. Arjun Reddy)", "qty": 1, "unit_price": 700},
            {"desc": "Complete Blood Count (CBC) & CRP", "qty": 1, "unit_price": 550},
        ])
        b3 = json.dumps([
            {"desc": "Orthopedic Surgical Consult (Dr. Vikram Singh)", "qty": 1, "unit_price": 900},
            {"desc": "Digital X-Ray Knee (AP & Lateral)", "qty": 2, "unit_price": 600},
            {"desc": "MRI Right Knee Joint (3-Tesla)", "qty": 1, "unit_price": 4800},
        ])
        conn.executemany(
            "INSERT INTO bills VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ("INV-1001", "CARE-901A", "patient1", "Ravi Kumar", "9876543210", "Cardiology", "Dr. Priya Nair", b1, 4400.0, 220.0, 200.0, 4420.0, "UPI", "Paid", "2026-12-03 11:45", "MRN-2026-0412", "UPI-4339182041"),
                ("INV-1002", "CARE-903C", "patient2", "Sravani Devi", "9123456789", "Pediatrics", "Dr. Arjun Reddy", b2, 1250.0, 62.5, 0.0, 1312.5, "Card", "Pending", "2026-12-03 12:30", "MRN-2026-0418", "PENDING-AUTH"),
                ("INV-1003", "CARE-904D", "walkin", "Kiran Verma", "9988776655", "Orthopedics", "Dr. Vikram Singh", b3, 6900.0, 345.0, 400.0, 6845.0, "Insurance (Star Health)", "Paid", "2026-12-03 14:10", "MRN-2026-0425", "TPA-SH-992104"),
            ],
        )

        conn.executemany(
            "INSERT INTO callbacks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ("CALL-701", "patient2", "Sravani Devi", "9123456789", "Today 5:00 PM", "Cashless Star Health inpatient pre-authorization", "Telugu (తెలుగు)", "Open", "2026-12-03 10:20"),
                ("CALL-702", "patient1", "Ravi Kumar", "9876543210", "Tomorrow 10:00 AM", "Fasting lipid profile preparation instructions", "English", "Completed", "2026-12-02 16:00"),
                ("CALL-703", "walkin", "Mohan Reddy", "9000112233", "Today 6:30 PM", "Orthopedic knee replacement package estimate", "English", "Open", "2026-12-03 15:10"),
            ],
        )

        conn.executemany(
            "INSERT INTO operations VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ("OP-201", "DOC-102", "Ramesh Babu", "Coronary Angioplasty (DES)", "2026-12-03", "02:30 PM", "OT-1 (Cath Lab)", "Scheduled", "Pre-op ECG & dual antiplatelet loaded"),
                ("OP-202", "DOC-102", "Lakshmi Devi", "Dual-Chamber Pacemaker Implant", "2026-12-04", "10:00 AM", "OT-1 (Cath Lab)", "Scheduled", "NPO from 10:00 PM; anesthesia clearance OK"),
                ("OP-203", "DOC-102", "Ramesh Babu", "Diagnostic Coronary Angiogram", "2026-11-20", "11:00 AM", "OT-2", "Completed", "LAD 80% stenosis documented; discharged stable"),
                ("OP-204", "DOC-104", "Karthik Varma", "Arthroscopic ACL Reconstruction", "2026-12-03", "11:30 AM", "OT-3 (Modular)", "In-OT", "Spinal anesthesia active; graft prepared"),
                ("OP-205", "DOC-104", "Sita Ram", "Total Hip Replacement (Uncemented)", "2026-12-05", "09:00 AM", "OT-3 (Modular)", "Scheduled", "2 units cross-matched PRBC reserved"),
            ],
        )

        conn.executemany(
            "INSERT INTO leave_requests VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ("LVE-301", "DOC-102", "Dr. Priya Nair", "2026-12-12", "2026-12-13", "National Interventional Cardiology Conference (Hyderabad)", "Dr. Kavitha Rao", "Pending Chairman", "2026-12-03 09:00"),
                ("LVE-302", "DOC-104", "Dr. Vikram Singh", "2026-12-20", "2026-12-21", "AO Trauma Workshop Faculty Session", "Dr. Kavitha Rao", "Approved", "2026-12-01 16:30"),
            ],
        )

        p1 = json.dumps([
            {"param": "Troponin-I (High Sensitivity)", "val": "0.02", "unit": "ng/mL", "ref": "< 0.04", "flag": "NORMAL"},
            {"param": "LDL Cholesterol (Direct)", "val": "142", "unit": "mg/dL", "ref": "< 100", "flag": "HIGH"},
            {"param": "HDL Cholesterol", "val": "44", "unit": "mg/dL", "ref": "> 40", "flag": "NORMAL"},
            {"param": "Serum Triglycerides", "val": "168", "unit": "mg/dL", "ref": "< 150", "flag": "HIGH"},
            {"param": "Hemoglobin (Hb)", "val": "13.8", "unit": "g/dL", "ref": "13.0 - 17.0", "flag": "NORMAL"},
        ])
        p2 = json.dumps([
            {"param": "Lung Fields (Bilateral)", "val": "Clear", "unit": "-", "ref": "No consolidation", "flag": "NORMAL"},
            {"param": "Costophrenic Angles", "val": "Sharp", "unit": "-", "ref": "No effusion", "flag": "NORMAL"},
            {"param": "Cardiothoracic Ratio", "val": "0.52", "unit": "ratio", "ref": "< 0.50", "flag": "BORDERLINE"},
        ])
        p3 = json.dumps([
            {"param": "Total Leukocyte Count (WBC)", "val": "11,400", "unit": "/uL", "ref": "4,000 - 11,000", "flag": "HIGH"},
            {"param": "C-Reactive Protein (CRP)", "val": "18.4", "unit": "mg/L", "ref": "< 6.0", "flag": "HIGH"},
            {"param": "Platelet Count", "val": "2.45", "unit": "Lakh/uL", "ref": "1.50 - 4.50", "flag": "NORMAL"},
        ])
        conn.executemany(
            "INSERT INTO diagnostic_reports VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ("LAB-401", "patient1", "Ravi Kumar", "Bed 204 · Cardiac Ward", "DOC-102", "Dr. Priya Nair", "Blood Lab", "Cardiac Risk & Lipid Profile", "Troponin-I normal (0.02 ng/mL); LDL Cholesterol elevated (142 mg/dL); Triglycerides 168 mg/dL.", "Bedside Phlebotomy", "Ready for Doctor Review", "", "Pending Review", "2026-12-03 10:40", p1, ""),
                ("XRAY-402", "patient1", "Ravi Kumar", "Bed 204 · Cardiac Ward", "DOC-102", "Dr. Priya Nair", "X-Ray / Radiology", "Portable Chest X-Ray (PA View)", "Bilateral lung fields clear. No pleural effusion. Mild borderline cardiothoracic ratio (0.52).", "Bedside Portable X-Ray", "Reviewed by Doctor", "Chest X-Ray is stable. Continue bed rest in Bed 204—no need to visit OPD. Take prescribed statin & aspirin.", "No - Bedside Managed", "2026-12-03 09:15", p2, ""),
                ("LAB-403", "patient2", "Sravani Devi", "Home Sample · Jubilee Hills", "DOC-101", "Dr. Kavitha Rao", "Blood Lab", "Complete Blood Count (CBC) & CRP", "Mildly elevated WBC (11,400 /uL) and CRP (18.4 mg/L) suggestive of mild bacterial inflammation.", "Home Collection", "Ready for Doctor Review", "", "Pending Review", "2026-12-03 12:10", p3, ""),
            ],
        )

        rx_meds = json.dumps([
            {"name": "Atorvastatin 10mg", "dosage": "1 Tablet", "frequency": "Once nightly after dinner", "duration": "14 Days", "delivered": True},
            {"name": "Aspirin 75mg (Ecosprin)", "dosage": "1 Tablet", "frequency": "Once daily after lunch", "duration": "30 Days", "delivered": True},
            {"name": "Pantoprazole 40mg", "dosage": "1 Tablet", "frequency": "Once daily before breakfast", "duration": "14 Days", "delivered": False},
        ])
        conn.executemany(
            "INSERT INTO prescriptions VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ("RX-801", "XRAY-402", "patient1", "Ravi Kumar", "DOC-102", "Dr. Priya Nair", rx_meds, "Remain on bed rest in Bed 204; Care Pharmacy has delivered medicines directly to bedside.", "Sent to Care Pharmacy", "2026-12-03 09:45", ""),
            ],
        )

        conn.executemany(
            "INSERT INTO medicine_stock VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            [
                ("MED-01", "Atorvastatin 10mg", "Cardiac / Statin", "BCH-AT26", "Rack A-1 · Cardiac Wing", "2028-04", 240, 18.0),
                ("MED-02", "Aspirin 75mg (Ecosprin)", "Antiplatelet", "BCH-AS19", "Rack A-2 · Cardiac Wing", "2027-11", 480, 6.0),
                ("MED-03", "Pantoprazole 40mg", "Gastroprotective", "BCH-PN44", "Rack B-1 · General Shelf", "2028-01", 320, 12.0),
                ("MED-04", "Amoxicillin + Clavulanate 625mg", "Antibiotic", "BCH-AM12", "Rack C-2 · Anti-Infective", "2027-08", 110, 28.0),
                ("MED-05", "Paracetamol 650mg (Dolo)", "Analgesic", "BCH-DL90", "Rack B-2 · General Shelf", "2028-06", 650, 4.0),
                ("MED-06", "Metformin 500mg SR", "Endocrine", "BCH-MF08", "Rack D-1 · Metabolic", "2028-03", 190, 9.0),
                ("MED-07", "Insulin Glargine 100IU", "Cold Chain Biologic", "BCH-IG31", "Cold Vault E-1 (2-8°C)", "2027-05", 18, 420.0),
                ("MED-08", "Ceftriaxone 1g IV Injection", "Injectable", "BCH-CF77", "ICU Emergency Tray F-1", "2027-09", 45, 95.0),
            ],
        )

        conn.execute("INSERT OR REPLACE INTO meta VALUES ('seed_version', 'v3_dispensary')")


def search_faq_docs(question: str) -> str:
    results = _faq_collection.query(query_texts=[question], n_results=3)
    return "\n".join(results["documents"][0])


def create_appointment(
    patient_username: str,
    patient_name: str,
    department: str,
    preferred_day: str,
    preferred_time: str,
    phone: str,
    language: str = "English",
    visit_type: str = "OPD",
    status: str = "Pending Approval",
) -> dict:
    booking_id = f"CARE-{str(uuid4())[:4].upper()}"
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    dept_clean = department.lower().strip()
    with get_conn() as conn:
        doc = conn.execute("SELECT doctor_id, name FROM doctors WHERE lower(department) = ? LIMIT 1", (dept_clean,)).fetchone()
        doc_id = doc["doctor_id"] if doc else "DOC-101"
        doc_name = doc["name"] if doc else "Dr. Kavitha Rao"
        conn.execute(
            "INSERT INTO appointments VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (booking_id, patient_username, patient_name, dept_clean, doc_id, doc_name, preferred_day, preferred_time, phone, language, visit_type, status, now),
        )
    return {
        "booking_id": booking_id,
        "patient_username": patient_username,
        "patient_name": patient_name,
        "department": dept_clean,
        "doctor_id": doc_id,
        "doctor_name": doc_name,
        "preferred_day": preferred_day,
        "preferred_time": preferred_time,
        "phone": phone,
        "language": language,
        "visit_type": visit_type,
        "status": status,
        "created_at": now,
    }


def create_bill(
    patient_name: str,
    phone: str,
    department: str,
    doctor_name: str,
    items: list[dict],
    discount: float = 0.0,
    payment_method: str = "UPI",
    status: str = "Paid",
    patient_username: str = "",
    booking_id: str = "",
) -> dict:
    bill_id = f"INV-{str(uuid4())[:4].upper()}"
    subtotal = sum(float(i["qty"]) * float(i["unit_price"]) for i in items)
    gst_amount = round(subtotal * 0.05, 2)
    total_amount = max(0.0, round(subtotal + gst_amount - float(discount), 2))
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    mrn = f"MRN-2026-{str(uuid4().int)[:4]}"
    txn_ref = f"TXN-{str(uuid4())[:8].upper()}"
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO bills VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (
                bill_id,
                booking_id,
                patient_username,
                patient_name,
                phone,
                department.title(),
                doctor_name,
                json.dumps(items),
                subtotal,
                gst_amount,
                float(discount),
                total_amount,
                payment_method,
                status,
                now,
                mrn,
                txn_ref,
            ),
        )
    return {
        "bill_id": bill_id,
        "booking_id": booking_id,
        "patient_username": patient_username,
        "patient_name": patient_name,
        "phone": phone,
        "department": department.title(),
        "doctor_name": doctor_name,
        "items": items,
        "subtotal": subtotal,
        "gst_amount": gst_amount,
        "discount": float(discount),
        "total_amount": total_amount,
        "payment_method": payment_method,
        "status": status,
        "created_at": now,
        "mrn": mrn,
        "txn_ref": txn_ref,
    }


init_db()
