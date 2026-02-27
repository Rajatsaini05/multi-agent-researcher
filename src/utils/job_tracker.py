import json
import redis.asyncio as aioredis
from datetime import datetime
from enum import Enum
from src.config import settings, logger


class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


async def get_redis() -> aioredis.Redis:
    return await aioredis.from_url(settings.redis_url, decode_responses=True)


async def create_job(job_id: str, topic: str) -> None:
    """Initialize a new research job in Redis."""
    r = await get_redis()
    job_data = {
        "job_id": job_id,
        "topic": topic,
        "status": JobStatus.PENDING,
        "created_at": datetime.utcnow().isoformat(),
        "updated_at": datetime.utcnow().isoformat(),
        "current_agent": None,
        "progress_log": [],
        "error": None,
        "report_path": None,
    }
    await r.setex(
        f"job:{job_id}",
        settings.redis_job_ttl,
        json.dumps(job_data),
    )
    logger.info(f"[JobTracker] Created job: {job_id}")


async def update_job_status(
    job_id: str,
    status: JobStatus,
    current_agent: str | None = None,
    progress_message: str | None = None,
    error: str | None = None,
    report_path: str | None = None,
) -> None:
    """Update job status and progress."""
    r = await get_redis()
    raw = await r.get(f"job:{job_id}")
    if not raw:
        logger.warning(f"[JobTracker] Job not found: {job_id}")
        return

    job_data = json.loads(raw)
    job_data["status"] = status
    job_data["updated_at"] = datetime.utcnow().isoformat()

    if current_agent:
        job_data["current_agent"] = current_agent
    if progress_message:
        job_data["progress_log"].append({
            "timestamp": datetime.utcnow().isoformat(),
            "message": progress_message,
            "agent": current_agent,
        })
    if error:
        job_data["error"] = error
    if report_path:
        job_data["report_path"] = report_path

    await r.setex(
        f"job:{job_id}",
        settings.redis_job_ttl,
        json.dumps(job_data),
    )
    logger.info(f"[JobTracker] Updated job {job_id}: status={status}")


async def get_job(job_id: str) -> dict | None:
    """Retrieve job data by ID."""
    r = await get_redis()
    raw = await r.get(f"job:{job_id}")
    if not raw:
        return None
    return json.loads(raw)
