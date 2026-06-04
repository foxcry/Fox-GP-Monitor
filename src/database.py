import functools
import logging

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.config import mask_db_url
from src.models import Base

logger = logging.getLogger(__name__)


@functools.lru_cache(maxsize=1)
def get_engine(db_url: str):
    """Return a cached async SQLAlchemy engine for the given database URL.

    Creates the engine on first call and reuses it for subsequent calls
    with the same URL.
    """
    logger.info("Engine created for %s", mask_db_url(db_url))
    return create_async_engine(
        db_url,
        echo=False,
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True,
        pool_recycle=3600,
    )


async def init_db(db_url: str):
    """Initialize the database by creating all tables defined in Base metadata.

    Returns the engine instance.
    """
    engine = get_engine(db_url)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables verified")
    return engine


def get_session_factory(engine) -> async_sessionmaker[AsyncSession]:
    """Create an async session factory bound to the given engine."""
    return async_sessionmaker(engine, expire_on_commit=False)


async def run_migrations(db_url: str | None = None):
    """Run Alembic migrations up to the latest revision.

    Args:
        db_url: Optional database URL override for the migration connection.
    """
    from alembic.config import Config

    from alembic import command

    alembic_cfg = Config("alembic.ini")
    if db_url:
        alembic_cfg.set_main_option("sqlalchemy.url", db_url)
    command.upgrade(alembic_cfg, "head")
