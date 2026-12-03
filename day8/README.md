# Day 8 · An AI Workforce with a Supervisor

> **CarePlus Hospital Theme:** Upgrading from a fixed linear workflow to a **multi-agent hospital team** led by an AI **Supervisor** (`supervisor` -> `awareness`, `reception`, `operations`, or `FINISH`), backed by **persistent ChromaDB**, **safety code rules**, **logging**, and **recursion limits**.

---

## 1. What You Will Learn Today (Big Picture)

On Day 7, our graph had one fixed path (`reception -> admin_approval -> operations/decline`). What if a patient asks an FAQ *first*, then books an appointment, then asks another policy question—all in one conversation?

Day 8 introduces the **Supervisor Multi-Agent Pattern**:
1. **Supervisor Architecture** — one manager (`supervisor`) routes dynamically between 3 specialist workers (`awareness`, `reception`, `operations`).
2. **Code Rules + LLM Decisions** — why you should **never** let an LLM make deterministic safety decisions (like skipping `admin_approval`!).
3. **Structured Completeness Check (`AppointmentCheck`)** — verifying all booking fields are present before calling `admin_approval`.
4. **Persistent ChromaDB (`PersistentClient(path="data/chroma")`)** — saving embeddings on disk instead of rebuilding from scratch every run.
5. **Production Guardrails** — Python `logging` (`team.log` + stdout) and `recursion_limit=15` (`GraphRecursionError`) to stop infinite agent loops.

---

## 2. Files in This Folder

| File | Purpose |
| :--- | :--- |
| `tools.py` | Persistent `chromadb.PersistentClient(path="data/chroma")` with CarePlus Hospital FAQs, `@tool` functions, and `save_appointment()` to `data/appointments.csv`. |
| `agents.py` | Defines `Appointment`, `AppointmentCheck`, `reception_agent`, `reception`, `awareness`, `admin_approval`, `operations` (issues `APPOINTMENT SLIP · CarePlus Hospital`), and `decline`. |
| `team.py` | Defines `TeamState`, `Decision` (`Literal["awareness", "reception", "operations", "FINISH"]`), `supervisor` (code rules + LLM `decider`), and compiles the full team graph. |
| `app.py` | Terminal runner with `logging` (writes to both `team.log` and stdout), `recursion_limit=15`, `GraphRecursionError` handling, and `Command(resume=...)` support. |
| `requirements.txt` | Python dependencies for Day 8. |
| `.env.example` | Environment variable template (`GROQ_API_KEY`). |
| `.gitignore` | Ignores `.env`, `data/`, `team.log`, and `__pycache__/`. |
| `README.md` | This beginner-friendly study guide. |

---

## 3. Concept-by-Concept Beginner Guide

### Topic 1: The Supervisor Pattern (Manager + Specialist Workers)

Think of CarePlus Hospital with a **Floor Manager (`supervisor`)** and 3 desks:
- **`awareness` (FAQ & Policy Desk):** Uses persistent ChromaDB to answer questions about visiting hours, insurance, ambulance, lab reports, parking, etc.
- **`reception` (Booking Desk):** Talks to the patient, checks `FEES`, uses `AppointmentCheck` to verify all 5 fields (`patient_name`, `department`, `preferred_day`, `preferred_time`, `phone`), and prepares `pending_appointment`.
- **`operations` (Fulfillment Desk):** Runs *only after* `admin_approval` approves! Saves the appointment to CSV and generates an official **`APPOINTMENT SLIP · CarePlus Hospital`**.

Unlike Day 6 (which ran once and stopped), every worker reports back to `supervisor`, so the patient can seamlessly move from asking an FAQ -> booking -> getting their slip!

```mermaid
flowchart TD
    START([START]) --> supervisor["supervisor (Code Rules + LLM Decider)"]
    supervisor -->|awareness| awareness["awareness (Persistent ChromaDB RAG)"]
    supervisor -->|reception| reception["reception (Collect & Check Appointment)"]
    supervisor -->|operations| admin_approval["admin_approval (interrupt! Human Gate)"]
    supervisor -->|FINISH| END([END])

    awareness --> supervisor
    reception --> supervisor
    admin_approval -->|approved == True| operations["operations (CSV + Appointment Slip)"]
    admin_approval -->|approved == False| decline["decline (Polite Rejection)"]
    operations --> supervisor
    decline --> supervisor
```

---

### Topic 2: Code Rules First, LLM Second (Safety by Design)

A classic beginner mistake is letting the LLM Supervisor decide *everything*. What if the LLM hallucinates and routes straight to `operations` before `pending_appointment` is ready, or loops back to `operations` after the slip is already issued?

In `team.py`, `supervisor(state)` enforces **hard Python `if` rules BEFORE asking the LLM**:
1. If an appointment was already completed/declined on this turn (`slip_issued` or `declined`), immediately route to `"FINISH"`.
2. If `pending_appointment` exists and hasn't been handled yet, route deterministically to `"operations"` (which passes through `admin_approval`!).
3. **Only when no deterministic rule applies** does `supervisor` call the LLM `decider` (with `Decision(next_step: Literal["awareness", "reception", "operations", "FINISH"])`).

> **Rule of Thumb:** If a routing rule can be written in 3 lines of Python `if/else`, **write it in Python**, not in a prompt!

---

### Topic 3: Persistent ChromaDB (`PersistentClient`)

On Day 5, `chromadb.Client()` lived in RAM and disappeared when the script ended.
In Day 8's `tools.py`, we use:
```python
client = chromadb.PersistentClient(path="data/chroma")
```
Now embeddings are saved on disk inside `data/chroma/`, so:
- Your hospital FAQ database survives restarts.
- Startup is faster because you don't re-embed everything from scratch.

---

### Topic 4: Guardrails — `logging` and `recursion_limit=15`

Because `supervisor` can call workers repeatedly in a loop, what happens if an LLM gets confused and bounces `supervisor -> reception -> supervisor -> reception` forever?

Without a limit, it burns your API quota until you hit `Ctrl+C`!

`app.py` adds two production guardrails:
1. **`recursion_limit=15`:** Passed in `config={"configurable": {"thread_id": tid}, "recursion_limit": 15}`. If the team takes more than 15 graph steps in a single turn, LangGraph raises `GraphRecursionError`, which `app.py` catches cleanly and explains instead of crashing.
2. **Dual Logging (`team.log` + stdout):** Python's `logging` module records every supervisor routing choice, tool call, and error to `team.log` so you can audit exactly what the AI workforce did after the fact.

---

## 4. Common Beginner Mistakes & Fixes

| Mistake | Why It Happens | How to Fix |
| :--- | :--- | :--- |
| `GraphRecursionError` triggered | Supervisor keeps routing back to a worker that isn't updating state | Check `team.log` to see which two nodes are bouncing, and add a Python code rule in `supervisor` to break the loop. |
| `operations` runs without approval | Edge wired straight from `supervisor` to `operations` instead of `admin_approval` | Ensure `"operations"` in `supervisor` points to `admin_approval`, which gates `operations` vs `decline`. |
| Duplicate records in `data/chroma` | Calling `.add()` instead of `.upsert()` on persistent collection | Use `collection.upsert(...)` when seeding FAQs into `PersistentClient`. |

---

## 5. How to Run

```powershell
cd day8
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
# Open .env and add your GROQ_API_KEY
python app.py
```

Try a multi-step conversation:
1. *"What are your ICU visiting hours and do you have parking?"* (Watch `supervisor` pick `awareness`.)
2. *"Great, book pediatrics for Aarav on Thursday at 5 PM, phone 9876543210."* (Watch `supervisor` pick `reception` -> `admin_approval` interrupt -> approve -> `operations` issues `APPOINTMENT SLIP · CarePlus Hospital`!)
3. Open `team.log` afterward to trace every step.

---

## 6. Learning Outcomes & Self-Check

After finishing Day 8, you should be able to explain:
1. How a **Supervisor** team differs from a Day 6/7 fixed workflow.
2. Why deterministic **code rules** should run before the LLM `decider` in `supervisor`.
3. The difference between `chromadb.Client()` and `chromadb.PersistentClient(path="data/chroma")`.
4. Why `recursion_limit=15` and `team.log` are essential for multi-agent systems.
