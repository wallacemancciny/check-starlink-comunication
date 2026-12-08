# Roadmap · do MVP a um sistema de produção

O NetMap é usado como **caso de estudo universal**: o mesmo domínio (uma rede
doméstica Starlink com Wi‑Fi mesh) evolui passo a passo por todos os pilares que o
mercado cobra de um sistema de produção. Cada passo tem uma spec com objetivo,
requisitos, desenho, critérios de aceite e o que se aprende.

O domínio é pequeno de propósito: a complexidade vem da engenharia, não do negócio.
E ele tem problemas reais que justificam cada pilar: dados que chegam o tempo todo
(séries temporais), um coletor que precisa rodar **dentro** da rede de casa (edge),
eventos (nó caiu, sinal piorou) e gente querendo ser avisada.

## Onde estamos (v0.1)

- API FastAPI em Clean Architecture, frontend React + TypeScript.
- Dados reais da antena e do roteador Starlink via gRPC local.
- Coletor em segundo plano, histórico **em memória** (zera ao reiniciar).
- 26 testes no backend, CI no GitHub Actions.

## Arquitetura-alvo

```mermaid
flowchart LR
    subgraph casa["Rede de casa (edge)"]
        starlink["Antena / roteador Starlink"]
        agent["netmap-agent<br/>(coletor)"]
        starlink -- gRPC --> agent
    end

    subgraph plataforma["Plataforma"]
        broker[("RabbitMQ")]
        api["netmap-api<br/>(FastAPI)"]
        workers["workers<br/>(consumidores de eventos)"]
        jobs["jobs agendados<br/>(Celery Beat)"]
        db[("PostgreSQL<br/>+ TimescaleDB")]
        cache[("Redis")]
        notify["notificações<br/>(Telegram / e-mail / push)"]
    end

    subgraph obs["Observabilidade"]
        otel["OpenTelemetry Collector"]
        grafana["Grafana<br/>(Prometheus, Loki, Tempo)"]
    end

    web["Frontend<br/>(React)"]

    agent -- "amostras e eventos (AMQP, saída)" --> broker
    broker --> workers
    workers --> db
    workers --> notify
    jobs --> db
    api --> db
    api --> cache
    api -- "SSE (tempo real)" --> web
    web -- HTTPS --> api
    api & workers & agent -. "traces, métricas, logs" .-> otel --> grafana
```

A virada mais importante de arquitetura é separar o **agente** (que precisa estar na
rede de casa para falar gRPC com a Starlink) da **plataforma** (que pode estar na
nuvem). O agente só abre conexões de saída, então não é preciso expor nada da casa
para a internet.

## Matriz de pilares

| Pilar | Spec | Tecnologias | Status |
|---|---|---|---|
| Arquitetura limpa e DDD tático | já no MVP | Clean Architecture, portas e adaptadores | ✅ feito |
| Containers e ambiente de dev | [SPEC-001](specs/SPEC-001-containers-ambiente.md) | Docker, Docker Compose, Makefile, pre-commit, devcontainer | 📝 |
| CI/CD | [SPEC-002](specs/SPEC-002-ci-cd.md) | GitHub Actions, quality gates, SemVer, GHCR | 🟡 CI básica feita |
| Estratégia de testes | [SPEC-003](specs/SPEC-003-testes.md) | pytest, Testcontainers, Vitest, Playwright, k6, Schemathesis | 🟡 unitários feitos |
| Governança de API | [SPEC-004](specs/SPEC-004-governanca-api.md) | OpenAPI, RFC 9457, versionamento, cliente TS gerado | 📝 |
| Persistência e histórico permanente | [SPEC-005](specs/SPEC-005-persistencia.md) | PostgreSQL, TimescaleDB, SQLAlchemy 2 (async), Alembic | 📝 |
| Dados e analytics | [SPEC-006](specs/SPEC-006-dados-analytics.md) | continuous aggregates, retenção, export, detecção de anomalias | 📝 |
| Mensageria e eventos | [SPEC-007](specs/SPEC-007-mensageria-eventos.md) | RabbitMQ, FastStream, eventos de domínio, outbox, AsyncAPI | 📝 |
| Processamento assíncrono | [SPEC-008](specs/SPEC-008-processamento-assincrono.md) | agente separado, workers, Celery + Beat, idempotência | 📝 |
| Tempo real | [SPEC-009](specs/SPEC-009-tempo-real.md) | Server-Sent Events, Redis Pub/Sub | 📝 |
| Notificações | [SPEC-010](specs/SPEC-010-notificacoes.md) | Telegram Bot API, e-mail, Web Push | 📝 |
| Cache e resiliência | [SPEC-011](specs/SPEC-011-cache-resiliencia.md) | Redis, timeouts, retry com backoff, circuit breaker, rate limit | 📝 |
| Observabilidade | [SPEC-012](specs/SPEC-012-observabilidade.md) | OpenTelemetry, Prometheus, Grafana, Loki, Tempo, SLOs | 📝 |
| Segurança | [SPEC-013](specs/SPEC-013-seguranca.md) | OIDC (Keycloak), JWT, RBAC, secrets, SAST/SCA, OWASP | 📝 |
| Engenharia de frontend | [SPEC-014](specs/SPEC-014-frontend.md) | TanStack Query, Vitest + RTL, Storybook, a11y, PWA, i18n | 📝 |
| Nuvem e IaC | [SPEC-015](specs/SPEC-015-nuvem-iac.md) | Terraform, AWS (ECS Fargate, RDS, Amazon MQ, ElastiCache) ou Kubernetes + Helm | 📝 |

## Ordem sugerida

Cada fase deixa o sistema funcionando e entrega algo visível.

```mermaid
flowchart LR
    f1["Fase 1 · Fundação<br/>001 containers<br/>002 CI/CD<br/>003 testes<br/>004 API"]
    f2["Fase 2 · Dados<br/>005 persistência<br/>006 analytics"]
    f3["Fase 3 · Eventos<br/>007 mensageria<br/>008 assíncrono<br/>009 tempo real<br/>010 notificações"]
    f4["Fase 4 · Operação<br/>011 resiliência<br/>012 observabilidade<br/>013 segurança"]
    f5["Fase 5 · Produção<br/>014 frontend<br/>015 nuvem e IaC"]
    f1 --> f2 --> f3 --> f4 --> f5
```

1. **Fundação.** Sem containers e CI, todo o resto fica difícil de rodar e de confiar.
2. **Dados.** É o pedido mais concreto hoje: guardar o histórico de forma permanente.
3. **Eventos.** Com dados guardados, o coletor vira um agente independente que publica
   eventos; workers gravam, agregam e notificam; a tela passa a receber por push.
4. **Operação.** Com vários processos conversando, é preciso enxergar (observabilidade),
   aguentar falhas (resiliência) e proteger (segurança).
5. **Produção.** Frontend com padrões de mercado e a plataforma na nuvem, com IaC.

## Como cada spec é escrita

Todas seguem o mesmo formato ([modelo](specs/README.md)): contexto, objetivo, escopo,
requisitos funcionais e não funcionais, desenho com mudanças por camada, critérios de
aceite verificáveis, tarefas e o que se aprende. Decisões com alternativas viram
[ADRs](adr).
