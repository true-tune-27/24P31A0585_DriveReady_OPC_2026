# Day 1: How LLMs Work and Your First API Call (CarePlus Hospital Agent)

> **Beginner's Goal:** By the end of Day 1, you will understand how ChatGPT-style AI models actually work under the hood, why they behave the way they do (including why they sometimes "hallucinate" or forget your name), and how to write your very first Python program that talks to an AI model for **CarePlus Hospital**.

---

## 1. Task Description

1. Understand the foundational mental model of **Large Language Models (LLMs)**: APIs, next-token prediction, tokens, temperature, statelessness, context windows, and hallucinations.
2. Connect Python to **Groq** using the OpenAI-compatible SDK (`openai` package).
3. Build the first **CarePlus Hospital** front-desk assistant prototype that answers patient questions using a `SYSTEM` prompt and low temperature (`0.2`).
4. Run 4 hands-on experiments to see temperature, hallucination, memory, and Telugu vs. English token counts in action.

---

## 2. Detailed Concept-by-Concept Guide (For Beginners)

### Topic 1: Why Is AI Suddenly Everywhere? (APIs & Wrappers)
- **What it means:** Artificial Intelligence has existed since the 1950s, but for decades you needed massive datasets, expensive GPUs, and a PhD team to train a model. Two breakthroughs changed everything:
  1. **The Transformer (2017):** A neural network architecture that let one general model read, write, translate, summarize, and code.
  2. **Public APIs (2022+):** Companies like OpenAI, Google, and Groq run these giant models on their own supercomputers and rent them to developers over the internet via an **API (Application Programming Interface)**.
- **Analogy:** **Ordering on Swiggy vs. opening a restaurant.** Earlier, to serve biryani you had to build a kitchen and hire chefs. Now, AI companies run the "kitchen" (the model), and your Python code places an order (an API call) to build your own app on top. Apps built this way are called **wrappers**.
- **At CarePlus Hospital:** CarePlus doesn't train its own medical AI. It rents a fast model via Groq's API for fractions of a rupee per day.

---

### Topic 2: What Does an LLM Actually Do? (Next-Token Prediction)
- **What it means:** An **LLM (Large Language Model)** does *one* core thing: given a sequence of text, it predicts the **next piece of text (token)**, appends it, and repeats in a loop until it emits a stop marker.
- **Why replies appear word-by-word:** When you see ChatGPT typing word by word, it isn't pretending to type—you are literally watching the prediction loop generate one token at a time!
- **Analogy:** **Super-autocomplete** or a game of *antakshari*: each new piece must naturally follow the words before it.
- **Example:**
  - Input: `"The hospital emergency room is open ___"`
  - Model scores possible next tokens: `"24"` (85%), `"all"` (10%), `"today"` (3%) → picks `"24"` → loops again with `"The hospital emergency room is open 24"` → predicts `"/7"` → `"."`.

---

### Topic 3: Tokens — The Unit of Cost and Limits
- **What it means:** Models do not read whole words or individual letters; they read **tokens** (chunks of characters).
  - Common English words like `"the"` or `"hospital"` are **1 token**.
  - Rare or long words like `"unbelievableness"` are split into pieces (`"un" + "believ" + "able" + "ness"` = 4 tokens).
  - **Rule of thumb:** `1 token ≈ 3/4 of an English word ≈ 4 characters`. So 300 English words ≈ 400 tokens.
- **Why this matters for Indian languages (Telugu, Hindi, etc.):** Tokenizers are trained mostly on English text. As a result, a sentence in **Telugu** (`"మీ వద్ద టెలి-కన్సల్టేషన్ ఉందా?"`) gets split into **many more tokens** than the same sentence in English (`"Do you offer tele-consultation?"`), which makes Telugu conversations cost slightly more tokens.
- **Analogy:** **Lego bricks.** Instead of making a custom plastic mold for every toy, a fixed set of ~100,000 Lego bricks can build any word—even a new one invented tomorrow.

---

### Topic 4: Temperature — The Creativity Dial
- **What it means:** When the model predicts the next token, it assigns probabilities to all possible choices. **Temperature** (usually `0.0` to `2.0`) controls how adventurous the pick is:
  - **Low Temperature (`0.0 – 0.3`):** Almost always picks the highest-probability token. Output is **focused, factual, and repeatable**.
  - **Balanced (`0.7`):** Natural variety for general chat.
  - **High Temperature (`1.0 – 1.2+`):** Spreads probability to less common words. Output is **creative and varied** every run.
- **Analogy:** A **strict exam evaluator** (`0.2`, wants the exact textbook answer) vs. a **creative-writing teacher** (`1.2`, loves surprising phrasing).
- **At CarePlus Hospital:**
  - Quoting fees (`Rs 500` for General Checkup) or OPD hours → **`temperature=0.2`** (must never vary or invent numbers!).
  - Brainstorming a health awareness tagline → **`temperature=1.2`** (gives 3 fresh ideas).

---

### Topic 5: The Model Has No Memory (Statelessness)
- **What it means:** Every API call is **100% independent**. Once a call finishes, the model forgets everything you said.
- **Then how does ChatGPT remember your name?** The *app* (not the model!) stores your conversation in a list and **resends the entire conversation** on every new API call.
- **Analogy:** A **doctor who forgets every patient** the moment they leave the room—yet gives great care because the **receptionist hands over your full case file** at every visit. The model is the doctor; your Python code is the receptionist.
- **At CarePlus Hospital:** If you call the API with `"My name is Ravi."` and then in a second call ask `"What is my name?"`, the model will say it doesn't know—unless you include both messages in the `messages` list.

---

### Topic 6: The Context Window — The Size of the Desk
- **What it means:** The **context window** is the maximum number of tokens a single API call can hold (for example, `128,000` tokens). Everything must fit inside this one budget:
  `System Instructions + Conversation History + Pasted Documents + Model's Reply ≤ Context Window`
- **Analogy:** A **5-litre bottle**. You cannot pour 5 litres of water in and still expect room for the ice cubes (the model's answer).
- **Why we care:** If you paste an entire 300-page hospital manual into every prompt, you pay for all those tokens on every single message, replies slow down, and the answer may get cut off. (On Day 5, we solve this with **RAG**.)

---

### Topic 7: How It Learned, and Why It Hallucinates
- **What it means:** LLMs are trained using **self-supervision**—hiding a word in billions of internet sentences and asking the model to guess it. This teaches grammar, facts, and reasoning, *but* it optimizes for **what sounds plausible**, not **what is true**.
- **Hallucination:** When the model doesn't know a private fact (like CarePlus Hospital's ambulance policy), it may **confidently invent** a realistic-sounding answer (e.g., *"Yes, we offer free 24/7 ambulance pickup across Kakinada!"*).
- **The Fix (Grounding / RAG):** Paste the real facts into the prompt at question time and instruct the model: *"Answer ONLY from these facts. If it isn't here, say 'I'll check with the hospital front desk.'"*
- **Analogy:** Turning a closed-book viva (where a nervous student bluffs) into an **open-book exam** (where the facts sit right on the desk).

---

### Topic 8: The AI Engineer's Job (4-Step Pattern)
- **Where you fit:** ML Researchers build the **engine** (the model). Software Engineers build the **road** (databases, servers, UI). **AI Engineers** build the **car** (choosing the model, writing prompts, managing context/cost, and making it reliable).
- **Every AI product follows 4 steps:**
  1. **Connect** to a model via API.
  2. **Give Context** (hospital fees, hours, rules).
  3. **Get the Answer** from the response object.
  4. **Wrap in a UI** (terminal, web app, or Telegram bot).

---

## 3. Architecture & Code Walkthrough

```
Your Python Script (day1_first_api_call.py)
   │
   ├── 1. client = OpenAI(api_key=..., base_url="https://api.groq.com/openai/v1")
   │      (Sets up the phone: no internet call happens on this line!)
   │
   └── 2. response = client.chat.completions.create(model=..., temperature=0.2, messages=[...])
             │
             ├── Sends JSON + Authorization header over HTTPS POST to Groq
             ├── Groq runs the model's next-token loop
             └── Returns `response` object:
                   ├── response.choices[0].message.content  ──► The reply text
                   └── response.usage.prompt_tokens         ──► Input tokens billed
```

### Files Included
- **`day1_first_api_call.py`** — Clean, runnable Python script with 6 functions:
  - `first_greeting_call(client)`: Basic API hello-world.
  - `hospital_first_answer(client)`: CarePlus Hospital `SYSTEM` prompt + `temperature=0.2` answering `"Can I book a cardiology appointment for today evening?"`.
  - `experiment_temperature(client)`: Compares `0.2` vs. `1.2` across 3 tagline runs.
  - `experiment_hallucination(client)`: Removes `FACTS` and asks about Kakinada ambulance pickup.
  - `experiment_no_memory(client)`: Proves statelessness vs. passing history.
  - `experiment_tokens_english_vs_telugu(client)`: Prints `prompt_tokens` for English vs. Telugu.
- **`day1_notebook.ipynb`** — Google Colab / Jupyter notebook version.

---

## 4. Common Errors & Troubleshooting

| Error | Why It Happens | How to Fix It |
| :--- | :--- | :--- |
| `OpenAIError: api_key client option must be set` | `GROQ_API_KEY` wasn't found in Colab Secrets or environment | Check the exact secret name (`GROQ_API_KEY`) and enable **Notebook access** in Colab. |
| `401 AuthenticationError` | Wrong, copied-with-spaces, or revoked API key | Create a new key at `console.groq.com` and update `.env` / Secrets. |
| `404 NotFoundError` | Model name typo or retired model | Run `client.models.list()` to check active model IDs. |
| `429 RateLimitError` | Too many requests per minute on one key | Wait a few seconds and retry; never share one key across a whole class. |

---

## 5. Execution Instructions

### Option A: Google Colab
1. Upload `day1_notebook.ipynb` to Google Colab.
2. Click the **Key icon (Secrets)** on the left sidebar → **Add new secret** → Name: `GROQ_API_KEY` → Paste your key → Toggle **Notebook access** ON.
3. Run each cell with `Shift + Enter`.

### Option B: Local Python (Windows PowerShell)
```powershell
pip install openai
$env:GROQ_API_KEY = "your_groq_api_key_here"
python day1_first_api_call.py
```

---

## 6. Glossary & Self-Check

- **API:** A way for your code to send a request to another computer's program and get a response back.
- **Token:** A piece of a word (~4 characters in English); the unit of AI billing and limits.
- **Temperature:** Dial controlling randomness (`0.2` = factual, `1.2` = creative).
- **Hallucination:** A confident, fluent, but completely made-up answer.

**Quick Check:**
1. *Why do we pass `base_url="https://api.groq.com/openai/v1"` to `OpenAI(...)`?* → Because without it, the `OpenAI` client sends requests to OpenAI's servers by default instead of Groq's.
2. *Which line actually sends a request over the internet?* → `client.chat.completions.create(...)`, not `OpenAI(...)`.

---

## 7. Learning Outcomes

- Understood how LLMs work via next-token prediction, tokens, temperature, context windows, and statelessness.
- Made your first working API call to Groq and inspected `response.choices[0].message.content` and `response.usage`.
- Built the first **CarePlus Hospital** assistant prototype and saw how `FACTS` + low temperature prevent hallucinations.
