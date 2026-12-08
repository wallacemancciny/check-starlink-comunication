# SPEC-008 · Processamento assíncrono: agente, workers e jobs

| Status | Fase | Depende de |
|---|---|---|
| 📝 proposta | Eventos | SPEC-007 |

## Contexto

O coletor roda como tarefa dentro da API (`main.py`, `lifespan`). Isso tem três
problemas: escalar a API duplica a coleta; a API precisa estar na rede de casa para
falar gRPC com a Starlink; e trabalho pesado (agregar, exportar, testar velocidade)
competiria com as requisições.

## Objetivo

Separar o sistema em processos com uma responsabilidade cada, conversando por
mensagens, e tirar da API todo trabalho que não é responder requisições.

## Processos

| Processo | Onde roda | Responsabilidade |
|---|---|---|
| `netmap-agent` | rede de casa (Raspberry Pi, NAS ou o próprio PC) | lê a Starlink via gRPC, publica `SnapshotCollected` e eventos |
| `netmap-api` | plataforma | responde HTTP e SSE; não coleta nada |
| `netmap-worker` | plataforma | consome eventos: grava, atualiza inventário, abre/fecha alertas |
| `netmap-scheduler` + workers Celery | plataforma | jobs agendados e sob demanda |

O agente só faz conexões de **saída** (AMQP sobre TLS): nenhuma porta da casa fica
exposta. Se o broker cair, o agente guarda as amostras num buffer local (SQLite) e
reenvia depois (**store-and-forward**).

## Jobs (Celery + Celery Beat)

| Job | Quando |
|---|---|
| Teste de velocidade (via agente, sob demanda ou agendado) | botão na tela / 3x ao dia |
| Relatório semanal (PDF/HTML por e-mail) | segunda, 8h |
| Limpeza e reprocessamento de agregados | diário |
| Export grande (CSV/Parquet) | sob demanda, com progresso |

Por que Celery para jobs e FastStream para eventos: Celery é o padrão de mercado para
tarefas agendadas e com resultado (status, progresso, retry); FastStream é melhor para
consumir fluxos de eventos de forma assíncrona. Ambos usam o mesmo RabbitMQ.

## Requisitos

- **RF1** Pacote `netmap.agent` reutiliza os adaptadores Starlink atuais e o `diff` de eventos.
- **RF2** API expõe `POST /api/v1/jobs/speedtest` → `202 Accepted` + `Location: /api/v1/jobs/{id}`;
  `GET /api/v1/jobs/{id}` mostra status e resultado.
- **RF3** O agente recebe comandos (ex.: rodar speedtest) por uma fila própria `agent.commands`.
- **RF4** Buffer local do agente com limite (ex.: 7 dias) e reenvio ordenado.
- **RF5** Desligamento gracioso: o worker termina a mensagem atual antes de sair.
- **RNF1** API sem nenhuma tarefa em segundo plano.
- **RNF2** Workers escalam horizontalmente sem duplicar efeitos (idempotência, SPEC-007).
- **RNF3** Jobs com timeout, retry exponencial e `acks_late`.

## Desenho

```mermaid
flowchart LR
    subgraph casa
        agent["netmap-agent"] --> buffer[("buffer local")]
    end
    agent -- "eventos" --> mq[("RabbitMQ")]
    mq -- "agent.commands" --> agent
    mq --> worker["netmap-worker"]
    api["netmap-api"] -- "POST /jobs → enfileira" --> mq
    beat["Celery Beat"] --> mq
    mq --> celery["Celery workers"]
    worker & celery --> db[("PostgreSQL")]
    api --> db
```

## Critérios de aceite

- [ ] A API roda sem acesso à rede de casa e continua mostrando dados (vindos do agente).
- [ ] Tirar o broker do ar por 10 min não perde amostras: o agente reenvia tudo depois.
- [ ] Clicar em "testar velocidade" mostra o progresso e o resultado na tela.
- [ ] Duas réplicas do worker processam eventos sem duplicar registros.
- [ ] `docker compose --profile events up` sobe todos os processos.

## O que se aprende

Separação de processos, padrão edge/agent, store-and-forward, filas de trabalho,
jobs agendados, `202 Accepted` com polling, desligamento gracioso, escala horizontal.
