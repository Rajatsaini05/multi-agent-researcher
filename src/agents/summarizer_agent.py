"""
Summarizer Agent — condenses and structures raw research content.
Uses ChromaDB retrieval (BERT embeddings) to get the most relevant findings,
then uses the LLM to produce clean, structured summaries.
"""

from langchain_core.messages import SystemMessage, HumanMessage
from src.llm.client import get_llm_with_fallback
from src.llm.structured_output import SummaryOutput
from src.llm.prompts.agents import SUMMARIZER_AGENT_SYSTEM_PROMPT
from src.vectordb.retriever import retrieve_findings
from src.vectordb.store import store_findings
from src.config import logger


class SummarizerAgent:
    """
    Processes raw gathered content into structured summaries.
    This is the quality gate — it turns noisy scraped data into
    clean, citable information the report agent can use directly.
    """

    def __init__(self):
        self.llm = get_llm_with_fallback(temperature=0.2)
        self.structured_llm = self.llm.with_structured_output(SummaryOutput)

    async def run(
        self,
        job_id: str,
        topic: str,
        raw_content_fallback: list[dict] | None = None,
    ) -> dict:
        """
        Summarize all research gathered so far for this job.
        Pulls from ChromaDB via semantic search first,
        falls back to raw content from state if DB is empty.
        """
        logger.info(f"[SummarizerAgent] Summarizing research for job: {job_id}")

        # Pull most relevant content from vector DB
        relevant = retrieve_findings(job_id=job_id, query=topic, n_results=15)

        if relevant:
            content_text = "\n\n---\n\n".join([
                f"[Source: {f['source']}]\n{f['content']}"
                for f in relevant
            ])
        elif raw_content_fallback:
            logger.warning("[SummarizerAgent] No vector DB content, using state fallback")
            content_text = "\n\n---\n\n".join([
                c.get("content", "") for c in raw_content_fallback
            ])
        else:
            logger.warning("[SummarizerAgent] No content to summarize")
            return {
                "summary": "No content available to summarize yet.",
                "key_points": [],
                "source": "summarizer",
                "confidence": 0.0,
            }

        prompt = f"""
Research Topic: {topic}

Content to summarize (from multiple sources):
{content_text[:6000]}

Produce a comprehensive summary following the SummaryOutput schema.
Identify the most important facts, note any contradictions between sources,
and rate your confidence in the summary quality (0.0 = poor, 1.0 = excellent).
        """

        try:
            summary: SummaryOutput = await self.structured_llm.ainvoke([
                SystemMessage(content=SUMMARIZER_AGENT_SYSTEM_PROMPT),
                HumanMessage(content=prompt),
            ])

            summary_dict = summary.model_dump()

            # Store the summary back in ChromaDB so the report agent can retrieve it
            summary_content = summary.summary + "\nKey Points:\n" + "\n".join(
                f"- {p}" for p in summary.key_points
            )
            store_findings(
                job_id=job_id,
                content=summary_content,
                source="summarizer_output",
                agent="summarizer_agent",
            )

            logger.info(
                f"[SummarizerAgent] Done | confidence={summary.confidence:.0%} | "
                f"key_points={len(summary.key_points)}"
            )
            return summary_dict

        except Exception as e:
            logger.error(f"[SummarizerAgent] Failed: {e}")
            return {
                "summary": "Summarization encountered an error.",
                "key_points": [],
                "source": "summarizer",
                "confidence": 0.0,
                "error": str(e),
            }
