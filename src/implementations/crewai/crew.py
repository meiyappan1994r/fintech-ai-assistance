
"""CrewAI implementation for Fintech AI Assistance."""

import os

from crewai import Agent, Crew, LLM, Process, Task
from crewai.tools import tool

from src.retrieval.rag import KnowledgeAssistant


def get_crew_llm():
    """Configure CrewAI to use the selected LLM provider."""
    provider = os.getenv("LLM_PROVIDER", "openai").lower()

    if provider == "openrouter":
        api_key = os.getenv("OPENROUTER_API_KEY")
        model = os.getenv("OPENROUTER_CHAT_MODEL")

        if not api_key or not model:
            raise ValueError(
                "Set OPENROUTER_API_KEY and OPENROUTER_CHAT_MODEL in .env"
            )

        return LLM(
            model=f"openrouter/{model}",
            api_key=api_key,
            base_url=os.getenv(
                "OPENROUTER_BASE_URL",
                "https://openrouter.ai/api/v1",
            ),
            temperature=0,
        )

    if provider == "openai":
        api_key = os.getenv("OPENAI_API_KEY")
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

        if not api_key:
            raise ValueError("Set OPENAI_API_KEY in .env")

        return LLM(
            model=f"openai/{model}",
            api_key=api_key,
            temperature=0,
        )

    raise ValueError(
        f"Unsupported LLM_PROVIDER: {provider}. Use openai or openrouter."
    )


def make_search_tool(role: str):
    """
    Create a retrieval tool with the caller's role fixed in its closure.

    The AI agent cannot change its own access role.
    """

    assistant = KnowledgeAssistant()

    @tool("Search enterprise knowledge base")
    def search_knowledge(question: str) -> str:
        """
        Search permitted enterprise documents.

        Input:
            question: The user's question.

        Returns:
            Relevant document excerpts with source references.
        """
        if not question or not question.strip():
            return "No question was provided."

        documents = assistant.retrieve(
            question=question,
            role=role,
            k=5,
        )

        if not documents:
            return (
                "No supporting documents were found for this user's role. "
                "Do not invent an answer."
            )

        excerpts = []

        for index, document in enumerate(documents, start=1):
            source = document.metadata.get("source", "unknown")
            excerpts.append(
                f"[Source {index}: {source}]\n"
                f"{document.page_content}"
            )

        return "\n\n".join(excerpts)

    return search_knowledge


def build_crew(question: str, role: str = "employee") -> Crew:
    """Build the three-agent enterprise knowledge workflow."""

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    allowed_roles = {"employee", "hr", "it"}

    if role not in allowed_roles:
        raise ValueError(
            f"Invalid role '{role}'. Allowed roles: {sorted(allowed_roles)}"
        )

    llm = get_crew_llm()
    retrieval_tool = make_search_tool(role)

    researcher = Agent(
        role="Fintech Knowledge Researcher",
        goal=(
            "Find relevant evidence in authorized enterprise documents "
            "and identify the source of each finding."
        ),
        backstory=(
            "You are a careful enterprise knowledge researcher. "
            "You rely only on retrieved documents and never invent facts."
        ),
        tools=[retrieval_tool],
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    analyst = Agent(
        role="Financial Services Analyst",
        goal=(
            "Analyze retrieved evidence and prepare a clear answer "
            "that directly addresses the user's question."
        ),
        backstory=(
            "You understand company policies and procedures. "
            "You distinguish explicit policy statements from assumptions."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    reviewer = Agent(
        role="Fintech Answer Reviewer",
        goal=(
            "Verify that the proposed answer is supported by the "
            "retrieved evidence and preserves accurate source references."
        ),
        backstory=(
            "You are a strict factual reviewer. You reject unsupported "
            "claims, invented citations, and conclusions not justified "
            "by the supplied evidence."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    research_task = Task(
        description=(
            "Research the following question using the enterprise "
            "knowledge search tool. Retrieve relevant evidence and "
            "preserve the source references.\n\n"
            f"User question: {question}"
        ),
        expected_output=(
            "Relevant document excerpts, source names, and a concise "
            "summary of the evidence. If no evidence is found, state that."
        ),
        agent=researcher,
    )

    analysis_task = Task(
        description=(
            "Analyze the research findings from the previous task. "
            "Answer the user's question using only the supplied evidence. "
            "Do not add external facts or assumptions. Preserve source "
            "references such as [Source 1].\n\n"
            f"User question: {question}"
        ),
        expected_output=(
            "A direct answer supported by retrieved evidence, with "
            "source references. If evidence is insufficient, say so."
        ),
        agent=analyst,
    )

    review_task = Task(
        description=(
            "Review the policy analyst's answer against the research "
            "evidence. Remove unsupported claims, preserve valid source "
            "references, and do not invent new sources. If evidence is "
            "insufficient, clearly state that the question cannot be "
            "answered from the available documents.\n\n"
            f"Original question: {question}"
        ),
        expected_output=(
            "A verified final answer with accurate source references, "
            "or a clear statement that supporting evidence is unavailable."
        ),
        agent=reviewer,
    )

    return Crew(
        agents=[researcher, analyst, reviewer],
        tasks=[research_task, analysis_task, review_task],
        process=Process.sequential,
        verbose=True,
    )


def run_crew(question: str, role: str = "employee") -> str:
    """Build and execute the CrewAI workflow."""
    crew = build_crew(question=question, role=role)
    result = crew.kickoff()
    return str(result)
