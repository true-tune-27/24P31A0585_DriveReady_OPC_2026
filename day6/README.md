# Day 6: Workflows, Planning, and LangGraph (CarePlus Hospital Agent)

## 1. Task Description

Transition from a single all-in-one agent to a **LangGraph workflow** with specialized agents inside. Build a **CarePlus Hospital** message router that classifies incoming patient messages into `appointment`, `faq`, or `other`, routes them via a conditional edge to focused specialist agents (`faq_agent` or `appointment_agent`), visualizes the graph, and streams step-by-step node updates.

---

## 2. Core Concepts Covered

| Concept | Key Idea | Analogy | Hospital Agent Application |
| :--- | :--- | :--- | :--- |
| **Workflows vs. Agents** | **Workflow:** you fix the path in code (predictable). **Agent:** the model chooses steps at runtime (flexible). Best pattern: **workflow outside, agents inside**. | A train on fixed tracks (workflow) + an auto-rickshaw in city traffic (agent). | Outer graph guarantees routing; inner agents choose which tools to call. |
| **Planning Techniques** | **CoT** (reason step-by-step in 1 reply), **ReAct** (think → tool → observe loop), **Plan-and-Execute** (write full numbered plan first, then execute). | Show exam working (CoT), taste while cooking (ReAct), wedding checklist (Plan-and-Execute). | `faq_agent` and `appointment_agent` use ReAct; complex multi-part tasks benefit from Plan-and-Execute. |
| **Plain-Python Router** | One structured LLM call (`with_structured_output(Intent)`) + `if / elif / else`. Works for simple cases, but gets messy when adding visualization, state, or approvals. | A hospital reception desk sending patients to the right department. | Replaced by LangGraph so the flow is visual, stateful, and extensible. |
| **LangGraph State (`TypedDict`)** | One shared dictionary passed through the graph. Each node reads what it needs and returns **only the keys it updates**. | A patient file or car service job card passed between departments. | `HospitalState` holds `message`, `intent`, and `reply`. |
| **Nodes & Edges** | **Nodes** are Python functions; **edges** connect `START` → nodes → `END`. Always call `builder.compile()` before `.invoke()`. | Stations and lines on a metro map. | `classify`, `faq`, `appointment`, and `other` nodes. |
| **Conditional Edges** | `add_conditional_edges(from_node, route_fn, mapping)` runs a lightweight function to pick the next node based on `state`. | Railway points or a traffic police officer at a 3-way junction. | `route(state)` returns `state["intent"]` (`"appointment"`, `"faq"`, or `"other"`). |
| **Draw & Stream** | `draw_mermaid_png()` visualizes the graph; `graph.stream(..., stream_mode="updates")` prints each node's output as it runs. | A ball-by-ball cricket replay vs. only seeing the final scorecard. | Instantly reveals if `classify` misrouted a message before debugging inner agents. |
| **Specialist Agents** | Give each branch an agent with fewer tools and a shorter prompt. Fewer choices = fewer mistakes. | College office departments (Admissions vs. Exams), each focused on its own rules. | `faq_agent` has no `book_appointment` tool, making accidental bookings impossible. |

---

## 3. LangGraph Router Architecture

```mermaid
flowchart LR
    START((START)) --> classify["classify\n(Intent: appointment | faq | other)"]
    classify -->|"intent == 'faq'"| faq["faq\n(faq_agent: search_faq, fees, hours)"]
    classify -->|"intent == 'appointment'"| appt["appointment\n(appointment_agent: fees, book)"]
    classify -->|"intent == 'other'"| other["other\n(fixed polite greeting)"]
    faq --> END((END))
    appt --> END
    other --> END
```

---

## 4. Implementation Details

### Files Included
- **`day6_langgraph_workflow.py`** — Complete Python script containing:
  - `HospitalState(TypedDict)` with `message: str`, `intent: str`, `reply: str`.
  - `Intent(BaseModel)` using `Literal["appointment", "faq", "other"]` with detailed `Field(description=...)` so `llm.with_structured_output(Intent)` never returns an unexpected label.
  - `faq_agent` — Tools: `[search_hospital_faq, get_consultation_fee, is_opd_open]`.
  - `appointment_agent` — Tools: `[get_consultation_fee, book_appointment]`.
  - `build_hospital_graph()` — Wires `StateGraph(HospitalState)`, nodes, `START`, `add_conditional_edges`, and `END`, then compiles.
  - `main()` — Prints the Mermaid diagram (`graph.get_graph().draw_mermaid()`) and runs `graph.stream({"message": msg}, stream_mode="updates")` on 4 test messages.
- **`day6_notebook.ipynb`** — Google Colab / Jupyter notebook rendering the visual graph via `display(Image(graph.get_graph().draw_mermaid_png()))` and streaming updates.

### Common Pitfalls & Fixes
| Issue | Cause | Fix |
| :--- | :--- | :--- |
| `Graph must have an entrypoint` | Missing `add_edge(START, "classify")` | Always connect `START` to your first node. |
| KeyError / routing mismatch | Classifier returns a label not in the conditional mapping | Keep `Literal[...]` in `Intent` and the mapping dict in `add_conditional_edges` in sync. |
| Question routed to `appointment` | Ambiguous `Field(description=...)` | Clarify in `Field` that asking *whether* or *how much* is `faq`, while *booking* is `appointment`. |

---

## 5. Execution Instructions

### Option A: Google Colab
1. Upload `day6_notebook.ipynb` to Google Colab.
2. Add `GROQ_API_KEY` to Colab **Secrets** with **Notebook access** enabled.
3. Run all cells in order to see the rendered Mermaid graph and streamed node updates.
   *(Note: `draw_mermaid_png()` requires internet access to render the PNG.)*

### Option B: Local Python Environment (Windows PowerShell)
1. Install dependencies:
   ```powershell
   pip install langchain langchain-groq langgraph chromadb pydantic
   ```
2. Set your Groq API key:
   ```powershell
   $env:GROQ_API_KEY = "your_groq_api_key_here"
   ```
3. Run the script:
   ```powershell
   python day6_langgraph_workflow.py
   ```

---

## 6. Learning Outcomes

- Learned how to design hybrid systems: **predictable workflows outside, flexible specialist agents inside**.
- Compared **Chain-of-Thought**, **ReAct**, and **Plan-and-Execute** planning patterns.
- Built a complete **LangGraph `StateGraph`** with `TypedDict` state, nodes, edges, and conditional routing.
- Visualized graph topology with Mermaid and debugged step-by-step execution using `stream_mode="updates"`.
- Reduced tool-selection errors by scoping each specialist agent (`faq_agent` vs. `appointment_agent`) to only the tools and prompt rules its job requires.
