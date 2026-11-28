"""MCP tool server exposing safe, read-only enterprise knowledge search."""
import os

from mcp.server.fastmcp import FastMCP
from src.retrieval.rag import KnowledgeAssistant

mcp = FastMCP('enterprise-knowledge-tools')

@mcp.tool()
def search_enterprise_knowledge(question: str) -> dict:
    """Search permitted enterprise documents and return answer plus source names."""
    role = os.getenv('ENTERPRISE_USER_ROLE', 'employee')
    if role not in {'employee', 'hr', 'it', 'admin'}:
        raise ValueError('Unauthorized role')
    if not question.strip() or len(question) > 2000:
        raise ValueError('Question must contain 1-2000 characters')
    return KnowledgeAssistant().answer(question, role)

if __name__ == '__main__':
    mcp.run()
