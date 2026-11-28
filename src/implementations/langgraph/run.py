"""Command-line entry point for the LangGraph knowledge assistant."""
import argparse
import json

from dotenv import load_dotenv

from src.implementations.langgraph.agent import build_graph


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask the enterprise knowledge assistant.")
    parser.add_argument("question", help="Question to answer from indexed documents")
    parser.add_argument(
        "--role",
        choices=("employee", "hr", "it", "admin"),
        default="employee",
        help="Access role used for document filtering (default: employee)",
    )
    args = parser.parse_args()

    load_dotenv()
    graph = build_graph()
    result = graph.invoke(
        {"question": args.question, "role": args.role, "result": {}}
    )
    print(json.dumps(result["result"], indent=2))


if __name__ == "__main__":
    main()
