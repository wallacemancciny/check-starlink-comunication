# SPEC-012 · Observabilidade

| Status | Fase | Depende de |
|---|---|---|
| 📝 proposta | Operação | SPEC-001, SPEC-008 |

## Contexto

Hoje só existe o log padrão do uvicorn e um `logger.warning` no coletor. Com agente,
API, workers e broker conversando, não dá para saber onde uma leitura se perdeu ou
por que a tela ficou lenta.

## Objetivo

Responder "o que está acontecendo e por quê?" com os três sinais (logs, métricas e
traces) correlacionados, e definir o que é "funcionando bem" com SLOs.

## Requisitos

- **RF1** **Logs estruturados** em JSON (`structlog`), com `trace_id`, `request_id`,
  `service`, `version`; nunca MAC ou IP em claro.
- **RF2** **Traces** com OpenTelemetry: requisição HTTP → caso de uso → gRPC → banco →
  publicação no broker → consumidor (propagação do `traceparent` nas mensagens).
- **RF3** **Métricas** técnicas (RED: taxa, erros, duração por rota; filas; pool do banco)
  e **de negócio**: velocidade da internet, sinal de cada nó mesh, aparelhos conectados,
  alertas abertos.
- **RF4** Stack local no perfil `obs` do Compose: OpenTelemetry Collector, Prometheus,
  Grafana, Loki (logs) e Tempo (traces).
- **RF5** Dashboards versionados em `ops/grafana/` (provisionados): "Saúde do sistema" e
  "Minha rede" (o NetMap no Grafana).
- **RF6** SLOs e alertas (Alertmanager):
  - disponibilidade do `/snapshot` ≥ 99,5% em 30 dias;
  - p95 do `/snapshot` < 300 ms;
  - atraso entre coleta e gravação < 10 s.
- **RNF1** Instrumentação automática onde existe (FastAPI, SQLAlchemy, aio-pika, gRPC) e
  manual só nos casos de uso.
- **RNF2** Overhead de instrumentação abaixo de 5% de latência.

## Desenho

```mermaid
flowchart LR
    api & worker & agent -- OTLP --> col["OTel Collector"]
    col --> prom["Prometheus"] & loki["Loki"] & tempo["Tempo"]
    prom & loki & tempo --> graf["Grafana"]
    prom --> am["Alertmanager"] --> notif["notificações (SPEC-010)"]
```

## Critérios de aceite

- [ ] Clicar num ponto lento do gráfico de latência leva ao trace e do trace aos logs daquela requisição.
- [ ] Um trace mostra o caminho agente → broker → worker → banco.
- [ ] O dashboard "Minha rede" mostra o sinal do PrimeiroAndar nas últimas 24 h.
- [ ] Derrubar o worker dispara o alerta de atraso de gravação.

## O que se aprende

Os três pilares da observabilidade, OpenTelemetry, propagação de contexto em sistemas
assíncronos, métricas RED/USE, SLI/SLO/error budget, dashboards como código.
