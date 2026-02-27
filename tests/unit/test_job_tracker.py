import pytest
import json
from unittest.mock import AsyncMock, patch, MagicMock
from src.utils.job_tracker import JobStatus, create_job, update_job_status, get_job


class TestJobTracker:
    @pytest.mark.asyncio
    @patch("src.utils.job_tracker.get_redis")
    async def test_create_job(self, mock_get_redis):
        """create_job should store job data in Redis."""
        mock_redis = AsyncMock()
        mock_get_redis.return_value = mock_redis

        await create_job("test-job-123", "AI research topic")

        mock_redis.setex.assert_called_once()
        call_args = mock_redis.setex.call_args
        assert "job:test-job-123" in call_args[0]

        stored_data = json.loads(call_args[0][2])
        assert stored_data["job_id"] == "test-job-123"
        assert stored_data["topic"] == "AI research topic"
        assert stored_data["status"] == JobStatus.PENDING

    @pytest.mark.asyncio
    @patch("src.utils.job_tracker.get_redis")
    async def test_update_job_status(self, mock_get_redis):
        """update_job_status should update the status field in Redis."""
        existing_job = json.dumps({
            "job_id": "test-job-456",
            "topic": "test topic",
            "status": "pending",
            "created_at": "2024-01-01T00:00:00",
            "updated_at": "2024-01-01T00:00:00",
            "current_agent": None,
            "progress_log": [],
            "error": None,
            "report_path": None,
        })

        mock_redis = AsyncMock()
        mock_redis.get.return_value = existing_job
        mock_get_redis.return_value = mock_redis

        await update_job_status(
            "test-job-456",
            JobStatus.RUNNING,
            current_agent="web_search_agent",
            progress_message="Searching the web",
        )

        mock_redis.setex.assert_called_once()
        stored = json.loads(mock_redis.setex.call_args[0][2])
        assert stored["status"] == JobStatus.RUNNING
        assert stored["current_agent"] == "web_search_agent"
        assert len(stored["progress_log"]) == 1

    @pytest.mark.asyncio
    @patch("src.utils.job_tracker.get_redis")
    async def test_get_job_not_found(self, mock_get_redis):
        """get_job should return None for non-existent job."""
        mock_redis = AsyncMock()
        mock_redis.get.return_value = None
        mock_get_redis.return_value = mock_redis

        result = await get_job("nonexistent-job")
        assert result is None
