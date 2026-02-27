from src.graph.state import ResearchState
from src.config import settings, logger


def route_from_orchestrator(state: ResearchState) -> str:
    """
    Conditional edge from orchestrator — decides which node to visit next.
    This is the core routing logic of the entire graph.
    """
    if state.get("should_end"):
        logger.info("[Router] Terminal condition met → END")
        return "END"

    if state.get("error") and state["research_cycles"] > 2:
        logger.warning(f"[Router] Error state + cycles > 2 → forcing report_agent")
        return "report_agent"

    # Safety valve: force report generation if we've iterated too long
    if state["research_cycles"] >= settings.max_agent_iterations:
        logger.warning(f"[Router] Max iterations reached ({settings.max_agent_iterations}) → report_agent")
        return "report_agent"

    next_agent = state.get("next_agent", "web_search_agent")
    logger.info(f"[Router] Routing to: {next_agent}")
    return next_agent


def should_continue_research(state: ResearchState) -> str:
    """
    After web_search_agent or summarizer_agent runs,
    decide if we go back to orchestrator or end.
    """
    if state.get("should_end"):
        return "END"
    return "orchestrator"
