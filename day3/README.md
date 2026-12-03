# Day 3: Your First Agent, LangChain Basics, and Automated Testing (CarePlus Hospital Agent)

> **Beginner's Goal:** Today you learn what separates a **chatbot** (which only talks) from an **AI agent** (which reasons and acts in a loop), rebuild the **CarePlus Hospital** assistant using **LangChain** (so your code is shorter and works with any model provider), and write your first automated test file (`tests.csv`) so you can measure if prompt edits actually help.

---

## 1. Task Description

1. Learn the core theory of AI Agents: Chatbot vs. Agent, the 4 parts of an agent, the ReAct loop, the 3 levels of AI, and when *not* to use an agent.
2. Rebuild the CarePlus Hospital assistant with **LangChain** (`ChatGroq`, `ChatPromptTemplate`, `MessagesPlaceholder`, `StrOutputParser`, and `|` pipe chains).
3. Create `tests.csv` with 5 real patient questions and expected keywords, and run `run_tests()` to compute an automated **pass rate**.
4. Preview `create_agent(model=llm, tools=[], system_prompt=SYSTEM)` as the bridge to Day 4 tools.

---

## 2. Detailed Concept-by-Concept Guide (For Beginners)

### Topic 1: Chatbot vs. Agent
- **What it means:**
  - A **Chatbot** answers with words. Ask it *"Cancel my appointment"*, and it replies with instructions: *"Please call the hospital desk to cancel."*
  - An **Agent** is given a **goal** and takes **actions** using tools until the goal is done. Ask it *"Cancel my appointment"*, and it looks up your booking, calls the cancel function, verifies it worked, and replies: *"Done, your appointment is cancelled."*
- **Analogy:** A **receptionist** who points you to Counter 4 vs. a **personal assistant** who walks over, gets the form signed, and brings back your receipt.

---

### Topic 2: The Four Parts of an Agent
Every AI agent you build in this program has the exact same 4 components:
1. **Brain (LLM):** Reads messages and decides what to do next (`ChatGroq`).
2. **Instructions (System Prompt):** The hospital's Role, Facts, Rules, and Format.
3. **Tools:** Python functions the agent is allowed to call (e.g., `get_consultation_fee`, `book_appointment` — added on Day 4).
4. **Memory:** What it keeps between steps and messages (`history` / `MessagesPlaceholder`).

- **Analogy:** A **new clinic assistant** needs a smart **brain**, the hospital's **rulebook**, **hands & a phone** (tools) to actually book slots, and a **notepad** (memory) to remember the patient's name.

---

### Topic 3: The Agent Loop (`Think → Act → Observe → Repeat`)
- **What it means:** Agents don't just answer in one shot—they work in a loop (often called **ReAct** = **Re**ason + **Act**):
  1. **Think:** *"The patient wants 2 pediatrics visits. I don't know the total yet—I should call `get_consultation_fee`."*
  2. **Act:** The model requests `get_consultation_fee("pediatrics", 2)`. **Your Python code** runs the function!
  3. **Observe:** Your code hands `1400` back to the model.
  4. **Think:** *"I have the fee (Rs 1400). I now have enough to answer."* → Outputs final reply and stops!
- **Safety Rule:** Always set a maximum round limit so a confused agent cannot loop forever.
- **Analogy:** **Cooking without a fixed recipe:** add salt (act), taste (observe), decide if it needs more (think), repeat until it tastes right.

---

### Topic 4: Three Levels of AI
1. **Traditional Software:** Follows fixed rules written by a programmer in advance (e.g., `fee * visits`). 100% exact, zero AI cost.
2. **Generative AI:** Creates text/images/code on request (e.g., *"Write a health awareness post"*).
3. **Agentic AI:** Plans steps and uses tools autonomously to reach a goal (e.g., reading a messy patient message, checking fees, checking OPD hours, and booking).

---

### Topic 5: Agent or Not? (Pick the Simplest Thing That Works)
Agents are powerful, but every loop round costs extra tokens and time, and more freedom means more ways to go wrong. Ask these 3 questions in order:
1. **Can I write the exact steps in advance?** → Use **Plain Python Code** (e.g., calculating `2 * 700`).
2. **Do I just need text written or translated once?** → Use **One LLM Call** (e.g., translating a menu to Telugu).
3. **Must it decide which steps and tools to use based on the input?** → Use an **Agent**.

- **Analogy:** You don't hire a **manager** just to switch on a fan!

---

### Topic 6: Why LangChain?
- **What it means:** On Days 1–2, you wrote raw `OpenAI(...)` calls by hand. That's fine for one call, but agents need prompt templates, memory placeholders, tool schemas, and loops. **LangChain** gives you tested building blocks AND a **universal interface** across providers (Groq, OpenAI, Gemini).
- **Analogy:** A **universal travel adapter**. Your code stays the same; switching from Groq (`ChatGroq`) to OpenAI (`ChatOpenAI`) or Gemini (`ChatGoogleGenerativeAI`) only changes 2–3 lines (import, model class, API key).

---

### Topic 7: LangChain Basics — Model, Template, and Chain (`|`)
1. **Chat Model:** `llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.3)` — called with `llm.invoke(...)`, reply text is in `.content`. Notice LangChain uses `"human"` for user and `"ai"` for assistant.
2. **Prompt Template:** Uses `{curly_braces}` as blanks filled at runtime:
   ```python
   prompt = ChatPromptTemplate.from_messages([
       ("system", SYSTEM),
       MessagesPlaceholder("history"),
       ("human", "{question}"),
   ])
   ```
   *(Common Trap: Never put literal `{ }` JSON inside a template unless doubled as `{{ }}`, or LangChain will think it's a missing variable!)*
3. **Chain (`|` pipe):** Joins steps like a factory conveyor belt:
   ```python
   chain = prompt | llm | StrOutputParser()
   answer = chain.invoke({"history": history, "question": "Do you offer tele-consultation?"})
   ```
   `StrOutputParser()` strips away metadata and returns just the clean string.

---

### Topic 8: Automated Testing with `tests.csv`
- **What it means:** Editing a prompt to fix one patient question can accidentally break another! Keep a `tests.csv` file of real questions and a `must_include` keyword/phrase, and re-run **all** tests after every prompt change.
- **Analogy:** A **practice test with an answer key** before the real exam—so you catch mistakes before real patients see them.

---

## 3. Architecture & Evaluation Flow

```
  tests.csv (5 patient questions + expected keywords)
       │
       ▼
  chain = ChatPromptTemplate | ChatGroq | StrOutputParser()
       │
       ├──► Ask each question with empty history=[]
       ├──► Check: must_include.lower() in answer.lower()
       └──► Print PASS / FAIL and overall Pass Rate (e.g., 5/5 passed — 100%)
```

---

## 4. Implementation Details

### Files Included
- **`day3_langchain_agent.py`** — Implements `build_chain()`, conversational `ask()` with `history`, `run_tests()` reading `tests.csv`, and a `create_agent(model=llm, tools=[], system_prompt=SYSTEM)` preview.
- **`day3_notebook.ipynb`** — Google Colab / Jupyter notebook for Day 3.
- **`tests.csv`** — 5 CarePlus Hospital test cases:
  - `How much is a general checkup?` → `500`
  - `Do you offer tele-consultation?` → `tele-consultation`
  - `Can I book a cardiology appointment for today evening?` → `24 hours`
  - `Do you provide ambulance pickup in Kakinada?` → `front desk`
  - `What is the total fee for 2 pediatrics visits?` → `1400`

---

## 5. Execution Instructions

### Option A: Google Colab
1. Upload `day3_notebook.ipynb` to Google Colab and add `GROQ_API_KEY` to **Secrets** with Notebook access enabled.
2. Run all cells in order (`%%writefile tests.csv` creates the CSV automatically).

### Option B: Local Python (Windows PowerShell)
```powershell
pip install langchain langchain-groq
$env:GROQ_API_KEY = "your_groq_api_key_here"
python day3_langchain_agent.py
```

---

## 6. Self-Check & Learning Outcomes

1. *In `chain = prompt | llm | StrOutputParser()`, what does `|` do?* → It pipes the output of each step as the input to the next step.
2. *Why re-run ALL tests in `tests.csv` after changing one line of the prompt?* → Because a fix for one answer can quietly break another (regression testing).

**Learning Outcomes:** You now understand the 4-part agent anatomy, the ReAct loop, LangChain LCEL chains (`|`), and how to measure prompt quality objectively with `tests.csv`.
