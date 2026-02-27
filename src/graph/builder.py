from __future__ import annotations
from src.config import logger


def build_research_graph():
    from langgraph.graph import StateGraph, END
    from src.graph.state import ResearchState
    from src.graph.nodes import (
        orchestrator_node,
        web_search_agent_node,
        summarizer_agent_node,
        report_agent_node,
    )
    from src.graph.edges import route_from_orchestrator

    logger.info("[GraphBuilder] Building research graph...")

    graph = StateGraph(ResearchState)

    graph.add_node("orchestrator", orchestrator_node)
    graph.add_node("web_search_agent", web_search_agent_node)
    graph.add_node("summarizer_agent", summarizer_agent_node)
    graph.add_node("report_agent", report_agent_node)

    graph.set_entry_point("orchestrator")

    graph.add_conditional_edges(
        "orchestrator",
        route_from_orchestrator,
        {
            "web_search_agent": "web_search_agent",
            "summarizer_agent": "summarizer_agent",
            "report_agent": "report_agent",
            "END": END,
        },
    )

    graph.add_edge("web_search_agent", "orchestrator")
    graph.add_edge("summarizer_agent", "orchestrator")
    graph.add_edge("report_agent", END)

    compiled = graph.compile()
    logger.info("[GraphBuilder] Graph compiled successfully")
    return compiled


# Lazy singleton — only built when first accessed
_research_graph = None


def get_research_graph():
    global _research_graph
    if _research_graph is None:
        _research_graph = build_research_graph()
    return _research_graph


# Keep research_graph as a property-style accessor for backward compatibility
class _GraphProxy:
    def __getattr__(self, name):
        return getattr(get_research_graph(), name)

    async def ainvoke(self, *args, **kwargs):
        return await get_research_graph().ainvoke(*args, **kwargs)

    def invoke(self, *args, **kwargs):
        return get_research_graph().invoke(*args, **kwargs)


research_graph = _GraphProxy()
