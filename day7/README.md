# Day 7: VS Code, Hand-Offs, and Admin Approval (CarePlus Hospital Agent)

## 1. Task Description

Move the **CarePlus Hospital** project out of Google Colab into a structured **VS Code** project with a virtual environment (`.venv`), secret management (`.env`), and `.gitignore`. Then split the monolithic agent into two specialized roles—**Reception** (patient intake & validation) and **Operations** (persistence)—with a **Human-in-the-Loop (Admin Approval)** gate between them using LangGraph's `interrupt()`, `Command(resume=...)`, and checkpoints.

---

## 2. Core Concepts Covered

| Concept | Key Idea | Analogy | Hospital Agent Application |
| :--- | :--- | :--- | :--- |
| **Colab → VS Code** | Colab sessions stop when idle and lose local files; real bots need a persistent folder of `.py` files run from a terminal. | A practice cooking-class kitchen vs. your own restaurant kitchen. | Splits code into `tools.py`, `graph.py`, `app.py`, `requirements.txt`, and `.env`. |
| **`.venv` & `.env`** | `.venv` isolates project libraries; `.env` stores `GROQ_API_KEY`; `.gitignore` prevents secrets from reaching GitHub. | Each student's private pencil box (`.venv`) and pocket locker key (`.env`). | Keeps `GROQ_API_KEY` and `data/` out of version control. |
| **When to Split an Agent** | Split when tools multiply, rules clash ("warm chat" vs. "strict records"), permissions differ, or a human must approve in between. | Hiring a second staff member as a clinic grows from 5 to 50 patients a day. | Separates **Reception** (talking/drafting) from **Operations** (saving records). |
| **Hand-Off via State** | Agents don't talk directly; one writes a validated key into `HospitalState` and the next reads it. | A doctor's structured prescription passed to the pharmacy, or a relay-race baton. | `reception` writes a Pydantic-checked `appointment` dict; `operations` reads it. |
| **Checkpoints** | `compile(checkpointer=InMemorySaver())` saves state after every node under a `thread_id`, enabling pause and resume. | Saving a video game at every level so a power cut doesn't send you back to Level 1. | Holds the paused appointment while waiting for the hospital admin's `yes`/`no`. |
| **Human-in-the-Loop** | Automate preparation; require human sign-off for money, patient commitments, or irreversible actions. | A chartered accountant prepares your tax return, and you sign it. | No appointment is confirmed or saved without the hospital admin's `yes`. |
| **`interrupt()` & `Command`** | `interrupt(payload)` pauses execution (`"__interrupt__"` in result); `graph.invoke(Command(resume=ans), config)` resumes on the same `thread_id`. | A patient file waiting on the medical director's desk for a signature. | Admin types `yes`/`no` in the terminal to resume the exact paused thread. |
| **Safety in Graph Topology** | Enforce "no save without approval" via graph edges—not just prompt text—so the model cannot bypass it. | A cheque book with a signature box: only signed cheques go to the bank. | The only edge to `operations` comes from `admin_approval` when `approved == True`. |

---

## 3. Approval Graph Architecture

```mermaid
flowchart LR
    START((START)) --> reception["reception\n(extract & validate Appointment)"]
    reception --> approval["admin_approval\n(interrupt: wait for yes/no)"]
    approval -->|"approved == True"| ops["operations\n(save_appointment + confirm)"]
    approval -->|"approved == False"| dec["decline\n(polite rejection)"]
    ops --> END((END))
    dec --> END
```

---

## 4. Implementation Details

### Project Files
- **`tools.py`** — Calls `load_dotenv()`, initializes `ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)`, defines `FEES`, and implements `save_appointment()` appending approved rows to `data/appointments.csv`.
- **`graph.py`** — Defines:
  - `Appointment(BaseModel)`: Pydantic schema validating `patient_name`, `department` (`Literal[...]`), `visits` (`ge=1`), `date`, and `teleconsult`.
  - `HospitalState(TypedDict, total=False)`: Shared state (`message`, `appointment`, `approved`, `reply`).
  - Nodes: `reception`, `admin_approval` (calls `interrupt(...)`), `operations` (saves only after `yes`), and `decline`.
  - Compiles `StateGraph` with `checkpointer=InMemorySaver()`.
- **`app.py`** — Terminal loop generating a unique `thread_id` (`uuid.uuid4()`) per appointment, catching `"__interrupt__"` to prompt the admin (`yes / no`), and resuming with `Command(resume=answer)`.
- **`requirements.txt`**, **`.env.example`**, **`.gitignore`** — Project dependencies and secret-protection config.

### Common Pitfalls & Fixes
| Issue | Cause | Fix |
| :--- | :--- | :--- |
| Duplicate rows saved on resume | Putting `save_appointment()` *before* `interrupt()` in the same node | On resume, the paused node re-runs from its first line. Always put saving in a separate node (`operations`) *after* `admin_approval`. |
| Graph doesn't resume | Using a new `thread_id` on `Command(resume=...)` | Pass the exact same `config` (`thread_id`) used in the initial `invoke()`. |
| `.env` pushed to GitHub | Missing `.gitignore` | Create `.gitignore` listing `.env`, `.venv/`, and `data/` **before** `git add .`. |

---

## 5. Execution Instructions (VS Code / Windows PowerShell)

1. Open the `day7/` folder in VS Code (`File → Open Folder`).
2. Create and activate the virtual environment:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Create `.env` from `.env.example` and add your `GROQ_API_KEY`:
   ```powershell
   Copy-Item .env.example .env
   ```
5. Run the application:
   ```powershell
   python app.py
   ```
6. Test with:
   - `"I'm Ravi, 2 pediatrics tele-consultations for 24 Dec"` → answer `yes` → verify `data/appointments.csv` has 1 new row.
   - `"I'm Sravani, 1 cardiology visit for 25 Dec"` → answer `no` → verify `data/appointments.csv` is unchanged.
   - `"3 dental visits for Friday"` → Pydantic validation catches the unsupported department before the admin is bothered.

---

## 6. Learning Outcomes

- Migrated from notebook cells to a clean, modular **VS Code** Python project with `.venv`, `.env`, and `.gitignore`.
- Learned when and how to split a single agent into specialized roles with a **Pydantic-validated state hand-off**.
- Implemented **Human-in-the-Loop** approval using LangGraph checkpoints, `interrupt()`, and `Command(resume=...)`.
- Enforced business-critical safety rules in the **graph structure** rather than relying solely on prompt instructions.
