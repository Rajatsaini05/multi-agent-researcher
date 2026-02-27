import pytest
from unittest.mock import patch, AsyncMock, MagicMock


class TestResearchGraph:
    """
    Tests for the LangGraph pipeline.
    Mocks all external calls (LLM, tools, ChromaDB) so no API keys needed.
    """

    @pytest.mark.asyncio
    @patch("src.agents.orchestrator.OrchestratorAgent.decide")
    @patch("src.agents.web_search_agent.WebSearchAgent.run")
    @patch("src.agents.report_agent.ReportAgent.run")
    async def test_graph_runs_to_completion(
        self,
        mock_report_run,
        mock_search_run,
        mock_orchestrator_decide,
    ):
        """Graph should complete and return a final report."""
        from src.llm.structured_output import OrchestratorPlan
        from src.graph.builder import build_research_graph

        # Orchestrator routes: search → report → END
        call_count = {"n": 0}

        async def orchestrator_side_effect(**kwargs):
            call_count["n"] += 1
            if call_count["n"] == 1:
                return OrchestratorPlan(
                    next_agent="web_search_agent",
                    reasoning="Need initial data",
                    subtask="Search for AI agents information",
                )
            else:
                return OrchestratorPlan(
                    next_agent="report_agent",
                    reasoning="Enough data gathered",
                    subtask="Compile the final report",
                )

        mock_orchestrator_decide.side_effect = orchestrator_side_effect
        mock_search_run.return_value = {
            "gathered": [{"tool": "web_search", "query": "test", "content": "test content"}],
            "sources": ["https://example.com"],
        }
        mock_report_run.return_value = {
            "topic": "AI agents",
            "executive_summary": "Test summary",
            "sections": [{"title": "Overview", "content": "Test content", "sources": []}],
            "key_findings": ["Finding 1", "Finding 2"],
            "conclusion": "Test conclusion",
            "limitations": "Test limitations",
            "sources_used": ["https://example.com"],
            "generated_at": "2024-01-01T00:00:00",
        }

        graph = build_research_graph()
        initial_state = {
            "job_id": "test-job-graph-001",
            "topic": "AI agents",
            "subtask": "Research AI agents",
            "gathered_content": [],
            "summaries": [],
            "sources": [],
            "research_cycles": 0,
            "agents_called": [],
            "progress_log": [],
            "next_agent": "web_search_agent",
            "should_end": False,
            "final_report": None,
            "error": None,
        }

        result = await graph.ainvoke(initial_state, config={"recursion_limit": 20})

        assert result["final_report"] is not None
        assert result["should_end"] is True
        assert "web_search_agent" in result["agents_called"]
        assert "report_agent" in result["agents_called"]


class TestResearchState:
    def test_state_list_accumulation(self):
        """Verify Annotated lists accumulate correctly."""
        import operator
        from typing import Annotated

        # Simulate LangGraph merge behavior
        state1 = {"agents_called": ["orchestrator"]}
        state2 = {"agents_called": ["web_search_agent"]}

        # LangGraph merges these using operator.add
        merged = operator.add(state1["agents_called"], state2["agents_called"])
        assert merged == ["orchestrator", "web_search_agent"]
