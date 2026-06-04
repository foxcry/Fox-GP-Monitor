import asyncio
import json
import logging
import re
import time
from datetime import datetime

import httpx
from playwright.async_api import Page
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

logger = logging.getLogger(__name__)

SCRIPT_RE = re.compile(
    r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',
    re.DOTALL,
)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
}

_shared_client: httpx.AsyncClient | None = None


def _get_shared_client() -> httpx.AsyncClient:
    global _shared_client
    if _shared_client is None:
        _shared_client = httpx.AsyncClient(timeout=30, headers=HEADERS, follow_redirects=True)
    return _shared_client


def _parse_date(val) -> datetime | None:
    if isinstance(val, datetime):
        return val
    if isinstance(val, str):
        try:
            return datetime.fromisoformat(val.replace("Z", "+00:00"))
        except (ValueError, TypeError):
            return None
    return None


def _normalize_job(job: dict, url: str, *, raw_json: dict | None = None) -> dict:
    career_page = job.get("careerPage") or {}
    published = _parse_date(job.get("publishedAt")) or _parse_date(job.get("publishedDate"))
    updated = _parse_date(job.get("updatedAt"))
    return {
        "id": job.get("id"),
        "name": job.get("name", ""),
        "company": career_page.get("name", ""),
        "description": job.get("description", ""),
        "workplace_type": job.get("workplaceType", ""),
        "city": job.get("addressCity", "") or job.get("address", {}).get("city", ""),
        "state": job.get("addressStateShortName", "") or job.get("addressState", "") or job.get("address", {}).get("stateShortName", ""),
        "job_type": job.get("type", "") or job.get("jobType", ""),
        "published_date": published,
        "updated_at": updated,
        "url": url,
        "raw_json": raw_json if raw_json is not None else job,
    }


def _extract_id_from_url(url: str) -> int | None:
    m = re.search(r"/jobs?/(\d{5,})", url)
    if m:
        return int(m.group(1))
    return None


async def _safe_extract_text(page: Page, selector: str, attr: str | None = None) -> str:
    try:
        if attr:
            val = await page.get_attribute(selector, attr)
            return val.strip() if val else ""
        el = await page.query_selector(selector)
        if el is None:
            return ""
        return (await el.inner_text()).strip()
    except Exception:
        logger.warning("Failed to extract text for '%s'", selector, exc_info=True)
        return ""


@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10),
    retry=retry_if_exception_type((httpx.RequestError, httpx.HTTPStatusError)),
)
async def _fetch_page_html(url: str, timeout: int = 30) -> str:
    async with httpx.AsyncClient(timeout=timeout, headers=HEADERS, follow_redirects=True) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.text


async def _extract_via_httpx(url: str, timeout: int = 30) -> dict | None:
    try:
        client = _get_shared_client()
        resp = await client.get(url)
        resp.raise_for_status()
        html = resp.text
    except Exception:
        logger.exception("Failed to fetch/extract %s via httpx", url)
        return None

    m = SCRIPT_RE.search(html)
    if not m:
        return None

    try:
        next_data = json.loads(m.group(1))
        job = next_data.get("props", {}).get("pageProps", {}).get("job")
        if job and job.get("id"):
            return _normalize_job(job, url, raw_json=next_data)
        return None
    except (json.JSONDecodeError, KeyError, TypeError):
        logger.exception("Failed to parse __NEXT_DATA__ for %s", url)
        return None


async def extract_job_via_httpx(url: str) -> dict | None:
    return await _extract_via_httpx(url)


async def extract_job_via_playwright(page: Page, url: str) -> dict | None:
    t0 = time.monotonic()
    await page.goto(url, wait_until="domcontentloaded", timeout=60_000)
    logger.debug("Page loaded in %.1fs", time.monotonic() - t0)

    try:
        await page.wait_for_selector('[data-testid="job-title"]', timeout=15_000)
    except Exception:
        logger.warning("Job title selector not found for %s", url, exc_info=True)

    job_data: dict = {}
    job_data["id"] = _extract_id_from_url(url)
    job_data["name"] = await _safe_extract_text(page, '[data-testid="job-title"], h1')

    company_text = await _safe_extract_text(
        page, '[data-testid="company-name"], [class*="company"]',
    )
    job_data["company"] = company_text

    desc = await _safe_extract_text(page, '[data-testid="job-description"]')
    job_data["description"] = desc

    workplace_text = await _safe_extract_text(page, '[data-testid="workplace-type"]')
    job_data["workplace_type"] = workplace_text

    loc_text = await _safe_extract_text(page, '[data-testid="job-location"]')
    if loc_text:
        parts = loc_text.split(" - ")
        job_data["city"] = parts[0].strip()
        job_data["state"] = parts[1].strip() if len(parts) > 1 else ""
    else:
        job_data["city"] = ""
        job_data["state"] = ""

    job_type_text = await _safe_extract_text(page, '[data-testid="job-type"]')
    job_data["job_type"] = job_type_text

    published_date: datetime | None = None
    updated_at: datetime | None = None

    published_dt = await _safe_extract_text(page, '[data-testid="published-date"]', attr="datetime")
    if published_dt:
        published_date = _parse_date(published_dt)
    if not published_date:
        published_text = await _safe_extract_text(page, '[data-testid="published-date"]')
        if published_text:
            published_date = _parse_date(published_text)

    updated_dt = await _safe_extract_text(page, '[data-testid="updated-at"]', attr="datetime")
    if updated_dt:
        updated_at = _parse_date(updated_dt)
    if not updated_at:
        updated_text = await _safe_extract_text(page, '[data-testid="updated-at"]')
        if updated_text:
            updated_at = _parse_date(updated_text)

    if not published_date or not updated_at:
        try:
            next_data_raw = await page.evaluate(
                """() => {
                    const el = document.getElementById('__NEXT_DATA__');
                    return el ? el.textContent : null;
                }"""
            )
            if next_data_raw:
                next_data = json.loads(next_data_raw)
                job_from_next = (
                    next_data.get("props", {}).get("pageProps", {}).get("job") or {}
                )
                if not published_date:
                    published_date = _parse_date(job_from_next.get("publishedDate"))
                if not updated_at:
                    updated_at = _parse_date(job_from_next.get("updatedAt"))
        except Exception:
            logger.warning("Failed to extract dates from __NEXT_DATA__ for %s", url, exc_info=True)

    if not published_date:
        time_text = await _safe_extract_text(page, "time[datetime]", attr="datetime")
        if time_text:
            published_date = _parse_date(time_text)

    raw_json: dict | None = None
    try:
        next_data_raw = await page.evaluate(
            """() => {
                const el = document.getElementById('__NEXT_DATA__');
                return el ? el.textContent : null;
            }"""
        )
        if next_data_raw:
            raw_json = json.loads(next_data_raw)
    except Exception:
        logger.warning("Failed to extract __NEXT_DATA__ raw json for %s", url, exc_info=True)

    job_data["url"] = url
    job_data["published_date"] = published_date
    job_data["updated_at"] = updated_at
    job_data["raw_json"] = raw_json if raw_json is not None else dict(job_data)

    if not job_data.get("id"):
        return None

    logger.debug("Extracted job %s in %.1fs", url, time.monotonic() - t0)
    return job_data


async def extract_job_details(
    urls: list[str],
    batch_size: int = 5,
    page: Page | None = None,
) -> list[dict | None]:
    t0 = time.monotonic()
    results: list[dict | None] = [None] * len(urls)

    for i in range(0, len(urls), batch_size):
        batch = urls[i : i + batch_size]
        batch_results = await asyncio.gather(
            *(extract_job_via_httpx(url) for url in batch),
            return_exceptions=True,
        )
        for j, result in enumerate(batch_results):
            if not isinstance(result, Exception) and result is not None:
                results[i + j] = result

    if page is not None:
        failed_indices = [
            idx for idx, r in enumerate(results) if r is None
        ]
        for idx in failed_indices:
            result = await extract_job_via_playwright(page, urls[idx])
            results[idx] = result

    elapsed = time.monotonic() - t0
    logger.debug("extract_job_details completed in %.1fs", elapsed)
    return results
