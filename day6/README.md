# Day 6: Workflows, Planning, and LangGraph (Hospital Agent)

## Task Description

Transition from a single monolithic agent to a **LangGraph workflow** with specialized agents inside. Build a **CarePlus Hospital** message router that classifies incoming patient messages into `appointment`, `faq`, or `other`, routes them via a conditional edge to focused specialist agents, visualizes the graph, and streams step-by-step updates.

---

## Implementation Details

- **Files included:**
  - `day6_langgraph_workflow.py` — Standalone Python script implementing `HospitalState` (`TypedDict`), `Intent` (`BaseModel`), two specialist agents (`faq_agent`, `appointment_agent`), `StateGraph` with `add_conditional_edges`, Mermaid diagram printing, and `graph.stream(..., stream_mode="updates")`.
  - `day6_notebook.ipynb` — Google Colab / Jupyter notebook with `draw_mermaid_png()` visualization and live streaming outputs.
- **Workflow Architecture:**
  - `START` → `classify` (structured output `Intent`) → conditional `route` → `faq` | `appointment` | `other` → `END`.
- **Specialist Agents:**
  - `faq_agent`: Has `search_hospital_faq`, `get_consultation_fee`, and `is_opd_open` (cannot book appointments by mistake).
  - `appointment_agent`: Has `get_consultation_fee` and `book_appointment` with focused booking instructions.

---

## Execution Instructions

### Option A: Google Colab
1. Upload `day6_notebook.ipynb` to Google Colab.
2. Ensure `GROQ_API_KEY` is configured in Colab **Secrets** with Notebook access enabled.
3. Run all cells in order to view the rendered Mermaid graph and streamed node updates.

### Option B: Local Python Environment
1. Install dependencies:
   ```bash
   pip install langchain langchain-groq langgraph chromadb pydantic
   ```
2. Set your API key:
   ```powershell
   $env:GROQ_API_KEY = "your_groq_api_key_here"
   ```
3. Run the script:
   ```bash
   python day6_langgraph_workflow.py
   ```

---

## Learning Outcomes

- Understood the trade-off between **workflows** (predictable, code-controlled paths) and **agents** (model-driven tool loops), and how to combine them ("workflow outside, agents inside").
- Compared planning strategies: **Chain-of-Thought (CoT)**, **ReAct**, and **Plan-and-Execute**.
- Modeled shared workflow memory using LangGraph `TypedDict` **State** where each node returns partial key updates.
- Built a **StateGraph** with `add_node`, `add_edge`, `add_conditional_edges`, `START`, `END`, and `compile()`.
- Debugged routing and agent execution step-by-step using `draw_mermaid_png()` and `graph.stream(..., stream_mode="updates")`.
