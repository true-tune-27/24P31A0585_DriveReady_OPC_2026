# Day 1: How LLMs Work and Your First API Call (CarePlus Hospital Agent)

## 1. Task Description

Understand the core mechanics of Large Language Models (LLMs) and make your first API call using the OpenAI-compatible Groq endpoint. Build the initial **CarePlus Hospital** front-desk assistant prototype and run controlled experiments to observe **temperature**, **hallucination**, **statelessness (no memory)**, and **token consumption** across English and Telugu.

---

## 2. Core Concepts Covered

| Concept | Key Idea | Analogy | Hospital Agent Application |
| :--- | :--- | :--- | :--- |
| **APIs & Wrappers** | You don't train models from scratch; you rent hosted models via an API and wrap your product around them. | Ordering via Swiggy instead of building your own restaurant kitchen. | CarePlus Hospital calls Groq's hosted LLM for a fraction of a rupee per day. |
| **Next-Token Prediction** | An LLM generates text by predicting one token at a time in a loop, appending it, and repeating. | Super-autocomplete or *antakshari*. | Explains why replies stream word-by-word and why there is no fixed "answer database." |
| **Tokens** | Pieces of words (`1 token ≈ ¾ English word ≈ 4 chars`). Both billing and limits are counted in tokens. | Lego bricks of language. | Telugu patient messages split into more tokens than English, increasing prompt cost. |
| **Temperature** | Controls randomness when picking the next token (`0.0–0.3` focused/repeatable; `1.0–1.2` creative/varied). | Strict exam evaluator vs. creative-writing teacher. | `0.2` for accurate hospital fees & timings; `1.2` for health awareness taglines. |
| **Statelessness (No Memory)** | The model forgets everything between API calls; the app must resend conversation history every time. | A doctor who forgets every patient, relying on the receptionist's case file. | Your Python code must pass prior `user` and `assistant` messages to remember a patient's name. |
| **Context Window** | Total token budget per call (`system + history + documents + reply`). | A 5-litre bottle that must hold both the input and the answer. | Keep prompts concise so replies aren't cut off and costs stay low. |
| **Hallucination & RAG** | Models learn *plausible* text, not *verified truth*. Grounding facts in the prompt prevents bluffing. | Turning a viva into an open-book exam. | Omitting `FACTS` causes the bot to invent ambulance policies; adding `FACTS` grounds it. |
| **AI Engineer Role** | Builds the product ("the car") around the model ("the engine") and software stack ("the road"). | A film director choosing actors, script, and budget. | Follow the 4-step pattern: **Connect → Give Context → Get Answer → Wrap in UI**. |

---

## 3. Architecture & API Request Flow

```
Your Code (Colab / Python)
   │
   ├──► 1. OpenAI(api_key=..., base_url="https://api.groq.com/openai/v1")   [No network call yet]
   │
   └──► 2. client.chat.completions.create(model=..., temperature=..., messages=[...])
              │
              ├──► Packs JSON + Authorization: Bearer <GROQ_API_KEY>
              ├──► HTTPS POST to Groq server
              ├──► Model runs next-token loop
              └──► Returns ChatCompletion object ──► response.choices[0].message.content
                                                 ──► response.usage (prompt_tokens, completion_tokens)
```

---

## 4. Implementation Details

### Files Included
- **`day1_first_api_call.py`** — Complete Python script containing:
  1. `get_groq_api_key()` — Loads `GROQ_API_KEY` from `google.colab.userdata` (Colab Secrets) or `os.getenv("GROQ_API_KEY")` (local).
  2. `first_greeting_call(client)` — Basic greeting call to verify API connectivity.
  3. `hospital_first_answer(client)` — CarePlus Hospital assistant with `SYSTEM` prompt (`temperature=0.2`) answering `"Can I book a cardiology appointment for today evening?"` and printing `response.usage`.
  4. `experiment_temperature(client)` — Runs 3 tagline generations at `temperature=0.2` vs. `1.2` to show determinism vs. variety.
  5. `experiment_hallucination(client)` — Asks `"Do you provide free ambulance pickup in Kakinada?"` *without* `FACTS` to demonstrate confident fabrication.
  6. `experiment_no_memory(client)` — Sends `"My name is Ravi."` followed by `"What is my name?"` in separate calls vs. in a single `messages` list.
  7. `experiment_tokens_english_vs_telugu(client)` — Compares `response.usage.prompt_tokens` for `"Do you offer tele-consultation?"` vs. `"మీ వద్ద టెలి-కన్సల్టేషన్ ఉందా?"`.
- **`day1_notebook.ipynb`** — Google Colab / Jupyter notebook with step-by-step runnable cells.

### Common Errors & Fixes
| Error | Cause | Fix |
| :--- | :--- | :--- |
| `api_key client option must be set` | `GROQ_API_KEY` not loaded | Check secret name in Colab Secrets and enable **Notebook access**. |
| `401 AuthenticationError` | Invalid or expired API key | Generate a fresh key at `console.groq.com`. |
| `404 NotFoundError` | Misspelled or retired model name | Verify active models with `client.models.list()`. |
| `429 RateLimitError` | Too many requests in a short window | Wait briefly and retry; use your own personal API key. |

---

## 5. Execution Instructions

### Option A: Google Colab
1. Upload `day1_notebook.ipynb` to Google Colab.
2. Open the **Secrets** (key icon) in the left sidebar, add `GROQ_API_KEY`, and toggle **Notebook access** ON.
3. Run all cells sequentially.

### Option B: Local Python Environment (Windows PowerShell)
1. Install the OpenAI SDK:
   ```powershell
   pip install openai
   ```
2. Set your Groq API key:
   ```powershell
   $env:GROQ_API_KEY = "your_groq_api_key_here"
   ```
3. Run the script:
   ```powershell
   python day1_first_api_call.py
   ```

---

## 6. Learning Outcomes

- Built and executed a working LLM API integration using `OpenAI` pointed at Groq's endpoint.
- Understood why **tokens**, **temperature**, **context windows**, and **statelessness** behave the way they do in production apps.
- Saw firsthand how **hallucinations** happen without grounded context and how a structured `SYSTEM` prompt prevents false hospital promises.
- Measured real token differences between English and Telugu queries using `response.usage`.
