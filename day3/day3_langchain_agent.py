"""Day 3: Your first agent, LangChain basics, and automated testing (CarePlus Hospital Agent)."""

import csv
import os
from pathlib import Path

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_groq import ChatGroq


def configure_groq_api_key() -> None:
    """Ensure GROQ_API_KEY is set in os.environ for LangChain."""
    if os.environ.get("GROQ_API_KEY"):
        return
    try:
        from google.colab import userdata  # type: ignore

        key = userdata.get("GROQ_API_KEY")
        if key:
            os.environ["GROQ_API_KEY"] = key
            return
    except ImportError:
        pass
    raise RuntimeError(
        "GROQ_API_KEY not found. Set it in Colab Secrets or as an environment variable."
    )


SYSTEM = """ROLE:   You are the helpful front-desk assistant for CarePlus Hospital.
FACTS:  General checkup Rs 500. Cardiology Rs 1200. Pediatrics Rs 700. Blood test Rs 400.
        OPD hours are 9 AM to 6 PM (Mon-Sat). Emergency care is open 24/7.
        Appointments need 24 hours' notice. Tele-consultation is available for General Checkup and Pediatrics.
RULES:  Never give medical diagnoses or prescribe medicines. Never promise an exact doctor slot.
        If it isn't in FACTS, say "I'll check with the hospital front desk." Work out fee totals carefully.
FORMAT: Under 50 words, empathetic and clear, English or Telugu matching the patient."""


def build_chain(temperature: float = 0.3):
    """Build the LangChain prompt | llm | StrOutputParser pipeline."""
    configure_groq_api_key()
    llm = ChatGroq(model="openai/gpt-oss-120b", temperature=temperature)
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM),
            MessagesPlaceholder("history"),
            ("human", "{question}"),
        ]
    )
    return llm, prompt | llm | StrOutputParser()


def run_tests(chain, path: str | Path = Path(__file__).with_name("tests.csv")) -> None:
    """Run regression tests from tests.csv and print PASS/FAIL and pass rate."""
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    passed = 0
    for row in rows:
        answer = chain.invoke({"history": [], "question": row["question"]})
        ok = row["must_include"].lower() in answer.lower()
        passed += int(ok)
        print("PASS" if ok else "FAIL", "|", row["question"], "->", answer[:70])

    print(f"\n{passed}/{len(rows)} passed ({passed / len(rows):.0%})")


def main() -> None:
    llm, chain = build_chain(temperature=0.3)

    history: list[tuple[str, str]] = []

    def ask(question: str) -> str:
        answer = chain.invoke({"history": history, "question": question})
        history.extend([("human", question), ("ai", answer)])
        return answer

    print("=== 1. Conversational Chain with Memory ===")
    print(ask("Hi, I'm Ravi. Do you offer tele-consultation?"))
    print(ask("What's my name?"))
    print()

    print("=== 2. Automated Tests (tests.csv) ===")
    run_tests(chain)
    print()

    print("=== 3. Sneak Peek: LangChain create_agent ===")
    from langchain.agents import create_agent

    agent = create_agent(model=llm, tools=[], system_prompt=SYSTEM)
    result = agent.invoke(
        {"messages": [{"role": "user", "content": "Do you offer tele-consultation?"}]}
    )
    print(result["messages"][-1].content)


if __name__ == "__main__":
    main()
