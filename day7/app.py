"""Day 7 CLI runner: handles patient input and admin interrupt/resume."""

import uuid

from langgraph.types import Command

from graph import graph


def main() -> None:
    print("CarePlus Hospital Approval System (type 'quit' to exit)")
    while True:
        msg = input("\nPatient (or 'quit'): ").strip()
        if msg.lower() == "quit":
            break

        config = {"configurable": {"thread_id": str(uuid.uuid4())}}
        try:
            result = graph.invoke({"message": msg}, config)
            if "__interrupt__" in result:
                a = result["__interrupt__"][0].value["appointment"]
                print(
                    f"ADMIN, approve? {a['patient_name']} · {a['visits']} x {a['department']} · "
                    f"{a['date']} · teleconsult={a['teleconsult']} · Rs {a['total']}"
                )
                answer = input("yes / no: ")
                result = graph.invoke(Command(resume=answer), config)
            print("Bot:", result["reply"])
        except Exception as e:
            print(
                "Bot: Sorry, I couldn't read that appointment. "
                "Please include patient name, department, visits, and date."
            )
            print("   (error:", e, ")")


if __name__ == "__main__":
    main()
