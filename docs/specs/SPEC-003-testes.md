# SPEC-003 · Estratégia de testes

| Status | Fase | Depende de |
|---|---|---|
| 🟡 unitários feitos | Fundação | SPEC-001 |

## Contexto

O backend tem 26 testes rápidos (domínio, casos de uso com fakes, adaptador do
roteador como função pura, API com `TestClient`). O frontend não tem testes, e não há
testes de integração com banco/broker reais, de contrato nem de carga.

## Objetivo

Uma pirâmide de testes que dê confiança para refatorar e para subir em produção, com
cada tipo de teste no lugar certo.

## Escopo

| Nível | Ferramenta | O que cobre |
|---|---|---|
| Unitário | pytest, Vitest | domínio, casos de uso, layout isométrico, formatadores |
| Componente | React Testing Library | componentes com dados de exemplo |
| Integração | Testcontainers (PostgreSQL, RabbitMQ, Redis) | adaptadores reais |
| Contrato | Schemathesis (property-based sobre o OpenAPI) | a API cumpre o próprio contrato |
| Ponta a ponta | Playwright | fluxos da tela com a API em modo simulado |
| Carga | k6 | `/snapshot` e `/stats` sob concorrência |
| Mutação | mutmut (só `domain`) | a qualidade dos próprios testes |

## Requisitos

- **RF1** Gravações (fixtures) de respostas reais do gRPC, anonimizadas, para testar
  os adaptadores Starlink sem equipamento.
- **RF2** Testes de integração marcados (`@pytest.mark.integration`) e rodando na CI
  em job separado.
- **RF3** E2E: abrir a tela, ver os nós, clicar num ponto, ver o filtro, ver o alerta.
- **RF4** Teste visual (screenshot do Playwright) da cena isométrica.
- **RNF1** Suíte unitária abaixo de 10 s; integração abaixo de 2 min.
- **RNF2** k6: p95 de `/snapshot` < 200 ms com 50 usuários virtuais no modo simulado.

## Critérios de aceite

- [ ] `make test` roda unitários; `make test-integration` sobe containers e roda integração.
- [ ] Schemathesis não encontra respostas fora do schema.
- [ ] Playwright passa no CI e guarda vídeo quando falha.
- [ ] Mutation score do `domain` ≥ 80%.

## Tarefas

1. Vitest + RTL no frontend; testes de `isoLayout.ts` e `format.ts` primeiro.
2. Fixtures gRPC gravadas e anonimizadas; testes do `StarlinkRouterGrpcReader`.
3. Testcontainers para os adaptadores das SPECs 005 e 007.
4. Schemathesis no CI.
5. Playwright com a API simulada.
6. Script k6 e job manual de carga.

## O que se aprende

Pirâmide de testes, test doubles (fakes × mocks), testes de integração com
dependências reais e descartáveis, contrato, testes baseados em propriedades, carga,
mutação.
