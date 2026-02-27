from __future__ import annotations
from fastapi import APIRouter, BackgroundTasks, HTTPException

router = APIRouter(prefix="/research", tags=["Research"])


@router.post("/", status_code=202)
async def create_research_job(topic: str, background_tasks: BackgroundTasks):
    from src.services.research_service import start_research, run_research_pipeline
    from src.config import logger
    logger.info(f"[API] New research request: {topic!r}")
    job_id = await start_research(topic)
    background_tasks.add_task(run_research_pipeline, job_id, topic)
    return {
        "job_id": job_id,
        "topic": topic,
        "status": "pending",
        "message": "Research job created. Poll /research/{job_id}/status for progress.",
        "status_url": f"/research/{job_id}/status",
    }


@router.get("/{job_id}/status")
async def get_job_status(job_id: str):
    from src.utils.job_tracker import get_job
    job = await get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id!r} not found")
    return job


@router.get("/{job_id}/report")
async def get_research_report(job_id: str):
    from src.utils.job_tracker import get_job
    from src.storage.report_store import load_report
    job = await get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id!r} not found")

    if job["status"] == "running":
        return {"job_id": job_id, "topic": job["topic"], "status": "running",
                "message": "Research still in progress."}
    if job["status"] == "failed":
        return {"job_id": job_id, "topic": job["topic"], "status": "failed",
                "message": f"Research failed: {job.get('error', 'Unknown error')}"}
    if job["status"] == "completed" and job.get("report_path"):
        report_data = await load_report(job["report_path"])
        return {"job_id": job_id, "topic": job["topic"], "status": "completed",
                "report": report_data.get("report") if report_data else None}

    return {"job_id": job_id, "topic": job["topic"], "status": job["status"],
            "message": "Report not yet available"}
