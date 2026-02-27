"""
UI utilities — all API calls from the Streamlit frontend live here.
Keeps app.py clean and makes it easy to change the API URL in one place.
"""

import os
import requests
from typing import Optional

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")
TIMEOUT = 10


def start_research(topic: str) -> dict:
    """POST /research/ — create a new research job."""
    resp = requests.post(
        f"{API_BASE}/research/",
        params={"topic": topic},
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()


def get_job_status(job_id: str) -> dict:
    """GET /research/{job_id}/status — poll job progress."""
    resp = requests.get(
        f"{API_BASE}/research/{job_id}/status",
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()


def get_report(job_id: str) -> dict:
    """GET /research/{job_id}/report — retrieve completed report."""
    resp = requests.get(
        f"{API_BASE}/research/{job_id}/report",
        timeout=TIMEOUT,
    )
    resp.raise_for_status()
    return resp.json()


def check_health() -> dict:
    """GET /health — check if the API is running."""
    try:
        resp = requests.get(f"{API_BASE}/health", timeout=5)
        return resp.json()
    except Exception:
        return {"status": "unreachable"}
