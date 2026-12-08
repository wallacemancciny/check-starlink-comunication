# SPEC-009 · Tempo real

| Status | Fase | Depende de |
|---|---|---|
| 📝 proposta | Eventos | SPEC-007 |

## Contexto

O frontend faz polling: `useNetworkSnapshot` a cada 2 s e `useAccessPointStats` a cada
3 s. Com várias abas abertas, cada uma consulta a API, e um alerta pode levar até 2 s
para aparecer.

## Objetivo

A API **empurra** para a tela cada snapshot novo e cada alerta, assim que acontecem.

## Decisão: Server-Sent Events

| Opção | Por que |
|---|---|
| **SSE** | o fluxo é só servidor → cliente; HTTP simples, reconexão automática, passa por proxies |
| WebSocket | bidirecional, que não é necessário aqui; fica como exercício para comandos ao vivo |

Com várias réplicas da API, cada uma assina o **Redis Pub/Sub** (alimentado por um
consumidor de `SnapshotCollected`) e repassa aos seus clientes.

## Requisitos

- **RF1** `GET /api/v1/stream` (`text/event-stream`) com eventos `snapshot`, `alert`, `stats`.
- **RF2** `Last-Event-ID` para retomar sem perder eventos recentes (buffer curto no Redis).
- **RF3** Heartbeat a cada 15 s.
- **RF4** No frontend, `useNetworkStream` substitui o polling; se o SSE falhar, volta
  para o polling automaticamente.
- **RNF1** Do evento no broker até a tela em menos de 500 ms (p95).
- **RNF2** 1.000 conexões simultâneas por réplica.

## Critérios de aceite

- [ ] Com a aba aberta, o DevTools mostra uma conexão SSE e nenhuma requisição de polling.
- [ ] Um alerta aparece na tela em menos de 1 s após o evento.
- [ ] Derrubar e subir a API: a tela reconecta sozinha.
- [ ] Duas réplicas da API atrás de um balanceador entregam os mesmos eventos.

## O que se aprende

Push × pull, SSE e WebSocket, fan-out com Pub/Sub, reconexão e retomada, escala de
conexões longas.
