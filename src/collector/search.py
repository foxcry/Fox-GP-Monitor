import asyncio
import logging
import time

from playwright.async_api import Browser, BrowserContext, Page

from src.collector.browser import managed_browser
from src.collector.job_detail import extract_job_details, extract_job_via_playwright

logger = logging.getLogger(__name__)


async def _safe_extract_text(page: Page, selector: str, attr: str | None = None) -> str:
    try:
        if attr:
            return await page.get_attribute(selector, attr) or ""
        el = await page.query_selector(selector)
        if el is None:
            return ""
        return (await el.inner_text()).strip()
    except Exception:
        logger.exception("Failed to extract text for selector '%s'", selector)
        return ""


def _build_url(cfg: dict) -> str:
    """Build the Gupy job search URL from configuration filters.

    Args:
        cfg: Application config dict with a "filter" key containing
             workplace_types, sort_by, search_term, state, city.

    Returns:
        Fully qualified Gupy search URL.
    """
    f = cfg["filter"]
    workplace = "&workplaceTypes[]=".join(f["workplace_types"])
    url = f"https://portal.gupy.io/job-search/sortBy={f['sort_by']}&workplaceTypes[]={workplace}"
    if f.get("search_term"):
        url += f"&searchTerm={f['search_term']}"
    if f.get("state"):
        url += f"&state={f['state']}"
    if f.get("city"):
        url += f"&city={f['city']}"
    return url


async def collect_job_urls(
    cfg: dict,
    browser: Browser | None = None,
    context: BrowserContext | None = None,
) -> list[str]:
    """Collect all job listing URLs from Gupy's search page."""
    owned = browser is None
    if owned:
        async with managed_browser() as (pw, browser, context):
            return await _collect_job_urls_inner(cfg, browser, context)
    return await _collect_job_urls_inner(cfg, browser, context)


async def _collect_job_urls_inner(
    cfg: dict,
    browser: Browser,
    context: BrowserContext,
) -> list[str]:
    url = _build_url(cfg)
    max_pages = cfg["monitor"]["max_pages"]
    seen: set = set()
    ordered: list[str] = []
    t_start = time.monotonic()

    page = await context.new_page()
    logger.info("Loading %s", url)
    try:
        await page.goto(url, wait_until="domcontentloaded", timeout=60_000)
    except Exception:
        logger.exception("Failed to load URL")

    try:
        await page.wait_for_selector('a[href*="/job/"]', timeout=15_000)
    except Exception:
        logger.exception("No job links found on initial load")

    await _collect_links(page, seen, ordered)
    logger.debug("Initial link collection took %.1fs", time.monotonic() - t_start)

    clicks = 0
    while clicks < max_pages:
        before = len(ordered)
        btn = page.locator("button:has-text('Carregar mais')")
        if await btn.count() == 0:
            btn = page.locator("button:has-text('Ver mais')")
        if await btn.count() == 0:
            logger.info("No more load button after %d clicks", clicks)
            break
        try:
            await btn.first.click(timeout=5_000)
            clicks += 1
            await asyncio.sleep(2)
            await _collect_links(page, seen, ordered)
            logger.info("Click %d/%d: %d total links", clicks, max_pages, len(ordered))
            if len(ordered) == before:
                logger.info("No new links, stopping")
                break
        except Exception:
            logger.exception("Click %d failed", clicks + 1)
            break

    await page.close()

    elapsed = time.monotonic() - t_start
    logger.info("Found %d job URLs in %.1fs", len(ordered), elapsed)
    return ordered


async def collect_job_details(
    urls: list[str],
    batch_size: int = 5,
    browser: Browser | None = None,
    context: BrowserContext | None = None,
    delay: float = 1.0,
) -> list[dict]:
    """Extract job details from a list of Gupy job URLs."""
    if not urls:
        return []

    t0 = time.monotonic()
    try:
        results = await extract_job_details(urls, batch_size=batch_size)
        valid = [r for r in results if r is not None]
        if valid:
            elapsed = time.monotonic() - t0
            logger.info("Extracted %d/%d job details via httpx in %.1fs", len(valid), len(urls), elapsed)
            return valid
    except Exception:
        logger.exception("httpx extraction failed, falling back to playwright")

    owned = browser is None
    if owned:
        async with managed_browser() as (pw, browser, context):
            return await _collect_job_details_pw(urls, batch_size, context, delay)
    return await _collect_job_details_pw(urls, batch_size, context, delay)


async def _collect_job_details_pw(
    urls: list[str],
    batch_size: int,
    context: BrowserContext,
    delay: float,
) -> list[dict]:
    t0 = time.monotonic()
    logger.info("Falling back to playwright for %d jobs", len(urls))
    results: list[dict] = []
    for i in range(0, len(urls), batch_size):
        batch = urls[i:i + batch_size]
        t_batch = time.monotonic()
        pages = [await context.new_page() for _ in batch]
        tasks = [extract_job_via_playwright(page, url) for page, url in zip(pages, batch, strict=False)]

        batch_results = await asyncio.gather(*tasks, return_exceptions=True)

        for page, url, result in zip(pages, batch, batch_results, strict=False):
            await page.close()
            if isinstance(result, Exception):
                logger.error("Failed to extract %s: %s", url, result, exc_info=result)
            elif result:
                results.append(result)

        logger.debug("Batch %d processed in %.1fs", i // batch_size + 1, time.monotonic() - t_batch)

        if i + batch_size < len(urls):
            await asyncio.sleep(delay)

    elapsed = time.monotonic() - t0
    logger.info("Extracted %d/%d job details via playwright in %.1fs", len(results), len(urls), elapsed)
    return results


async def _collect_links(page, seen: set, ordered: list):
    """Collect unique job links from the current page state.

    Args:
        page: Playwright page instance.
        seen: Set of already-collected URLs for deduplication.
        ordered: List to append new unique URLs to (maintains order).
    """
    hrefs = await page.eval_on_selector_all(
        'a[href*="/job/"]',
        "els => els.map(e => e.href)",
    )
    for h in hrefs:
        if h not in seen:
            seen.add(h)
            ordered.append(h)
