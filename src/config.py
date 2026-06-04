import functools
import os
from pathlib import Path

import yaml
from dotenv import load_dotenv

load_dotenv()


def mask_db_url(url: str) -> str:
    """Redact the password portion of a database URL for safe logging."""
    if not url or "@" not in url:
        return url or ""
    scheme, rest = url.split("://", 1)
    user_host = rest.split("@", 1)
    if len(user_host) == 2:
        user_part, host_part = user_host
        user = user_part.split(":", 1)[0] if ":" in user_part else user_part
        return f"{scheme}://{user}:****@{host_part}"
    return url


@functools.lru_cache(maxsize=1)
def load_config() -> dict:
    """Load and cache configuration from config.yaml and environment variables.

    Returns a dict with the following structure:
        filter:
            workplace_types (list[str]): e.g. ["remote"]
            sort_by (str): "publishedDate" or "relevance"
            search_term (str): optional keyword filter
            state (str): optional state filter (UF)
            city (str): optional city filter
        monitor:
            interval_minutes (int): collection interval
            max_pages (int): max "load more" clicks
        notifications:
            console (bool): print to stdout
            discord (bool): send Discord webhook
        applications:
            sync (bool): sync application status
            interval_minutes (int): sync interval
        db_url (str): PostgreSQL async connection string
        discord_webhook (str): Discord webhook URL
        gupy_session_cookie (str): session cookie for my/applications
        cors_origins (str): allowed CORS origins (default: http://localhost:4200)
    """
    config_path = Path("config.yaml")
    if not config_path.exists():
        raise FileNotFoundError("config.yaml not found")

    with open(config_path) as f:
        cfg = yaml.safe_load(f)

    cfg.setdefault("filter", {})
    cfg.setdefault("monitor", {})
    cfg.setdefault("notifications", {})
    cfg.setdefault("applications", {})

    cfg["filter"].setdefault("workplace_types", ["remote"])
    cfg["filter"].setdefault("sort_by", "publishedDate")
    cfg["filter"].setdefault("search_term", "")
    cfg["filter"].setdefault("state", "")
    cfg["filter"].setdefault("city", "")

    cfg["monitor"].setdefault("interval_minutes", 30)
    cfg["monitor"].setdefault("max_pages", 5)

    cfg["notifications"].setdefault("console", True)
    cfg["notifications"].setdefault("discord", False)

    cfg["applications"].setdefault("sync", False)
    cfg["applications"].setdefault("interval_minutes", 60)

    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise ValueError(
            "DATABASE_URL environment variable is required. "
            "Example: postgresql+asyncpg://user:password@host:5432/dbname"
        )
    cfg["db_url"] = db_url
    cfg["discord_webhook"] = os.getenv("DISCORD_WEBHOOK_URL", "")
    cfg["gupy_session_cookie"] = os.getenv("GUPY_SESSION_COOKIE", "")
    
    # CORS configuration: default is strict, only localhost for dev
    # In production, always set CORS_ORIGINS explicitly
    cfg["cors_origins"] = os.getenv("CORS_ORIGINS", "")
    if not cfg["cors_origins"]:
        # Default to development-only origins
        cfg["cors_origins"] = "http://localhost:4200,http://127.0.0.1:4200"

    return cfg


def reload_config() -> dict:
    """Clear cached config and reload from disk and environment."""
    load_config.cache_clear()
    load_dotenv(override=True)
    return load_config()
