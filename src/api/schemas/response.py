from pydantic import BaseModel, Field
from typing import Literal


class ResearchRequest(BaseModel):
    topic: str = Field(
        ...,
        min_length=5,
        max_length=500,
        description="The research topic to investigate",
        examples=["The impact of large language models on software development"],
    )
    depth: Literal["quick", "standard", "deep"] = Field(
        default="standard",
        description="Research depth: quick (1-2 cycles), standard (3-4), deep (5+)",
    )


class JobCreatedResponse(BaseModel):
    job_id: str
    topic: str
    status: str = "pending"
    message: str = "Research job created. Poll /research/{job_id}/status for progress."
    status_url: str


class ProgressEntry(BaseModel):
    timestamp: str
    message: str
    agent: str | None


class JobStatusResponse(BaseModel):
    job_id: str
    topic: str
    status: str
    created_at: str
    updated_at: str
    current_agent: str | None
    progress_log: list[ProgressEntry]
    error: str | None
    report_path: str | None


class ReportSectionResponse(BaseModel):
    title: str
    content: str
    sources: list[str]


class ResearchReportResponse(BaseModel):
    job_id: str
    topic: str
    status: str
    report: dict | None = None
    message: str | None = None
