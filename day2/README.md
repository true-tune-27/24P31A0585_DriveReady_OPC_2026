# Day 2: Prompts, Memory, and Python for Agents (CarePlus Hospital Agent)

> **Beginner's Goal:** On Day 1, your bot answered *one* question and immediately forgot everything. Today you will learn how to control *how* the model behaves using structured prompts, how to build conversation memory by hand, and the 4 Python skills (`dicts`/JSON, functions with type hints, decorators, and `try/except`) that every AI agent framework relies on.

---

## 1. Task Description

1. Master **prompt engineering**: message roles (`system`, `user`, `assistant`), the 4-part System Prompt (`Role · Facts · Rules · Format`), few-shot examples, and JSON output extraction.
2. Build a **multi-turn chat loop** with sliding-window history trimming (`MAX_TURNS = 8`) so the **CarePlus Hospital** bot remembers the patient's name and department without exceeding token budgets.
3. Practice the Python building blocks for agents: safe dictionary lookups (`.get()`), `json.dumps()`/`json.loads()`, functions with type hints & docstrings, decorators (`@log_call`), and `try/except` error handling.

---

## 2. Detailed Concept-by-Concept Guide (For Beginners)

### Topic 1: Messages and Roles (`system`, `user`, `assistant`)
- **What it means:** Every API call sends a Python list called `messages`. Each item in the list is a dictionary with two keys: `"role"` and `"content"`.
  - **`system`:** Your secret instructions to the model (the patient never sees this).
  - **`user`:** What the patient typed.
  - **`assistant`:** What the model replied earlier in the conversation.
- **Analogy:** A **drama script**. The `system` message is the director's note at the top (*"You are a calm hospital receptionist"*). `user` and `assistant` are the alternating lines of dialogue. The model reads the whole script from top to bottom and writes the next `assistant` line.

---

### Topic 2: The 4-Part System Prompt (`Role · Facts · Rules · Format`)
If you write a vague prompt, you get unpredictable answers. Break every system prompt into 4 clear sections:
1. **ROLE** *(Who are you?)*: `"You are the helpful front-desk assistant for CarePlus Hospital."` (Without this, the bot sounds generic and robotic.)
2. **FACTS** *(What must you know?)*: Fees (`General checkup Rs 500`, `Cardiology Rs 1200`), OPD hours (`9 AM–6 PM Mon–Sat`), `24 hours' notice`. (Without this, the bot guesses prices!)
3. **RULES** *(What must you NEVER do?)*: `"Never give medical diagnoses or prescribe medicines. Never promise an exact doctor slot. If it isn't in FACTS, say 'I'll check with the hospital front desk.'"` (Knowing facts isn't enough—rules stop risky promises!)
4. **FORMAT** *(How should the reply look?)*: `"Under 50 words, empathetic and clear, English or Telugu matching the patient."` (Prevents 5-paragraph essays.)

- **Analogy:** A new employee's **first-day briefing**. Skip any of the 4 parts and you can predict the exact mistake they will make on Day 1.

---

### Topic 3: Few-Shot Prompting (Show, Don't Just Tell)
- **What it means:** If you only tell a model *"Label this message as appointment, inquiry, or emergency"*, it might reply `"This looks like an appointment"` on one call and `"Category: Inquiry"` on the next. Your Python `if/else` code cannot reliably check changing sentences!
- **The Fix:** Add 2–3 worked examples (called **shots**) as `user`/`assistant` pairs right before the real message. The model copies the exact 1-word shape.
- **Analogy:** Training a **new billing clerk**: instead of lecturing for an hour, you show them two completed bills. By the third customer, they match your exact layout.
- **In `day2_chatbot_memory.py`:** `classify_message()` gives 3 examples (`"need a cardiology appointment"` → `"appointment"`, `"do you offer tele-consultation?"` → `"inquiry"`, `"severe chest pain right now"` → `"emergency"`).

---

### Topic 4: Asking for JSON Output (`json.loads`)
- **What it means:** Humans read paragraphs; computer programs read **structured fields** (`patient_name`, `department`, `date`). You can instruct the model: *"Return ONLY JSON, no other text, with these keys..."* and then convert that text string into a Python dictionary using `json.loads(reply)`.
- **Analogy:** A **WhatsApp paragraph** vs. a **Google Form**. Both hold the same info, but only the form gives clean columns your code can calculate and save.
- **Common Slip:** Models sometimes wrap JSON in markdown fences (` ```json ... ``` `), which causes `json.loads()` to crash with `JSONDecodeError`. Always strip fences if present and wrap `json.loads()` in `try/except`.

---

### Topic 5: Memory by Hand (The Chat Loop + Trimming)
- **What it means:** Because LLMs are stateless (Day 1), your code must maintain a `history` list:
  1. Start with `history = [{"role": "system", "content": SYSTEM}]`.
  2. When the patient types a message, append `{"role": "user", "content": user_text}`.
  3. Send `history` to the API.
  4. Append `{"role": "assistant", "content": reply}` to `history`.
- **Why Trim (`MAX_TURNS`)?** Every turn adds 2 messages, so `history` grows forever and costs more tokens on every single call. Real apps keep the system prompt plus only the last `N` messages:
  ```python
  recent = [history[0]] + history[1:][-MAX_TURNS:]
  ```
- **Trade-off:** Anything older than `MAX_TURNS` is dropped and forgotten—so choose `MAX_TURNS` carefully!

---

### Topic 6: Python for Agents ① — Dicts and JSON
- **Dictionaries (`dict`):** Store `key -> value` pairs, like `FEES = {"general checkup": 500, "cardiology": 1200}`.
- **Safe Lookups:** `FEES["dental"]` **crashes** the entire program with `KeyError`. Always normalize user text (`key.lower().strip()`) and use `FEES.get(key, "not available")` which returns a safe default instead of crashing.
- **JSON vs. Python Dict:** JSON is a **text string** (uses double quotes `"` and lowercase `true`/`false`). A Python `dict` is a live object in memory (uses `True`/`False`).
  - `json.dumps(dict)` → packs dict into JSON text.
  - `json.loads(text)` → unpacks JSON text back into a dict.

---

### Topic 7: Python for Agents ② — Functions, Type Hints & Docstrings
```python
def get_consultation_fee(department: str, visits: int = 1) -> int:
    """Return the total fee in rupees for visits to a CarePlus Hospital department."""
    return FEES[department.lower().strip()] * visits
```
- **Type Hints (`department: str`, `visits: int = 1`, `-> int`):** Labels showing what types go in and come out. (Note: Python does *not* enforce them at runtime—they are documentation for humans and AI tools.)
- **Docstring (`"""..."""`):** A one-line description right below `def`.
- **Why Agents Care:** Starting on Day 4, the LLM will *never* see the code inside your function—it decides **when and how** to call a tool purely by reading its **function name, type hints, and docstring**!

---

### Topic 8: Python for Agents ③ — Decorators (`@`)
- **What it means:** A decorator is a wrapper function placed above another function with `@`. Writing `@log_call` above `def get_consultation_fee(...)` is Python shorthand for:
  ```python
  get_consultation_fee = log_call(get_consultation_fee)
  ```
- **Analogy:** **Gift wrapping** (the gift inside doesn't change, the wrapping adds a card) or a **security guard** who logs everyone entering and leaving an office.
- **Why Agents Care:** On Day 4, you will write `@tool` above Python functions to turn them into LangChain agent tools!

---

### Topic 9: Python for Agents ④ — `try / except` (Failing Politely)
- **What it means:** APIs can fail (no internet, `429` rate limit, bad key). Without `try/except`, Python crashes and the patient gets silence.
- **Rule:** Catch **specific** exceptions (`RateLimitError`, `APIConnectionError`, `AuthenticationError`) and return a polite message. **Never** write `except: pass`, which silently hides bugs.
- **Analogy:** A **safety net under a tightrope walker**.

---

## 3. Implementation Details (`day2_chatbot_memory.py` & `day2_notebook.ipynb`)

- **`FEES` & `SYSTEM`:** Injects `json.dumps(FEES)` directly into `FACTS` so prices stay in one single source of truth.
- **`@log_call` + `get_consultation_fee()`:** Demonstrates decorators, type hints, docstrings, and safe `KeyError` checks.
- **`classify_message()`:** Few-shot triage classifier (`appointment`, `inquiry`, `emergency`).
- **`extract_appointment()`:** Extracts JSON appointment fields with `try/except json.JSONDecodeError`.
- **`run_chat_loop(client, max_turns=8)`:** Interactive terminal loop (`Patient:` / `Assistant:`) with sliding-window memory and `try/except` around the API call.

---

## 4. Execution Instructions

### Option A: Google Colab
1. Upload `day2_notebook.ipynb` to Google Colab and ensure `GROQ_API_KEY` is in **Secrets** with Notebook access enabled.
2. Run all cells; chat with the hospital bot in the final cell and type `quit` or `bye` to stop.

### Option B: Local Python (Windows PowerShell)
```powershell
pip install openai
$env:GROQ_API_KEY = "your_groq_api_key_here"
python day2_chatbot_memory.py
```

---

## 5. Self-Check & Learning Outcomes

1. *After 3 full turns (3 patient questions + 3 bot replies), how many messages are in `history`?* → **7** (1 `system` + 3 `user` + 3 `assistant`).
2. *Why is `except: pass` dangerous?* → It swallows errors silently so the patient gets no reply and you never know what broke.

**Learning Outcomes:** You can now write 4-part hospital prompts, enforce structured outputs with few-shot/JSON, manage sliding-window memory, and write safe, decorated, documented Python functions ready to become agent tools.
