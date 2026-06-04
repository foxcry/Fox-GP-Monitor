import logging
from datetime import datetime

logger = logging.getLogger(__name__)


def notify_new_jobs(jobs: list[dict], updated_count: int = 0) -> dict:
    result = {"notified": len(jobs), "updated_count": updated_count}
    if not jobs and updated_count == 0:
        logger.debug("No new or updated jobs to notify")
        return result
    if not jobs:
        print(f"\nNenhuma vaga nova. {updated_count} vagas atualizadas.")
        logger.info("Console notified: %d updated, 0 new", updated_count)
        return result
    try:
        print(f"\n{'='*60}")
        print(f"  NOVAS VAGAS REMOTAS ENCONTRADAS ({len(jobs)})")
        if updated_count > 0:
            print(f"  {updated_count} vagas existentes atualizadas.")
        print(f"{'='*60}")
        for job in jobs:
            company = job.get("company", "N/A")
            name = job.get("name", "N/A")
            city = job.get("city", "Remoto")
            state = job.get("state", "")
            location = f"{city}/{state}" if state else city
            published = job.get("published_date", "")
            if isinstance(published, datetime):
                published = published.strftime("%d/%m/%Y")
            url = job.get("url", "")
            print(f"\n  {company}")
            print(f"  {name}")
            print(f"  Local: {location}")
            print(f"  Publicada: {published}")
            print(f"  Link: {url}")
            print(f"  {'-'*50}")
        logger.info("Console notified: %d new, %d updated", len(jobs), updated_count)
    except Exception as e:
        logger.exception("Console notification failed: %s", e)
    return result
