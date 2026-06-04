import pytest
from datetime import datetime, timezone
from src.models import Job, ApplicationLog


@pytest.mark.asyncio
async def test_create_job(session):
    job = Job(
        id=1,
        name="Engenheiro de Dados",
        company="Data Inc",
        workplace_type="remote",
        visualizada=False,
        inscrito=False,
    )
    session.add(job)
    await session.commit()

    result = await session.get(Job, 1)
    assert result is not None
    assert result.name == "Engenheiro de Dados"
    assert result.company == "Data Inc"
    assert result.visualizada is False
    assert result.inscrito is False


@pytest.mark.asyncio
async def test_job_defaults(session):
    job = Job(id=2, name="Analista", company="Corp")
    session.add(job)
    await session.commit()

    assert job.visualizada is False
    assert job.inscrito is False
    assert job.created_at is not None


@pytest.mark.asyncio
async def test_create_application_log(session, sample_job):
    log = ApplicationLog(
        job_id=sample_job.id,
        status="applied",
    )
    session.add(log)
    await session.commit()

    result = await session.get(ApplicationLog, log.id)
    assert result is not None
    assert result.job_id == sample_job.id
    assert result.status == "applied"
    assert result.checked_at is not None
