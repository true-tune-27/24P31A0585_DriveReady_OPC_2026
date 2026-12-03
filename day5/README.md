# Day 5 · Memory and RAG: An Agent That Remembers and Looks Things Up

> **CarePlus Hospital Theme:** Teaching our hospital receptionist agent to **remember the patient across turns** (`InMemorySaver` + `thread_id`) and **look up 12 hospital policies in a vector database** (`ChromaDB` + RAG).

---

## 1. What You Will Learn Today (Big Picture)

Up to Day 4, our agent had two big blind spots:
- **Goldfish memory:** Every time you called `agent.invoke(...)`, it forgot who you were and what you said 10 seconds ago.
- **Prompt bloat:** If CarePlus Hospital has 50 pages of policies (visiting hours, insurance, parking, ambulance, lab reports, ICU rules...), stuffing all 50 pages into the system prompt wastes tokens, slows down responses, and confuses the LLM.

Day 5 solves both problems:
1. **Short-Term Memory (Checkpointer + `thread_id`)** — Keeping separate, persistent conversations for different patients (`"ravi"`, `"sravani"`, etc.).
2. **Embeddings** — Turning English sentences into lists of numbers ("meaning coordinates") so computers can compare *meaning*, not just exact words.
3. **Vector Databases (`ChromaDB`)** — Storing document chunks and finding the top matches in milliseconds.
4. **RAG (Retrieval-Augmented Generation)** — Giving the agent a `search_hospital_faq` tool so it pulls *only* the 3 most relevant policies before answering.
5. **Automated Evaluation (`tests.csv`)** — Testing 10 patient scenarios automatically with isolated `test-{idx}` threads so test cases never leak memory into each other.

---

## 2. Files in This Folder

| File | Purpose |
| :--- | :--- |
| `day5_memory_and_rag.py` | Full Day 5 script: 12-policy `FAQS` dictionary, `chromadb.Client()` collection `careplus_hospital_faq`, `@tool search_hospital_faq`, `InMemorySaver()` checkpointer, multi-thread demo (`"ravi"` & `"sravani"`), and `run_tests()`. |
| `day5_notebook.ipynb` | Interactive notebook version of Day 5. |
| `tests.csv` | 10 hospital test questions & expected behaviors used by `run_tests()`. |
| `README.md` | This beginner-friendly study guide. |

---

## 3. Concept-by-Concept Beginner Guide

### Topic 1: Short-Term Memory (`InMemorySaver` and `thread_id`)

**Plain-English Idea:** Think of a hospital reception desk with **patient folders**.
- Without memory, every sentence you say starts a brand-new blank piece of paper.
- With a **Checkpointer** (`InMemorySaver()`), LangChain saves the message history after every turn.
- With a **`thread_id`**, you tell the agent *which* patient folder to open!

```python
config_ravi = {"configurable": {"thread_id": "ravi"}}
config_sravani = {"configurable": {"thread_id": "sravani"}}
```

**What happens in `day5_memory_and_rag.py`:**
1. Ravi says: *"Hi, I'm Ravi. I need a cardiology checkup."* -> Saved under `"ravi"`.
2. Sravani says: *"Hi, I'm Sravani. Do you accept cashless insurance?"* -> Saved under `"sravani"`.
3. Ravi asks: *"What department did I ask about?"* -> Agent opens folder `"ravi"` and accurately replies **"cardiology"**, without mixing up Sravani's insurance question!

> **Important Note:** `InMemorySaver` stores conversations in RAM. When you stop the Python script, RAM clears. (In production apps, you swap `InMemorySaver` for a database checkpointer like SQLite or Postgres—without changing your agent logic!)

---

### Topic 2: Why Keyword Search Fails (and What Embeddings Do)

Suppose CarePlus Hospital's policy says:
> *"Cashless hospitalization is available for Star Health, HDFC Ergo, and ICICI Lombard policies."*

Now a patient asks:
> *"Can I use my medical coverage without paying upfront?"*

Look closely: **Not a single keyword matches!**
- Policy uses: *cashless hospitalization, Star Health*
- Patient uses: *medical coverage, without paying upfront*

Normal `Ctrl+F` keyword search finds **0 results**.

**Embeddings solve this:** An embedding model converts any sentence into a vector of numbers (for example, 384 numbers) representing its **meaning**. Sentences with similar meanings land near each other in vector space—so *"medical coverage without paying upfront"* lands right next to *"cashless hospitalization"*.

---

### Topic 3: ChromaDB — Our Vector Database

In `day5_memory_and_rag.py`, we store 12 hospital `FAQS` inside **ChromaDB**:

```python
import chromadb

client = chromadb.Client()
collection = client.get_or_create_collection("careplus_hospital_faq")
collection.add(
    ids=list(FAQS.keys()),
    documents=list(FAQS.values()),
)
```

Behind the scenes, ChromaDB:
1. Takes each of our 12 CarePlus Hospital policies (visiting hours, emergency 24/7, insurance, ambulance, lab reports, pharmacy, parking, wheelchair access, etc.).
2. Automatically computes an embedding vector for each policy using its built-in embedding function.
3. Stores both the text and the vector so we can query by meaning later.

---

### Topic 4: RAG (Retrieval-Augmented Generation) as a Tool

**RAG** stands for:
1. **R — Retrieve:** Search ChromaDB for the top `n_results=3` policies matching the patient's question.
2. **A — Augment:** Hand those 3 policies to the LLM.
3. **G — Generate:** The LLM reads those 3 policies and writes a polite, accurate answer.

In `day5_memory_and_rag.py`, we expose retrieval as a `@tool`:

```python
@tool
def search_hospital_faq(query: str) -> str:
    """Search CarePlus Hospital FAQs and policies for answers."""
    results = collection.query(query_texts=[query], n_results=3)
    return "\n\n".join(results["documents"][0])
```

**Why RAG as a `@tool` is smart (Agentic RAG):**
- If the patient just says *"Hello!"*, the agent does **not** waste time searching ChromaDB.
- If the patient asks *"When can I visit my uncle in the ICU?"*, the agent calls `search_hospital_faq("ICU visiting hours")` and gets the exact policy!

---

### Topic 5: Why `run_tests()` Uses Fresh `test-{idx}` Thread IDs

Imagine `tests.csv` has 10 rows:
- Row 1 asks about Ravi's cardiology appointment.
- Row 2 asks *"What is my name?"* expecting *"I don't know yet."*

If every test shared `thread_id="default"`, Row 2 would accidentally remember Row 1 ("Ravi") and **fail the test for the wrong reason**!

That's why `run_tests()` in `day5_memory_and_rag.py` creates a brand-new `{"configurable": {"thread_id": f"test-{idx}"}}` for every single row in `tests.csv`. Each test starts with a clean slate.

---

## 4. Common Beginner Mistakes & Fixes

| Mistake | Why It Happens | How to Fix |
| :--- | :--- | :--- |
| Agent forgets previous turn | Forgot to pass `config={"configurable": {"thread_id": "..."}}` to `invoke()` | Pass the **exact same `thread_id`** on follow-up turns, and ensure `checkpointer=InMemorySaver()` is attached to the agent. |
| ChromaDB `DuplicateIDError` on second run | Calling `collection.add(...)` when IDs already exist in a persistent collection | Use `collection.upsert(...)` or an in-memory `chromadb.Client()` for fresh runs. |
| Agent answers policy questions from general knowledge | System prompt didn't tell it to check `search_hospital_faq` first | Add: `"For hospital rules, visiting hours, insurance, parking, or facilities, ALWAYS call search_hospital_faq first."` |
| Tests interfere with each other | Reusing the same `thread_id` across test cases | Always use unique `f"test-{idx}"` per test row. |

---

## 5. How to Run

```powershell
pip install langchain langchain-groq langgraph chromadb
$env:GROQ_API_KEY="your_groq_api_key_here"
python day5_memory_and_rag.py
```

Look at the terminal output to watch:
1. Two independent conversations (`"ravi"` and `"sravani"`) running side by side without mixing up memory.
2. `search_hospital_faq` pulling the top 3 matching policies from ChromaDB.
3. All 10 cases in `tests.csv` running cleanly with isolated `test-{idx}` threads.

---

## 6. Learning Outcomes & Self-Check

After finishing Day 5, you should be able to explain:
1. What a `checkpointer` and a `thread_id` do together.
2. Why embeddings beat keyword search when patients phrase questions differently.
3. What the 3 letters of **RAG** stand for and how ChromaDB powers the **R** step.
4. Why automated tests must use separate `thread_id`s.
