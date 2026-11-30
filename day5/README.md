# Day 5: Memory and RAG — An Agent That Remembers and Looks Things Up (CarePlus Hospital Agent)

## 1. Task Description

Complete the single **CarePlus Hospital** agent by adding two essential capabilities:
1. **Thread-Based Conversation Memory:** Use LangGraph's `InMemorySaver` checkpointer and per-patient `thread_id` so multiple patients can chat simultaneously without mixing up their histories.
2. **Retrieval-Augmented Generation (RAG) with ChromaDB:** Store CarePlus Hospital's policies and FAQs in a vector database (`ChromaDB`) and expose `search_hospital_faq` as an `@tool` so the agent retrieves only relevant policies on demand instead of stuffing everything into the prompt.

---

## 2. Core Concepts Covered

| Concept | Key Idea | Analogy | Hospital Agent Application |
| :--- | :--- | :--- | :--- |
| **3 Kinds of Memory** | **Conversation** (this chat), **Customer** (facts across chats), **Knowledge** (business documents). | A notepad during a call, a customer register, and a policy file on the shelf. | Today builds the notepad (threads) and the policy file (RAG). |
| **Threads (`InMemorySaver`)** | Pass `checkpointer=InMemorySaver()` to `create_agent` and `{"configurable": {"thread_id": id}}` on each call. | Separate email threads so two conversations with the same subject never mix. | Patient `"ravi"` and patient `"sravani"` keep isolated histories concurrently. |
| **Why Not Stuff the Prompt?** | Sending 300+ facts on every call wastes tokens, slows responses, and buries the relevant line. | Carrying an index to the exam instead of the entire library. | Only the top 3 matching hospital policies are injected per query. |
| **Embeddings** | An embedding model converts text into a list of numbers (coordinates); similar *meanings* sit close together even with different words. | A supermarket layout where related items sit on nearby shelves. | `"When do lab results arrive?"` matches `"Routine blood test reports are ready within 6 hours"`. |
| **Vector Database (ChromaDB)** | Stores documents + their embeddings and answers `.query(query_texts=[...], n_results=3)` by semantic similarity. | A librarian who knows what every book is about and fetches the 3 best matches. | `careplus_hospital_faq` stores 12 hospital policies in memory. |
| **Chunking** | Split long documents into focused pieces (~1 idea per chunk) with ~15% overlap so sentences aren't cut in half. | Cutting a cake into neat slices—neither one giant piece nor tiny crumbs. | Each CarePlus FAQ is stored as one clean, self-contained chunk. |
| **RAG Pipeline** | **Retrieve** (search vector DB) → **Augment** (add results to prompt/tool output) → **Generate** (answer *only* from retrieved facts, or say "I'll check"). | An open-book exam with a strict rule: no bluffing if it's not in the book. | `search_hospital_faq` tool grounds policy answers and blocks hallucination. |

---

## 3. Memory + RAG Architecture

```
Patient ("ravi") asks: "Do you accept UPI for tele-consultation?"
   │
   ▼
InMemorySaver loads thread "ravi"
   │
   ▼
Agent (ChatGroq) decides to call: search_hospital_faq("UPI for tele-consultation")
   │
   ▼
ChromaDB embeds query ──► Cosine similarity search ──► Returns top 3 chunks:
   • payment: "We accept UPI, cards, and cash... Tele-consultations are prepaid by UPI."
   • teleconsult: "Online tele-consultation is available for General Checkup and Pediatrics."
   • cancellation: "..."
   │
   ▼
Agent generates grounded reply ──► InMemorySaver saves turn to thread "ravi"
```

---

## 4. Implementation Details

### Files Included
- **`day5_memory_and_rag.py`** — Complete Python script containing:
  - `FAQS` dictionary (12 hospital policies: `opd_hours`, `notice`, `teleconsult`, `payment`, `cancellation`, `lab_reports`, `insurance`, `visiting_hours`, `pharmacy`, `wheelchair`, `parking`, `ambulance`).
  - `build_faq_collection()` — Initializes `chromadb.Client()`, creates `careplus_hospital_faq`, and runs `.upsert(...)`.
  - `@tool search_hospital_faq(question)` — Queries ChromaDB (`n_results=3`) and returns the matching policy lines.
  - `create_hospital_agent()` — Combines all 4 tools (`get_consultation_fee`, `is_opd_open`, `book_appointment`, `search_hospital_faq`) with `InMemorySaver()`.
  - Multi-thread demo (`"ravi"` and `"sravani"`) + `run_tests()` using a fresh `thread_id` (`test-{idx}`) per test row.
- **`day5_notebook.ipynb`** — Google Colab / Jupyter notebook for Day 5.
- **`tests.csv`** — Expanded 10-row evaluation suite testing fees, timings, RAG policy lookups (`12 hours`, `6 hours`, `UPI`, `insurance`), and out-of-scope fallback (`Do you sell cake?` → `front desk`).

### Important Notes
- `InMemorySaver` stores threads in RAM—restarting the Python process or Colab runtime clears them (for persistence across restarts, swap in a SQLite/Postgres checkpointer).
- Always give automated tests a fresh `thread_id` per row so earlier test questions don't leak into later ones.

---

## 5. Execution Instructions

### Option A: Google Colab
1. Upload `day5_notebook.ipynb` to Google Colab.
2. Add `GROQ_API_KEY` to Colab **Secrets** with **Notebook access** enabled.
3. Run all cells in order.

### Option B: Local Python Environment (Windows PowerShell)
1. Install dependencies:
   ```powershell
   pip install langchain langchain-groq langgraph chromadb pydantic
   ```
2. Set your Groq API key:
   ```powershell
   $env:GROQ_API_KEY = "your_groq_api_key_here"
   ```
3. Run the script from the `day5/` folder:
   ```powershell
   python day5_memory_and_rag.py
   ```

---

## 6. Learning Outcomes

- Distinguished **Conversation**, **Customer**, and **Knowledge** memory and implemented isolated multi-user chat threads with `InMemorySaver`.
- Understood **embeddings**, **chunking**, and **semantic similarity search** in **ChromaDB**.
- Built a **RAG tool** (`search_hospital_faq`) that prevents hallucination by grounding answers strictly in retrieved hospital policies.
- Signed off on a complete, tested single agent ready for multi-agent workflows in Day 6.
