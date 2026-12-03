# 🏥 Care Hospitals 3-Bot Suite

A modular **3-Bot Hospital AI Platform** where **Patient Bot**, **Hospital Bot**, and **Team Bot** share one live SQLite database (`data/care_hospitals.db`) and ChromaDB FAQ store (`data/chroma`).

---

## 🤖 The 3 Bots

| Bot | File | Responsibilities |
| :--- | :--- | :--- |
| **1. Patient Bot** | `patient_bot.py` | OPD appointment booking/cancellation, Phone Call Bookings (callbacks), doctor availability, fees, ChromaDB FAQs, and 5-language support (**English, Telugu, Hindi, Tamil, Kannada**). |
| **2. Hospital Bot** | `hospital_bot.py` | Receptionist **Approve / Decline** buttons for incoming patient bookings (auto-sends official Appointment Slip back to Patient Bot), walk-in registration, visit status updates, open callback tickets, and doctor duty view. |
| **3. Team Bot** | `team_bot.py` | **Private per-doctor login (`/login <DOC-ID> <PIN>`)** with isolated AI memory & row-level DB filtering: operations/surgeries count (total or per patient), OT schedule management, OPD patient list, and **Leave Requests to Chairman** with **Approve / Decline** buttons. |

---

## 🔐 Default Doctor Demo Logins (for Team Bot)

| Doctor ID | Name | Department | Default PIN |
| :--- | :--- | :--- | :--- |
| `DOC-101` | Dr. Kavitha Rao | General Checkup | `1011` |
| `DOC-102` | Dr. Priya Nair | Cardiology | `1022` |
| `DOC-103` | Dr. Arjun Reddy | Pediatrics | `1033` |
| `DOC-104` | Dr. Vikram Singh | Orthopedics | `1044` |
| `DOC-105` | Dr. Ananya Sharma | Dermatology | `1055` |
| `DOC-106` | Dr. Meera Iyer | Blood Test | `1066` |

> **Privacy Guarantee:** Each doctor logs into their own private Telegram DM with Team Bot, binds their Telegram ID, and uses an isolated `doc-<ID>` LangGraph thread—no doctor can see another doctor's chat, surgeries, or leave history.

---

## 🚀 Setup & Run

1. **Create virtual environment & install packages:**
   ```powershell
   cd care_hospitals_suite
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. **Create `.env` from `.env.example`:**
   ```powershell
   copy .env.example .env
   ```
   Fill in `GROQ_API_KEY`, your 3 `@BotFather` tokens (`PATIENT_BOT_TOKEN`, `HOSPITAL_BOT_TOKEN`, `TEAM_BOT_TOKEN`), `HOSPITAL_ADMIN_CHAT_ID`, and `CHAIRMAN_CHAT_ID`.
3. **Run all configured bots together:**
   ```powershell
   python run_all.py
   ```
   *(Or run any individual bot directly: `python patient_bot.py`, `python hospital_bot.py`, `python team_bot.py`.)*
