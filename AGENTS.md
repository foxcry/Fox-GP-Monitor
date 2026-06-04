# Fox-GP-Monitor — Análise e Correções

## Documento de Atividades

> Mantido automaticamente pelos agentes de correção.
> Cada atividade realizada é registrada abaixo com arquivo, linha, descrição e status.

---

## Resumo

| Batch | Descrição | Status | Itens |
|-------|-----------|--------|-------|
| 1 | Correções rápidas no backend | Pendente | 12 |
| 2 | Config, error handling e segurança | Pendente | 10 |
| 3 | Testes | Pendente | 8 |
| 4 | Docker/Infra | Pendente | 7 |
| 5 | Frontend Angular | Pendente | 12 |
| 6 | Limpeza final e verificação | Pendente | — |

---

## Log de Atividades

### Batch 1 — Correções rápidas no backend

| # | Arquivo | Linha | Descrição | Status |
|---|---------|-------|-----------|--------|
| A2 | `src/collector/search.py` | 25-32 | URL parameters sem percent-encoding | Pendente |
| A4 | `src/collector/job_detail.py` | 179-215 | `__NEXT_DATA__` extraído 2x | Pendente |
| A7 | `src/collector/job_detail.py` | 149-152 | Location split quebra em multi-part | Pendente |
| A8 | `src/notifier/discord.py` | 78 | `logger.exception()` sem contexto | Pendente |
| M3 | `src/collector/job_detail.py` | 87-91 | `_fetch_page_html` código morto | Pendente |
| M4 | `src/collector/job_detail.py` | 247-253 | Parâmetro `page` morto | Pendente |
| M5 | `src/web/app.py` | 114-133 | `/health` e `/api/health` duplicados | Pendente |
| B2 | `src/scheduler.py` | 44,118 | TODOs obsoletos | Pendente |
| B5 | `src/main.py` | 232 | `import sys` no corpo da função | Pendente |
| B7 | `src/collector/job_detail.py` | 220 | `raw_json` fallback incorreto | Pendente |
| — | `src/collector/applications.py` | 14-30 | `async_retry` → tenacity | Pendente |

### Batch 2 — Config, error handling e segurança

| # | Arquivo | Linha | Descrição | Status |
|---|---------|-------|-----------|--------|
| A1 | `src/collector/search.py` | 62-70 | Erros de page.goto engolidos | Pendente |
| A3 | `src/database.py` | 47-60 | `run_migrations` sync em async | Pendente |
| A5 | `src/scheduler.py` | 24-28 | Notificação envia todas vagas | Pendente |
| A6 | `src/web/app.py` | 30 | Config carregado no import | Pendente |
| M1 | `src/config.py` | 49 | Config path relativo ao CWD | Pendente |
| M6 | `src/web/app.py` | 55-58 | `rate_limit_enabled` no import | Pendente |
| M7 | `src/main.py` | 216,234-235,247 | Path traversal no export | Pendente |
| S1 | `src/web/app.py` | 121-133 | Health endpoints vazam `str(e)` | Pendente |
| S4 | `src/web/app.py` | 143,145,161-165 | Inputs sem validação de bounds | Pendente |
| B1 | `src/main.py` | 206-208 | `show` marca visualizada como side effect | Pendente |

### Batch 3 — Testes

| # | Arquivo | Linha | Descrição | Status |
|---|---------|-------|-----------|--------|
| C4 | `tests/test_web_app.py` | — | Testes usam DB real | Pendente |
| C5 | `tests/test_config.yaml` | — | Arquivo de test config nunca usado | Pendente |
| T5 | `tests/test_config.py` | 16-19 | `os.environ` sem monkeypatch | Pendente |
| M10 | `tests/test_web_app.py` | 20 | `@pytest.mark.anyio` incorreto | Pendente |

### Batch 4 — Docker/Infra

| # | Arquivo | Linha | Descrição | Status |
|---|---------|-------|-----------|--------|
| C1 | `.dockerignore` | 14 | `alembic/` excluído da imagem | Pendente |
| C2 | `src/scheduler.py` | 159-161 | `create_all` bypassa Alembic | Pendente |
| I1 | `Dockerfile` | 1 | Imagem única ~1.8GB | Pendente |
| I2 | `Dockerfile` | — | Faltam PYTHON env vars | Pendente |
| I3 | `docker-compose.yml` | — | Sem resource limits | Pendente |
| I4 | `docker-compose.yml` | — | Sem entrypoint de migração | Pendente |
| I5 | `docker-compose.yml` | 26,39 | DB_PASSWORD sem fail-fast | Pendente |
| M18 | `docker-compose.yml` | 28-29 | Volumes sem `:ro` | Pendente |

### Batch 5 — Frontend Angular

| # | Arquivo | Linha | Descrição | Status |
|---|---------|-------|-----------|--------|
| F1 | `job-list.component.spec.ts` | 54-74 | Testes chamam métodos que não existem | Pendente |
| F2 | `job-detail.component.ts` | 52-60 | Subscription aninhada | Pendente |
| F3 | `*.html` | múltiplas | Funções no template em todo CD cycle | Pendente |
| — | `job-list.component.ts` | 11 | CUSTOM_ELEMENTS_SCHEMA desnecessário | Pendente |
| — | `*.component.ts` | — | Falta OnPush change detection | Pendente |
| — | `*.html` | — | `$any()` casts nos templates | Pendente |
| — | `*.ts` | — | Subscriptions sem takeUntilDestroyed | Pendente |
| — | `job-list.component.css` | 58 | `::ng-deep` deprecated | Pendente |
| — | `job-list.component.html` | 82-134 | Sort sem sortProperty | Pendente |
| — | `job-list.component.ts` | 37 | searchValue sem debounce | Pendente |
| — | `job-list.component.ts` | 144-146 | window.open sem noopener | Pendente |
| — | `jobs.service.ts` | 33 | retry(1) retenta 4xx | Pendente |

---

## Legenda

- **🔴 Crítico**: Pode quebrar em produção/CI
- **🟠 Alto**: Deve ser corrigido
- **🟡 Médio**: Importante
- **⚪ Baixo**: Nice to have
- **✅ Feito**: Implementado e verificado
