# SPEC-011 · Cache e resiliência

| Status | Fase | Depende de |
|---|---|---|
| 📝 proposta | Operação | SPEC-007 |

## Contexto

Cada requisição a `/snapshot` faz duas chamadas gRPC (antena e roteador). O leitor do
roteador reconecta quando falha (`router_grpc.py`), mas não há timeout por etapa,
retentativa com backoff, circuit breaker nem degradação: se o roteador não responde, a
tela inteira dá erro, mesmo com a antena funcionando.

## Objetivo

O sistema continua útil quando uma parte falha, e não sobrecarrega os equipamentos.

## Requisitos

- **RF1** Cache do último snapshot no Redis (TTL de 5 s); a API lê do cache, nunca
  direto da Starlink (depois da SPEC-008 só o agente fala com o equipamento).
- **RF2** **Degradação parcial:** se o roteador falhar e a antena não, a resposta traz a
  internet e marca a topologia como `stale` com o horário da última leitura boa.
- **RF3** Timeouts explícitos por chamada externa (gRPC 3 s, banco 2 s, broker 5 s).
- **RF4** Retentativa com backoff exponencial e jitter (`tenacity`) só em operações idempotentes.
- **RF5** Circuit breaker por equipamento: após 5 falhas seguidas, abre por 30 s.
- **RF6** Rate limit por IP e por usuário na API (Redis, token bucket); `429` com `Retry-After`.
- **RF7** Bulkhead: limite de concorrência para chamadas gRPC.
- **RNF1** Readiness (`/health/ready`) separado de liveness (`/health/live`): pronto só
  com banco e broker acessíveis.
- **RNF2** Teste de caos: derrubar banco, broker e Redis, um de cada vez, e registrar o comportamento.

## Desenho

- **application:** `GetNetworkSnapshot` aceita resultado parcial; novo campo
  `staleness` no snapshot.
- **infrastructure:** decorators de resiliência nos adaptadores; `RedisSnapshotCache`.
- **frontend:** selo "dados de 1 min atrás" quando `stale`.

## Critérios de aceite

- [ ] Com o roteador fora do ar, a tela mostra a internet e um aviso de topologia desatualizada.
- [ ] 100 requisições por segundo a `/snapshot` geram no máximo 1 leitura por segundo no equipamento.
- [ ] O circuito abre e fecha conforme configurado (visível nas métricas, SPEC-012).
- [ ] Ultrapassar o limite de requisições retorna `429` com `Retry-After`.

## O que se aprende

Padrões de estabilidade (timeout, retry, circuit breaker, bulkhead), degradação
graciosa, cache e invalidação, rate limiting, health checks corretos, engenharia de caos.
