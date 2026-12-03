# 🏥 Care Hospitals Bot

An intelligent, multilingual **Multi-Agent Hospital AI System** built with **LangGraph**, **LangChain**, **Groq**, **ChromaDB**, and **Telegram (`python-telegram-bot`)**.

---

## ✨ Key Capabilities

1. **📅 Receptionist Agent (`reception`)**
   - Books new OPD appointments (extracting Patient Name, Department, Day, Time, and Phone with Pydantic `AppointmentCheck`).
   - Checks department consultation fees (`General Checkup`, `Cardiology`, `Pediatrics`, `Orthopedics`, `Dermatology`, `Blood Test`) and OPD timings.
   - Cancels or reschedules existing appointments in `data/appointments.csv`.
   - Routes every new booking through **Human-in-the-Loop Admin Approval** (`admin_approval` -> `Approve` / `Decline` inline buttons on Telegram) before generating the official **`APPOINTMENT SLIP · Care Hospitals`**.

2. **👨‍⚕️ Hospital Team Agent (`hospital_team`)**
   - Full **Care Hospitals Doctors Directory** (qualifications, OPD rooms, shift days/timings, spoken languages, and live duty status).
   - Live **Team Roster Summary** (on-duty doctors, 24/7 Emergency & Trauma Bay, ALS Ambulances, and ICU Coordinator Desk).

3. **📞 Customer Care & Phone Call Booking Agent (`customer_care`)**
   - Schedules **Phone Call Bookings / Callbacks** (`data/callbacks.csv`) with a unique `CALL-XXXXXX` ticket ID.
   - Answers hospital FAQs (cashless insurance, 6-hour lab reports, 24/7 pharmacy, visiting hours, ambulance, parking) using **ChromaDB RAG**.

4. **🌐 Multi-Language Support**
   - Supports **English, Telugu (తెలుగు), Hindi (हिन्दी), Tamil (தமிழ்), and Kannada (ಕನ್ನಡ)**.
   - Switch languages anytime via `/language` or the **🌐 Change Language** button on `/start`, or simply message the bot in your language!

---

## 🏗️ Architecture

```mermaid
flowchart TD
    TG[Telegram Patient / Staff] --> BOT[bot.py<br/>Menu + /language + Anti-Spoofing]
    BOT --> SUP[supervisor<br/>team.py]
    SUP --> REC[reception<br/>Booking, Fees, Cancel/Reschedule]
    SUP --> TEAM[hospital_team<br/>Doctors & Duty Roster]
    SUP --> CARE[customer_care<br/>Phone Call Booking & ChromaDB RAG]
    REC -->|Complete 5 fields| GATE[admin_approval<br/>interrupt -> Telegram Approve/Decline]
    GATE -->|Approved| OPS[operations<br/>Sheets/CSV + Gmail + Appointment Slip]
    GATE -->|Declined| DEC[decline<br/>Polite Notice]
```

---

## 📂 Project Files

| File | Description |
| :--- | :--- |
| `bot.py` | Telegram interface (`/start`, `/myid`, `/language`, interactive inline menu, `asyncio.to_thread`, and Admin Approve/Decline buttons). |
| `team.py` | LangGraph `StateGraph` (`TeamState`), Floor `supervisor` router, and `InMemorySaver` checkpointer. |
| `agents.py` | Specialist agents (`reception`, `hospital_team`, `customer_care`), `admin_approval`, `operations`, and `decline`. |
| `tools.py` | Doctors directory, multilingual `FAQS` in `ChromaDB`, `@tool` functions, CSV/Google Sheets adapters, and Gmail `SMTP_SSL`. |
| `requirements.txt` | Python dependencies. |
| `.env.example` | Template for `GROQ_API_KEY`, `TELEGRAM_BOT_TOKEN`, `ADMIN_CHAT_ID`, and optional Google Sheets / Gmail settings. |

---

## 🚀 Setup & Run

1. **Create and activate a virtual environment:**
   ```powershell
   cd care_hospitals_bot
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure `.env` with your Telegram Token & User ID:**
   ```powershell
   copy .env.example .env
   ```
   Open `.env` and fill in:
   - `GROQ_API_KEY` — your Groq API key
   - `TELEGRAM_BOT_TOKEN` — your bot token from `@BotFather` (name the bot **Care Hospitals Bot**)
   - `ADMIN_CHAT_ID` — your numeric Telegram User ID (you can also run the bot and send `/myid` to it!)

3. **Run Care Hospitals Bot:**
   ```powershell
   python bot.py
   ```
