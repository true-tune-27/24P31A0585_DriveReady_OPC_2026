# Day 3: Your First Agent, LangChain Basics, and Automated Testing (Hospital Agent)

## Task Description

Transition from raw API calls to **LangChain** and understand what turns a chatbot into an **AI Agent** (brain, instructions, tools, memory, and the ReAct loop: Think → Act → Observe → Repeat). Rebuild the **CarePlus Hospital** front-desk assistant using LangChain templates, chains, and `MessagesPlaceholder` memory, add an automated regression test suite (`tests.csv`), and preview `create_agent`.

---

## Implementation Details

- **Files included:**
  - `day3_langchain_agent.py` — Complete Python script implementing the LangChain pipeline, conversation memory, `run_tests()` against `tests.csv`, and a `create_agent` preview for CarePlus Hospital.
  - `day3_notebook.ipynb` — Google Colab / Jupyter notebook with step-by-step Day 3 cells.
  - `tests.csv` — 5-row patient Q&A evaluation file with `question` and `must_include` columns (checking checkup fees, tele-consultation, 24-hour notice, ambulance fallback to front desk, and multi-visit fee calculation).
- **LangChain Pipeline (LCEL):**
  - `ChatGroq(model="openai/gpt-oss-120b", temperature=0.3)`
  - `ChatPromptTemplate.from_messages([...])` with `MessagesPlaceholder("history")`
  - Pipe chain: `prompt | llm | StrOutputParser()`
- **Automated Testing (`run_tests`):** Reads `tests.csv` with `csv.DictReader`, invokes the chain with an empty history for each patient question, checks whether `must_include` appears (case-insensitive), prints `PASS`/`FAIL`, and reports the overall pass rate.
- **Agent Sneak Peek:** Uses `langchain.agents.create_agent(model=llm, tools=[], system_prompt=SYSTEM)` ready for hospital tool integration (`get_consultation_fee`, `check_doctor_availability`, `book_appointment`) on Day 4.

---

## Execution Instructions

### Option A: Google Colab
1. Upload `day3_notebook.ipynb` to Google Colab.
2. Ensure `GROQ_API_KEY` is configured in Colab **Secrets** with Notebook access enabled.
3. Run all cells in order (the notebook writes `tests.csv` automatically via `%%writefile`).

### Option B: Local Python Environment
1. Install dependencies:
   ```bash
   pip install langchain langchain-groq
   ```
2. Set your API key:
   ```powershell
   $env:GROQ_API_KEY = "your_groq_api_key_here"
   ```
3. Run the script from the `day3/` folder:
   ```bash
   python day3_langchain_agent.py
   ```

---

## Learning Outcomes

- Distinguished between a **chatbot** (answers with words) and an **agent** (given a goal, chooses steps, and uses tools in a loop).
- Learned the **four parts of an agent**: Brain (LLM), Instructions (system prompt), Tools (callable functions), and Memory (history).
- Understood the **ReAct agent loop** (`Think → Act → Observe → Repeat`) and the three levels of AI (**Traditional**, **Generative**, **Agentic**), choosing the simplest solution that works for hospital workflows.
- Built modular LLM pipelines with **LangChain** (`ChatGroq`, `ChatPromptTemplate`, `MessagesPlaceholder`, `StrOutputParser`, and `|` pipes).
- Implemented **regression testing** (`tests.csv`) to measure hospital assistant reliability with a pass rate after every prompt update.
