from fastapi import APIRouter
import redis.asyncio as aioredis
from src.config import settings

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check():
    """System health check — verifies Redis connectivity."""
    redis_ok = False
    try:
        r = await aioredis.from_url(settings.redis_url)
        await r.ping()
        redis_ok = True
        await r.aclose()
    except Exception:
        pass

    return {
        "status": "healthy" if redis_ok else "degraded",
        "redis": "connected" if redis_ok else "disconnected",
        "version": "1.0.0",
    }
