"""Day 1: How LLMs work and your first API call (CarePlus Hospital Agent)."""

import os
from openai import OpenAI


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

SYSTEM = """ROLE:   You are the helpful front-desk assistant for CarePlus Hospital.
FACTS:  OPD hours are 9 AM to 6 PM (Mon-Sat). Emergency care is open 24/7.
        Appointments need 24 hours' notice. Tele-consultation is available for General Checkup and Pediatrics.
        General checkup Rs 500. Cardiology Rs 1200. Pediatrics Rs 700. Blood test Rs 400.
RULES:  Never give medical diagnoses or prescribe medicines. Never promise an exact doctor slot.
        If the answer isn't in FACTS, say "I'll check with the hospital front desk."
FORMAT: Under 50 words, empathetic and clear, English or Telugu matching the patient."""


def create_client() -> OpenAI:
    """Create an OpenAI client pointed at Groq's OpenAI-compatible endpoint."""
    return OpenAI(
        api_key=get_groq_api_key(),
        base_url="https://api.groq.com/openai/v1",
    )


def first_greeting_call(client: OpenAI) -> None:
    """Basic first API call to verify connectivity."""
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are a polite hospital receptionist."},
            {"role": "user", "content": "Hello, what can you help me with?"},
        ],
    )
    print("=== 1. First API Call ===")
    print(response.choices[0].message.content)
    print()


def hospital_first_answer(client: OpenAI) -> None:
    """Ask the CarePlus Hospital assistant a patient question with low temperature."""
    response = client.chat.completions.create(
        model=MODEL,
        temperature=0.2,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": "Can I book a cardiology appointment for today evening?"},
        ],
    )
    print("=== 2. Hospital Assistant First Answer ===")
    print(response.choices[0].message.content)
    print("Usage:", response.usage)
    print()


def experiment_temperature(client: OpenAI) -> None:
    """Compare temperature 0.2 (focused) vs 1.2 (creative) for health awareness taglines."""
    print("=== 3. Temperature Experiment ===")
    for temp in (0.2, 1.2):
        print(f"--- Temperature = {temp} ---")
        for i in range(1, 4):
            resp = client.chat.completions.create(
                model=MODEL,
                temperature=temp,
                messages=[
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": "Write a one-line health awareness tagline for CarePlus Hospital."},
                ],
            )
            print(f"  Run {i}: {resp.choices[0].message.content.strip()}")
    print()


def experiment_hallucination(client: OpenAI) -> None:
    """Show how omitting FACTS can cause the model to invent hospital policies."""
    print("=== 4. Hallucination Experiment (No FACTS) ===")
    resp = client.chat.completions.create(
        model=MODEL,
        temperature=0.2,
        messages=[
            {"role": "system", "content": "You are the assistant for CarePlus Hospital."},
            {"role": "user", "content": "Do you provide free ambulance pickup in Kakinada?"},
        ],
    )
    print(resp.choices[0].message.content)
    print()


def experiment_no_memory(client: OpenAI) -> None:
    """Demonstrate statelessness vs. passing conversation history."""
    print("=== 5. Stateless vs. Stateful Memory ===")
    client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": "My name is Ravi."}],
    )
    stateless = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": "What is my name?"}],
    )
    print("Without history:", stateless.choices[0].message.content)

    stateful = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": "My name is Ravi."},
            {"role": "assistant", "content": "Hello Ravi! How can CarePlus Hospital help you today?"},
            {"role": "user", "content": "What is my name?"},
        ],
    )
    print("With history:   ", stateful.choices[0].message.content)
    print()


def experiment_tokens_english_vs_telugu(client: OpenAI) -> None:
    """Compare prompt_tokens between English and Telugu for the same patient question."""
    print("=== 6. Token Usage: English vs. Telugu ===")
    prompts = {
        "English": "Do you offer tele-consultation?",
        "Telugu": "మీ వద్ద టెలి-కన్సల్టేషన్ ఉందా?",
    }
    for lang, text in prompts.items():
        resp = client.chat.completions.create(
            model=MODEL,
            temperature=0.2,
            messages=[
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": text},
            ],
        )
        print(f"  {lang} prompt_tokens: {resp.usage.prompt_tokens}")
    print()


if __name__ == "__main__":
    client = create_client()
    first_greeting_call(client)
    hospital_first_answer(client)
    experiment_temperature(client)
    experiment_hallucination(client)
    experiment_no_memory(client)
    experiment_tokens_english_vs_telugu(client)
