"""LangGraph implementation: retrieve -> answer. LangSmith tracing is configured via env vars."""
from typing import TypedDict
from langgraph.graph import StateGraph, END
from src.retrieval.rag import KnowledgeAssistant

class State(TypedDict):
    question: str
    role: str
    result: dict

def build_graph():
    rag = KnowledgeAssistant()
    def run_rag(state: State):
        return {'result': rag.answer(state['question'], state.get('role', 'employee'))}
    graph = StateGraph(State)
    graph.add_node('retrieve_and_answer', run_rag)
    graph.set_entry_point('retrieve_and_answer')
    graph.add_edge('retrieve_and_answer', END)
    return graph.compile()
