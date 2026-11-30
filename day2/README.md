# Day 2: Prompts, Memory, and Python for Agents (Hospital Agent)

## Task Description

Upgrade the **CarePlus Hospital** front-desk assistant from a single-turn Q&A call into a stateful, resilient chatbot. Master prompt engineering (Role, Facts, Rules, Format, few-shot prompting, and structured JSON output) alongside the core Python building blocks needed for AI agents: dictionaries, JSON serialization, functions with type hints and docstrings, decorators, and `try/except` error handling.

---

## Implementation Details

- **Files included:**
  - `day2_chatbot_memory.py` — Complete Python implementation including `FEES` dictionary, `@log_call` decorator, `get_consultation_fee()` with type hints and docstring, few-shot patient message classifier (`appointment`, `inquiry`, `emergency`), JSON appointment extractor, and the `chat()` loop with `MAX_TURNS` history trimming and `try/except` error handling.
  - `day2_notebook.ipynb` — Google Colab / Jupyter notebook with Day 2 exercises and interactive patient chat session.
- **System Prompt Design:** Uses the **Role · Facts · Rules · Format** framework with `json.dumps(FEES)` injected dynamically into `FACTS`.
- **Memory Management:** Maintains a `history` list starting with the `system` message, appending each `user` and `assistant` turn, and trimming to `[history[0]] + history[1:][-MAX_TURNS:]` (`MAX_TURNS = 8`) to control token growth.
- **Error Handling:** Wraps API calls in `try/except` for `RateLimitError`, `APIConnectionError`, and `AuthenticationError`, and wraps `json.loads()` in `try/except json.JSONDecodeError`.

---

## Execution Instructions

### Option A: Google Colab
1. Upload `day2_notebook.ipynb` to Google Colab.
2. Ensure `GROQ_API_KEY` is configured in Colab **Secrets** with Notebook access enabled.
3. Run the cells in order; type patient messages in the interactive loop and type `quit` or `bye` to exit.

### Option B: Local Python Environment
1. Install dependencies:
   ```bash
   pip install openai
   ```
2. Set your API key:
   ```powershell
   $env:GROQ_API_KEY = "your_groq_api_key_here"
   ```
3. Run the script:
   ```bash
   python day2_chatbot_memory.py
   ```

---

## Learning Outcomes

- Learned how the `messages` list (`system`, `user`, `assistant`) acts as a script for the LLM.
- Structured reliable hospital prompts using **Role, Facts, Rules, and Format** (ensuring no medical diagnoses or unverified slot promises).
- Applied **few-shot prompting** to enforce consistent triage labels (`appointment`, `inquiry`, `emergency`) for downstream routing.
- Extracted structured **JSON** appointment details from natural-language patient messages and parsed them into Python dictionaries with `json.loads()`.
- Implemented **conversation memory by hand** with sliding-window trimming (`MAX_TURNS`).
- Practiced agent-ready Python: safe dict lookups (`.get()`), **type hints & docstrings** (used later by LLM tool-calling), **decorators** (`@log_call`), and **graceful error handling** (`try/except`).
