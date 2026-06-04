import logging
from playwright.async_api import Page

logger = logging.getLogger(__name__)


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


_shared_clients: list = []


def register_shared_client(client):
    _shared_clients.append(client)


async def close_shared_clients():
    for client in _shared_clients:
        try:
            if hasattr(client, 'aclose'):
                await client.aclose()
            elif hasattr(client, 'close'):
                client.close()
        except Exception:
            logger.exception("Failed to close shared client")
    _shared_clients.clear()
