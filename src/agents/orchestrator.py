"""
Orchestrator Agent — the supervisor that routes tasks to specialized agents.

This is a standalone class version of the orchestrator logic.
The actual LangGraph node is in graph/nodes.py and calls these methods.
Having this as a class makes it easier to test and extend.
"""

from langchain_core.messages import SystemMessage, HumanMessage
from src.llm.client import get_llm_with_fallback
from src.llm.structured_output import OrchestratorPlan
from src.llm.prompts.agents import ORCHESTRATOR_SYSTEM_PROMPT
from src.config import settings, logger


class OrchestratorAgent:
    """
    Supervisor agent that decides which sub-agent to run next.
    Uses structured output to make routing decisions reliably.
    """

    def __init__(self):
        self.llm = get_llm_with_fallback(temperature=0.0)
        self.structured_llm = self.llm.with_structured_output(OrchestratorPlan)

    async def decide(
        self,
        topic: str,
        research_cycles: int,
        agents_called: list[str],
        summaries_count: int,
        gathered_count: int,
        progress_log: list[str],
    ) -> OrchestratorPlan:
        """
        Make a routing decision based on current research state.
        Returns an OrchestratorPlan with next_agent and subtask.
        """
        context = f"""
Research Topic: {topic}
Research Cycles Completed: {research_cycles}
Max Allowed Cycles: {settings.max_agent_iterations}
Agents Called So Far: {', '.join(agents_called) or 'None'}
Summaries Available: {summaries_count}
Gathered Content Pieces: {gathered_count}

Recent Progress:
{chr(10).join(progress_log[-5:]) or 'No progress yet'}

Decision rules:
- Cycles 0-1: Always use web_search_agent to gather initial data
- Cycle 2: Use summarizer_agent to process what was gathered
- Cycle 3+: More web search if gaps exist, else report_agent
- If summaries exist AND cycles >= 3: route to report_agent
- If cycles >= {settings.max_agent_iterations}: ALWAYS route to report_agent
        """

        try:
            plan = await self.structured_llm.ainvoke([
                SystemMessage(content=ORCHESTRATOR_SYSTEM_PROMPT),
                HumanMessage(content=context),
            ])
            logger.info(f"[Orchestrator] Decision: {plan.next_agent} | {plan.reasoning[:80]}")
            return plan

        except Exception as e:
            logger.error(f"[Orchestrator] Decision failed, defaulting to report: {e}")
            return OrchestratorPlan(
                next_agent="report_agent",
                reasoning="Fallback due to orchestrator error",
                subtask="Compile report from all available research",
            )
