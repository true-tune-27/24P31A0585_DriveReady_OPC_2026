# Day 4 · Tools, Structured Output, and Google Sheets

> **CarePlus Hospital Theme:** Giving our hospital receptionist agent real hands (`@tool`), guaranteed form-filling (`Pydantic` structured output), and a real database (`Google Sheets` / `appointments.csv`).

---

## 1. What You Will Learn Today (Big Picture)

On Day 3, our agent could *think* and *chat*, and maybe call a simple tool. On Day 4, we make the agent **reliable enough for a real clinic**:

1. **Why plain text isn't enough** when saving data to a database or spreadsheet.
2. **Structured Output with Pydantic** — forcing the LLM to return a clean, validated Python object instead of a messy paragraph.
3. **Custom `@tool` functions** — giving the agent safe, exact Python functions for CarePlus Hospital fees, OPD hours, and appointment booking.
4. **How `create_agent` decides** which tool to call (and when to just answer).
5. **Reading `msg.pretty_print()` traces** — watching the agent's step-by-step tool calls.
6. **Connecting to Google Sheets (`gspread`)** — saving every booked appointment into a live cloud spreadsheet (with a local `appointments.csv` fallback when running outside Colab).

---

## 2. Files in This Folder

| File | Purpose |
| :--- | :--- |
| `day4_tools_and_sheets.py` | Standalone Python script with Pydantic `Appointment` model, 3 hospital `@tool` functions, `create_agent`, local CSV saving, and trace printing. |
| `day4_notebook.ipynb` | Google Colab notebook version that authenticates with `google.colab.auth` and writes appointments directly to a `"CarePlus Hospital Appointments"` Google Sheet using `gspread`. |
| `README.md` | This beginner-friendly study guide. |

---

## 3. Concept-by-Concept Beginner Guide

### Topic 1: Why Plain Text Fails for Real Work

Imagine a patient types:
> *"Book cardiology for Ravi Kumar tomorrow at 11 am, phone 9876543210."*

If you ask an LLM to reply in plain text, it might say:
> *"Sure! I have noted down Ravi Kumar for Cardiology at 11:00 AM tomorrow. We'll reach out at 9876543210."*

That sounds nice to a human, **but a spreadsheet cannot insert a paragraph into columns!** Your Python code needs separate values:
- `patient_name`: `"Ravi Kumar"`
- `department`: `"cardiology"`
- `preferred_day`: `"tomorrow"`
- `preferred_time`: `"11:00 AM"`
- `phone`: `"9876543210"`

Trying to slice those out of random English sentences with `.split()` breaks the moment the LLM phrases a sentence slightly differently.

---

### Topic 2: Structured Output with Pydantic (`BaseModel`)

**Plain-English Idea:** Pydantic lets you draw a **strict form** in Python. When you pass that form to `llm.with_structured_output(Appointment)`, the LLM is forced to fill in those exact fields (or report what is missing).

In `day4_tools_and_sheets.py`, we define an `Appointment` schema:

```python
from pydantic import BaseModel, Field

class Appointment(BaseModel):
    patient_name: str = Field(description="Full name of the patient")
    department: str = Field(description="Hospital department, e.g. general checkup, cardiology, pediatrics, blood test")
    preferred_day: str = Field(description="Day of the week, e.g. Monday, Tuesday")
    preferred_time: str = Field(description="Preferred time slot, e.g. 10:30 AM")
    phone: str = Field(description="10-digit contact phone number")
```

**Why beginners love this:**
- **Type safety:** `patient_name` is guaranteed to be a string, not `None` or a random list.
- **Field descriptions:** The `Field(description=...)` text acts like helpful labels on a paper form, telling the LLM *what* to put in each box.
- **Easy saving:** Once you have an `Appointment` object `appt`, turning it into a spreadsheet row is just `[appt.patient_name, appt.department, appt.preferred_day, appt.preferred_time, appt.phone]`.

---

### Topic 3: Building Custom Tools with `@tool`

**Plain-English Idea:** An LLM cannot check today's CarePlus Hospital fee table or write to your computer's files by itself. A **tool** is a normal Python function decorated with `@tool` that the LLM is allowed to ask Python to run.

In `day4_tools_and_sheets.py`, our CarePlus Hospital agent gets 3 tools:

1. **`get_consultation_fee(department: str) -> str`**
   - Looks up exact fees from our hospital dictionary:
     - `general checkup`: ₹500
     - `cardiology`: ₹1200
     - `pediatrics`: ₹700
     - `blood test`: ₹400
   - **Why a tool instead of memory?** Because if fees change tomorrow, you update the Python dict/database once and the agent never quotes an old price.

2. **`is_opd_open(day: str) -> str`**
   - Checks `OPD_HOURS`:
     - Monday–Saturday: `9 am to 6 pm`
     - Sunday: `OPD closed (Emergency care open 24/7)`
   - **Why a tool?** Prevents the LLM from guessing or apologizing wrongly about Sunday emergency care.

3. **`book_appointment(patient_name, department, preferred_day, preferred_time, phone) -> str`**
   - Validates/formats the booking and writes a row to `appointments.csv` (or Google Sheets in Colab).

> **Golden Rule of `@tool` Docstrings:**
> The LLM *reads your function's docstring* (`"""..."""`) to decide **when** to call the tool and **what arguments** to pass. A vague docstring = wrong tool calls!

---

### Topic 4: How `create_agent` Uses Tools (The Thought Loop)

When you run `create_agent(model=llm, tools=[get_consultation_fee, is_opd_open, book_appointment], system_prompt=...)`:

1. **User asks:** *"How much is cardiology, and is OPD open on Sunday?"*
2. **LLM thinks:** *"I shouldn't guess prices or hours. I see two tools: `get_consultation_fee` and `is_opd_open`. Let me ask Python to run both."*
3. **Python runs the tools** and sends the exact string results back to the LLM as `ToolMessage`s.
4. **LLM writes final answer:** *"Cardiology consultation is ₹1200. On Sunday, regular OPD is closed, though Emergency care is open 24/7."*

Notice the LLM **never lied** and **never invented numbers**—it grounded its reply in Python tool outputs.

---

### Topic 5: Reading Agent Traces with `msg.pretty_print()`

When an agent fails or acts weird, beginners often only print the final string. Instead, `day4_tools_and_sheets.py` loops over `result["messages"]` and calls `msg.pretty_print()`.

You will see 4 distinct message types in order:
1. **`HumanMessage`** — What the user asked.
2. **`AIMessage` (with Tool Calls)** — The LLM asking Python to run e.g. `get_consultation_fee(department="cardiology")`.
3. **`ToolMessage`** — What your Python function returned (e.g. `"₹1200"`).
4. **`AIMessage` (final text)** — The friendly reply shown to the patient.

**Debugging superpower:** If the final answer is wrong, check step 3 (`ToolMessage`). Did the tool return wrong data, or did the LLM ignore the tool output?

---

### Topic 6: Google Sheets (`gspread`) vs Local CSV Fallback

In `day4_notebook.ipynb` (designed for Google Colab):
1. `from google.colab import auth` + `auth.authenticate_user()` logs in with your Google account.
2. `gspread.authorize(creds)` opens (or creates) a spreadsheet named `"CarePlus Hospital Appointments"`.
3. `sheet.append_row([...])` adds each booked patient as a new row in real time so hospital staff can open Google Sheets and see bookings immediately!

In `day4_tools_and_sheets.py` (designed to run locally on your PC without Colab):
- It saves the exact same columns to a local `appointments.csv` file using Python's built-in `csv` module, so you can test everything offline without Google auth setup.

---

## 4. Common Beginner Mistakes & Fixes

| Mistake | Why It Happens | How to Fix |
| :--- | :--- | :--- |
| LLM forgets to call a tool and guesses the fee | Tool docstring is unclear or system prompt doesn't instruct it | Add `"Always use tools to check fees, OPD hours, and book appointments. Never guess."` to the system prompt. |
| `TypeError` when calling tool | Missing type hints (`str`, `int`) on tool parameters | Always annotate every parameter in `@tool` functions (e.g. `day: str`). |
| `gspread.SpreadsheetNotFound` in Colab | Sheet wasn't created yet or wrong name | Use `try: gc.open(...) except gspread.SpreadsheetNotFound: gc.create(...)` and add header row. |
| `GROQ_API_KEY` missing | Running locally without setting environment variable | Set `$env:GROQ_API_KEY="gsk_..."` in PowerShell before running. |

---

## 5. How to Run

### Option A: Local Python Script (CSV Fallback)
```powershell
pip install langchain langchain-groq pydantic
$env:GROQ_API_KEY="your_groq_api_key_here"
python day4_tools_and_sheets.py
```

### Option B: Google Colab Notebook (Live Google Sheets)
1. Upload `day4_notebook.ipynb` to Google Colab.
2. Add your `GROQ_API_KEY` in Colab Secrets (the key icon on the left).
3. Run all cells — approve the Google account popup when `auth.authenticate_user()` runs.
4. Check your Google Drive for **"CarePlus Hospital Appointments"**!

---

## 6. Learning Outcomes & Self-Check

After finishing Day 4, you should be able to explain:
1. Why `BaseModel` (Pydantic) is safer than asking an LLM for comma-separated text.
2. What role a `@tool` docstring plays in tool selection.
3. What the 4 message types in `result["messages"]` represent.
4. Why we keep a local CSV fallback alongside Google Sheets.
