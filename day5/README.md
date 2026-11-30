# Day 5: Memory and RAG — An Agent That Remembers and Looks Things Up (Hospital Agent)

## Task Description

Complete the single **CarePlus Hospital** agent by adding two critical capabilities:
1. **Thread-based Conversation Memory:** Use LangGraph's `InMemorySaver` checkpointer and per-patient `thread_id` so multiple patients can chat concurrently without mixing up conversations.
2. **Retrieval-Augmented Generation (RAG):** Store CarePlus Hospital's policies and FAQs in **ChromaDB** and expose `search_hospital_faq` as an `@tool` so the agent retrieves only relevant policies on demand instead of stuffing everything into the system prompt.

---

## Implementation Details

- **Files included:**
  - `day5_memory_and_rag.py` — Complete Python script with ChromaDB FAQ collection (`12` hospital policy documents), `search_hospital_faq` RAG tool, `InMemorySaver` checkpointer, multi-thread patient demo, and automated regression testing.
  - `day5_notebook.ipynb` — Google Colab / Jupyter notebook for Day 5.
  - `tests.csv` — Expanded 10-question regression test suite covering fees, timings, RAG policy lookups, and out-of-scope fallback.
- **RAG Flow:** `Retrieve` (`faq.query(query_texts=[question], n_results=3)`) → `Augment` (tool output returned to the LLM) → `Generate` (grounded answer or fallback to `"I'll check with the hospital front desk."`).
- **Thread Isolation:** Each patient conversation passes `config={"configurable": {"thread_id": thread_id}}`.

---

## Execution Instructions

### Option A: Google Colab
1. Upload `day5_notebook.ipynb` to Google Colab.
2. Ensure `GROQ_API_KEY` is configured in Colab **Secrets** with Notebook access enabled.
3. Run all cells in order.

### Option B: Local Python Environment
1. Install dependencies:
   ```bash
   pip install langchain langchain-groq langgraph chromadb pydantic
   ```
2. Set your API key:
   ```powershell
   $env:GROQ_API_KEY = "your_groq_api_key_here"
   ```
3. Run the script from the `day5/` folder:
   ```bash
   python day5_memory_and_rag.py
   ```

---

## Learning Outcomes

- Distinguished the three types of agent memory: **Conversation** (short-term threads), **Customer** (long-term facts), and **Knowledge** (searchable documents).
- Implemented isolated multi-user conversations using `InMemorySaver` and `thread_id`.
- Understood **embeddings** (text represented as semantic vectors), **chunking** (one topic/FAQ per chunk), and **vector databases** (`ChromaDB`).
- Built a **RAG tool** (`search_hospital_faq`) so the agent answers hospital policy questions strictly from retrieved documents without hallucinating.
- Validated the complete single agent against an expanded 10-row `tests.csv` suite.
