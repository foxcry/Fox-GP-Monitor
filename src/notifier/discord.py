import asyncio
import logging
from datetime import datetime

import httpx

from src.collector.utils import register_shared_client

logger = logging.getLogger(__name__)

_shared_client: httpx.AsyncClient | None = None


def _get_shared_client() -> httpx.AsyncClient:
    global _shared_client
    if _shared_client is None:
        _shared_client = httpx.AsyncClient(timeout=10)
        register_shared_client(_shared_client)
    return _shared_client


async def send_discord_webhook(webhook_url: str, jobs: list[dict], updated_count: int = 0) -> dict:
    result = {"notified": len(jobs), "updated_count": updated_count, "batches_sent": 0}
    if not webhook_url:
        logger.warning("No webhook URL configured")
        return result
    if not jobs and updated_count == 0:
        logger.debug("No new or updated jobs to send to Discord")
        return result

    embeds = []
    for job in jobs:
        company = job.get("company", "N/A")
        name = job.get("name", "N/A")
        url = job.get("url", "")
        published = job.get("published_date", "")
        if isinstance(published, datetime):
            published = published.strftime("%d/%m/%Y")

        embed = {
            "title": f"{company} — {name}",
            "url": url,
            "color": 0x178BEA,
            "fields": [
                {"name": "Publicada", "value": str(published), "inline": True},
                {"name": "Tipo", "value": "Remoto", "inline": True},
            ],
        }
        embeds.append(embed)

    client = _get_shared_client()

    for i in range(0, len(embeds), 10):
        batch = embeds[i:i + 10]
        payload = {"embeds": batch}
        last_error: Exception | None = None
        for attempt in range(3):
            try:
                r = await client.post(webhook_url, json=payload)
                if r.status_code == 429:
                    retry_after = r.headers.get("Retry-After")
                    wait = float(retry_after) if retry_after else r.json().get("retry_after", 1)
                    logger.warning("Discord rate limited, retrying in %.1fs", wait)
                    await asyncio.sleep(wait)
                    continue
                r.raise_for_status()
                result["batches_sent"] += 1
                break
            except httpx.TimeoutException:
                wait = 2 ** attempt
                logger.warning("Discord timeout (attempt %d), retrying in %ds", attempt + 1, wait)
                await asyncio.sleep(wait)
            except Exception as e:
                last_error = e
                if attempt < 2:
                    wait = 2 ** attempt
                    logger.warning("Discord send failed (attempt %d), retrying in %ds: %s", attempt + 1, wait, e)
                    await asyncio.sleep(wait)
        else:
            logger.error("Failed to send Discord batch after 3 attempts: %s", last_error)

    logger.info("Discord notified: %d batches for %d jobs", result["batches_sent"], len(jobs))
    return result
