from pydantic import BaseModel, Field
from typing import Literal


class ResearchRequest(BaseModel):
    """Request body for creating a new research job."""

    topic: str = Field(
        ...,
        min_length=5,
        max_length=500,
        description="The research topic to investigate",
        examples=["The impact of large language models on software development in 2024"],
    )
    depth: Literal["quick", "standard", "deep"] = Field(
        default="standard",
        description=(
            "Research depth:\n"
            "- quick: 1-2 agent cycles, fast results\n"
            "- standard: 3-4 cycles, balanced\n"
            "- deep: 5+ cycles, comprehensive"
        ),
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "topic": "How RAG improves LLM accuracy in enterprise applications",
                    "depth": "standard",
                }
            ]
        }
    }
