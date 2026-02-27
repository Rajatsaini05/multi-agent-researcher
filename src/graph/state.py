from typing import Annotated, TypedDict
import operator


class ResearchState(TypedDict):
    """
    Shared state that flows through all nodes in the LangGraph.

    This is the single source of truth for the entire pipeline.
    Every agent reads from and writes to this state.

    Key design decision: we use Annotated[list, operator.add] for
    lists that accumulate over time — LangGraph merges them automatically
    rather than replacing them, which prevents data loss between nodes.
    """

    # Core research context
    job_id: str                                           # Unique job identifier
    topic: str                                            # Original research topic
    subtask: str                                          # Current subtask from orchestrator

    # Accumulated research data
    gathered_content: Annotated[list[dict], operator.add]  # Raw content from all agents
    summaries: Annotated[list[dict], operator.add]          # Processed summaries
    sources: Annotated[list[str], operator.add]             # All URLs/sources found

    # Progress tracking
    research_cycles: int                                  # How many search rounds done
    agents_called: Annotated[list[str], operator.add]     # History of which agents ran
    progress_log: Annotated[list[str], operator.add]      # Human-readable progress messages

    # Control flow
    next_agent: str                                       # Orchestrator's routing decision
    should_end: bool                                      # Terminal condition flag

    # Output
    final_report: dict | None                             # Completed report (populated at end)
    error: str | None                                     # Error message if pipeline fails
