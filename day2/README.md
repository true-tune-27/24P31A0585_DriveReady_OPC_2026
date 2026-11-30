# Day 2: Prompts, Memory, and Python for Agents (CarePlus Hospital Agent)

## 1. Task Description

Upgrade the **CarePlus Hospital** assistant from a single-turn Q&A script into a stateful, resilient chatbot. Master structured prompt engineering (**Role · Facts · Rules · Format**, **few-shot prompting**, and **JSON extraction**) alongside the essential Python building blocks used in every AI agent: **dictionaries**, **JSON serialization**, **functions with type hints & docstrings**, **decorators**, and **`try/except` error handling**.

---

## 2. Core Concepts Covered

### Part A: Prompt Engineering & Conversation Memory
| Concept | Key Idea | Analogy | Hospital Agent Application |
| :--- | :--- | :--- | :--- |
| **Message Roles** | `messages` is a list of `{role, content}` dicts: `system` (instructions), `user` (patient), `assistant` (bot). | A drama script with director notes (`system`) and actor lines (`user`/`assistant`). | Keeps hospital rules invisible to patients while guiding every reply. |
| **System Prompt (4 Parts)** | **Role** (identity) · **Facts** (truths) · **Rules** (boundaries) · **Format** (length/tone/language). | A new employee's first-day briefing sheet. | Prevents medical diagnoses, forbids slot promises, and enforces `< 50 words`. |
| **Few-Shot Prompting** | Include 2–3 worked `user`/`assistant` examples before the real input to lock in output format. | Showing a new cashier two finished bills instead of lecturing. | Reliably classifies messages as `appointment`, `inquiry`, or `emergency`. |
| **JSON Output** | Instruct the model to return **ONLY JSON**, then parse it with `json.loads()` into a Python dict. | An application form with labelled boxes vs. an unstructured letter. | Turns `"hi ravi here, need pediatrics teleconsult..."` into structured fields. |
| **Memory by Hand** | Keep a `history` list, append each turn, and trim old turns (`[history[0]] + history[1:][-MAX_TURNS:]`). | Reading a class notebook aloud, keeping only the last few pages when it gets long. | Remembers the patient's name and department while capping token cost. |

### Part B: Python for Agents
| Concept | Key Idea | Analogy | Why Agents Need It |
| :--- | :--- | :--- | :--- |
| **Dicts & `.get()`** | `d[key]` crashes with `KeyError` if missing; `d.get(key, default)` fails safely. Normalize keys with `.lower().strip()`. | Phone contacts: `.get()` returns "not found" instead of crashing. | Stores `FEES` (`{"general checkup": 500, ...}`) and safely checks departments. |
| **`json.dumps` / `loads`** | `dumps()` converts dict → JSON string; `loads()` converts JSON string → Python dict. | Packing/unpacking a parcel for transport. | Embeds `FEES` into prompts and parses structured LLM replies. |
| **Type Hints & Docstrings** | `def fn(arg: str, n: int = 1) -> int:` + `"""One-line description."""`. | Labels and instructions on a vending machine. | On Day 4+, the LLM reads function names, hints, and docstrings to pick tools! |
| **Decorators (`@`)** | `@log_call` is shorthand for `fn = log_call(fn)` — wraps extra behaviour around a function without editing its body. | Gift wrapping around a gift, or a security guard logging visitors. | Prepares you for LangChain's `@tool` decorator on Day 4. |
| **`try / except`** | Catch specific errors (`RateLimitError`, `APIConnectionError`, `JSONDecodeError`) and return a polite message. Never use `except: pass`. | A safety net under a tightrope walker. | Ensures the hospital bot never crashes on network or rate-limit errors. |

---

## 3. Chat Loop Architecture

```
Patient types message
   │
   ▼
history.append({"role": "user", "content": user_text})
   │
   ▼
recent = [history[0]] + history[1:][-MAX_TURNS:]    ◄── Always keep System prompt + last 8 messages
   │
   ▼
try:
    client.chat.completions.create(messages=recent)
except RateLimitError / APIConnectionError / AuthenticationError:
    return polite fallback message
   │
   ▼
history.append({"role": "assistant", "content": reply})
```

---

## 4. Implementation Details

### Files Included
- **`day2_chatbot_memory.py`** — Complete Python script containing:
  - `FEES` dictionary (`general checkup`: 500, `cardiology`: 1200, `pediatrics`: 700, `blood test`: 400).
  - `SYSTEM` prompt dynamically embedding `json.dumps(FEES)`.
  - `log_call` decorator using `functools.wraps`.
  - `get_consultation_fee(department: str, visits: int = 1) -> int` decorated with `@log_call`.
  - `classify_message(client, message)` — Few-shot classifier returning `appointment`, `inquiry`, or `emergency`.
  - `extract_appointment(client, message)` — Extracts JSON (`patient_name`, `department`, `visits`, `date`, `teleconsult`) with fence-stripping and `try/except json.JSONDecodeError`.
  - `run_chat_loop(client, max_turns=8)` — Interactive console loop (`Patient:` / `Assistant:`) with sliding-window memory and error handling.
- **`day2_notebook.ipynb`** — Google Colab / Jupyter notebook for Day 2.

---

## 5. Execution Instructions

### Option A: Google Colab
1. Upload `day2_notebook.ipynb` to Google Colab.
2. Ensure `GROQ_API_KEY` is saved in Colab **Secrets** with **Notebook access** enabled.
3. Run all cells in order. In the final interactive cell, chat with the CarePlus Hospital bot and type `quit`, `exit`, or `bye` to stop.

### Option B: Local Python Environment (Windows PowerShell)
1. Install dependencies:
   ```powershell
   pip install openai
   ```
2. Set your Groq API key:
   ```powershell
   $env:GROQ_API_KEY = "your_groq_api_key_here"
   ```
3. Run the script:
   ```powershell
   python day2_chatbot_memory.py
   ```

---

## 6. Learning Outcomes

- Structured production-ready prompts using **Role, Facts, Rules, and Format** to enforce hospital safety boundaries.
- Used **few-shot examples** and **JSON output** to bridge unstructured patient chat and structured Python code.
- Built a stateful **chat loop** with sliding-window trimming (`MAX_TURNS`) to balance memory and token cost.
- Mastered the Python primitives required for agent frameworks: safe dicts, type hints, docstrings, decorators, and `try/except` resilience.
