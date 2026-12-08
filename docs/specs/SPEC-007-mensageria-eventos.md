# SPEC-007 · Mensageria e eventos de domínio

| Status | Fase | Depende de |
|---|---|---|
| 📝 proposta | Eventos | SPEC-005 |

## Contexto

Hoje tudo acontece dentro de um processo: o coletor
(`presentation/collector.py`) chama o caso de uso, que grava em memória. Os alertas são
recalculados a cada leitura e ninguém é avisado quando algo muda. Para ter agente
separado, notificações e tela em tempo real, as partes precisam conversar sem se
conhecer.

## Objetivo

Comunicação assíncrona entre agente, API e workers por **eventos de domínio**
publicados num broker, com entrega confiável.

## Decisão: RabbitMQ (com FastStream)

| Opção | Bom para | Por que não agora |
|---|---|---|
| **RabbitMQ** | filas de trabalho, roteamento por tópico, confirmação e DLQ simples | — |
| Kafka | log de eventos com replay e alto volume | volume de uma casa não justifica; fica como evolução (ADR) |
| Redis Streams | leve, já teremos Redis | menos recursos de roteamento e de operação |
| NATS | muito leve, ótimo para edge | menos presente em vagas |

**FastStream** dá consumidores assíncronos tipados (Pydantic) e gera documentação
**AsyncAPI**. Kafka entra como exercício opcional: trocar o adaptador do broker sem
tocar nos casos de uso.

## Eventos

| Evento | Quando | Consumidores |
|---|---|---|
| `SnapshotCollected` | a cada coleta do agente | gravador (SPEC-005), tempo real (SPEC-009) |
| `DeviceJoined` / `DeviceLeft` | aparelho apareceu / sumiu | inventário, notificações |
| `UpstreamChanged` | nó ou aparelho trocou de caminho | histórico, notificações |
| `SignalDegraded` / `SignalRecovered` | qualidade cruzou o limiar | alertas, notificações |
| `InternetWentDown` / `InternetCameBack` | antena desconectou / voltou | alertas, notificações |
| `SpeedAnomalyDetected` | ver SPEC-006 | notificações |

Envelope padrão (CloudEvents): `id`, `type`, `source`, `time`, `subject`,
`datacontenttype`, `data`, mais `traceparent` (SPEC-012).

## Requisitos

- **RF1** O domínio gera eventos comparando o snapshot atual com o anterior
  (`domain/events.py`, função pura `diff(previous, current) -> list[DomainEvent]`).
- **RF2** Exchange `netmap.events` (topic); routing key = tipo do evento.
- **RF3** Cada consumidor tem fila própria com **dead-letter queue** e retentativas
  com backoff (3 tentativas).
- **RF4** **Transactional outbox** na API: o evento é gravado na mesma transação do dado
  e publicado por um relay, evitando "gravou mas não publicou".
- **RF5** Consumidores **idempotentes**: tabela `processed_event(id)` evita processar duas vezes.
- **RNF1** Entrega pelo menos uma vez; ordem garantida por `subject` (aparelho) quando necessário.
- **RNF2** Documentação AsyncAPI publicada junto com o OpenAPI.

## Desenho

```mermaid
sequenceDiagram
    participant Agent as netmap-agent
    participant MQ as RabbitMQ
    participant Rec as worker gravador
    participant DB as PostgreSQL
    participant Relay as outbox relay
    participant Not as worker notificações

    Agent->>MQ: SnapshotCollected
    MQ->>Rec: entrega
    Rec->>DB: grava amostras + outbox(SignalDegraded) na mesma transação
    Rec-->>MQ: ack
    Relay->>DB: lê outbox pendente
    Relay->>MQ: publica SignalDegraded
    MQ->>Not: entrega
    Not->>Not: idempotência por event.id
```

- **domain:** `DomainEvent` e eventos concretos; `diff` entre snapshots.
- **application:** porta `EventPublisher`; casos de uso publicam em vez de chamar uns aos outros.
- **infrastructure:** `messaging/rabbitmq.py` (FastStream), `persistence/outbox.py`, relay.

## Critérios de aceite

- [ ] Desligar um nó mesh gera `DeviceLeft` uma única vez.
- [ ] Derrubar o worker, gerar eventos e religá-lo: nenhum evento é perdido.
- [ ] Um consumidor que falha 3 vezes manda a mensagem para a DLQ, visível no painel do RabbitMQ.
- [ ] Reentregar a mesma mensagem não duplica efeitos.
- [ ] `docs/api/asyncapi.yaml` é gerado na CI.

## O que se aprende

Arquitetura orientada a eventos, eventos de domínio × eventos de integração,
CloudEvents, outbox, idempotência, DLQ e retentativas, semântica de entrega, AsyncAPI.
