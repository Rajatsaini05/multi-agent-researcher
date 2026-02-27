"""
Report Agent — synthesizes all research into a final structured report.
Pulls everything from ChromaDB (all agents' contributions),
structures it using the FinalReport schema, and validates output quality.
"""

from datetime import datetime
from langchain_core.messages import SystemMessage, HumanMessage
from src.llm.client import get_llm_with_fallback
from src.llm.structured_output import FinalReport
from src.llm.prompts.agents import REPORT_AGENT_SYSTEM_PROMPT
from src.vectordb.retriever import retrieve_all_for_job, retrieve_findings
from src.services.report_service import validate_report
from src.config import logger


class ReportAgent:
    """
    Terminal agent that compiles the final research report.
    Uses all content stored in ChromaDB across all research cycles.
    """

    def __init__(self):
        self.llm = get_llm_with_fallback(temperature=0.3)
        self.structured_llm = self.llm.with_structured_output(FinalReport)

    async def run(
        self,
        job_id: str,
        topic: str,
        summaries: list[dict],
        sources: list[str],
    ) -> dict:
        """
        Generate the final research report.
        Retrieves all stored findings and synthesizes them into a structured report.
        """
        logger.info(f"[ReportAgent] Generating report for: {topic!r}")

        # Get ALL findings stored for this job
        all_findings = retrieve_all_for_job(job_id)

        # Also get semantically relevant findings for the core topic
        relevant_findings = retrieve_findings(job_id=job_id, query=topic, n_results=20)

        # Build the context — combine all_findings + summaries
        findings_text = "\n\n---\n\n".join([
            f"[{f['source'].upper()} | Agent: {f['agent']}]\n{f['content']}"
            for f in all_findings[:25]
        ])

        summaries_text = ""
        for s in summaries:
            if s.get("summary"):
                summaries_text += f"\nSummary (confidence: {s.get('confidence', 0):.0%}):\n"
                summaries_text += s["summary"] + "\n"
                key_points = s.get("key_points", [])
                if key_points:
                    summaries_text += "Key Points:\n"
                    summaries_text += "\n".join(f"- {p}" for p in key_points) + "\n"

        unique_sources = list(set(sources))[:25]

        prompt = f"""
Research Topic: {topic}

PROCESSED SUMMARIES:
{summaries_text or 'No summaries available — use raw findings directly'}

RAW RESEARCH FINDINGS (from all agents):
{findings_text[:8000]}

SOURCES COLLECTED:
{chr(10).join(unique_sources) or 'No external sources recorded'}

Generate a comprehensive research report now.
Current timestamp: {datetime.utcnow().isoformat()}
        """

        try:
            report: FinalReport = await self.structured_llm.ainvoke([
                SystemMessage(content=REPORT_AGENT_SYSTEM_PROMPT),
                HumanMessage(content=prompt),
            ])

            report_dict = report.model_dump()

            # Validate report quality
            is_valid, issues = validate_report(report_dict)
            if not is_valid:
                logger.warning(f"[ReportAgent] Quality issues: {issues}")
                # Don't fail — just log it. Partial reports are better than nothing.

            logger.info(
                f"[ReportAgent] ✓ Report done | "
                f"sections={len(report.sections)} | "
                f"findings={len(report.key_findings)} | "
                f"valid={is_valid}"
            )
            return report_dict

        except Exception as e:
            logger.error(f"[ReportAgent] Failed: {e}")
            # Return a minimal fallback report so the job doesn't completely fail
            return {
                "topic": topic,
                "executive_summary": f"Research on '{topic}' was partially completed.",
                "sections": [
                    {
                        "title": "Available Findings",
                        "content": findings_text[:2000] if findings_text else "No findings available.",
                        "sources": unique_sources[:5],
                    }
                ],
                "key_findings": ["Report generation encountered an error. Raw findings are available above."],
                "conclusion": "This report is incomplete due to a processing error.",
                "limitations": f"Error: {str(e)}",
                "sources_used": unique_sources,
                "generated_at": datetime.utcnow().isoformat(),
            }
