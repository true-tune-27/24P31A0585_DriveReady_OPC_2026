# Day 3: Your First Agent, LangChain Basics, and Automated Testing (CarePlus Hospital Agent)

## 1. Task Description

Understand what transforms a simple chatbot into an **AI Agent** (goal-directed reasoning, tools, and the ReAct loop) and transition from raw `openai` API calls to **LangChain**. Rebuild the **CarePlus Hospital** assistant using LangChain's composable primitives (`ChatGroq`, `ChatPromptTemplate`, `MessagesPlaceholder`, `StrOutputParser`), build an automated regression test suite (`tests.csv`), and preview `create_agent`.

---

## 2. Core Concepts Covered

| Concept | Key Idea | Analogy | Hospital Agent Application |
| :--- | :--- | :--- | :--- |
| **Chatbot vs. Agent** | A chatbot *answers with words*; an agent is given a *goal* and uses *tools* in steps until done. | Receptionist (gives directions) vs. personal assistant (books the appointment). | Moves CarePlus from explaining policies to looking up fees and booking visits. |
| **4 Parts of an Agent** | **Brain** (LLM) + **Instructions** (System Prompt) + **Tools** (Python functions) + **Memory** (History). | A new shop assistant: brain, rulebook, hands/phone, and notebook. | Brain = `ChatGroq`; Instructions = `SYSTEM`; Memory = `history`; Tools = Day 4. |
| **The Agent Loop (ReAct)** | **Think** (what next?) → **Act** (request tool) → **Observe** (read result) → **Repeat** until final answer or round limit. | Cooking without a fixed recipe: add ingredient, taste, adjust until done. | Your code executes tools and feeds results back; always cap max rounds. |
| **Three Levels of AI** | **Traditional** (fixed rules) → **Generative** (creates content) → **Agentic** (plans & acts with tools). | Calculator → good writer → intern given a goal. | Fee math (`visits * fee`) = Traditional; Awareness post = Generative; Triage & booking = Agentic. |
| **Agent or Not?** | Use the simplest option that works: known steps → plain code; one-off text → 1 LLM call; unknown steps + tools → agent. | Don't hire a manager to switch on a fan. | Keeps CarePlus fast, cheap, and testable. |
| **Why LangChain?** | One unified interface across providers (Groq, OpenAI, Gemini) plus ready-made blocks for prompts, memory, and agents. | A universal travel adapter for power sockets. | Switching providers only changes the import, model line, and API key env var. |
| **LCEL Chains (`\|`)** | `chain = prompt \| llm \| StrOutputParser()` passes output from each step to the next. | A printed form moving along a factory conveyor belt. | Fills `{question}` + `history`, calls `ChatGroq`, and extracts plain text. |
| **Automated Evals (`tests.csv`)** | Store real customer questions + `must_include` keywords and re-run all tests after every prompt edit. | A practice test with an answer key before the real exam. | Regression testing ensures fixing one hospital rule doesn't break another. |

---

## 3. LangChain Pipeline & Evaluation Flow

```
Inputs: {"history": [...], "question": "..."}
   │
   ▼
ChatPromptTemplate  ──► Fills SYSTEM + MessagesPlaceholder("history") + {question}
   │
   ▼
ChatGroq (LLM)      ──► Generates AIMessage
   │
   ▼
StrOutputParser()   ──► Extracts clean string reply
   │
   ▼
run_tests("tests.csv") ──► Checks `must_include.lower() in answer.lower()` ──► Prints PASS / FAIL & Pass Rate %
```

---

## 4. Implementation Details

### Files Included
- **`day3_langchain_agent.py`** — Complete Python script containing:
  - `build_chain(temperature=0.3)` — Initializes `ChatGroq(model="openai/gpt-oss-120b")`, builds `ChatPromptTemplate` with `MessagesPlaceholder("history")`, and pipes into `StrOutputParser()`.
  - `ask(question)` — Invokes the chain and appends `("human", question)` and `("ai", answer)` to `history`.
  - `run_tests(chain, path="tests.csv")` — Evaluates all 5 test cases with empty history and prints `PASS`/`FAIL` and overall pass rate.
  - `create_agent(model=llm, tools=[], system_prompt=SYSTEM)` — Sneak peek of the LangChain agent wrapper before adding real tools on Day 4.
- **`day3_notebook.ipynb`** — Google Colab / Jupyter notebook for Day 3 (includes `%%writefile tests.csv`).
- **`tests.csv`** — 5-row patient Q&A evaluation file:
  1. `How much is a general checkup?` → must include `500`
  2. `Do you offer tele-consultation?` → must include `tele-consultation`
  3. `Can I book a cardiology appointment for today evening?` → must include `24 hours`
  4. `Do you provide ambulance pickup in Kakinada?` → must include `front desk`
  5. `What is the total fee for 2 pediatrics visits?` → must include `1400`

### Common Trap
- Because `{ }` denotes template variables in `ChatPromptTemplate`, literal curly braces (like raw JSON) inside a `SYSTEM` prompt will raise a missing-variable error unless escaped as `{{ }}` or written as plain text.

---

## 5. Execution Instructions

### Option A: Google Colab
1. Upload `day3_notebook.ipynb` to Google Colab.
2. Add `GROQ_API_KEY` to Colab **Secrets** with **Notebook access** enabled.
3. Run all cells in order (`%%writefile tests.csv` creates the test file automatically).

### Option B: Local Python Environment (Windows PowerShell)
1. Install dependencies:
   ```powershell
   pip install langchain langchain-groq
   ```
2. Set your Groq API key:
   ```powershell
   $env:GROQ_API_KEY = "your_groq_api_key_here"
   ```
3. Run the script from the `day3/` folder:
   ```powershell
   python day3_langchain_agent.py
   ```

---

## 6. Learning Outcomes

- Clearly distinguished **chatbots** from **agents** and understood the **ReAct** loop (`Think → Act → Observe → Repeat`).
- Learned when to choose **plain code**, **one LLM call**, or a **full agent**.
- Built modular, provider-agnostic pipelines using **LangChain** (`ChatPromptTemplate`, `MessagesPlaceholder`, `StrOutputParser`, and `|` pipes).
- Adopted **regression testing (`tests.csv`)** to measure prompt reliability objectively after every change.
