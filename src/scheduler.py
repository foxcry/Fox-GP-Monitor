import asyncio
import logging
import time
from datetime import UTC, datetime
from typing import Any, Dict, List

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncEngine

from src.collector.applications import sync_applications
from src.collector.search import collect_job_details, collect_job_urls
from src.collector.utils import close_shared_clients
from src.database import get_engine, get_session_factory
from src.models import ApplicationLog, Job
from src.notifier.console import notify_new_jobs
from src.notifier.discord import send_discord_webhook

logger = logging.getLogger(__name__)


async def _notify(cfg: Dict[str, Any], new_jobs: List[Dict], inserted: int, updated: int):
    """Dispatch notifications to both console and Discord."""
    notify_jobs = new_jobs if inserted > 0 else []
    if cfg["notifications"]["console"]:
        notify_new_jobs(notify_jobs, updated_count=updated)
    if cfg["notifications"]["discord"] and cfg.get("discord_webhook"):
        await send_discord_webhook(cfg["discord_webhook"], notify_jobs, updated_count=updated)


async def run_collect_jobs(cfg: Dict[str, Any], engine: AsyncEngine):
    """Run a full job collection cycle: search, extract details, upsert into DB.

    Searches for job URLs via Playwright, extracts details via httpx/Playwright,
    upserts into the database, and sends notifications for new jobs.

    Args:
        cfg: Application config dict.
        engine: Async SQLAlchemy engine instance.
    """
    t0 = time.monotonic()
    logger.info("Collecting remote jobs...")

    # TODO: wrap browser usage in try/finally once context manager is available
    urls = await collect_job_urls(cfg)
    if not urls:
        logger.info("No URLs found")
        return

    logger.info("%d URLs found, extracting data...", len(urls))

    request_delay = cfg.get("monitor", {}).get("request_delay", 1.0)
    new_jobs = await collect_job_details(urls, delay=request_delay)
    if not new_jobs:
        logger.info("No data extracted")
        return

    session_factory = get_session_factory(engine)

    job_ids = [jd["id"] for jd in new_jobs if jd.get("id")]
    if not job_ids:
        logger.info("No valid job IDs found")
        return

    inserted = 0
    async with session_factory() as session:
        result = await session.execute(select(Job).where(Job.id.in_(job_ids)))
        existing_map = {j.id: j for j in result.scalars().all()}

        for jd in new_jobs:
            jid = jd.get("id")
            if not jid:
                continue
            existing = existing_map.get(jid)
            if existing:
                existing.name = jd.get("name", existing.name)
                existing.company = jd.get("company", existing.company)
                existing.description = jd.get("description", existing.description)
                existing.workplace_type = jd.get("workplace_type", existing.workplace_type)
                existing.city = jd.get("city", existing.city)
                existing.state = jd.get("state", existing.state)
                existing.job_type = jd.get("job_type", existing.job_type)
                existing.published_date = jd.get("published_date", existing.published_date)
                existing.updated_at = jd.get("updated_at", existing.updated_at)
                existing.raw_json = jd.get("raw_json", existing.raw_json)
            else:
                session.add(Job(**jd))
                inserted += 1
        await session.commit()

    updated = len(new_jobs) - inserted
    elapsed = time.monotonic() - t0
    logger.info(
        "%d new, %d updated in %.1fs", inserted, updated, elapsed,
    )

    await _notify(cfg, new_jobs, inserted, updated)


async def run_sync_applications(cfg: Dict[str, Any], engine: AsyncEngine):
    """Sync application status from Gupy's my/applications page.

    Requires a valid GUPY_SESSION_COOKIE. Updates job records with current
    application status and logs changes to the application_log table.

    Args:
        cfg: Application config dict.
        engine: Async SQLAlchemy engine instance.
    """
    if not cfg["applications"]["sync"]:
        return
    if not cfg.get("gupy_session_cookie"):
        logger.warning("No session cookie configured for syncing applications")
        return

    t0 = time.monotonic()
    logger.info("Syncing applications...")
    # TODO: wrap browser usage in try/finally once context manager is available
    apps = await sync_applications(cfg["gupy_session_cookie"])
    if not apps:
        return

    session_factory = get_session_factory(engine)

    job_ids = [a["job_id"] for a in apps if a.get("job_id")]

    async with session_factory() as session:
        result = await session.execute(select(Job).where(Job.id.in_(job_ids)))
        existing_map = {j.id: j for j in result.scalars().all()}

        for app in apps:
            job = existing_map.get(app["job_id"])
            if job:
                job.inscrito = True
                job.status_candidatura = app["status"]
                job.aplicado_em = datetime.now(UTC)

                session.add(ApplicationLog(
                    job_id=app["job_id"],
                    status=app.get("status"),
                ))

        await session.commit()

    elapsed = time.monotonic() - t0
    logger.info("%d applications synced in %.1fs", len(apps), elapsed)


async def start_monitor(cfg: Dict[str, Any]):
    """Start the APScheduler-based monitoring loop.

    Initializes the database, schedules periodic job collection and application
    syncing, and runs until interrupted.

    Args:
        cfg: Application config dict.
    """
    engine = get_engine(cfg["db_url"])
    async with engine.begin() as conn:
        from src.models import Base
        await conn.run_sync(Base.metadata.create_all)

    scheduler = AsyncIOScheduler()

    interval = cfg["monitor"]["interval_minutes"]

    async def job_collect():
        await run_collect_jobs(cfg, engine)

    async def job_apps():
        await run_sync_applications(cfg, engine)

    scheduler.add_job(job_collect, "interval", minutes=interval)

    if cfg["applications"]["sync"]:
        apps_interval = cfg["applications"]["interval_minutes"]
        scheduler.add_job(job_apps, "interval", minutes=apps_interval)

    logger.info("Monitor started every %d minute(s)", interval)
    try:
        scheduler.start()
        await asyncio.Event().wait()
    except (KeyboardInterrupt, asyncio.CancelledError):
        logger.info("Shutting down...")
        scheduler.shutdown()
    finally:
        await close_shared_clients()
        await engine.dispose()
