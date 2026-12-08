# SPEC-005 · Persistência e histórico permanente

| Status | Fase | Depende de |
|---|---|---|
| 📝 proposta | Dados | SPEC-001 |

## Contexto

As amostras de velocidade ficam em `InMemorySampleStore`
(`backend/src/netmap/infrastructure/in_memory_sample_store.py`): somem quando a API
reinicia e só cobrem 24 h. Também não há registro de quais aparelhos já passaram pela
rede, nem de quando um nó mudou de caminho.

## Objetivo

Guardar de forma permanente as amostras, a topologia ao longo do tempo e os alertas,
para responder perguntas como "qual foi o pico da semana?" ou "desde quando o
PrimeiroAndar está com sinal fraco?".

## Escopo

- **Dentro:** banco, esquema, migrações, novos adaptadores das portas existentes,
  inventário de aparelhos, histórico de alertas.
- **Fora:** agregações e telas de histórico (SPEC-006).

## Decisão: PostgreSQL + TimescaleDB

| Opção | Prós | Contras |
|---|---|---|
| SQLite | zero infraestrutura | sem concorrência real de escrita; não ensina o que o mercado usa |
| **PostgreSQL + TimescaleDB** | SQL padrão de mercado + séries temporais (hypertables, compressão, retenção, agregados contínuos) | uma extensão a mais |
| InfluxDB | feito para séries temporais | segundo banco para os dados relacionais |

Escolha: **PostgreSQL 16 com TimescaleDB**. Um banco só, para dados relacionais
(aparelhos, alertas) e temporais (amostras). Registrar como ADR.

## Requisitos

- **RF1** Amostras por ponto de acesso **e por ligação** (não só por ponto), a cada coleta.
- **RF2** Inventário de aparelhos: primeiro e último visto, nome mais recente, MAC
  anonimizável (hash) e apelido editável.
- **RF3** Histórico de topologia: registrar quando um aparelho ou nó muda de `upstream`.
- **RF4** Histórico de alertas com início, fim e duração.
- **RF5** A porta `SampleStore` ganha consultas por intervalo; o caso de uso
  `GetAccessPointStats` funciona igual com memória ou banco (escolha no `container.py`).
- **RNF1** Escrita em lote: uma transação por coleta.
- **RNF2** Retenção: dados brutos 30 dias (política do Timescale); compressão após 7 dias.
- **RNF3** Migrações versionadas (Alembic), aplicadas no start por um job separado,
  nunca pela própria API.
- **RNF4** Consultas de estatística de 7 dias em menos de 300 ms.

## Desenho

```mermaid
erDiagram
    device ||--o{ link_sample : "origem"
    device ||--o{ topology_change : "muda de upstream"
    device ||--o{ alert : "afeta"
    device {
        uuid id PK
        text mac_hash UK
        text name
        text alias
        text kind
        timestamptz first_seen
        timestamptz last_seen
    }
    link_sample {
        timestamptz at "hypertable"
        uuid source_id FK
        uuid target_id FK
        float download_bps
        float upload_bps
        float capacity_down_bps
        float signal_dbm
        text band
    }
    internet_sample {
        timestamptz at "hypertable"
        float download_bps
        float upload_bps
        float latency_ms
        bool online
    }
    topology_change {
        timestamptz at
        uuid device_id FK
        uuid from_upstream
        uuid to_upstream
    }
    alert {
        uuid id PK
        text kind
        uuid device_id FK
        timestamptz started_at
        timestamptz ended_at
    }
```

Mudanças por camada:

- **domain:** novas entidades `Device` e `TopologyChange`; portas `DeviceRepository`,
  `AlertRepository`; `SampleStore` com `history(since, until)`.
- **application:** `RecordSnapshot` (grava amostras, atualiza inventário, detecta
  mudanças de upstream e abre/fecha alertas), substituindo `CollectAccessPointSamples`.
- **infrastructure:** `infrastructure/persistence/` com SQLAlchemy 2 (async, asyncpg),
  modelos, repositórios e Alembic. Unit of Work para a transação por coleta.
- **presentation:** nenhuma mudança de rota nesta spec.

## Critérios de aceite

- [ ] Reiniciar a API não zera a média nem o pico (com `since` antigo).
- [ ] Mover um nó mesh de lugar gera uma linha em `topology_change`.
- [ ] Um alerta de sinal fraco tem início e fim registrados quando o sinal melhora.
- [ ] `alembic upgrade head` num banco vazio cria tudo; `downgrade -1` desfaz a última migração.
- [ ] Testes de integração com Testcontainers cobrem os repositórios.
- [ ] Com `NETMAP_STORAGE=memory` o sistema funciona como hoje (sem banco).

## Tarefas

1. ADR da escolha do banco. 2. Serviço `postgres` (imagem TimescaleDB) no Compose.
3. Modelos + primeira migração. 4. `SqlSampleStore` e repositórios.
5. `RecordSnapshot` com Unit of Work. 6. Retenção e compressão. 7. Testes de integração.

## O que se aprende

Modelagem relacional e temporal, ORM assíncrono, migrações, Unit of Work, políticas de
retenção, como trocar um adaptador sem tocar no domínio (o ganho da Clean Architecture).
