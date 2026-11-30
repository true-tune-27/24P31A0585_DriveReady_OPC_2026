# Day 4: Tools, Structured Output, and Google Sheets (Hospital Agent)

## Task Description

Give the **CarePlus Hospital** agent real capabilities using LangChain `@tool` functions, **Pydantic** schema validation, and **Google Sheets** persistence (`gspread`). Build an end-to-end appointment assistant that looks up consultation fees, checks OPD timings, validates patient booking details, and logs confirmed appointments cleanly.

---

## Implementation Details

- **Files included:**
  - `day4_tools_and_sheets.py` — Standalone Python script implementing the Pydantic `Appointment` model, three `@tool` functions (`get_consultation_fee`, `is_opd_open`, `book_appointment`), and `create_agent` with trace printing (writes to local `appointments.csv` when run outside Colab).
  - `day4_notebook.ipynb` — Google Colab / Jupyter notebook connecting directly to Google Sheets via `gspread` and `google.colab.auth`.
- **Pydantic Validation (`Appointment`):** Enforces `patient_name`, `department` (`Literal[...]`), `visits` (`ge=1`), `date`, and `teleconsult` (`bool`) before any row is saved.
- **Resilience:** Configures `max_retries=3` on `ChatGroq` for `429` rate limits, wraps `agent.invoke` in `try/except`, and returns helpful error messages from tools instead of crashing.

---

## Execution Instructions

### Option A: Google Colab
1. Upload `day4_notebook.ipynb` to Google Colab.
2. Add `GROQ_API_KEY` to Colab **Secrets** with Notebook access enabled.
3. Run the cells in order and complete the Google account pop-up to create/append to the `"CarePlus Hospital Appointments"` Google Sheet.

### Option B: Local Python Environment
1. Install dependencies:
   ```bash
   pip install langchain langchain-groq pydantic
   ```
2. Set your API key:
   ```powershell
   $env:GROQ_API_KEY = "your_groq_api_key_here"
   ```
3. Run the script:
   ```bash
   python day4_tools_and_sheets.py
   ```

---

## Learning Outcomes

- Understood **function calling**: the LLM requests a tool call with arguments, your code executes the function, and the output is returned as a `tool` message.
- Wrote clean `@tool` functions with descriptive `snake_case` names, type hints, and docstrings explaining *when* to use each tool.
- Used **Pydantic** (`BaseModel`, `Field`, `Literal`, `ge=1`) to validate model outputs before saving to external storage.
- Integrated **Google Sheets** (`gspread.authorize`, `append_row`) as a live database for hospital appointments.
- Inspected multi-step tool execution traces using `pretty_print()` and handled `429` rate limits with `max_retries` and `try/except`.
