"""Day 7 tools: LLM setup, hospital fee menu, and CSV appointment persistence."""

import csv
import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()  # Reads GROQ_API_KEY from .env
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)

FEES: dict[str, int] = {
    "general checkup": 500,
    "cardiology": 1200,
    "pediatrics": 700,
    "blood test": 400,
}


def save_appointment(appointment: dict, path: str = "data/appointments.csv") -> None:
    """Append one approved hospital appointment to the CSV file."""
    os.makedirs("data", exist_ok=True)
    is_new = not os.path.exists(path)
    with open(path, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["patient_name", "department", "visits", "date", "teleconsult", "total"],
        )
        if is_new:
            writer.writeheader()
        writer.writerow(appointment)
