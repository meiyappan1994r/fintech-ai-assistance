
"""Agno implementation using the shared CrewAI-compatible MCP server."""

import asyncio
import os
import sys
from pathlib import Path

from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.mcp import MCPTools
from dotenv import load_dotenv
from mcp import StdioServerParameters


PROJECT_ROOT = Path(__file__).resolve().parents[3]
SERVER_PYTHON = PROJECT_ROOT / ".venv-crewai" / "Scripts" / "python.exe"


def get_model():
    provider = os.getenv("LLM_PROVIDER", "openai").lower()

    if provider == "openrouter":
        return OpenAIChat(
            id=os.getenv("OPENROUTER_CHAT_MODEL"),
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url=os.getenv(
                "OPENROUTER_BASE_URL",
                "https://openrouter.ai/api/v1",
            ),
        )

    return OpenAIChat(
        id=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        api_key=os.getenv("OPENAI_API_KEY"),
    )


async def run_agno(question: str, role: str = "employee") -> str:
    load_dotenv(PROJECT_ROOT / ".env")

    if not question.strip() or len(question) > 2000:
        raise ValueError("Question must contain 1-2000 characters.")

    if role not in {"employee", "hr", "it", "admin"}:
        raise ValueError("Invalid enterprise role.")

    if not SERVER_PYTHON.is_file():
        raise FileNotFoundError(
            f"CrewAI Python environment not found: {SERVER_PYTHON}"
        )

    server_env = dict(os.environ)
    server_env["ENTERPRISE_USER_ROLE"] = role
    server_env["PYTHONPATH"] = (
        str(PROJECT_ROOT)
        + os.pathsep
        + server_env.get("PYTHONPATH", "")
    )

    server_params = StdioServerParameters(
        command=str(SERVER_PYTHON),
        args=["-m", "src.mcp.server"],
        env=server_env,
    )

    async with MCPTools(
        transport="stdio",
        server_params=server_params,
        include_tools=["search_enterprise_knowledge"],
        timeout_seconds=30,
    ) as mcp_tools:

        agent = Agent(
            name="Fintech AI Assistance",
            model=get_model(),
            tools=[mcp_tools],
            instructions=[
                "Use the enterprise knowledge MCP tool to answer questions.",
                "Base answers on retrieved enterprise documents.",
                "Preserve source references.",
                "Never invent unsupported facts.",
                "Respect the user's authorized role.",
            ],
            markdown=True,
        )

        response = await agent.arun(question)
        return str(response.content or "")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument(
        "--role",
        choices=["employee", "hr", "it", "admin"],
        default="employee",
    )

    args = parser.parse_args()
    print(asyncio.run(run_agno(args.question, args.role)))
