# Day 1: How LLMs Work and Your First API Call (Hospital Agent)

## Task Description

Understand the fundamentals of Large Language Models (LLMs) and make your first API call using the OpenAI-compatible Groq endpoint. Build the first working front-desk assistant prototype for **CarePlus Hospital** and explore core LLM behaviours: temperature, hallucination, statelessness (no memory), and token usage across languages.

---

## Implementation Details

- **Files included:**
  - `day1_first_api_call.py` — Standalone Python script covering the initial API call, the CarePlus Hospital assistant, and Day 1 experiments (temperature comparison, hallucination test, memory test, and English vs. Telugu token usage).
  - `day1_notebook.ipynb` — Google Colab / Jupyter notebook with step-by-step cells for the Hospital Agent.
- **Model & Provider:** Groq (`https://api.groq.com/openai/v1`) using `openai/gpt-oss-120b` via the `openai` Python SDK.
- **API Key Handling:** Reads `GROQ_API_KEY` from Google Colab Secrets (`google.colab.userdata`) when running in Colab, or from the `GROQ_API_KEY` environment variable locally.
- **CarePlus Hospital System Prompt:** Defines Role, Facts (OPD hours, 24/7 emergency, 24-hour appointment notice, tele-consultation, consultation fees), Rules (no medical diagnoses/prescriptions, no exact slot promises, fallback to checking with the hospital front desk), and Format (under 50 words, empathetic, English or Telugu).

---

## Execution Instructions

### Option A: Google Colab
1. Upload `day1_notebook.ipynb` to Google Colab.
2. Open the **Secrets** (key icon) panel in the left sidebar and add `GROQ_API_KEY` with Notebook access enabled.
3. Run the cells in order.

### Option B: Local Python Environment
1. Install dependencies:
   ```bash
   pip install openai
   ```
2. Set your API key in the environment:
   ```powershell
   $env:GROQ_API_KEY = "your_groq_api_key_here"
   ```
3. Run the script:
   ```bash
   python day1_first_api_call.py
   ```

---

## Learning Outcomes

- Understood how modern AI products act as **wrappers** around hosted foundation models accessed via APIs.
- Learned that LLMs generate text via **next-token prediction** in a loop, and that **tokens** (approx. 3/4 of an English word) govern both cost and context limits.
- Observed how **temperature** controls determinism vs. creativity (low temperature `0.2` for hospital fees/policies; high temperature `1.2` for awareness taglines).
- Verified that LLMs are **stateless** between API calls and require conversation history to be resent each time.
- Saw how **hallucination** occurs when hospital facts are omitted from the prompt and how grounding facts prevents made-up medical or policy claims.
- Measured token usage differences between English and Telugu patient queries using `response.usage`.
