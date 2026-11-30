"""Day 2: Prompts, memory, and Python for agents (CarePlus Hospital Agent)."""

import functools
import json
import os
from typing import Any

from openai import APIConnectionError, AuthenticationError, OpenAI, RateLimitError


def get_groq_api_key() -> str:
    """Load GROQ_API_KEY from Colab Secrets if available, else environment."""
    try:
        from google.colab import userdata  # type: ignore

        key = userdata.get("GROQ_API_KEY")
        if key:
            return key
    except ImportError:
        pass

    key = os.getenv("GROQ_API_KEY")
    if not key:
        raise RuntimeError(
            "GROQ_API_KEY not found. Set it in Colab Secrets or as an environment variable."
        )
    return key


MODEL = "openai/gpt-oss-120b"
FEES: dict[str, int] = {
    "general checkup": 500,
    "cardiology": 1200,
    "pediatrics": 700,
    "blood test": 400,
}

SYSTEM = f"""ROLE:   You are the helpful front-desk assistant for CarePlus Hospital.
FACTS:  Consultation and test fees in rupees: {json.dumps(FEES)}
        OPD hours are 9 AM to 6 PM (Mon-Sat). Emergency care is open 24/7.
        Appointments need 24 hours' notice. Tele-consultation is available for General Checkup and Pediatrics.
RULES:  Never give medical diagnoses or prescribe medicines. Never promise an exact doctor slot.
        If it isn't in FACTS, say "I'll check with the hospital front desk."
        Remember the patient's name and requested department during the chat.
FORMAT: Under 50 words, empathetic and clear, English or Telugu matching the patient."""


def create_client() -> OpenAI:
    """Create an OpenAI client pointed at Groq."""
    return OpenAI(
        api_key=get_groq_api_key(),
        base_url="https://api.groq.com/openai/v1",
    )


def log_call(func):
    """Decorator that logs function arguments and return value."""

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"   [log] {func.__name__}{args} -> {result!r}")
        return result

    return wrapper


@log_call
def get_consultation_fee(department: str, visits: int = 1) -> int:
    """Return the total fee in rupees for visits to a CarePlus Hospital department."""
    key = department.lower().strip()
    if key not in FEES:
        raise KeyError(f"{department!r} is not an available hospital service.")
    return FEES[key] * visits


def classify_message(client: OpenAI, message: str) -> str:
    """Classify a patient message using few-shot examples."""
    messages = [
        {
            "role": "system",
            "content": "Label the patient message with one word: appointment, inquiry or emergency.",
        },
        {"role": "user", "content": "need a cardiology appointment for friday"},
        {"role": "assistant", "content": "appointment"},
        {"role": "user", "content": "do you offer tele-consultation?"},
        {"role": "assistant", "content": "inquiry"},
        {"role": "user", "content": "severe chest pain right now, need ambulance"},
        {"role": "assistant", "content": "emergency"},
        {"role": "user", "content": message},
    ]
    resp = client.chat.completions.create(model=MODEL, messages=messages, temperature=0.0)
    return resp.choices[0].message.content.strip().lower()


def extract_appointment(client: OpenAI, message: str) -> dict[str, Any] | None:
    """Extract structured appointment JSON from a patient message."""
    extract_prompt = (
        "Extract the appointment request from the patient's message. "
        "Return ONLY JSON, no other text, with these keys: "
        "patient_name (text), department (text), visits (number), date (text), teleconsult (true/false)."
    )
    resp = client.chat.completions.create(
        model=MODEL,
        temperature=0.0,
        messages=[
            {"role": "system", "content": extract_prompt},
            {"role": "user", "content": message},
        ],
    )
    raw = resp.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.strip("`").removeprefix("json").strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return None


def run_chat_loop(client: OpenAI, max_turns: int = 8) -> None:
    """Run an interactive CarePlus Hospital chatbot with trimmed history and error handling."""
    history: list[dict[str, str]] = [{"role": "system", "content": SYSTEM}]

    def chat(user_text: str) -> str:
        history.append({"role": "user", "content": user_text})
        recent = [history[0]] + history[1:][-max_turns:]
        try:
            response = client.chat.completions.create(
                model=MODEL, messages=recent, temperature=0.3
            )
            reply = response.choices[0].message.content
        except RateLimitError:
            reply = "Our desk is a little busy. Please try again in a minute."
        except AuthenticationError:
            reply = "Setup problem: please inform the hospital IT desk about the API key."
        except APIConnectionError:
            reply = "I can't reach the server right now. Please try again shortly."
        history.append({"role": "assistant", "content": reply})
        return reply

    print("CarePlus Hospital Assistant ready! Type 'quit', 'exit', or 'bye' to stop.")
    while True:
        text = input("Patient: ")
        if text.lower().strip() in ("bye", "exit", "quit"):
            print("Assistant: Thank you for contacting CarePlus Hospital. Take care!")
            break
        print("Assistant:", chat(text))


if __name__ == "__main__":
    print("Fee lookup (.get):", FEES.get("dental", "department not available"))
    print("Total for 2 pediatrics visits:", get_consultation_fee("pediatrics", 2))

    client = create_client()
    print("Sample classification:", classify_message(client, "what are OPD timings on Saturday?"))
    print(
        "Sample extracted appointment:",
        extract_appointment(
            client, "hi ravi here, need pediatrics teleconsult for my child on 24th dec"
        ),
    )
    run_chat_loop(client)
