import csv
import io
import logging
import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlalchemy import func, select
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request as StarletteRequest
from starlette.responses import Response as StarletteResponse

from src.config import load_config
from src.collector.utils import close_shared_clients
from src.database import get_engine, get_session_factory
from src.models import Job

logger = logging.getLogger(__name__)

cfg = load_config()

_engine = None
_session_factory = None


def _ensure_engine():
    global _engine, _session_factory
    if _engine is None:
        _engine = get_engine(cfg["db_url"])
        _session_factory = get_session_factory(_engine)


@asynccontextmanager
async def lazy_session() -> AsyncIterator:
    _ensure_engine()
    async with _session_factory() as session:
        yield session


rate_limit_enabled = os.getenv("RATE_LIMIT_ENABLED", "true").lower() == "true"

limiter = Limiter(key_func=get_remote_address)


def _limit(limit_str: str):
    if rate_limit_enabled:
        return limiter.limit(limit_str)
    return lambda f: f


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await close_shared_clients()
    if _engine is not None:
        await _engine.dispose()


app = FastAPI(title="Fox-GP-Monitor API", lifespan=lifespan)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

cors_origins = cfg["cors_origins"]

if cors_origins == "*":
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )
else:
    cors_origins_list = [o.strip() for o in cors_origins.split(",")]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self, request: StarletteRequest, call_next: RequestResponseEndpoint
    ) -> StarletteResponse:
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=(), interest-cohort=()"
        )
        return response


app.add_middleware(SecurityHeadersMiddleware)


@app.get("/health")
async def health():
    """Health check endpoint for Docker container probes."""
    try:
        async with lazy_session() as s:
            await s.execute(select(1))
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        return JSONResponse({"status": "error", "database": str(e)}, status_code=503)


@app.get("/api/health")
async def api_health():
    """API health check endpoint."""
    try:
        async with lazy_session() as s:
            await s.execute(select(1))
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        return JSONResponse({"status": "error", "database": str(e)}, status_code=503)


@app.get("/api/jobs")
@_limit("60/minute")
async def list_jobs(
    request: Request,
    novas: bool = Query(False),
    visualizadas: bool = Query(False),
    inscritas: bool = Query(False),
    limit: int = Query(50),
    offset: int = Query(0),
    search: str | None = Query(None),
    brief: bool = Query(False),
):
    """List stored jobs with optional filters.

    Supports filtering by viewed status, applied status, and text search
    across job name and company name.
    """
    q = select(Job).order_by(Job.published_date.desc().nullslast())

    if novas:
        q = q.where(~Job.visualizada)
    if visualizadas:
        q = q.where(Job.visualizada)
    if inscritas:
        q = q.where(Job.inscrito)
    if search:
        search_term = f"%{search}%"
        q = q.where(
            Job.name.ilike(search_term) | Job.company.ilike(search_term)
        )

    total_q = select(func.count()).select_from(q.subquery())
    q = q.limit(limit).offset(offset)

    async with lazy_session() as session:
        jobs_result = await session.execute(q)
        jobs = jobs_result.scalars().all()
        total_result = await session.execute(total_q)
        total = total_result.scalar()

    return {
        "jobs": [j.to_dict(include_raw_json=not brief) for j in jobs],
        "total": total,
        "offset": offset,
    }


@app.get("/api/stats")
@_limit("60/minute")
async def get_stats(request: Request):
    """Return aggregate statistics for all stored jobs.

    Returns counts for total, new (unviewed), viewed, and applied jobs.
    """
    async with lazy_session() as session:
        total_q = select(
            func.count().label("total"),
            func.count().filter(~Job.visualizada).label("novas"),
            func.count().filter(Job.visualizada).label("visualizadas"),
            func.count().filter(Job.inscrito).label("inscritas"),
        ).select_from(Job)
        row = (await session.execute(total_q)).one()

    return {
        "total": row.total,
        "novas": row.novas,
        "visualizadas": row.visualizadas,
        "inscritas": row.inscritas,
    }


class BulkViewRequest(BaseModel):
    ids: list[int] = Field(..., min_length=1, max_length=1000)


@app.post("/api/jobs/bulk/view")
@_limit("60/minute")
async def bulk_mark_viewed(request: Request, req: BulkViewRequest):
    """Mark multiple jobs as viewed in a single request."""
    if not req.ids:
        return {"success": True, "updated": 0}
    async with lazy_session() as session:
        result = await session.execute(select(Job).where(Job.id.in_(req.ids)))
        jobs = result.scalars().all()
        for job in jobs:
            job.visualizada = True
        await session.commit()
    return {"success": True, "updated": len(jobs)}


@app.get("/api/jobs/{job_id}")
@_limit("60/minute")
async def get_job(request: Request, job_id: int):
    """Get detailed information for a single job by its ID."""
    async with lazy_session() as session:
        result = await session.execute(select(Job).where(Job.id == job_id))
        job = result.scalar_one_or_none()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    data = job.to_dict(include_raw_json=True)
    return data


@app.post("/api/jobs/{job_id}/view")
@_limit("60/minute")
async def mark_viewed(request: Request, job_id: int):
    """Mark a single job as viewed."""
    async with lazy_session() as session:
        result = await session.execute(select(Job).where(Job.id == job_id))
        job = result.scalar_one_or_none()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        job.visualizada = True
        await session.commit()
    return {"success": True}


@app.post("/api/jobs/{job_id}/apply")
@_limit("60/minute")
async def mark_applied(request: Request, job_id: int):
    """Mark a single job as applied (inscrito)."""
    async with lazy_session() as session:
        result = await session.execute(select(Job).where(Job.id == job_id))
        job = result.scalar_one_or_none()
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        job.inscrito = True
        job.aplicado_em = datetime.now(UTC)
        await session.commit()
    return {"success": True}


@app.post("/api/collect")
@_limit("5/minute")
async def trigger_collect(request: Request):
    """Trigger an immediate job collection cycle."""
    from src.scheduler import run_collect_jobs

    _ensure_engine()
    await run_collect_jobs(cfg, _engine)
    return {"success": True}


@app.get("/api/jobs/export")
@_limit("5/minute")
async def export_jobs(
    request: Request,
    format: str = Query("json"),
):
    """Export all jobs as CSV or JSON file download."""
    async with lazy_session() as session:
        result = await session.execute(select(Job).order_by(Job.published_date.desc().nullslast()))
        jobs = result.scalars().all()

    data = [job.to_dict(include_raw_json=True) for job in jobs]

    if format == "csv":
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=data[0].keys() if data else [])
        writer.writeheader()
        writer.writerows(data)
        output.seek(0)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=jobs.csv"},
        )

    return JSONResponse(
        content=data,
        headers={"Content-Disposition": "attachment; filename=jobs.json"},
    )


static_dir = Path(os.getenv("STATIC_DIR", "fox-gp-monitor-ui/dist/fox-gp-monitor-ui/browser"))
if static_dir.is_dir():
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="ui")
