import pytest
from httpx import ASGITransport, AsyncClient
from datetime import datetime, timezone

from src.web.app import app
from src.models import Job


@pytest.mark.asyncio
async def test_list_jobs_empty():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/jobs")
        assert response.status_code == 200
        data = response.json()
        assert "jobs" in data
        assert "total" in data


@pytest.mark.anyio
async def test_stats():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "novas" in data
        assert "visualizadas" in data
        assert "inscritas" in data
