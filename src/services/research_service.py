from __future__ import annotations
import uuid
from src.config import logger


async def start_research(topic: str) -> str:
    from src.utils.job_tracker import create_job
    job_id = str(uuid.uuid4())
    await create_job(job_id, topic)
    logger.info(f"[ResearchService] Starting | job_id={job_id} | topic={topic!r}")
    return job_id


async def run_research_pipeline(job_id: str, topic: str) -> dict:
    from src.graph.builder import get_research_graph
    from src.graph.state import ResearchState
    from src.storage.report_store import save_report
    from src.utils.job_tracker import update_job_status, JobStatus

    logger.info(f"[ResearchService] Pipeline started | job_id={job_id}")
    await update_job_status(job_id, JobStatus.RUNNING, progress_message=f"Starting research on: {topic}")

    initial_state: ResearchState = {
        "job_id": job_id,
        "topic": topic,
        "subtask": f"Research everything about: {topic}",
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

    try:
        graph = get_research_graph()
        final_state = await graph.ainvoke(initial_state, config={"recursion_limit": 50})

        if final_state.get("final_report"):
            report_path = await save_report(job_id, topic, final_state["final_report"])
            await update_job_status(job_id, JobStatus.COMPLETED,
                                    progress_message="Research complete", report_path=report_path)
            logger.info(f"[ResearchService] Completed | job_id={job_id}")
            return final_state["final_report"]
        else:
            error_msg = final_state.get("error", "No report generated")
            await update_job_status(job_id, JobStatus.FAILED, error=error_msg)
            return {"error": error_msg}

    except Exception as e:
        logger.error(f"[ResearchService] Failed | job_id={job_id} | {e}")
        await update_job_status(job_id, JobStatus.FAILED, error=str(e))
        raise
