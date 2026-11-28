
import argparse
from dotenv import load_dotenv

from src.implementations.crewai.crew import run_crew


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="Run the Fintech AI Assistance CrewAI workflow"
    )
    parser.add_argument("question", help="Question to ask")
    parser.add_argument(
        "--role",
        default="employee",
        choices=["employee", "hr", "it"],
    )

    args = parser.parse_args()

    result = run_crew(
        question=args.question,
        role=args.role,
    )

    print("\n========== FINAL ANSWER ==========\n")
    print(result)


if __name__ == "__main__":
    main()
