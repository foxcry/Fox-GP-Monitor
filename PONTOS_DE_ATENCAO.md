# Pontos de Atenção — Fox-GP-Monitor

> ⚠️ **Legenda:** ✅ Corrigido | ❌ Pendente | 🔄 Em andamento

---

## 🏗️ 1. Infraestrutura e Configuração

| # | Ponto | Status | Severidade | Descrição |
|--|-------|--------|-----------|-----------|
| 1.1 | **Sem sistema de migrations** | ✅ | Alta | Migration inicial criada em `alembic/versions/0001_initial.py`. |
| 1.2 | **Static path hardcoded** | ✅ | Média | Agora lê de `STATIC_DIR` env var com fallback. |
| 1.3 | **Webservice sem shutdown handler** | ✅ | Média | Lifespan handler adicionado com `engine.dispose()`. |
| 1.4 | **Playwright Chromium na imagem Docker** | ✅ | Baixa | Imagem mudada para `mcr.microsoft.com/playwright:python` (Chromium pré-instalado e otimizado). |
| 1.5 | **Config via módulo global** | ✅ | Baixa | `load_config()` agora usa `@functools.lru_cache` para lazy loading. |
| 1.6 | **Sem healthcheck endpoint** | ✅ | Média | Endpoints `/health` e `/api/health` adicionados. |
| 1.7 | **Sem `.dockerignore`** | ✅ | Baixa | `.dockerignore` criado excluindo `node_modules`, `__pycache__`, `.git`, etc. |
| 1.8 | **Imagem Docker muito grande** | ✅ | Baixa | Dockerfile migrado para `mcr.microsoft.com/playwright:python` (imagem oficial otimizada). |
| 1.9 | **`aiosqlite` em produção** | ✅ | Baixa | `aiosqlite` removido do `requirements.txt`. |

## 🐍 2. Backend — Código

| # | Ponto | Status | Severidade | Descrição |
|---|-------|--------|-----------|-----------|
| 2.1 | **`run_sync_applications()` sem execução imediata** | ✅ | Alta | Agora roda imediatamente no startup com trigger `"date"`. |
| 2.2 | **Discord webhook: Retry-After incompleto** | ✅ | Média | Lê header `Retry-After` primeiro, fallback JSON, retry único. |
| 2.3 | **Parâmetro `session_factory` não utilizado** | ✅ | Baixa | Removido de `collect_job_details()`. |
| 2.4 | **Tuple return não padrão no FastAPI** | ✅ | Baixa | Substituído por `raise HTTPException()`. |
| 2.5 | **Sem proteção contra Playwright não instalado** | ✅ | Média | `_create_browser()` com try/except e mensagem clara de instalação. |
| 2.6 | **Logging misturado com `print()`** | ✅ | Baixa | `search.py` agora usa `logger` em vez de `print()`. |
| 2.7 | **`httpx` duplicado em requirements.txt** | ✅ | Baixa | Duplicata removida do `requirements.txt`. |
| 2.8 | **`run_sync_applications` com trigger duplicado** | ✅ | Baixa | Trigger `"date"` redundante removido do `scheduler.py`. Interval já executa imediatamente. |
| 2.9 | **`run_collect_jobs` com DOIS triggers "date"** | ✅ | Média | Trigger `"date"` redundante removido. |
| 2.10 | **Sem notificação se nenhuma vaga nova** | ✅ | Média | `console.py` e `discord.py` agora notificam mesmo com `inserted == 0` (mostra "Nenhuma vaga nova. X vagas atualizadas."). |
| 2.11 | **Playwright duplicado** | ✅ | Média | `_create_browser()` / `_close_browser()` extraídos para `src/collector/browser.py` compartilhado. |
| 2.12 | **Console notifier pode pular vagas** | ✅ | Baixa | Notificações agora sempre executam com contagem de atualizações. |
| 2.13 | **Falta endpoint de exportação** | ✅ | Baixa | Endpoint `GET /api/jobs/export?format=csv|json` + comando CLI `export` adicionados. |

## 🅰️ 3. Frontend — Angular

| # | Ponto | Status | Severidade | Descrição |
|---|-------|--------|-----------|-----------|
| 3.1 | **Teste `app.component.spec.ts` desatualizado** | ✅ | Alta | Reescrito com NgModule, testa menus e elementos corretos. |
| 3.2 | **`PoChartModule` importado mas não usado** | ✅ | Baixa | Removido do dashboard. |
| 3.3 | **Sem tratamento de erro HTTP** | ✅ | Alta | `PoNotificationService` injetado em todos componentes com toasts de erro para falhas HTTP. |
| 3.4 | **Sem lazy loading otimizado** | ✅ | Baixa | `PreloadAllModules` adicionado ao `RouterModule.forRoot()`. |
| 3.5 | **Proxy conf com logLevel debug** | ✅ | Baixa | Alterado para `"warn"`. |
| 3.6 | **Botão "Coletar Agora" não atualiza listagem** | ✅ | Média | Dashboard navega para `/vagas` após coleta com toast de sucesso. |
| 3.7 | **`<html lang="en">` no index.html** | ✅ | Baixa | Alterado para `lang="pt-BR"`. |
| 3.8 | **Sem paginação na listagem** | ✅ | Média | Paginação server-side implementada com `offset`/`limit` na API e PoTable pagination no frontend. |
| 3.9 | **Sem PWA / offline** | ❌ | Baixa | Angular poderia ser configurado como PWA para acesso offline. |
| 3.10 | **Sem dark mode** | ❌ | Baixa | PO UI suporta temas; adicionar toggle. |

## 🧪 4. Qualidade e Testes

| # | Ponto | Status | Severidade | Descrição |
|---|-------|--------|-----------|-----------|
| 4.1 | **Testes de backend insuficientes** | ✅ | Média | Testes adicionados: `test_collector.py` (5 testes) e `test_notifier.py` (2 testes). |
| 4.2 | **Testes frontend básicos** | ✅ | Média | Testes expandidos nos 3 componentes + service com spies e cenários de erro. |
| 4.3 | **Sem CI/CD** | ✅ | Alta | Pipeline GitHub Actions configurado: `ci.yml` (backend + frontend + lint) e `docker-build.yml`. |
| 4.4 | **Sem lint/config de formatação** | ✅ | Média | `ruff.toml` para Python, `.prettierrc` e `eslint.config.js` para Angular. |
| 4.5 | **Sem testes E2E** | ❌ | Baixa | Sem Playwright ou Cypress para testes de ponta a ponta. |

## 🔒 5. Segurança e Boas Práticas

| # | Ponto | Status | Severidade | Descrição |
|---|-------|--------|-----------|-----------|
| 5.1 | **CORS totalmente aberto** | ✅ | Alta | `allow_origins` agora lê de `CORS_ORIGINS` env var (default `*` para dev). |
| 5.2 | **Cookie de sessão Gupy sem proteção** | ❌ | Média | `GUPY_SESSION_COOKIE` armazenado em `.env` sem criptografia ou secret management (ex: HashiCorp Vault, Docker secrets). |
| 5.3 | **Sem validação de input** | ✅ | Baixa | `_validate_job_id()` adicionada nos comandos `view`, `apply`, `show`. |
| 5.4 | **Sem rate limiting na API** | ✅ | Média | `slowapi` integrado: limites de 5/min no `/api/collect` e 60/min nos demais endpoints. |

## 📝 6. Documentação

| # | Ponto | Status | Severidade | Descrição |
|---|-------|--------|-----------|-----------|
| 6.1 | **README.md não revisado** | ✅ | Baixa | `README.md` reescrito com seções de instalação, configuração, CLI, API, Docker e arquitetura. |
| 6.2 | **Sem docstrings ou type hints parciais** | ✅ | Baixa | Docstrings Google-style adicionadas em todos os módulos e funções públicas. |
| 6.3 | **Sem guia de contribuição** | ❌ | Baixa | Sem `CONTRIBUTING.md` ou `CODE_OF_CONDUCT.md`. |
| 6.4 | **Changelog inexistente** | ❌ | Baixa | Sem `CHANGELOG.md` para registrar versões. |

## 💡 7. Funcionalidades Futuras

| # | Ponto | Prioridade | Descrição |
|---|-------|-----------|-----------|
| 7.1 | **Notificação por Email / Telegram / Slack** | Média | Adicionar canais de notificação além de Console e Discord. |
| 7.2 | **Autenticação de usuários** | Alta | Login na web UI para proteger API e permitir múltiplos usuários. |
| 7.3 | **WebSocket em tempo real** | Média | Notificar frontend em tempo real quando novas vagas forem coletadas. |
| 7.4 | **Exportar CSV/JSON** | ✅ | Baixa | Implementado em 2.13: `GET /api/jobs/export` + comando `export` no CLI. |
| 7.5 | **Estatísticas históricas** | Baixa | Gráficos de evolução diária de vagas por empresa/tipo. |
| 7.6 | **Presets de filtro** | Baixa | Salvar combinações de filtros nomeados. |
| 7.7 | **Renovação automática de cookie** | Média | Guiar usuário quando sessão Gupy expirar. |
| 7.8 | **Detecção de vagas similares** | Baixa | Agrupar vagas duplicadas ou semelhantes. |
| 7.9 | **Internacionalização (i18n)** | Baixa | Suporte a múltiplos idiomas (atualmente apenas pt-BR). |

---

## 📊 Resumo

| Status | Quantidade |
|--------|-----------|
| ✅ Corrigido | 39 |
| ❌ Pendente | 7 |
| **Total** | **46** |
