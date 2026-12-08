# SPEC-006 · Dados e analytics

| Status | Fase | Depende de |
|---|---|---|
| 📝 proposta | Dados | SPEC-005 |

## Contexto

Com o histórico guardado (SPEC-005), a tela ainda só mostra o momento atual e o
recorte desde a abertura da página.

## Objetivo

Transformar o histórico em respostas: horários de pico, tendência do sinal de cada nó,
consumo por aparelho e anomalias.

## Requisitos

- **RF1** Agregados contínuos de 1 min, 1 h e 1 dia (média, p95, máximo) por ligação e
  para a internet.
- **RF2** `GET /api/v1/history?node=&from=&to=&bucket=`: escolhe sozinho o agregado
  certo para o intervalo pedido.
- **RF3** Tela "Histórico": gráfico de velocidade por ponto (24 h, 7 dias, 30 dias),
  mapa de calor de uso por hora do dia × dia da semana, sinal de cada nó mesh no tempo.
- **RF4** Ranking de consumo por aparelho no período.
- **RF5** Exportar CSV e Parquet de um intervalo.
- **RF6** Detecção de anomalias simples: queda de velocidade abaixo de 3 desvios da
  média móvel do mesmo horário gera o evento `SpeedAnomalyDetected` (SPEC-007).
- **RNF1** Consultas de 30 dias respondem em menos de 500 ms usando os agregados.
- **RNF2** Agregados mantidos por 1 ano; dados brutos por 30 dias.

## Desenho

- Agregados contínuos do TimescaleDB (`CREATE MATERIALIZED VIEW ... WITH (timescaledb.continuous)`)
  com política de atualização.
- **domain:** `TimeBucket`, `SeriesPoint`; regra de escolha do bucket pelo tamanho do intervalo.
- **application:** `GetHistory`, `GetUsageRanking`, `ExportSamples`.
- **infrastructure:** consultas SQL nos agregados; export Parquet com `pyarrow`.
- **frontend:** rota `/historico`, gráficos com `visx` ou `Recharts`, seguindo o tema escuro.

## Critérios de aceite

- [ ] Pedir 30 dias com `bucket=auto` usa o agregado de 1 h (verificável no `EXPLAIN`).
- [ ] O mapa de calor mostra o horário de maior uso da casa.
- [ ] O CSV exportado abre no Excel com datas no fuso local.
- [ ] Uma queda simulada de velocidade gera o evento de anomalia.

## O que se aprende

Séries temporais em produção, downsampling, agregados materializados, desenho de
endpoints analíticos, visualização de dados, detecção estatística de anomalias.
