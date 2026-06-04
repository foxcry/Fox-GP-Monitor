import contextlib
from collections.abc import AsyncIterator

from playwright.async_api import Browser, BrowserContext, Playwright, async_playwright

_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0.0.0 Safari/537.36"
)


async def _create_browser() -> tuple[Playwright, Browser, BrowserContext]:
    pw = await async_playwright().start()
    try:
        browser = await pw.chromium.launch(headless=True)
    except Exception:
        await pw.stop()
        raise
    try:
        context = await browser.new_context(
            user_agent=_USER_AGENT,
            locale="pt-BR",
        )
    except Exception:
        await browser.close()
        await pw.stop()
        raise
    return pw, browser, context


@contextlib.asynccontextmanager
async def managed_browser() -> AsyncIterator[tuple[Playwright, Browser, BrowserContext]]:
    pw, browser, context = await _create_browser()
    try:
        yield pw, browser, context
    finally:
        await _close_browser(pw, browser, context)


async def _close_browser(
    pw: Playwright, browser: Browser, context: BrowserContext,
) -> None:
    with contextlib.suppress(Exception):
        await context.close()
    with contextlib.suppress(Exception):
        await browser.close()
    with contextlib.suppress(Exception):
        await pw.stop()
