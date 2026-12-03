# Day 8: An AI Workforce with a Supervisor (CarePlus Hospital Agent)

## 1. Task Description

Build the complete **CarePlus Hospital AI Workforce** with three specialized agents—**Health Awareness**, **Reception & Triage**, and **Operations**—coordinated by a central **Supervisor**. Design the team from real hospital pain points using **Role Cards** and a **Shared-State Contract** (`TeamState`), organize the codebase into clean single-responsibility modules (`tools.py`, `agents.py`, `team.py`, `app.py`), prevent runaway loops with `recursion_limit`, and record every decision to `team.log`.

---

## 2. Core Concepts Covered

| Concept | Key Idea | Analogy | Hospital Agent Application |
| :--- | :--- | :--- | :--- |
| **Design from Pain Points** | Group real operational bottlenecks into roles; each role's job must fit in one clear sentence. | A doctor diagnosing before prescribing. | "Health camp posts" → **Awareness**; "Repeated FAQs & bookings" → **Reception**; "Slips & records" → **Operations**. |
| **Role Cards** | Define Job, Tools, Reads, Writes, Needs Approval, and **Never** for every agent before coding. | A cricket team sheet (opener, keeper, spinner) so nobody chases the same ball. | `awareness` has no posting tools; `reception` never saves; `operations` never chats about policies. |
| **Shared-State Contract** | One `TypedDict` board with **one writer per key** (and any number of readers) plus a `done` list. | A college attendance register: only the teacher writes; others read. | `reception` is the sole writer of `appointment`; `operations` is the sole writer of `slip`. |
| **Modular Project Structure** | One-way dependency chain: `tools.py` → `agents.py` → `team.py` → `app.py`. | Labelled kitchen stations (spices, fridge, utensils). | Fixing an appointment slip bug means opening `agents.py` → `operations` immediately. |
| **Supervisor Pattern** | Hub-and-spoke manager: every worker reports back to `supervisor`, which picks who works next or `FINISH`. | A head chef calling stations, or a cricket captain choosing the next bowler. | Coordinates `awareness`, `reception`, and `operations` (always gating `operations` behind `admin_approval`). |
| **Code Rules + Model Judgement** | Handle deterministic cases with fast, free `if/elif` rules; call the LLM (`Decision`) only when judgement is needed. | A traffic signal (automatic) + traffic police officer (unusual jams). | Code rules finish immediately after `approved` or `awareness`; LLM classifies new messages. |
| **Recursion Limit (Safety Fuse)** | Set top-level `"recursion_limit": 15` in `config` and catch `GraphRecursionError` politely. | A household electrical fuse cutting power before wiring burns. | Prevents infinite bouncing between agents if a supervisor gets confused. |
| **Logging (`team.log`)** | Write timestamped decisions, reasons, and actions to both console and `team.log`—never log secrets. | An aeroplane's black box recording every step quietly. | Answers *"why was this appointment declined or duplicated?"* in seconds. |

---

## 3. Supervisor Hub-and-Spoke Architecture

```mermaid
flowchart TB
    START((START)) --> sup["supervisor\n(code rules first, then LLM Decision)"]
    sup -->|"next == 'awareness'"| aw["awareness\n(draft health post)"]
    sup -->|"next == 'reception'"| rec["reception\n(FAQs + AppointmentCheck)"]
    sup -->|"next == 'operations'"| appr["admin_approval\n(interrupt: yes/no)"]
    sup -->|"next == 'FINISH'"| END((END))

    appr -->|"approved == True"| ops["operations\n(save_appointment + slip)"]
    appr -->|"approved == False"| dec["decline\n(polite rejection)"]

    aw --> sup
    rec --> sup
    ops --> sup
    dec --> sup
```

---

## 4. Implementation Details

### Role Cards Summary
| | Awareness (`awareness`) | Reception & Triage (`reception`) | Operations (`operations`) |
| :--- | :--- | :--- | :--- |
| **Job** | Draft health awareness & camp posts for the Admin | Answer patient FAQs; collect complete appointments | Save approved appointments; issue appointment slips |
| **Tools** | None (drafting only) | `get_consultation_fee`, `is_opd_open`, `search_hospital_faq` | `save_appointment` |
| **Reads / Writes** | Reads `message` / Writes `post`, `reply` | Reads `message` / Writes `reply`, `appointment` | Reads `appointment` / Writes `slip`, `reply` |
| **Never** | Invent fees or offers; publish without review | Diagnose, prescribe, or save appointments | Answer general policy questions |

### Files Included
- **`tools.py`** — Initializes `ChatGroq`, `FEES`, `OPD_HOURS`, `FAQS`, `chromadb.PersistentClient(path="data/chroma")`, `@tool` functions, and `save_appointment()`.
- **`agents.py`** — Defines `Appointment`, `AppointmentCheck`, `reception_agent`, and the 5 node functions (`reception`, `awareness`, `admin_approval`, `operations`, `decline`) with `logging`.
- **`team.py`** — Defines `TeamState` (with writer/reader comments), `Decision(BaseModel)`, `supervisor()` (code rules + LLM `decider`), `StateGraph` wiring, and `compile(checkpointer=InMemorySaver())`.
- **`app.py`** — Configures `logging` (`team.log` + stdout), sets `recursion_limit=15`, catches `GraphRecursionError`, and handles `Command(resume=...)`.
- **`requirements.txt`**, **`.env.example`**, **`.gitignore`** — Excludes `.env`, `.venv/`, `data/`, and `team.log`.

---

## 5. Execution Instructions (VS Code / Windows PowerShell)

1. Open `day8/` in VS Code (`File → Open Folder`).
2. Create and activate `.venv`, then install dependencies:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Create `.env` from `.env.example` and set your `GROQ_API_KEY`.
4. Run the workforce:
   ```powershell
   python app.py
   ```
5. Test all 4 paths:
   - `"Do you offer tele-consultation?"` → `reception` answers, `supervisor` finishes (no approval needed).
   - `"I'm Ravi, 2 pediatrics tele-consultations for 24 Dec"` → `reception` → `admin_approval` → `yes` → `operations` saves to `data/appointments.csv` and prints the slip.
   - Same appointment, answer `no` → `decline` runs, CSV is untouched.
   - `"Admin: write a free diabetes camp post for Sunday"` → `awareness` drafts the post.
   - Open `team.log` to inspect every supervisor decision and reason.

---

## 6. Learning Outcomes

- Designed a multi-agent system from **real hospital pain points** using **Role Cards** and a **Shared-State Contract**.
- Structured a clean 4-file Python architecture (`tools.py` → `agents.py` → `team.py` → `app.py`) with one-way imports.
- Built a **Supervisor** combining deterministic code rules (zero cost, instant) with structured LLM routing (`Decision`).
- Protected against infinite agent loops with `recursion_limit=15` and `GraphRecursionError`, and added persistent `team.log` observability.
