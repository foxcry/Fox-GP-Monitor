# Fox-GP-Monitor

Automated job monitoring for [portal.gupy.io](https://portal.gupy.io/) — scrapes remote job listings, stores them in PostgreSQL, and provides CLI + web UI for tracking viewed/applied status with Discord notifications.

## Prerequisites

- **Python 3.12+**
- **PostgreSQL 16** (or Docker, see below)
- **Node.js 18+** (for frontend development)
- **Playwright Chromium** browser (installed via `playwright install`)

## Installation

```bash
# Clone the repository
git clone <repo-url> && cd Fox-GP-Monitor

# Install Python dependencies
pip install -r requirements.txt

# Install Playwright Chromium
playwright install --with-deps chromium
```

## Configuration

### `config.yaml` — Search and monitoring settings

```yaml
filter:
  workplace_types: [remote]        # remote, hybrid, on-site
  sort_by: publishedDate            # publishedDate, relevance
  search_term: ""                   # e.g. "desenvolvedor"
  state: ""                         # e.g. "SP"
  city: ""                          # e.g. "São Paulo"

monitor:
  interval_minutes: 30              # how often to collect jobs
  max_pages: 5                      # max "Load more" clicks

notifications:
  console: true                     # print to stdout
  discord: false                    # send via Discord webhook

applications:
  sync: false                       # sync Gupy application status
  interval_minutes: 60
```

### `.env` — Secrets

```env
DB_PASSWORD=changeme
GUPY_SESSION_COOKIE=     # Session cookie for my/applications (optional)
DISCORD_WEBHOOK_URL=     # Discord webhook URL (optional)
```

Copy `.env.example` to `.env` and fill in your values.

## Usage

### CLI Commands

| Command | Description |
|---------|-------------|
| `python -m src.main monitor` | Start continuous monitoring (APScheduler) |
| `python -m src.main collect` | Run a single collection cycle |
| `python -m src.main list` | List stored jobs (--novas, --visualizadas, --inscritas, --limit) |
| `python -m src.main view <id>` | Mark a job as viewed |
| `python -m src.main apply <id>` | Mark a job as applied |
| `python -m src.main show <id>` | Show full job details |
| `python -m src.main export <format>` | Export jobs as CSV or JSON *(planned)* |

### Web API

Start the API server:

```bash
uvicorn src.web.app:app --host 0.0.0.0 --port 8000
```

#### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/jobs` | List jobs (query: `novas`, `visualizadas`, `inscritas`, `limit`, `search`) |
| GET | `/api/jobs/{id}` | Get single job details |
| GET | `/api/stats` | Get aggregate statistics |
| POST | `/api/jobs/bulk/view` | Bulk mark jobs as viewed |
| POST | `/api/jobs/{id}/view` | Mark a job as viewed |
| POST | `/api/jobs/{id}/apply` | Mark a job as applied |
| POST | `/api/collect` | Trigger immediate collection |

### Frontend (Angular)

```bash
cd fox-gp-monitor-ui
npm install
ng serve
```

The frontend proxies API calls to `localhost:8000`.

## Docker

```bash
# Start PostgreSQL + monitor app + web server
docker compose up -d

# View logs
docker compose logs -f app web
```

- **db**: PostgreSQL 16 (port 5432)
- **app**: Monitor daemon (CLI + scheduler)
- **web**: FastAPI + static frontend (port 8000)

## Architecture

```
                ┌──────────────────────┐
                │   portal.gupy.io     │
                └──────┬───────────────┘
                       │ Playwright / httpx
        ┌──────────────┼───────────────┐
        ▼              ▼               ▼
  ┌──────────┐  ┌──────────┐  ┌────────────────┐
  │ Search   │  │ Job      │  │ Applications   │
  │ (Playwr.)│  │ Detail   │  │ (Playwr.+cookies)│
  └────┬─────┘  │ (httpx)  │  └───────┬────────┘
       │        └────┬─────┘          │
       └─────────────┼────────────────┘
                     ▼
            ┌────────────────┐
            │   PostgreSQL   │
            │  (SQLAlchemy)  │
            └───────┬────────┘
                    │
          ┌─────────┼─────────┐
          ▼                   ▼
    ┌──────────┐       ┌──────────┐
    │   CLI    │       │ Web API  │
    │ (Typer)  │       │ (FastAPI)│
    └──────────┘       └────┬─────┘
                            ▼
                     ┌──────────┐
                     │ Angular  │
                     │ Frontend │
                     └──────────┘
```

### Components

- **collector/search.py** — Playwright-based job search with infinite scroll pagination
- **collector/job_detail.py** — httpx extraction of `__NEXT_DATA__` JSON with Playwright fallback
- **collector/applications.py** — Authenticated Playwright session to sync application status
- **scheduler.py** — APScheduler for periodic collection and sync
- **notifier/** — Console and Discord notification channels
- **src/web/app.py** — FastAPI REST API serving the Angular frontend
- **alembic/** — Database migrations (Alembic)
