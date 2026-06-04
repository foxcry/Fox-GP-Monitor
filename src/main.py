import asyncio
import csv
import json
import logging
import sys
from datetime import timezone
from pathlib import Path

import typer
from sqlalchemy import select

from src.config import load_config, mask_db_url
from src.database import get_engine, get_session_factory, init_db
from src.models import Job
from src.scheduler import start_monitor

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("fox_gp_monitor")

app = typer.Typer()


@app.command()
def monitor():
    """Start the continuous monitoring loop (APScheduler).

    Collects new jobs and syncs applications at configured intervals.
    Runs until interrupted with Ctrl+C.
    """
    cfg = load_config()
    logger.info("=" * 50)
    logger.info("Fox-GP-Monitor started")
    logger.info("  DB:          %s", mask_db_url(cfg["db_url"]))
    logger.info("  Interval:    %d min(s)", cfg["monitor"]["interval_minutes"])
    logger.info("  Notify:      console=%s, discord=%s", cfg["notifications"]["console"], cfg["notifications"]["discord"])
    logger.info("  Apps sync:   %s", cfg["applications"]["sync"])
    logger.info("  CORS:        %s", cfg["cors_origins"])
    logger.info("=" * 50)
    asyncio.run(start_monitor(cfg))


@app.command()
def collect():
    """Run a single collection cycle and exit."""
    cfg = load_config()

    async def _run():
        from src.scheduler import run_collect_jobs
        engine = await init_db(cfg["db_url"])
        await run_collect_jobs(cfg, engine)

    asyncio.run(_run())


@app.command()
def list(
    novas: bool = typer.Option(False, "--novas", help="Apenas vagas não visualizadas"),
    visualizadas: bool = typer.Option(False, "--visualizadas", help="Apenas vagas visualizadas"),
    inscritas: bool = typer.Option(False, "--inscritas", help="Apenas vagas inscritas"),
    limit: int = typer.Option(50, "--limit", "-n", help="Número máximo de vagas"),
):
    """List stored jobs with optional filtering by viewed/applied status."""
    cfg = load_config()

    if novas and visualizadas:
        logger.error("Use --novas OU --visualizadas, não ambos.")
        raise typer.Exit(code=1)

    async def _run():
        engine = get_engine(cfg["db_url"])
        session_factory = get_session_factory(engine)

        async with session_factory() as session:
            q = select(Job).order_by(Job.published_date.desc().nullslast())

            if novas:
                q = q.where(~Job.visualizada)
            if visualizadas:
                q = q.where(Job.visualizada)
            if inscritas:
                q = q.where(Job.inscrito)

            q = q.limit(limit)
            result = await session.execute(q)
            jobs = result.scalars().all()

            if not jobs:
                print("Nenhuma vaga encontrada.")
                return

            print(f"\n{'ID':<8} {'Empresa':<25} {'Vaga':<40} {'Tipo':<10} {'Status':<10}")
            print("-" * 100)
            for j in jobs:
                status_parts = []
                if j.visualizada:
                    status_parts.append("visto")
                if j.inscrito:
                    status_parts.append("inscrito")
                status = ",".join(status_parts) if status_parts else ""
                print(
                    f"{j.id:<8} {j.company:<25} {j.name:<40} "
                    f"{(j.workplace_type or 'N/A'):<10} {status:<10}"
                )

    asyncio.run(_run())


def _validate_job_id(job_id: int):
    if job_id <= 0:
        logger.error("job_id must be a positive integer")
        raise typer.Exit(code=1)


@app.command()
def view(
    job_id: int = typer.Argument(..., help="ID da vaga"),
):
    """Mark a job as viewed by its ID."""
    _validate_job_id(job_id)
    cfg = load_config()

    async def _run():
        engine = get_engine(cfg["db_url"])
        session_factory = get_session_factory(engine)

        async with session_factory() as session:
            result = await session.execute(select(Job).where(Job.id == job_id))
            job = result.scalar_one_or_none()
            if not job:
                logger.warning("Job %d not found", job_id)
                print(f"Vaga {job_id} não encontrada.")
                return
            job.visualizada = True
            await session.commit()
            print(f"Vaga {job_id} marcada como visualizada.")

    asyncio.run(_run())


@app.command()
def apply(
    job_id: int = typer.Argument(..., help="ID da vaga"),
):
    """Mark a job as applied (inscrito) by its ID."""
    _validate_job_id(job_id)
    cfg = load_config()

    async def _run():
        from datetime import datetime

        engine = get_engine(cfg["db_url"])
        session_factory = get_session_factory(engine)

        async with session_factory() as session:
            result = await session.execute(select(Job).where(Job.id == job_id))
            job = result.scalar_one_or_none()
            if not job:
                logger.warning("Job %d not found", job_id)
                print(f"Vaga {job_id} não encontrada.")
                return
            job.inscrito = True
            job.aplicado_em = datetime.now(timezone.utc)
            await session.commit()
            print(f"Vaga {job_id} marcada como inscrita.")

    asyncio.run(_run())


@app.command()
def show(
    job_id: int = typer.Argument(..., help="ID da vaga"),
):
    """Display full details of a job by its ID."""
    _validate_job_id(job_id)
    cfg = load_config()

    async def _run():
        engine = get_engine(cfg["db_url"])
        session_factory = get_session_factory(engine)

        async with session_factory() as session:
            result = await session.execute(select(Job).where(Job.id == job_id))
            job = result.scalar_one_or_none()
            if not job:
                logger.warning("Job %d not found", job_id)
                print(f"Vaga {job_id} não encontrada.")
                return

            print(f"\n{'='*60}")
            print(f"  {job.name}")
            print(f"  {job.company}")
            print(f"{'='*60}")
            print(f"  ID:          {job.id}")
            print(f"  Local:       {job.city}/{job.state}" if job.city else "  Local:       Remoto")
            print(f"  Tipo:        {job.workplace_type}")
            print(f"  Publicada:   {job.published_date}")
            print(f"  Visualizada: {'Sim' if job.visualizada else 'Não'}")
            print(f"  Inscrito:    {'Sim' if job.inscrito else 'Não'}")
            if job.inscrito:
                print(f"  Status:      {job.status_candidatura}")
                print(f"  Aplicado em: {job.aplicado_em}")
            print(f"  Link:        {job.url}")

            if not job.visualizada:
                job.visualizada = True
                await session.commit()

    asyncio.run(_run())


@app.command()
def export(
    format: str = typer.Option("json", "--format", "-f", help="csv or json"),
    output: Path | None = typer.Option(None, "--output", "-o", help="Output file path"),  # noqa: B008
):
    """Export all jobs as CSV or JSON to stdout or a file."""
    cfg = load_config()

    async def _run():
        engine = get_engine(cfg["db_url"])
        session_factory = get_session_factory(engine)

        async with session_factory() as session:
            result = await session.execute(select(Job).order_by(Job.published_date.desc().nullslast()))
            jobs = result.scalars().all()

        data = [j.to_dict() for j in jobs]

        if format == "csv":
            fieldnames = data[0].keys() if data else []
            if output:
                with open(output, "w", newline="") as fh:
                    writer = csv.DictWriter(fh, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(data)
                print(f"Exported {len(data)} jobs to {output}")
            else:
                writer = csv.DictWriter(sys.stdout, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
        else:
            content = json.dumps(data, ensure_ascii=False, indent=2, default=str)
            if output:
                output.write_text(content, encoding="utf-8")
                print(f"Exported {len(data)} jobs to {output}")
            else:
                print(content)

    asyncio.run(_run())


if __name__ == "__main__":
    app()
