# Requisitos — Fox-GP-Monitor

## 1. Objetivo
Aplicação para monitorar vagas **remotas** no portal [portal.gupy.io](https://portal.gupy.io/), armazenar em banco PostgreSQL via Docker, e permitir acompanhamento com flags de **visualizada** e **inscrito**.

---

## 2. Fonte de Dados

### 2.1. Portal (portal.gupy.io) — Next.js SPA
O portal é um SPA Next.js. As vagas são carregadas via JavaScript no cliente.

### 2.2. Job Search
**URL de busca com filtro remoto:**
```
https://portal.gupy.io/job-search/sortBy=publishedDate&workplaceTypes[]=remote
```
**Abordagem de coleta:**
- **Playwright** (headless Chromium) para renderizar a página de busca e extrair links das vagas (principal)
- A página lista vagas com paginação infinita (botão "Carregar mais")
- Campos extraídos: título, empresa, local, tipo (remoto), data de publicação

### 2.3. Job Detail (via requests)
Cada vaga individual (`https://portal.gupy.io/job/<id>`) contém `__NEXT_DATA__` com JSON completo:
- id, name, careerPage name, description, publishedDate, updatedAt
- workplaceType, addressCity, addressState
- type (effective, internship, etc.)
- disabilities, applicationDeadline, etc.

### 2.4. My Applications
`https://portal.gupy.io/my/applications` — Requer **login** (autenticação via cookies/sessão).
- Necessário injetar cookies de sessão autenticada no Playwright
- Extrair: jobId, status da candidatura (applied, in_progress, rejected, etc.)

---

## 3. Filtro (configurável via YAML)
Com base na URL `sortBy=publishedDate&workplaceTypes[]=remote`:
- **workplaceTypes[]**: remote, hybrid, on-site
- **sortBy**: publishedDate, relevance
- **searchTerm** (opcional): texto para buscar (ex.: "desenvolvedor")
- **state** (opcional): filtro por estado (UF)
- **city** (opcional): filtro por cidade

---

## 4. Flags por Vaga

| Flag | Descrição |
|------|-----------|
| `visualizada` | O usuário já visualizou a vaga (marcação manual ou automática ao abrir) |
| `inscrito` | O usuário se candidatou à vaga (marcação manual OU sincronizado do `my/applications`) |
| `aplicado_em` | Timestamp de quando se inscreveu |
| `status_candidatura` | Status atual (caso sincronizado): applied, in_progress, rejected, hired |

---

## 5. Stack

| Componente | Tecnologia |
|------------|-----------|
| Linguagem | Python 3.12 |
| Scraping | Playwright (Chromium headless) + httpx |
| Banco | PostgreSQL 16 (Docker) |
| ORM | SQLAlchemy + asyncpg |
| CLI | Typer |
| Agendador | APScheduler |
| Notificação | Console + Discord webhook |
| Config | YAML + .env |
| Containerização | Docker (app + db) |

---

## 6. Estrutura do Projeto

```
Fox-GP-Monitor/
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
├── config.yaml
├── src/
│   ├── __init__.py
│   ├── main.py                  # CLI (Typer)
│   ├── config.py                # Leitura config.yaml
│   ├── database.py              # SQLAlchemy models + engine
│   ├── collector/
│   │   ├── __init__.py
│   │   ├── search.py            # Playwright: busca vagas remotas
│   │   ├── job_detail.py        # requests: extrai __NEXT_DATA__
│   │   └── applications.py      # Playwright + sessão: my/applications
│   ├── models.py                # SQLAlchemy models (Job, Application)
│   ├── scheduler.py             # APScheduler
│   └── notifier/
│       ├── __init__.py
│       ├── console.py
│       └── discord.py
└── README.md
```

---

## 7. Fluxo de Funcionamento

### 7.1. Coleta de Vagas (a cada N minutos)
1. Playwright abre `job-search/sortBy=publishedDate&workplaceTypes[]=remote`
2. Rola a página clicando "Carregar mais" até esgotar
3. Extrai URLs das vagas (`a[href*="/job/"]`)
4. Para cada URL, faz requisição HTTP e extrai `__NEXT_DATA__` → job JSON
5. Insere/atualiza no banco (dedup por job.id)
6. Se é vaga nova → dispara notificação

### 7.2. Sincronização de Candidaturas (a cada N minutos)
1. Playwright abre `my/applications` com cookies de sessão
2. Extrai lista de vagas com status de candidatura
3. Atualiza flag `inscrito` e `status_candidatura` no banco

### 7.3. Marcações Manuais
- CLI: `fox-gp-monitor view <job-id>` → marca como visualizada
- CLI: `fox-gp-monitor apply <job-id>` → marca como inscrito
- CLI: `fox-gp-monitor list [--novas] [--visualizadas] [--inscritas]` → lista vagas

---

## 8. Banco de Dados

### Tabela: `jobs`
| Coluna | Tipo | Descrição |
|--------|------|-----------|
| id | INTEGER PK | ID da vaga na Gupy |
| name | VARCHAR(255) | Título da vaga |
| company | VARCHAR(255) | Nome da empresa (careerPage) |
| description | TEXT | Descrição completa |
| workplace_type | VARCHAR(50) | remote, hybrid, on-site |
| city | VARCHAR(100) | Cidade |
| state | VARCHAR(50) | Estado |
| job_type | VARCHAR(50) | effective, internship, etc. |
| published_date | TIMESTAMP | Data de publicação |
| updated_at | TIMESTAMP | Última atualização |
| url | TEXT | Link para a vaga |
| raw_json | JSONB | JSON completo do __NEXT_DATA__ |
| visualizada | BOOLEAN | DEFAULT FALSE |
| inscrito | BOOLEAN | DEFAULT FALSE |
| status_candidatura | VARCHAR(50) | Status da candidatura (se inscrito) |
| aplicado_em | TIMESTAMP | Quando se inscreveu |
| created_at | TIMESTAMP | Quando foi inserido no banco |

### Tabela: `application_log`
| Coluna | Tipo | Descrição |
|--------|------|-----------|
| id | SERIAL PK | |
| job_id | INTEGER FK | FK → jobs.id |
| status | VARCHAR(50) | applied, rejected, etc. |
| checked_at | TIMESTAMP | Momento da verificação |

---

## 9. Docker

```yaml
# docker-compose.yml
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: fox_gp_monitor
      POSTGRES_USER: gupy
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  app:
    build: .
    depends_on:
      - db
    environment:
      DATABASE_URL: postgresql+asyncpg://gupy:${DB_PASSWORD}@db:5432/fox_gp_monitor
    volumes:
      - ./config.yaml:/app/config.yaml
      - ./.env:/app/.env
    command: python -m src.main monitor
```

---

## 10. Riscos e Observações
- **Rate limit:** Gupy pode bloquear IP após muitas requisições — usar delays e retry.
- **Playwright:** Requer Chromium (~300MB na imagem Docker). Alternativa futura: encontrar API pública.
- **Sessão `my/applications`:** Cookies expiram — usuário precisará reautenticar periodicamente.
- **Mudanças no frontend:** A estrutura do `__NEXT_DATA__` e os seletores CSS podem mudar sem aviso.
- **Termos de uso:** Respeitar robots.txt e termos de serviço da Gupy.
