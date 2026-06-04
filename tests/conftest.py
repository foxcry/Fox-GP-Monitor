import pytest
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from src.models import Base, Job


@pytest.fixture
async def engine():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest.fixture
async def session(engine):
    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session


@pytest.fixture
async def sample_job(session):
    job = Job(
        id=12345,
        name="Desenvolvedor Python",
        company="Tech Corp",
        description="Vaga para desenvolvedor Python",
        workplace_type="remote",
        city="São Paulo",
        state="SP",
        job_type="effective",
        published_date=None,
        url="https://portal.gupy.io/job/12345",
    )
    session.add(job)
    await session.commit()
    return job
