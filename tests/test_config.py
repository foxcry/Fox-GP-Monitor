import os
from pathlib import Path
from src.config import load_config


def test_load_config():
    cfg = load_config()
    assert "filter" in cfg
    assert "monitor" in cfg
    assert "notifications" in cfg
    assert "applications" in cfg
    assert cfg["filter"]["workplace_types"] == ["remote"]
    assert cfg["monitor"]["interval_minutes"] == 30


def test_config_env_override():
    os.environ["DATABASE_URL"] = "postgresql+asyncpg://test:test@localhost:5432/test_db"
    cfg = load_config()
    assert cfg["db_url"] == "postgresql+asyncpg://test:test@localhost:5432/test_db"
    del os.environ["DATABASE_URL"]
