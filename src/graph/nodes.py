from __future__ import annotations
from src.graph.state import ResearchState
from src.config import logger


async def orchestrator_node(state: ResearchState) -> dict:
    from src.agents.orchestrator import OrchestratorAgent
    agent = OrchestratorAgent()
    plan = await agent.decide(
        topic=state["topic"],
        research_cycles=state["research_cycles"],
        agents_called=state.get("agents_called", []),
        summaries_count=len(state.get("summaries", [])),
        gathered_count=len(state.get("gathered_content", [])),
        progress_log=state.get("progress_log", []),
    )
    return {
        "next_agent": plan.next_agent,
        "subtask": plan.subtask,
        "agents_called": ["orchestrator"],
        "progress_log": [f"Orchestrator -> {plan.next_agent}: {plan.reasoning}"],
        "should_end": plan.next_agent == "END",
    }


async def web_search_agent_node(state: ResearchState) -> dict:
    from src.agents.web_search_agent import WebSearchAgent
    agent = WebSearchAgent()
    result = await agent.run(
        job_id=state["job_id"],
        topic=state["topic"],
        subtask=state["subtask"],
    )
    return {
        "gathered_content": result["gathered"],
        "sources": result["sources"],
        "research_cycles": state["research_cycles"] + 1,
        "agents_called": ["web_search_agent"],
        "progress_log": [f"Web search: {len(result['gathered'])} results | {len(result['sources'])} sources"],
    }


async def summarizer_agent_node(state: ResearchState) -> dict:
    from src.agents.summarizer_agent import SummarizerAgent
    agent = SummarizerAgent()
    summary = await agent.run(
        job_id=state["job_id"],
        topic=state["topic"],
        raw_content_fallback=state.get("gathered_content"),
    )
    return {
        "summaries": [summary],
        "agents_called": ["summarizer_agent"],
        "progress_log": [f"Summarization complete (confidence: {summary.get('confidence', 0):.0%})"],
    }


async def report_agent_node(state: ResearchState) -> dict:
    from src.agents.report_agent import ReportAgent
    agent = ReportAgent()
    report = await agent.run(
        job_id=state["job_id"],
        topic=state["topic"],
        summaries=state.get("summaries", []),
        sources=state.get("sources", []),
    )
    return {
        "final_report": report,
        "should_end": True,
        "agents_called": ["report_agent"],
        "progress_log": [f"Final report generated: {len(report.get('sections', []))} sections"],
    }
