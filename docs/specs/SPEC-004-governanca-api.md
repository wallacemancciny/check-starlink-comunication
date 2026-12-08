# SPEC-004 · Governança de API

| Status | Fase | Depende de |
|---|---|---|
| 📝 proposta | Fundação | — |

## Contexto

A API já é versionada no caminho (`/api/v1`) e gera OpenAPI pelo FastAPI. Mas os
erros não têm formato padrão, o frontend escreve os tipos da API à mão
(`httpNetworkRepository.ts`) e não há regras para mudanças incompatíveis.

## Objetivo

Um contrato de API explícito, estável e verificado automaticamente, do qual o cliente
TypeScript é gerado.

## Requisitos

- **RF1** Erros no formato **Problem Details (RFC 9457)**: `type`, `title`, `status`,
  `detail`, `instance`, mais `code` próprio (ex.: `STARLINK_UNAVAILABLE`).
- **RF2** Cliente TypeScript gerado do OpenAPI (`openapi-typescript` + `openapi-fetch`),
  substituindo os DTOs escritos à mão.
- **RF3** Listagens paginadas por cursor quando existirem (histórico, SPEC-006).
- **RF4** Cabeçalhos: `X-Request-ID` (correlação), `ETag` / `If-None-Match` no snapshot.
- **RF5** OpenAPI versionado em `docs/api/openapi.json`; a CI falha se ele mudar sem
  o arquivo ser atualizado.
- **RF6** Detector de quebra de contrato (`oasdiff`) no PR: mudança incompatível em
  `v1` bloqueia o merge.
- **RNF1** Guia de estilo: nomes em `snake_case` no JSON, datas ISO 8601 UTC, taxas em
  bps, durações com sufixo (`_ms`, `_s`).

## Desenho

- `presentation/api/errors.py` passa a mapear exceções do domínio para Problem Details.
- `frontend/src/infrastructure/` usa o cliente gerado; o mapeamento para o domínio do
  frontend continua lá (o domínio não depende do formato da API).

## Critérios de aceite

- [ ] A antena fora do ar retorna `503` com `application/problem+json`.
- [ ] Renomear um campo de resposta faz o job `oasdiff` falhar.
- [ ] `npm run gen:api` atualiza os tipos e o build continua passando.

## Tarefas

1. Handler de Problem Details e catálogo de códigos de erro.
2. Exportar o OpenAPI no CI e versionar o arquivo.
3. Gerar o cliente TS e migrar o repositório HTTP.
4. `oasdiff` no CI. 5. `X-Request-ID` e `ETag`.

## O que se aprende

Design de API orientado a contrato, padrões de erro, compatibilidade e versionamento,
geração de clientes, cache HTTP condicional.
