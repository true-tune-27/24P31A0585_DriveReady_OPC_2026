# Day 6 · Workflows, Planning, and LangGraph

> **CarePlus Hospital Theme:** Moving from **one giant jack-of-all-trades agent** to a **structured hospital workflow (`LangGraph`)** where a receptionist classifies intent and routes patients to specialized agents!

---

## 1. What You Will Learn Today (Big Picture)

By Day 5, we had a single smart agent with tools, memory, and RAG. So why learn **LangGraph** on Day 6?

Because as a system grows, **one agent with 15 tools and a 2-page prompt gets confused**. It forgets instructions, calls the wrong tool, or mixes up booking steps with FAQ answers.

Day 6 teaches you how to build a **stateful flowchart in code** using **LangGraph**:
1. **Nodes, Edges, and Conditional Edges** — building blocks of every LangGraph workflow.
2. **`State` (`TypedDict`)** — the shared clipboard passed from one step to the next.
3. **Structured Intent Classification (`Intent`)** — forcing a classifier node to output strictly `"appointment"`, `"faq"`, or `"other"`.
4. **Specialist Sub-Agents** — separating `faq_agent` (reads policies) from `appointment_agent` (books slots).
5. **Visualizing with `draw_mermaid()`** and **streaming node-by-node updates** (`stream_mode="updates"`).

---

## 2. Files in This Folder

| File | Purpose |
| :--- | :--- |
| `day6_langgraph_workflow.py` | Full LangGraph workflow: `HospitalState`, `Intent` classifier, specialist `faq_agent` and `appointment_agent`, conditional routing, Mermaid diagram printer, and streaming execution. |
| `day6_notebook.ipynb` | Google Colab / Jupyter version with `draw_mermaid_png()` visual graph rendering. |
| `README.md` | This beginner-friendly study guide. |

---

## 3. Concept-by-Concept Beginner Guide

### Topic 1: Agent vs. Workflow (When to Use Which?)

| Concept | Best Analogy | When to Use |
| :--- | :--- | :--- |
| **Single Agent** | One smart intern who decides what to do next on the fly | Simple tasks with 2–4 tools and flexible steps. |
| **Workflow (`LangGraph`)** | A hospital triage desk + specialized departments | Multi-step processes where **you** want to guarantee the exact order, routing rules, and specialist boundaries. |

Think of CarePlus Hospital in real life:
- When you walk in, a **Triage Receptionist** doesn't perform blood tests or explain insurance claims themselves—they listen for 5 seconds and send you to either the **FAQ Helpdesk** or the **Appointment Counter**.
- LangGraph lets you code that exact architecture!

---

### Topic 2: Shared State (`HospitalState`) — The Patient Clipboard

**Plain-English Idea:** Every node in a LangGraph workflow reads from and writes to one shared dictionary called **State**. Think of it like a clipboard that travels with the patient from desk to desk.

In `day6_langgraph_workflow.py`:

```python
from typing import TypedDict, Optional

class HospitalState(TypedDict):
    user_message: str
    intent: Optional[str]
    reply: Optional[str]
```

**How it flows:**
1. At the start (`START`), only `user_message` is filled in (e.g., `"Book pediatrics for Friday at 4 pm"`).
2. The `classify` node reads `user_message` and returns `{"intent": "appointment"}` — LangGraph merges that onto the clipboard!
3. The `handle_appointment` node reads `user_message` and returns `{"reply": "..."}` — merged onto the clipboard!
4. At `END`, the caller reads `state["reply"]`.

> **Key Beginner Rule:** Each node only needs to return the keys it *updates* (e.g. `return {"intent": "faq"}`), **not** the entire dictionary. LangGraph merges updates automatically!

---

### Topic 3: Nodes and Edges (Regular vs. Conditional)

A `StateGraph(HospitalState)` is made of two things:

1. **Nodes** = Python functions (the "desks"):
   - `classify` — figures out what the patient wants.
   - `handle_faq` — runs the specialist `faq_agent`.
   - `handle_appointment` — runs the specialist `appointment_agent`.
   - `handle_other` — gives a polite fallback message for unrelated queries (like *"What's the weather?"*).

2. **Edges** = Arrows connecting desks:
   - **Normal edge (`add_edge`):** Always goes one way.
     - `START -> classify`
     - `handle_faq -> END`
     - `handle_appointment -> END`
     - `handle_other -> END`
   - **Conditional edge (`add_conditional_edges`):** A traffic cop (`route(state)`) checks `state["intent"]` and chooses the next node dynamically:

```python
def route(state: HospitalState) -> str:
    return state["intent"]  # "appointment", "faq", or "other"

builder.add_conditional_edges(
    "classify",
    route,
    {
        "appointment": "handle_appointment",
        "faq": "handle_faq",
        "other": "handle_other",
    },
)
```

---

### Topic 4: Structured Intent Classification (`Literal[...]`)

How do we make sure `classify` *never* returns `"booking"` or `"I think it's an appointment"` (which would crash the router)?

We use **Pydantic + `Literal`**:

```python
from typing import Literal
from pydantic import BaseModel

class Intent(BaseModel):
    intent: Literal["appointment", "faq", "other"]
```

Because `Literal["appointment", "faq", "other"]` restricts the LLM to **only those 3 exact strings**, `route(state)` is guaranteed to match one of the keys in `add_conditional_edges(...)`!

---

### Topic 5: Specialist Agents Inside Nodes

Instead of giving one agent every tool:
- `faq_agent` only gets `search_hospital_faq` + a concise FAQ-answering prompt.
- `appointment_agent` only gets `get_consultation_fee`, `is_opd_open`, and `book_appointment` + a booking prompt.

**Benefits:**
- Shorter prompts -> faster, cheaper, fewer hallucinations.
- Better security -> the FAQ desk cannot accidentally book an appointment!

---

### Topic 6: Visualizing & Streaming Your Graph

1. **Visualize the flowchart:**
   - `graph.get_graph().draw_mermaid()` prints Mermaid text you can paste into any viewer (or GitHub Markdown!).
   - In `day6_notebook.ipynb`, `draw_mermaid_png()` renders a clean PNG diagram right inside Colab.

2. **Watch every step live (`stream_mode="updates"`):**
   ```python
   for step in graph.stream({"user_message": query}, stream_mode="updates"):
       print(step)
   ```
   Instead of waiting silently until `END`, you see each node report in real time:
   - `{'classify': {'intent': 'appointment'}}`
   - `{'handle_appointment': {'reply': '...'}}`

---

## 4. Visual Flowchart of CarePlus Hospital Day 6

```mermaid
flowchart TD
    START([START]) --> classify["classify (Intent LLM)"]
    classify -->|intent == 'appointment'| handle_appointment["handle_appointment (appointment_agent)"]
    classify -->|intent == 'faq'| handle_faq["handle_faq (faq_agent)"]
    classify -->|intent == 'other'| handle_other["handle_other (polite fallback)"]
    handle_appointment --> END([END])
    handle_faq --> END
    handle_other --> END
```

---

## 5. Common Beginner Mistakes & Fixes

| Mistake | Why It Happens | How to Fix |
| :--- | :--- | :--- |
| `KeyError` during conditional routing | Classifier returned a string not listed in `add_conditional_edges` mapping | Always constrain the classifier with Pydantic `Literal[...]` matching the exact dict keys. |
| Node overwrites previous state fields | Returning a fresh dict expecting it to replace nothing, or mutating incorrectly | Only return the keys your node changes (`{"intent": ...}`). |
| Graph forgets to call `.compile()` | Calling `.invoke()` on `StateGraph` instead of the compiled graph | Always do `graph = builder.compile()` before `.invoke()` or `.stream()`. |

---

## 6. How to Run

```powershell
pip install langchain langchain-groq langgraph chromadb pydantic
$env:GROQ_API_KEY="your_groq_api_key_here"
python day6_langgraph_workflow.py
```

---

## 7. Learning Outcomes & Self-Check

After finishing Day 6, you should be able to explain:
1. The difference between a single autonomous agent and a LangGraph workflow.
2. What `State`, a **Node**, an **Edge**, and a **Conditional Edge** do.
3. Why `Literal["appointment", "faq", "other"]` prevents routing bugs.
4. Why `stream_mode="updates"` is useful for debugging workflows.
