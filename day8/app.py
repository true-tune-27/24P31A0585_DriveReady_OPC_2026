"""Day 8 CLI runner: logging, recursion_limit safety fuse, and admin interrupt/resume."""

import logging
import uuid

from langgraph.errors import GraphRecursionError
from langgraph.types import Command

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(message)s",
    handlers=[logging.FileHandler("team.log"), logging.StreamHandler()],
)

from team import graph  # noqa: E402


def main() -> None:
    print(
        "CarePlus Hospital Workforce ready! "
        "Type a patient message, or start with 'Admin:' for health posts. 'quit' to stop."
    )
    while True:
        msg = input("\n> ").strip()
        if msg.lower() == "quit":
            break

        config = {"configurable": {"thread_id": str(uuid.uuid4())}, "recursion_limit": 15}
        try:
            result = graph.invoke({"message": msg, "done": []}, config)
            if "__interrupt__" in result:
                a = result["__interrupt__"][0].value["appointment"]
                print(
                    f"ADMIN, approve? {a['patient_name']} · {a['visits']} x {a['department']} · "
                    f"{a['date']} · Rs {a['total']}"
                )
                result = graph.invoke(Command(resume=input("yes / no: ")), config)
            print("Bot:", result["reply"])
        except GraphRecursionError:
            print(
                "Bot: Sorry, that took longer than expected. "
                "The hospital front desk will reply personally."
            )
        except Exception:
            logging.getLogger("team").exception("error")
            print("Bot: Sorry, something went wrong. Please try again.")


if __name__ == "__main__":
    main()
