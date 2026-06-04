FROM mcr.microsoft.com/playwright/python:v1.48.0-jammy AS base

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Multi-stage build: in the future, separate build deps (e.g. Playwright browsers)
# from runtime deps by copying only the final artifact to a slimmer image.
RUN playwright install --with-deps chromium

COPY src/ ./src/

# Create app user with a unique UID or check if it exists
RUN if ! id "appuser" >/dev/null 2>&1; then \
      useradd -m appuser; \
    fi
USER appuser

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

CMD ["python", "-m", "src.main", "monitor"]
