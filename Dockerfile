FROM mcr.microsoft.com/playwright:python AS base

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Multi-stage build: in the future, separate build deps (e.g. Playwright browsers)
# from runtime deps by copying only the final artifact to a slimmer image.
RUN playwright install --with-deps chromium

COPY src/ ./src/
COPY fox-gp-monitor-ui/dist/ ./fox-gp-monitor-ui/dist/

RUN useradd -m -u 1000 appuser
USER appuser

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

CMD ["python", "-m", "src.main", "monitor"]
