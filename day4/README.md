# Day 4: Tools, Structured Output, and Google Sheets (CarePlus Hospital Agent)

## 1. Task Description

Give the **CarePlus Hospital** agent real "hands" by equipping it with Python `@tool` functions, **Pydantic** schema validation, and **Google Sheets** persistence (`gspread`). Build a complete appointment assistant that looks up exact consultation fees, checks OPD timings, asks for missing patient details, validates bookings with Pydantic, and logs confirmed appointments to a live Google Sheet (or local CSV).

---

## 2. Core Concepts Covered

| Concept | Key Idea | Analogy | Hospital Agent Application |
| :--- | :--- | :--- | :--- |
| **Why Tools?** | LLMs cannot access live data, perform exact arithmetic reliably, or save records. Tools bridge text generation to real actions. | A smart student in an exam hall given a phone (live facts) and a register (save actions). | Checks live `FEES` and `OPD_HOURS` and writes confirmed bookings to a sheet. |
| **Function Calling** | The model **never** runs your code. It returns a tool-call request (name + args); your code runs it and returns a `tool` message. | A waiter writing an order ticket for the kitchen, then bringing the dish back to the customer. | `create_agent` runs this loop automatically until a final reply is ready. |
| **Writing Good Tools (`@tool`)** | Use clear `snake_case` names, type hints on all parameters, one job per tool, and a docstring stating *when* to use it. Return helpful messages instead of crashing. | Clear labels on kitchen drawers so a new helper opens the right drawer first time. | `get_consultation_fee`, `is_opd_open`, and `book_appointment` each handle one distinct task. |
| **Agent Traces (`pretty_print`)** | `result["messages"]` contains the full execution trace: human query → tool calls → tool results → final AI reply (`[-1]`). | A courier tracking timeline showing every scan from pickup to delivery. | Lets you verify which tools ran, what arguments were passed, and how many model calls occurred. |
| **Rate Limits (`429`) & Errors** | Agents make multiple LLM calls per question. Use `max_retries=3`, personal API keys, small test batches, and `try/except`. | A toll plaza that slows traffic when too many vehicles arrive at once. | Keeps the hospital desk responsive and polite even during API rate limits. |
| **Pydantic Validation** | `BaseModel` defines exact field types, `Literal` allowed values, and constraints (`ge=1`), rejecting invalid data before saving. | A bank deposit slip checked by a cashier at the counter. | `Appointment` rejects `visits=0` or invalid departments like `"dental"` before reaching the sheet. |
| **Google Sheets (`gspread`)** | A familiar, zero-setup database for small businesses; `ws.append_row([...])` adds one structured row per booking. | A digital order register that updates live on the hospital receptionist's phone. | Appends `[patient_name, department, visits, date, teleconsult, total]`. |

---

## 3. End-to-End Tool Execution Flow

```
Patient: "I'm Ravi. Book 2 pediatrics tele-consultations for 24 Dec."
   │
   ▼
[Model Call 1] ──► Requests tool: get_consultation_fee(department="pediatrics", visits=2)
   │
   ▼
[Your Code]    ──► Executes tool ──► Returns "2 x pediatrics = Rs 1400"
   │
   ▼
[Model Call 2] ──► All 4 required fields present ──► Requests tool: book_appointment(...)
   │
   ▼
[Your Code]    ──► Validates via Pydantic Appointment(...) ──► Appends row to Google Sheet / CSV
   │
   ▼
[Model Call 3] ──► Final confirmation reply: "Booked: 2 x pediatrics (tele-consultation) for Ravi on 24 Dec, Rs 1400."
```

---

## 4. Implementation Details

### Files Included
- **`day4_tools_and_sheets.py`** — Standalone Python script containing:
  - `Appointment(BaseModel)` — Validates `patient_name`, `department` (`Literal["general checkup", "cardiology", "pediatrics", "blood test"]`), `visits` (`ge=1`), `date`, and `teleconsult` (`bool`).
  - `@tool get_consultation_fee(department, visits=1)` — Exact fee lookup with polite message if department is unknown.
  - `@tool is_opd_open(day)` — Checks `OPD_HOURS` (`9 am to 6 pm` Mon–Sat; `OPD closed (Emergency care open 24/7)` on Sunday).
  - `@tool book_appointment(patient_name, department, visits, date, teleconsult)` — Re-validates with `Appointment(...)` inside `try/except`, computes total, and writes a row to `appointments.csv` locally (or Google Sheets in Colab).
  - `create_agent(...)` + `chat()` wrapper with `try/except` and `msg.pretty_print()` trace output.
- **`day4_notebook.ipynb`** — Google Colab notebook authenticating with `google.colab.auth` and `gspread` to create and append rows to `"CarePlus Hospital Appointments"`.

### Common Pitfalls & Fixes
| Issue | Cause | Fix |
| :--- | :--- | :--- |
| Agent picks the wrong tool | Vague function name or missing docstring | Use descriptive `snake_case` names and state *"Use only when..."* in the docstring. |
| Partial booking saved without date | Tool docstring didn't require all fields | Add: *"Use only when the patient has given name, department, visits, and date."* |
| `429 Too Many Requests` | Multiple tool rounds or shared class key | Set `max_retries=3` on `ChatGroq` and use your own API key. |

---

## 5. Execution Instructions

### Option A: Google Colab (with Google Sheets)
1. Upload `day4_notebook.ipynb` to Google Colab.
2. Add `GROQ_API_KEY` to Colab **Secrets** with **Notebook access** enabled.
3. Run Cell 1 and complete the Google sign-in prompt to authorize `gspread`.
4. Run the remaining cells and open the printed Google Sheet URL to see booked rows appear live.

### Option B: Local Python Environment (Windows PowerShell)
1. Install dependencies:
   ```powershell
   pip install langchain langchain-groq pydantic
   ```
2. Set your Groq API key:
   ```powershell
   $env:GROQ_API_KEY = "your_groq_api_key_here"
   ```
3. Run the script:
   ```powershell
   python day4_tools_and_sheets.py
   ```
   Confirmed appointments are saved to `day4/appointments.csv`.

---

## 6. Learning Outcomes

- Mastered **function calling** and built production-style `@tool` functions with type hints, docstrings, and non-crashing error messages.
- Used **Pydantic** (`BaseModel`, `Field`, `Literal`, `ge=1`) as a strict validation gate before saving any AI-generated data.
- Connected an agent to **Google Sheets** (`gspread`) for persistent, human-readable storage.
- Learned to debug multi-step agent behaviour using **`pretty_print()`** traces and handle **rate limits (`429`)** gracefully.
