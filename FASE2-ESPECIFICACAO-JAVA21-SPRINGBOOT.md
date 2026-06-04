# FASE 2 - Especificação de Atualização do Backend para Java 21 com Spring Boot

## 1. Visão Geral

**Projeto:** Fox-GP-Monitor
**Objetivo:** Migrar o backend de Python 3.12 (FastAPI) para Java 21 (Spring Boot 3.x)
**Frontend:** Mantido inalterado — Angular 19 + PO UI (consome API REST via `/api`)
**Banco de Dados:** Mantido — PostgreSQL 16 (schema compatível)
**Infraestrutura:** Docker / Docker Compose (atualizado)

---

## 2. Stack Tecnológica Atual vs. Proposto

| Camada | Atual (Python) | Proposto (Java 21) |
|--------|---------------|-------------------|
| **Linguagem** | Python 3.12+ | Java 21 (LTS) |
| **Framework Web** | FastAPI 0.115 | Spring Boot 3.4.x |
| **ORM** | SQLAlchemy 2.0 (async) | Spring Data JPA + Hibernate 6 |
| **Driver BD** | asyncpg | PostgreSQL JDBC (HikariCP) |
| **Migrations** | Alembic | Flyway |
| **CLI** | Typer | Spring Shell (picocli) |
| **Scraping** | Playwright + httpx | Playwright for Java (Microsoft) + WebClient/HttpClient |
| **HTTP Client** | httpx | Spring WebClient / Java HttpClient |
| **Agendador** | APScheduler | Spring Schedule ( @Scheduled / Quartz) |
| **Rate Limiting** | SlowAPI | Bucket4j / Spring Filter + Redis |
| **Validação** | Pydantic | Jakarta Validation / Spring Boot Validation |
| **Segurança** | CORS middleware | Spring Security (CORS + CSP) |
| **Serialização** | Pydantic / dict | Jackson (JSON) |
| **Configuração** | YAML + .env + env vars | application.yml + env vars + @ConfigurationProperties |
| **Retry** | tenacity | Spring Retry / Resilience4j |
| **Testes** | pytest + pytest-asyncio | JUnit 5 + Mockito + Testcontainers |
| **Build** | pip + requirements.txt | Gradle (Kotlin DSL) / Maven |
| **Container** | Docker (playwright:python) | Docker (Playwright Java + JRE 21) |
| **Logging** | logging (stdlib) | SLF4J + Logback |
| **Lint** | Ruff | Spotless + Checkstyle + PMD |

---

## 3. Estrutura de Diretórios do Novo Backend

```
monitor-backend/
|-- build.gradle.kts          # Gradle build (Kotlin DSL)
|-- settings.gradle.kts
|-- gradle.properties
|-- Dockerfile
|-- docker-compose.yml
|-- src/
|   |-- main/
|   |   |-- java/com/gupymonitor/
|   |   |   |-- GupyMonitorApplication.java     # @SpringBootApplication
|   |   |   |-- config/
|   |   |   |   |-- AppConfig.java              # @ConfigurationProperties (config.yaml)
|   |   |   |   |-- WebConfig.java              # CORS, Security Headers, Rate Limiting
|   |   |   |   |-- JacksonConfig.java           # ObjectMapper config
|   |   |   |-- domain/
|   |   |   |   |-- model/
|   |   |   |   |   |-- Job.java                 # @Entity
|   |   |   |   |   |-- ApplicationLog.java      # @Entity
|   |   |   |   |-- repository/
|   |   |   |   |   |-- JobRepository.java       # JpaRepository
|   |   |   |   |   |-- ApplicationLogRepository.java
|   |   |   |   |-- dto/
|   |   |   |   |   |-- JobDTO.java              # Record / DTO de resposta
|   |   |   |   |   |-- StatsDTO.java
|   |   |   |   |   |-- BulkViewRequest.java     # Record
|   |   |   |   |   |-- JobFilters.java          # Record / filtros de busca
|   |   |   |   |   |-- JobListResponse.java
|   |   |   |-- api/
|   |   |   |   |-- rest/
|   |   |   |   |   |-- HealthController.java    # @RestController
|   |   |   |   |   |-- JobController.java       # @RestController
|   |   |   |   |   |-- StatsController.java
|   |   |   |   |   |-- CollectController.java   # @RestController
|   |   |   |   |   |-- ExportController.java    # @RestController
|   |   |   |   |-- exception/
|   |   |   |   |   |-- GlobalExceptionHandler.java  # @ControllerAdvice
|   |   |   |   |   |-- JobNotFoundException.java
|   |   |   |-- service/
|   |   |   |   |-- JobService.java              # Lógica de negócio
|   |   |   |   |-- StatsService.java
|   |   |   |   |-- CollectService.java          # Orquestração de coleta
|   |   |   |   |-- ApplicationSyncService.java  # Sincronização de candidaturas
|   |   |   |   |-- ExportService.java           # CSV/JSON export
|   |   |   |   |-- NotificationService.java     # Notificações (Discord + Console)
|   |   |   |-- collector/
|   |   |   |   |-- BrowserManager.java          # Gerenciamento Playwright
|   |   |   |   |-- SearchCollector.java         # Coleta URLs via Playwright
|   |   |   |   |-- JobDetailCollector.java      # Extrai detalhes (httpx + Playwright)
|   |   |   |   |-- ApplicationCollector.java    # Sync candidaturas
|   |   |   |   |-- GupyPageParser.java          # Parsing de páginas Gupy
|   |   |   |   |-- NextDataExtractor.java       # Extrai __NEXT_DATA__ JSON
|   |   |   |-- scheduler/
|   |   |   |   |-- CollectScheduler.java        # @Scheduled / coleta periódica
|   |   |   |   |-- ApplicationSyncScheduler.java # @Scheduled / sync candidaturas
|   |   |   |-- cli/
|   |   |   |   |-- MonitorCommands.java         # Spring Shell commands
|   |   |   |-- notifier/
|   |   |   |   |-- ConsoleNotifier.java
|   |   |   |   |-- DiscordNotifier.java
|   |   |   |   |-- Notifier.java                # Interface
|   |   |-- resources/
|   |       |-- application.yml                  # Config principal
|   |       |-- application-dev.yml              # Config dev
|   |       |-- application-prod.yml             # Config prod
|   |       |-- db/migration/                    # Flyway migrations
|   |       |   |-- V1__initial_schema.sql
|   |-- test/
|       |-- java/com/gupymonitor/
|           |-- api/rest/
|           |   |-- JobControllerTest.java
|           |   |-- HealthControllerTest.java
|           |-- service/
|           |   |-- JobServiceTest.java
|           |   |-- CollectServiceTest.java
|           |-- collector/
|           |   |-- GupyPageParserTest.java
|           |-- config/
|               |-- AppConfigTest.java
```

---

## 4. Migração Detalhada por Módulo

### 4.1 Modelos / Entidades (src/models.py → domain/model/)

**Tabela `jobs`:**
```java
@Entity
@Table(name = "jobs")
public class Job {
    @Id
    private Integer id;                    // ID da vaga na Gupy

    @Column(nullable = false, length = 255)
    private String name;

    @Column(length = 255)
    private String company;

    @Column(columnDefinition = "TEXT")
    private String description;

    @Column(length = 50)
    private String workplaceType;

    @Column(length = 100)
    private String city;

    @Column(length = 50)
    private String state;

    @Column(length = 50)
    private String jobType;

    @Column
    private OffsetDateTime publishedDate;

    @Column
    private OffsetDateTime updatedAt;

    @Column(columnDefinition = "TEXT")
    private String url;

    @Column(columnDefinition = "JSONB")
    @Lob  // JSON column (PostgreSQL JSONB)
    @Convert(converter = JsonConverter.class)
    private Map<String, Object> rawJson;    // deferred loading via @Basic(fetch = LAZY)

    @Column(nullable = false)
    private boolean visualizada = false;

    @Column(nullable = false)
    private boolean inscrito = false;

    @Column(length = 50)
    private String statusCandidatura;

    @Column
    private OffsetDateTime aplicadoEm;

    @Column(nullable = false, updatable = false)
    private OffsetDateTime createdAt;

    @PrePersist
    void onCreate() {
        createdAt = OffsetDateTime.now(ZoneOffset.UTC);
    }
}
```

**Tabela `application_log`:**
```java
@Entity
@Table(name = "application_log")
public class ApplicationLog {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private Integer jobId;

    @Column(length = 50)
    private String status;

    @Column
    private OffsetDateTime checkedAt;
}
```

**Observações:**
- `raw_json` migrado de `deferred(Column(JSON))` para `@Basic(fetch = FetchType.LAZY)` com coluna JSONB
- `created_at` usa `@PrePersist` (server_default no PostgreSQL será mantido via Flyway)
- `to_dict()` substituído por DTOs via `JobDTO` (record) com conversão Jackson
- Datas migradas de `datetime` (Python) para `OffsetDateTime` (Java 21)
- `__NEXT_DATA__` raw JSON armazenado como `Map<String, Object>` com conversão via Hibernate Types ou Jackson

### 4.2 Repositórios (database.py + operações CRUD → Spring Data JPA)

**JobRepository.java:**
```java
public interface JobRepository extends JpaRepository<Job, Integer>, JpaSpecificationExecutor<Job> {

    @Query("SELECT COUNT(j) FROM Job j WHERE j.visualizada = false")
    long countNovas();

    @Query("SELECT COUNT(j) FROM Job j WHERE j.visualizada = true")
    long countVisualizadas();

    @Query("SELECT COUNT(j) FROM Job j WHERE j.inscrito = true")
    long countInscritas();

    @Modifying
    @Query("UPDATE Job j SET j.visualizada = true WHERE j.id IN :ids")
    int bulkMarkViewed(@Param("ids") List<Integer> ids);
}
```

**Specifications para filtros avançados:**
```java
public class JobSpecifications {
    public static Specification<Job> searchByTerm(String term) {
        return (root, query, cb) -> {
            String pattern = "%" + term.toLowerCase() + "%";
            return cb.or(
                cb.like(cb.lower(root.get("name")), pattern),
                cb.like(cb.lower(root.get("company")), pattern)
            );
        };
    }

    public static Specification<Job> byStatus(String status) {
        return switch (status) {
            case "novas" -> (root, q, cb) -> cb.isFalse(root.get("visualizada"));
            case "visualizadas" -> (root, q, cb) -> cb.isTrue(root.get("visualizada"));
            case "inscritas" -> (root, q, cb) -> cb.isTrue(root.get("inscrito"));
            default -> Specification.where(null);
        };
    }
}
```

### 4.3 API REST (src/web/app.py → api/rest/)

**Mapeamento de Endpoints:**

| Método | Path | Controlador | Status |
|--------|------|-------------|--------|
| GET | `/health` | `HealthController` | Público |
| GET | `/api/health` | `HealthController` | Público |
| GET | `/api/jobs` | `JobController.listJobs()` | Rate limited |
| GET | `/api/jobs/{id}` | `JobController.getJob()` | Rate limited |
| GET | `/api/stats` | `StatsController.getStats()` | Rate limited |
| POST | `/api/jobs/bulk/view` | `JobController.bulkMarkViewed()` | Rate limited |
| POST | `/api/jobs/{id}/view` | `JobController.markViewed()` | Rate limited |
| POST | `/api/jobs/{id}/apply` | `JobController.markApplied()` | Rate limited |
| POST | `/api/collect` | `CollectController.triggerCollect()` | Rate limited (5/min) |
| GET | `/api/jobs/export` | `ExportController.exportJobs()` | Rate limited (5/min) |

**Exemplo de Controller:**
```java
@RestController
@RequestMapping("/api/jobs")
public class JobController {

    private final JobService jobService;

    @GetMapping
    @RateLimited("60/minute")
    public ResponseEntity<JobListResponse> listJobs(
            @RequestParam(defaultValue = "false") boolean novas,
            @RequestParam(defaultValue = "false") boolean visualizadas,
            @RequestParam(defaultValue = "false") boolean inscritas,
            @RequestParam(defaultValue = "50") int limit,
            @RequestParam(defaultValue = "0") int offset,
            @RequestParam(required = false) String search,
            @RequestParam(defaultValue = "false") boolean brief) {

        var filters = new JobFilters(novas, visualizadas, inscritas, search, limit, offset);
        return ResponseEntity.ok(jobService.listJobs(filters, brief));
    }

    @GetMapping("/{jobId}")
    public ResponseEntity<JobDTO> getJob(@PathVariable int jobId) {
        return ResponseEntity.ok(jobService.getJob(jobId));
    }

    @PostMapping("/bulk/view")
    public ResponseEntity<Map<String, Object>> bulkMarkViewed(@Valid @RequestBody BulkViewRequest request) {
        int updated = jobService.bulkMarkViewed(request.ids());
        return ResponseEntity.ok(Map.of("success", true, "updated", updated));
    }

    @PostMapping("/{jobId}/view")
    public ResponseEntity<Map<String, Object>> markViewed(@PathVariable int jobId) {
        jobService.markViewed(jobId);
        return ResponseEntity.ok(Map.of("success", true));
    }

    @PostMapping("/{jobId}/apply")
    public ResponseEntity<Map<String, Object>> markApplied(@PathVariable int jobId) {
        jobService.markApplied(jobId);
        return ResponseEntity.ok(Map.of("success", true));
    }
}
```

**Tratamento de Exceções:**
```java
@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(JobNotFoundException.class)
    public ResponseEntity<Map<String, String>> handleNotFound(JobNotFoundException ex) {
        return ResponseEntity.status(404).body(Map.of("detail", ex.getMessage()));
    }

    @ExceptionHandler(ConstraintViolationException.class)
    public ResponseEntity<Map<String, String>> handleValidation(ConstraintViolationException ex) {
        return ResponseEntity.badRequest().body(Map.of("detail", ex.getMessage()));
    }
}
```

### 4.4 Serviços (scheduler.py + main.py → service/)

**JobService — orquestra todas as operações de negócio:**
```java
@Service
@Transactional
public class JobService {

    private final JobRepository jobRepository;

    public JobListResponse listJobs(JobFilters filters, boolean brief) {
        var spec = Specification.where(JobSpecifications.byStatus(filters.status()))
            .and(filters.search() != null ? JobSpecifications.searchByTerm(filters.search()) : null);

        var page = jobRepository.findAll(spec,
            PageRequest.of(filters.offset() / filters.limit(), filters.limit(),
                Sort.by(Sort.Direction.DESC, "publishedDate").nullsLast()));

        var jobs = page.getContent().stream()
            .map(job -> JobDTO.fromEntity(job, !brief))
            .toList();

        return new JobListResponse(jobs, page.getTotalElements(), filters.offset());
    }

    public JobDTO getJob(int jobId) {
        return jobRepository.findById(jobId)
            .map(job -> JobDTO.fromEntity(job, true))
            .orElseThrow(() -> new JobNotFoundException(jobId));
    }

    public void markViewed(int jobId) {
        var job = jobRepository.findById(jobId)
            .orElseThrow(() -> new JobNotFoundException(jobId));
        job.setVisualizada(true);
        jobRepository.save(job);
    }

    public void markApplied(int jobId) {
        var job = jobRepository.findById(jobId)
            .orElseThrow(() -> new JobNotFoundException(jobId));
        job.setInscrito(true);
        job.setAplicadoEm(OffsetDateTime.now(ZoneOffset.UTC));
        jobRepository.save(job);
    }

    public int bulkMarkViewed(List<Integer> ids) {
        return jobRepository.bulkMarkViewed(ids);
    }
}
```

### 4.5 Coletor (collector/ — scraping via Playwright + httpx)

**Arquitetura do Coletor em Java:**

```java
@Service
public class SearchCollector {

    private final BrowserManager browserManager;
    private final GupyPageParser gupyPageParser;

    public List<String> collectJobUrls(AppConfig config) {
        var url = buildUrl(config.getFilter());
        var maxPages = config.getMonitor().getMaxPages();
        var seen = new HashSet<String>();
        var ordered = new ArrayList<String>();

        try (var ctx = browserManager.createContext()) {
            var page = ctx.newPage();
            page.navigate(url, new Page.NavigateOptions().setWaitUntil(LoadState.DOMCONTENTLOADED));

            page.waitForSelector("a[href*=\"/job/\"]",
                new Page.WaitForSelectorOptions().setTimeout(15_000));

            collectLinks(page, seen, ordered);

            for (int click = 0; click < maxPages; click++) {
                var btn = page.locator("button:has-text('Carregar mais'), button:has-text('Ver mais')");
                if (btn.count() == 0) break;

                int before = ordered.size();
                btn.first().click(new Locator.ClickOptions().setTimeout(5_000));
                page.waitForTimeout(2_000);
                collectLinks(page, seen, ordered);

                if (ordered.size() == before) break;
            }

            page.close();
        }

        return ordered;
    }
}
```

**BrowserManager — abstração do Playwright:**
```java
@Component
public class BrowserManager implements AutoCloseable {

    private Playwright playwright;
    private Browser browser;

    @PostConstruct
    void init() {
        playwright = Playwright.create();
        browser = playwright.chromium().launch(new BrowserType.LaunchOptions()
            .setHeadless(true));
    }

    public BrowserContext createContext() {
        return browser.newContext(new Browser.NewContextOptions()
            .setUserAgent("Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...")
            .setLocale("pt-BR"));
    }

    @Override
    public void close() {
        if (browser != null) browser.close();
        if (playwright != null) playwright.close();
    }
}
```

**JobDetailCollector — extração httpx + fallback Playwright:**
```java
@Service
public class JobDetailCollector {

    private final WebClient webClient;
    private final BrowserManager browserManager;

    // httpx extraction (primary)
    public Optional<JobRawData> extractViaHttpx(String url) {
        return webClient.get()
            .uri(url)
            .retrieve()
            .bodyToMono(String.class)
            .map(this::parseNextData)
            .flatMap(Mono::fromOptional)
            .blockOptional();
    }

    // Playwright fallback
    public Optional<JobRawData> extractViaPlaywright(String url) {
        try (var ctx = browserManager.createContext()) {
            var page = ctx.newPage();
            page.navigate(url);
            page.waitForSelector("[data-testid=\"job-title\"]", ...);

            var data = new JobRawData();
            data.setId(extractIdFromUrl(url));
            data.setName(page.locator("[data-testid=\"job-title\"], h1").innerText());
            // ... demais campos
            page.close();
            return Optional.of(data);
        } catch (Exception e) {
            log.error("Failed to extract via Playwright: {}", url, e);
            return Optional.empty();
        }
    }

    private Optional<JobRawData> parseNextData(String html) {
        var pattern = Pattern.compile(
            "<script id=\"__NEXT_DATA__\" type=\"application/json\">(.*?)</script>",
            Pattern.DOTALL);
        var matcher = pattern.matcher(html);
        if (!matcher.find()) return Optional.empty();

        try {
            var mapper = new ObjectMapper();
            var nextData = mapper.readTree(matcher.group(1));
            var job = nextData.path("props").path("pageProps").path("job");
            if (job.isMissingNode()) return Optional.empty();

            return Optional.of(normalizeJob(job));
        } catch (Exception e) {
            log.warn("Failed to parse __NEXT_DATA__", e);
            return Optional.empty();
        }
    }
}
```

**Retry com Resilience4j:**
```java
@Service
public class RetryableCollector {

    @Retry(name = "gupyApi", fallbackMethod = "fallbackExtract")
    public List<JobRawData> extractJobDetails(List<String> urls) {
        // ... httpx extraction with retry
    }

    public List<JobRawData> fallbackExtract(List<String> urls, Exception ex) {
        log.warn("httpx failed, falling back to Playwright", ex);
        return urls.stream()
            .map(url -> detailCollector.extractViaPlaywright(url))
            .filter(Optional::isPresent)
            .map(Optional::get)
            .toList();
    }
}
```

**ApplicationCollector — sync candidaturas:**
```java
@Service
public class ApplicationCollector {

    public List<ApplicationData> syncApplications(String sessionCookie) {
        try (var ctx = browserManager.createContext()) {
            ctx.addCookies(List.of(new Cookie("__session", sessionCookie)
                .setDomain(".gupy.io").setPath("/")));

            var page = ctx.newPage();
            page.navigate("https://portal.gupy.io/my/applications",
                new Page.NavigateOptions().setWaitUntil(LoadState.DOMCONTENTLOADED));
            page.waitForTimeout(3_000);

            if (page.url().contains("login.gupy.io")) {
                log.warn("Session expired");
                return List.of();
            }

            var cards = page.querySelectorAll("[data-testid=\"application-card\"]");
            return cards.stream()
                .map(card -> extractApplicationData(card))
                .filter(Objects::nonNull)
                .toList();
        }
    }
}
```

### 4.6 Agendador (scheduler.py → scheduler/)

```java
@Configuration
@EnableScheduling
public class CollectScheduler {

    private final CollectService collectService;
    private final ApplicationSyncService applicationSyncService;
    private final AppConfig config;

    @Scheduled(fixedDelayString = "#{@appConfig.monitor.intervalMinutes * 60 * 1000}")
    public void scheduledCollection() {
        collectService.runCollectCycle();
    }

    @Scheduled(fixedDelayString = "#{@appConfig.applications.intervalMinutes * 60 * 1000}")
    public void scheduledApplicationSync() {
        if (config.getApplications().isSync()) {
            applicationSyncService.sync();
        }
    }
}
```

**Para evitar execuções concorrentes:**
```java
@Component
public class CollectScheduler {

    private final CollectService collectService;
    private final AtomicBoolean running = new AtomicBoolean(false);
    private final AppConfig config;

    @Scheduled(fixedDelay = 10_000) // check every 10s
    public void tryCollect() {
        if (!running.compareAndSet(false, true)) return;
        try {
            // check if interval has passed
            collectService.runCollectCycle();
        } finally {
            running.set(false);
        }
    }
}
```

### 4.7 Notificador (notifier/ → notifier/)

```java
public interface Notifier {
    void notifyNewJobs(List<JobDTO> newJobs, int updatedCount);
}

@Component
public class ConsoleNotifier implements Notifier {
    @Override
    public void notifyNewJobs(List<JobDTO> jobs, int updatedCount) {
        if (jobs.isEmpty() && updatedCount == 0) return;

        log.info("{} new jobs, {} updated", jobs.size(), updatedCount);
        System.out.println("\n============================================================");
        System.out.printf("  NOVAS VAGAS REMOTAS ENCONTRADAS (%d)%n", jobs.size());
        if (updatedCount > 0) {
            System.out.printf("  %d vagas existentes atualizadas.%n", updatedCount);
        }
        // ... formatação detalhada no console
    }
}

@Component
public class DiscordNotifier implements Notifier {

    private final WebClient webClient;

    @Override
    public void notifyNewJobs(List<JobDTO> jobs, int updatedCount) {
        if (discordWebhookUrl == null || discordWebhookUrl.isBlank()) return;

        var embeds = jobs.stream()
            .map(this::toEmbed)
            .toList();

        // Envia em lotes de 10 (limite do Discord)
        List<List<EmbedDTO>> batches = Lists.partition(embeds, 10);
        batches.forEach(batch -> {
            var payload = Map.of("embeds", batch);
            webClient.post().uri(discordWebhookUrl)
                .bodyValue(payload)
                .retrieve()
                .toBodilessEntity()
                .retryWhen(Retry.backoff(3, Duration.ofSeconds(1)))
                .block();
        });
    }
}
```

### 4.8 Configuração (config.py → application.yml + @ConfigurationProperties)

**application.yml:**
```yaml
server:
  port: 8000

spring:
  datasource:
    url: ${DATABASE_URL:jdbc:postgresql://localhost:5432/fox_gp_monitor}
    username: ${DB_USER:gupy}
    password: ${DB_PASSWORD:changeme}
    hikari:
      maximum-pool-size: 5
      minimum-idle: 2
      idle-timeout: 300000
      connection-timeout: 20000
      pool-name: GupyMonitorPool
  jpa:
    hibernate:
      ddl-auto: validate   # Flyway gerencia o schema
    open-in-view: false
    properties:
      hibernate:
        jdbc:
          batch_size: 20
        format_sql: true
  flyway:
    enabled: true
    locations: classpath:db/migration

app:
  filter:
    workplace-types:
      - remote
    sort-by: publishedDate
    search-term: ""
    state: ""
    city: ""
  monitor:
    interval-minutes: 30
    max-pages: 5
  notifications:
    console: true
    discord: false
  applications:
    sync: false
    interval-minutes: 60

app-config:
  discord-webhook-url: ${DISCORD_WEBHOOK_URL:}
  gupy-session-cookie: ${GUPY_SESSION_COOKIE:}
  cors-origins: ${CORS_ORIGINS:http://localhost:4200}
```

**AppConfig.java:**
```java
@Configuration
@ConfigurationProperties(prefix = "app-config")
public class AppConfig {
    private String discordWebhookUrl;
    private String gupySessionCookie;
    private String corsOrigins;

    private Filter filter = new Filter();
    private Monitor monitor = new Monitor();
    private Notifications notifications = new Notifications();
    private Applications applications = new Applications();

    // getters/setters/records internos

    @PostConstruct
    void validate() {
        if (corsOrigins == null) corsOrigins = "http://localhost:4200";
    }
}
```

### 4.9 Segurança / CSP / CORS

```java
@Configuration
public class WebConfig implements WebMvcConfigurer {

    @Value("${app-config.cors-origins}")
    private String corsOrigins;

    @Bean
    public FilterRegistrationBean<CorsFilter> corsFilter() {
        var config = new CorsConfiguration();
        if ("*".equals(corsOrigins)) {
            config.addAllowedOriginPattern("*");
        } else {
            Arrays.stream(corsOrigins.split(","))
                .map(String::trim)
                .forEach(config::addAllowedOrigin);
        }
        config.addAllowedMethod("*");
        config.addAllowedHeader("*");
        config.setAllowCredentials(!"*".equals(corsOrigins));

        var source = new UrlBasedCorsConfigurationSource();
        source.registerCorsConfiguration("/api/**", config);
        return new FilterRegistrationBean<>(new CorsFilter(source));
    }

    @Bean
    public FilterRegistrationBean<SecurityHeadersFilter> securityHeadersFilter() {
        var filter = new SecurityHeadersFilter();
        return new FilterRegistrationBean<>(filter);
    }
}
```

**SecurityHeadersFilter (CSP, X-Frame-Options, etc.):**
```java
@Component
public class SecurityHeadersFilter extends OncePerRequestFilter {
    @Override
    protected void doFilterInternal(HttpServletRequest request,
            HttpServletResponse response, FilterChain chain) throws IOException, ServletException {
        response.setHeader("Content-Security-Policy",
            "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; ...");
        response.setHeader("X-Content-Type-Options", "nosniff");
        response.setHeader("X-Frame-Options", "DENY");
        response.setHeader("Referrer-Policy", "strict-origin-when-cross-origin");
        response.setHeader("Permissions-Policy",
            "camera=(), microphone=(), geolocation=(), interest-cohort=()");
        chain.doFilter(request, response);
    }
}
```

### 4.10 Rate Limiting (Bucket4j)

```java
@Configuration
public class RateLimitingConfig {

    @Bean
    @ConditionalOnProperty(name = "rate-limit.enabled", havingValue = "true", matchIfMissing = true)
    public FilterRegistrationBean<RateLimitingFilter> rateLimitingFilter(ObjectMapper mapper) {
        var filter = new RateLimitingFilter(mapper);
        return new FilterRegistrationBean<>(filter);
    }
}

@Component
public class RateLimitingFilter extends OncePerRequestFilter {

    private final Map<String, Bucket> buckets = new ConcurrentHashMap<>();
    private final ObjectMapper mapper;

    @Override
    protected void doFilterInternal(HttpServletRequest request,
            HttpServletResponse response, FilterChain chain) throws IOException, ServletException {

        var path = request.getRequestURI();
        var limit = resolveLimit(path);

        if (limit > 0) {
            var key = request.getRemoteAddr() + ":" + path;
            var bucket = buckets.computeIfAbsent(key, k ->
                Bucket.builder()
                    .addLimit(Bandwidth.simple(limit, Duration.ofMinutes(1)))
                    .build());

            if (!bucket.tryConsume(1)) {
                response.setStatus(429);
                response.setContentType("application/json");
                mapper.writeValue(response.getWriter(),
                    Map.of("detail", "Rate limit exceeded. Try again later."));
                return;
            }
        }

        chain.doFilter(request, response);
    }

    private int resolveLimit(String path) {
        if (path.matches("/api/collect|/api/jobs/export")) return 5;
        if (path.startsWith("/api/")) return 60;
        return 0; // sem limite
    }
}
```

### 4.11 CLI (Typer → Spring Shell / picocli)

```java
@ShellComponent
public class MonitorCommands {

    private final CollectService collectService;
    private final JobService jobService;
    private final AppConfig config;

    @ShellMethod("Start continuous monitoring (APScheduler)")
    public void monitor() {
        log.info("Monitor started");
        // Scheduling already handled by @Scheduled
    }

    @ShellMethod("Run a single collection cycle")
    public void collect() {
        collectService.runCollectCycle();
    }

    @ShellMethod("List stored jobs with filters")
    public void list(
        @ShellOption(defaultValue = "false") boolean novas,
        @ShellOption(defaultValue = "false") boolean visualizadas,
        @ShellOption(defaultValue = "false") boolean inscritas,
        @ShellOption(defaultValue = "50") int limit) {

        var filters = new JobFilters(novas, visualizadas, inscritas, null, limit, 0);
        var response = jobService.listJobs(filters, true);

        System.out.printf("\n%-8s %-25s %-40s %-10s %-10s%n",
            "ID", "Empresa", "Vaga", "Tipo", "Status");
        System.out.println("-".repeat(100));
        response.jobs().forEach(j -> {
            var status = (j.visualizada() ? "visto" : "")
                + (j.inscrito() ? ",inscrito" : "");
            System.out.printf("%-8d %-25s %-40s %-10s %-10s%n",
                j.id(), j.company(), j.name(), j.workplaceType(), status);
        });
    }
}
```

### 4.12 Configuração de Build (Gradle Kotlin DSL)

```kotlin
plugins {
    java
    id("org.springframework.boot") version "3.4.5"
    id("io.spring.dependency-management") version "1.1.7"
    id("org.flywaydb.flyway") version "10.22.0"
}

group = "com.gupymonitor"
version = "2.0.0"

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }
}

repositories {
    mavenCentral()
}

val resilience4jVersion = "2.2.0"

dependencies {
    // Spring Boot
    implementation("org.springframework.boot:spring-boot-starter-web")
    implementation("org.springframework.boot:spring-boot-starter-data-jpa")
    implementation("org.springframework.boot:spring-boot-starter-validation")

    // Database
    runtimeOnly("org.postgresql:postgresql:42.7.5")
    implementation("org.flywaydb:flyway-core")
    implementation("org.flywaydb:flyway-database-postgresql")

    // Playwright
    implementation("com.microsoft.playwright:playwright:1.48.0")

    // HTTP Client (reactive for httpx-style)
    implementation("org.springframework.boot:spring-boot-starter-webflux")

    // Resilience4j (retry)
    implementation("io.github.resilience4j:resilience4j-spring-boot3:$resilience4jVersion")
    implementation("io.github.resilience4j:resilience4j-retry:$resilience4jVersion")

    // Rate Limiting
    implementation("com.bucket4j:bucket4j-core:8.9.0")

    // Config
    implementation("org.springframework.boot:spring-boot-configuration-processor")
    annotationProcessor("org.springframework.boot:spring-boot-configuration-processor")

    // CLI (Spring Shell)
    implementation("org.springframework.shell:spring-shell-starter:3.4.0")

    // YAML
    implementation("org.yaml:snakeyaml:2.3")

    // Logging
    implementation("net.logstash.logback:logstash-logback-encoder:8.0")

    // Jackson (JSON columns)
    implementation("com.fasterxml.jackson.datatype:jackson-datatype-jsr310")
    implementation("com.fasterxml.jackson.core:jackson-databind")

    // Hibernate Types (JSONB)
    implementation("io.hypersistence:hypersistence-utils-hibernate-63:3.9.0")

    // Dev
    developmentOnly("org.springframework.boot:spring-boot-devtools")

    // Test
    testImplementation("org.springframework.boot:spring-boot-starter-test")
    testImplementation("org.springframework.boot:spring-boot-testcontainers")
    testImplementation("org.testcontainers:postgresql:1.20.5")
    testImplementation("org.testcontainers:testcontainers:1.20.5")
    testImplementation("org.junit.jupiter:junit-jupiter:5.12.1")
    testImplementation("org.mockito:mockito-core:5.17.0")
}

tasks.withType<Test> {
    useJUnitPlatform()
}

flyway {
    url = System.getenv("DATABASE_URL") ?: "jdbc:postgresql://localhost:5432/fox_gp_monitor"
    user = System.getenv("DB_USER") ?: "gupy"
    password = System.getenv("DB_PASSWORD") ?: "changeme"
}
```

### 4.13 Dockerfile Atualizado

```dockerfile
# Stage 1: Build
FROM gradle:8.12-jdk21 AS build
WORKDIR /app
COPY build.gradle.kts settings.gradle.kts ./
COPY src/ ./src/
RUN gradle build --no-daemon -x test

# Stage 2: Runtime
FROM eclipse-temurin:21-jre
WORKDIR /app

# Instalar dependências do Chromium para Playwright
RUN apt-get update && apt-get install -y \
    libnss3 libnspr4 libatk1.0-0 libatk-bridge2.0-0 libcups2 \
    libdrm2 libdbus-1-3 libxkbcommon0 libxcomposite1 libxdamage1 \
    libxrandr2 libgbm1 libpango-1.0-0 libcairo2 libasound2 \
    --no-install-recommends && rm -rf /var/lib/apt/lists/*

COPY --from=build /app/build/libs/monitor-backend-*.jar app.jar

# Frontend compilado (copiado do build do Angular)
COPY fox-gp-monitor-ui/dist/ ./fox-gp-monitor-ui/dist/

RUN useradd -m -u 1000 appuser
USER appuser

HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

EXPOSE 8000

ENTRYPOINT ["java", "-jar", "app.jar"]
```

### 4.14 docker-compose.yml Atualizado

```yaml
services:
  db:
    image: postgres:16-alpine
    restart: unless-stopped
    environment:
      POSTGRES_DB: fox_gp_monitor
      POSTGRES_USER: gupy
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U gupy -d fox_gp_monitor"]
      interval: 5s
      timeout: 5s
      retries: 5

  app:
    build:
      context: .
      dockerfile: Dockerfile
    restart: unless-stopped
    depends_on:
      db:
        condition: service_healthy
    environment:
      DATABASE_URL: jdbc:postgresql://gupy:${DB_PASSWORD}@db:5432/fox_gp_monitor
      GUPY_SESSION_COOKIE: ${GUPY_SESSION_COOKIE:-}
      DISCORD_WEBHOOK_URL: ${DISCORD_WEBHOOK_URL:-}
    volumes:
      - ./config.yaml:/app/config.yaml
    command: ["--spring.profiles.active=prod", "--app.mode=daemon"]

  web:
    build:
      context: .
      dockerfile: Dockerfile
    restart: unless-stopped
    depends_on:
      db:
        condition: service_healthy
    environment:
      DATABASE_URL: jdbc:postgresql://gupy:${DB_PASSWORD}@db:5432/fox_gp_monitor
      CORS_ORIGINS: ${CORS_ORIGINS:-http://localhost:4200}
    ports:
      - "8000:8000"
    command: ["--spring.profiles.active=prod", "--app.mode=api"]
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      start_period: 10s
      retries: 3

volumes:
  pgdata:

networks:
  default:
    name: fox-gp-monitor-network
```

---

## 5. Testes

| Suite | Tecnologia | Responsabilidade |
|-------|-----------|-----------------|
| Unitários | JUnit 5 + Mockito | Testar services, collectors (mock) |
| Integração | SpringBootTest + Testcontainers | Testar repositories com PostgreSQL real |
| API | WebMvcTest + MockMvc | Testar controllers com serialização |
| Testcontainers | Testcontainers (postgres) | Ambiente isolado para testes de banco |

**Exemplo de teste de API:**
```java
@WebMvcTest(JobController.class)
class JobControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private JobService jobService;

    @Test
    void listJobs_shouldReturnJobs() throws Exception {
        var jobs = List.of(new JobDTO(/* ... */));
        when(jobService.listJobs(any(), anyBoolean()))
            .thenReturn(new JobListResponse(jobs, 1, 0));

        mockMvc.perform(get("/api/jobs"))
            .andExpect(status().isOk())
            .andExpect(jsonPath("$.total").value(1));
    }
}
```

**Exemplo de teste de integração:**
```java
@SpringBootTest
@Testcontainers
class JobRepositoryTest {

    @Container
    static PostgreSQLContainer<?> postgres = new PostgreSQLContainer<>("postgres:16-alpine")
        .withDatabaseName("testdb")
        .withUsername("test")
        .withPassword("test");

    @DynamicPropertySource
    static void configure(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", postgres::getJdbcUrl);
        registry.add("spring.datasource.username", postgres::getUsername);
        registry.add("spring.datasource.password", postgres::getPassword);
    }

    @Autowired
    private JobRepository jobRepository;

    @Test
    void shouldSaveAndFindJob() {
        var job = new Job();
        job.setId(12345);
        job.setName("Desenvolvedor Java");
        job.setCompany("Empresa X");
        jobRepository.save(job);

        var found = jobRepository.findById(12345);
        assertThat(found).isPresent();
        assertThat(found.get().getName()).isEqualTo("Desenvolvedor Java");
    }
}
```

---

## 6. Considerações de Performance

| Aspecto | Python Atual | Java 21 Proposto |
|---------|-------------|-------------------|
| **Startup** | Instantâneo (interpretado) | ~3-5s (JVM + CDS + Spring) |
| **Throughput API** | ~500 req/s (uvicorn) | ~5000+ req/s (Tomcat virtual threads) |
| **Memória base** | ~80-150 MB | ~200-400 MB (JVM) |
| **Scraping (Playwright)** | Via subprocess Chromium | Via Playwright Java (mesmo subprocess) |
| **Virtual Threads** | N/A | Structured Concurrency (Java 21) |

**Uso de Virtual Threads (Java 21):**
```java
@Configuration
public class TomcatConfig {
    @Bean
    public TomcatProtocolHandlerCustomizer<?> protocolHandler() {
        return handler -> handler.setExecutor(Executors.newVirtualThreadPerTaskExecutor());
    }
}

// Para scraping concorrente:
try (var scope = new StructuredTaskScope.ShutdownOnFailure()) {
    var urlsFuture = scope.fork(() -> searchCollector.collectJobUrls(config));
    scope.join();
    scope.throwIfFailed();

    var urls = urlsFuture.get();
    var results = urls.stream()
        .map(url -> scope.fork(() -> detailCollector.extractJobDetails(url)))
        .map(future -> future.resultNow())
        .toList();
}
```

---

## 7. Plano de Migração

### Fase 2a — Fundação (Semanas 1-2)
1. Criar projeto Spring Boot com Gradle
2. Migrar modelos (Job, ApplicationLog) → JPA Entities
3. Migrar configuração (config.yaml → application.yml + @ConfigurationProperties)
4. Criar Flyway migration inicial (V1 = schema atual)
5. Implementar Repositories (Spring Data JPA)
6. Implementar endpoints de Health check
7. Configurar Dockerfile + docker-compose

### Fase 2b — API (Semanas 3-4)
8. Implementar JobController (list, get, view, apply, bulk)
9. Implementar StatsController
10. Implementar ExportController (CSV/JSON)
11. Implementar CollectController
12. Rate limiting com Bucket4j
13. Segurança (CORS, CSP, Security Headers)
14. GlobalExceptionHandler
15. Testes de API (MockMvc) + integração (Testcontainers)

### Fase 2c — Collectors (Semanas 5-7)
16. BrowserManager (Playwright Java)
17. SearchCollector (coleta URLs)
18. JobDetailCollector (httpx + Playwright fallback)
19. ApplicationCollector (sync candidaturas)
20. GupyPageParser + NextDataExtractor
21. Resilience4j retry policy
22. Testes de collector com mocks

### Fase 2d — Scheduler + CLI + Notifications (Semanas 8-9)
23. Scheduler (Spring @Scheduled + controle concorrência)
24. Notificadores (Console + Discord)
25. CLI (Spring Shell commands)
26. Testes integrados end-to-end

### Fase 2e — Infra + CI/CD (Semanas 10)
27. Atualizar Dockerfile multi-stage
28. Atualizar docker-compose.yml
29. Atualizar GitHub Actions workflows
30. Documentação final
31. Deploy de homologação

---

## 8. Riscos e Mitigações

| Risco | Impacto | Mitigação |
|-------|---------|-----------|
| Playwright Java API diferente da Python | Médio | Microsoft fornece bindings equivalentes; mas há diferenças na API assíncrona |
| Performance do scraping via JVM | Baixo | O overhead da JVM é irrelevante comparado ao tempo de carregamento de páginas |
| Quebra de compatibilidade de schema | Alto | Flyway com validação; rollback testado |
| Perda de funcionalidade durante migração | Alto | Manter versão Python rodando em paralelo; feature flags |
| Curva de aprendizado da equipe | Médio | Java 21 + Spring Boot é padrão de mercado; documentação extensa |
| JSONB com Hibernate | Médio | hypersistence-utils resolve mapeamento JSONB; testar com dados reais |

---

## 9. Compatibilidade com Frontend

**Nenhuma alteração no frontend Angular é necessária.** O contrato da API REST permanece idêntico:

- Mesmos endpoints (`/api/jobs`, `/api/stats`, etc.)
- Mesma estrutura de JSON (campos `snake_case`)
- Mesmos parâmetros de query (`novas`, `visualizadas`, `inscritas`, `search`, `limit`, `offset`)
- CORS configurado para `http://localhost:4200` (dev)

**Proxy de desenvolvimento (`proxy.conf.js`) inalterado:**
```javascript
const PROXY_CONFIG = {
  "/api": {
    "target": "http://localhost:8000",  // Spring Boot na porta 8000
    "secure": false,
    "logLevel": "warn"
  }
};
```

---

## 10. Métricas de Sucesso

- [ ] Todos os endpoints retornam respostas idênticas ao backend Python
- [ ] Testes unitários com cobertura > 85%
- [ ] Testes de integração com PostgreSQL via Testcontainers
- [ ] Scraping funcional com Playwright Java
- [ ] Migrações Flyway aplicadas sem erros
- [ ] pipeline CI/CD verde (build + test + lint)
- [ ] Frontend Angular operando sem alterações
- [ ] Docker build multi-stage < 500MB
- [ ] Startup da aplicação < 10s
- [ ] Throughput da API >= 1000 req/s (baseline para comparação)
