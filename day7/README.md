# Day 7 · VS Code, Hand-Offs, and Owner Approval

> **CarePlus Hospital Theme:** Moving out of single-file notebooks into a **clean VS Code project**, passing work between nodes (**hand-offs**), and **pausing for a real human Hospital Admin to approve** an appointment before saving it (`interrupt()` + `Command(resume=...)`).

---

## 1. What You Will Learn Today (Big Picture)

Up to Day 6, everything lived in one file and ran from start to finish without stopping. In a real hospital, **AI should not finalize a booking without a human gatekeeper** when approval is needed—and real projects shouldn't live inside one 400-line notebook!

Day 7 teaches you 5 production habits:
1. **Multi-file VS Code project layout** — splitting `tools.py`, `graph.py`, `app.py`, `requirements.txt`, `.env`, and `.gitignore`.
2. **Keeping secrets safe (`.env` + `.gitignore`)** — never accidentally pushing your `GROQ_API_KEY` to GitHub.
3. **Node Hand-Offs (`HospitalState`)** — `reception` collects patient details and hands a clean `Appointment` object to `admin_approval` -> `operations` (or `decline`).
4. **Human-in-the-Loop (`interrupt()` & `Command(resume=...)`)** — freezing the graph mid-flight, waiting for a human to type `yes` or `no`, and resuming cleanly.
5. **Why `InMemorySaver()` + `uuid4()` `thread_id` are mandatory** for pause/resume to work.

---

## 2. Files in This Folder

| File | Purpose |
| :--- | :--- |
| `tools.py` | Loads `.env` (`load_dotenv()`), initializes `ChatGroq`, defines CarePlus `FEES` (`general checkup: 500`, `cardiology: 1200`, `pediatrics: 700`, `blood test: 400`), and `save_appointment()` writing to `data/appointments.csv`. |
| `graph.py` | Defines `Appointment`, `HospitalState`, nodes (`reception`, `admin_approval`, `operations`, `decline`), router `after_approval`, and compiles the `StateGraph` with `InMemorySaver()`. |
| `app.py` | Terminal chat runner creating a fresh `uuid4()` `thread_id` per session and resuming paused interrupts using `Command(resume=answer)`. |
| `requirements.txt` | Exact Python packages needed for Day 7. |
| `.env.example` | Safe template showing which environment variables to put in your private `.env` file. |
| `.gitignore` | Prevents `.env`, `data/`, and `__pycache__/` from being committed to Git. |
| `README.md` | This beginner-friendly study guide. |

---

## 3. Concept-by-Concept Beginner Guide

### Topic 1: Why Leave Colab for VS Code? (Modular Architecture)

In Colab, one giant notebook is fine for experiments. In real software:
- If you want to change where appointments are saved, you shouldn't have to scroll past prompt text and graph wiring.
- Splitting code into **layers** makes every file small and easy to test:
  1. `tools.py` = **Data & External Actions** (LLM config, fees, CSV saving).
  2. `graph.py` = **Brain & Workflow Rules** (state, nodes, approval pause, routing).
  3. `app.py` = **User Interface** (terminal chat loop that talks to the patient & admin).

---

### Topic 2: Secrets Management (`.env`, `.env.example`, `.gitignore`)

**Golden Security Rule:** Never hardcode `GROQ_API_KEY = "gsk_..."` inside `.py` files, and never push `.env` to GitHub!

How we do it properly in Day 7:
1. Create a `.env` file locally (ignored by Git via `.gitignore`):
   ```env
   GROQ_API_KEY=gsk_your_actual_secret_key
   ```
2. Commit `.env.example` instead—it shows teammates *which* variables are needed without revealing your real key.
3. Call `load_dotenv()` at the top of `tools.py` so `os.getenv("GROQ_API_KEY")` reads `.env` automatically.

---

### Topic 3: Hand-Offs Across Nodes (`reception` -> `operations` / `decline`)

Instead of one node doing everything, `graph.py` models a real CarePlus Hospital desk:

1. **`reception` node:** Talks to the patient, checks CarePlus `FEES`, collects `Appointment` details (`patient_name`, `department`, `preferred_day`, `preferred_time`, `phone`), and writes `pending_appointment` into `HospitalState`.
2. **`admin_approval` node:** Pauses the graph and asks the Hospital Admin whether to approve this `pending_appointment`.
3. **`after_approval` router:**
   - If `approved == True` -> routes to **`operations`** (calls `save_appointment(...)` to write to `data/appointments.csv` and confirms the booking).
   - If `approved == False` -> routes to **`decline`** (politely informs the patient the slot could not be approved).

```mermaid
flowchart TD
    START([START]) --> reception["reception (collect Appointment)"]
    reception --> admin_approval["admin_approval (interrupt! wait for human)"]
    admin_approval -->|approved == True| operations["operations (save_appointment to CSV)"]
    admin_approval -->|approved == False| decline["decline (polite rejection)"]
    operations --> END([END])
    decline --> END
```

---

### Topic 4: How `interrupt()` and `Command(resume=...)` Actually Work

**Plain-English Idea:** Imagine clicking **Save** on a bank transfer, and the app pops up an OTP screen. Your request **freezes in place** until you type the OTP, then picks up from the *exact line* where it paused.

In LangGraph:
1. Inside `admin_approval(state)` in `graph.py`, we call:
   ```python
   decision = interrupt({
       "question": "Approve this CarePlus Hospital appointment?",
       "appointment": state["pending_appointment"],
   })
   ```
2. **What happens at `interrupt(...)`?**
   - LangGraph immediately **freezes** execution, saves the entire `HospitalState` into the checkpointer (`InMemorySaver()`), and returns `{"__interrupt__": [...]}` to `app.py`!
   - Python is **not** blocked in an `input()` call inside the graph—the graph cleanly exits so a terminal UI, web server, or Telegram bot (Day 9!) can ask the human later.
3. **Resuming in `app.py`:**
   - `app.py` detects `"__interrupt__"` in the result, asks the admin `(yes/no)`, and calls:
   ```python
   graph.invoke(Command(resume=answer), config=config)
   ```
   - LangGraph reloads the frozen state using `thread_id`, **returns `answer` as the value of `interrupt(...)`**, and continues to `after_approval`!

> **Critical Rule:** If you forget `checkpointer=InMemorySaver()` when compiling the graph, or pass a *different* `thread_id` during `Command(resume=...)`, LangGraph cannot find the paused snapshot and will fail or restart from scratch!

---

## 4. Common Beginner Mistakes & Fixes

| Mistake | Why It Happens | How to Fix |
| :--- | :--- | :--- |
| `interrupt()` doesn't pause / crashes | Compiled graph without `checkpointer=InMemorySaver()` | Always pass `checkpointer=InMemorySaver()` in `builder.compile(...)`. |
| Graph restarts instead of resuming | Generated a new `uuid4()` `thread_id` when calling `Command(resume=...)` | Create `thread_id = str(uuid4())` **once** per conversation and reuse the exact same `config` for `Command(resume=answer)`. |
| `GROQ_API_KEY` not found | Copied `.env.example` wasn't renamed to `.env` | Copy `.env.example` to `.env` and paste your real key. |
| `data/appointments.csv` missing directory error | `data/` folder doesn't exist yet | `tools.py` creates `data/` automatically with `os.makedirs("data", exist_ok=True)`. |

---

## 5. How to Run

```powershell
cd day7
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Open .env and add your GROQ_API_KEY
python app.py
```

Try asking: *"Book a cardiology appointment for Ananya on Tuesday at 11 AM, phone 9876543210."*  
Watch the graph pause at `admin_approval`, type `yes` (or `no`), and inspect `data/appointments.csv`!

---

## 6. Learning Outcomes & Self-Check

After finishing Day 7, you should be able to explain:
1. Why separating `tools.py`, `graph.py`, and `app.py` is better than one huge file.
2. Why `.env` must be in `.gitignore` while `.env.example` is committed.
3. How `interrupt()` pauses a LangGraph workflow and how `Command(resume=...)` wakes it up.
4. Why `InMemorySaver` and a consistent `thread_id` are required for human-in-the-loop approval.
