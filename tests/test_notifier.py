import sys
from io import StringIO
from datetime import datetime, timezone

from src.notifier.console import notify_new_jobs


def test_notify_new_jobs_output(capsys):
    jobs = [
        {
            "company": "Tech Corp",
            "name": "Desenvolvedor Python",
            "city": "Remoto",
            "state": "",
            "published_date": datetime(2024, 1, 15, 10, 0, 0, tzinfo=timezone.utc),
            "url": "https://portal.gupy.io/job/12345",
        }
    ]
    notify_new_jobs(jobs)
    captured = capsys.readouterr()
    assert "Tech Corp" in captured.out
    assert "Desenvolvedor Python" in captured.out
    assert "Remoto" in captured.out
    assert "15/01/2024" in captured.out
    assert "https://portal.gupy.io/job/12345" in captured.out


def test_notify_new_jobs_empty(capsys):
    notify_new_jobs([])
    captured = capsys.readouterr()
    assert "NOVAS VAGAS REMOTAS ENCONTRADAS (0)" in captured.out
