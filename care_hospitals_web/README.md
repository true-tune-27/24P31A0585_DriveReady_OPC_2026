# Care Hospitals · AI-Enabled Hospital Management System (HMS)

> **Enterprise Multispecialty Healthcare Platform** featuring a luxury client website, 6 role-based clinical portals, zero-roaming bedside diagnostics, direct e-prescriptions, dispensary stock & billing integration, NABL-grade ReportLab PDFs with digital signatures, and a 5-language AI Voice Customer Care Agent.

---

## Executive Highlights

- **Luxury Client Website & Triage:** Built with **React 18 + Tailwind CSS**, **Instrument Serif + Plus Jakarta Sans** typography, photorealistic AI clinical photography, a **Smart Symptom-to-Specialist Finder**, interactive **Doctor Directory**, **Preventive Health Packages**, and a **BMI Wellness Estimator**.
- **24/7 AI Voice Customer Care (`+91-40-6165-6565`):** Live browser voice call dialer (`SpeechRecognition` + `speechSynthesis`) and **Twilio TwiML** webhooks (`/voice/incoming`, `/voice/respond`) that answer calls, quote fees, check doctor duty, and book OPD appointments in **5 languages** (*English, Telugu, Hindi, Tamil, Kannada*).
- **Zero-Roaming Bedside Diagnostics & E-Prescriptions:** Lab & Radiology staff upload **1, 2, 3, or more reports** in a single batch directly to the assigned physician. Doctors review results, advise whether an in-person visit is needed (`No - Bedside Managed` vs `Yes - Visit Doctor Desk`), and prescribe medicines straight to the **Care Dispensary** & **Patient Portal**.
- **Medicine Dispensary & Lab Dispensary Portals:** Full **Stock Ledger**, **Rack/Bin Placement**, **Dispensary-only Prescription Pricing**, **Medical Delivery Checkboxes**, and **1-Click Billing Dispatch** with duplicate-bill protection.
- **Hospital-Grade PDFs with Digital Signatures:** Every **Diagnostic Report**, **Tax Invoice (CGST 2.5% + SGST 2.5% + SAC 999312 + Amount in Words)**, and **Appointment Slip** is rendered by **ReportLab** with structured metadata grids, abnormal value highlighting, calligraphic **vector digital signatures**, and **official Doctor Registration Stamps**.

---

## System Architecture

```mermaid
flowchart LR
    PUB[Public Website & AI Voice Desk] --> API[FastAPI Backend · main.py]
    PAT[Patient Portal] <--> API
    REC[Reception & Billing] <--> API
    DOC[Doctor Private Portal] <--> API
    PHARM[Medicine Dispensary] <--> API
    LAB[Lab Dispensary] <--> API
    CHAIR[Chairman Governance] <--> API
    API <--> DB[(SQLite HMS DB + ChromaDB)]
    API --> PDF[ReportLab PDF Engine<br/>Invoices · Reports · Slips]
    API <--> AI[LangGraph / Groq AI Bots]
```

---

## Verified Portal Logins (1-Click Demo Access)

| Role | Username | Password / PIN | Key Capabilities |
| :--- | :--- | :--- | :--- |
| **Patient** | `patient1` | `care123` | MRN profile, OPD booking, Phone Callbacks, Bedside Lab/X-Ray results & Doctor advice, E-Prescriptions, PDF Invoices & Slips, 5-Language AI Bot. |
| **Reception & Billing** | `reception` | `care123` | Approve/Decline bookings, Walk-In registration, Itemized PDF Bill Generator (1-click `Bill Patient`), Open Callbacks, Pharmacy dispatch. |
| **Physician (Private)** | `DOC-102` | `1022` | Private surgery/OT schedule & per-patient operation counts, review Lab/X-Ray reports & prescribe medicines, submit Leave Requests to Chairman. |
| **Medicine Dispensary** | `pharmacy` | `care123` | Stock Ledger & Rack Placement, Doctor Prescriptions with dispensary-only pricing, Medical Delivery Checkboxes, 1-click `Send Bill to Billing Dept`. |
| **Lab Dispensary** | `labdesk` | `care123` | Flexible 1/2/3+ Multi-Report Uploader with dynamic parameters & file attachments, accurate catalog pricing, duplicate-protected `Send Bill`. |
| **Chairman** | `chairman` | `care123` | Hospital-wide KPIs, Department Revenue Breakdown chart, Approve/Decline Doctor Leave Requests, Medical Team status. |

---

## Project Structure

| File | Purpose |
| :--- | :--- |
| `main.py` | FastAPI server, REST APIs, batch diagnostic upload, billing endpoints, PDF streaming, and Twilio Voice webhooks. |
| `database.py` | SQLite schema (`users`, `doctors`, `appointments`, `bills`, `callbacks`, `operations`, `leave_requests`, `diagnostic_reports`, `prescriptions`, `medicine_stock`) + ChromaDB FAQ store. |
| `pdf_generator.py` | ReportLab A4 PDF engine for Tax Invoices, Diagnostic Reports + E-Prescriptions, and Appointment Slips with vector digital signatures & doctor stamps. |
| `ai_bots.py` | Role-scoped LangChain/Groq AI assistants for Patient, Reception, and Private Doctor portals. |
| `voice_agent.py` | Multilingual AI Voice Customer Care agent for live browser calls and Twilio telephony. |
| `static/index.html` & `static/app.jsx` | React 18 + Tailwind CSS luxury hospital website & 6-role HMS workspace. |

---

## Quick Start

```powershell
cd care_hospitals_web
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Add your GROQ_API_KEY in .env
uvicorn main:app --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000** in your browser.
