import asyncio
import logging
from datetime import UTC, datetime
from functools import wraps

from src.collector.browser import managed_browser

logger = logging.getLogger(__name__)

BASE_URL = "https://portal.gupy.io/my/applications"
LOGIN_URL = "https://login.gupy.io/candidates/signin"


def async_retry(max_retries=1):
    """Decorator that retries an async function up to max_retries times on failure."""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_retries:
                        logger.warning("Retry %d/%d after error: %s", attempt + 1, max_retries, e)
                        await asyncio.sleep(2)
            raise last_exception
        return wrapper
    return decorator


@async_retry(max_retries=1)
async def sync_applications(session_cookie: str, cookie_name: str = "__session") -> list[dict]:
    """Navigate to Gupy's my/applications page and extract application statuses."""
    if not session_cookie:
        logger.warning("No session cookie provided")
        return []

    checked_at = datetime.now(UTC)
    results: list[dict] = []

    async with managed_browser() as (pw, browser, context):
        await context.add_cookies([
            {
                "name": cookie_name,
                "value": session_cookie,
                "domain": ".gupy.io",
                "path": "/",
            }
        ])

        page = await context.new_page()
        logger.info("Loading %s", BASE_URL)
        await page.goto(BASE_URL, wait_until="domcontentloaded", timeout=60_000)
        await page.wait_for_timeout(3_000)

        if LOGIN_URL in page.url:
            logger.warning("Session expired, cannot sync applications")
            return []

        await asyncio.sleep(1)

        cards = await page.query_selector_all('[data-testid="application-card"]')
        if not cards:
            logger.warning("No application cards found (selectors may have changed)")

        for card in cards:
            try:
                job_id_str = await card.get_attribute("data-job-id")
                status_el = await card.query_selector('[data-testid="status-badge"]')
                status = await status_el.inner_text() if status_el else "unknown"
                job_id = int(job_id_str) if job_id_str else None
                if job_id:
                    results.append({
                        "job_id": job_id,
                        "status": status.strip(),
                        "checked_at": checked_at,
                    })
            except Exception:
                logger.warning("Failed to process application card", exc_info=True)

        await asyncio.sleep(1)

    logger.info("Found %d applications", len(results))
    return results
