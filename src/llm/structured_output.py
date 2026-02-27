from pydantic import BaseModel, Field
from typing import Literal


class OrchestratorPlan(BaseModel):
    """What the orchestrator decides to do next."""
    next_agent: Literal["web_search_agent", "document_agent", "summarizer_agent", "report_agent", "END"]
    reasoning: str = Field(description="Why this agent was chosen")
    subtask: str = Field(description="Specific instruction for the chosen agent")


class SearchQuery(BaseModel):
    """Structured search query from web search agent."""
    query: str
    tool: Literal["web_search", "wikipedia_fetch", "news_fetch"]
    reasoning: str


class SummaryOutput(BaseModel):
    """Output from summarizer agent."""
    summary: str = Field(description="Concise summary of the content")
    key_points: list[str] = Field(description="Bullet-point key facts extracted")
    source: str = Field(description="Where this content came from")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence in the summary quality")


class ReportSection(BaseModel):
    """A single section in the final report."""
    title: str
    content: str
    sources: list[str] = Field(default_factory=list)


class FinalReport(BaseModel):
    """Complete structured research report."""
    topic: str
    executive_summary: str = Field(description="2-3 sentence overview")
    sections: list[ReportSection]
    key_findings: list[str] = Field(description="Top 5-7 key findings")
    conclusion: str
    sources_used: list[str] = Field(default_factory=list)
    limitations: str = Field(description="What this research doesn't cover or limitations")
    generated_at: str = Field(description="ISO timestamp of generation")
