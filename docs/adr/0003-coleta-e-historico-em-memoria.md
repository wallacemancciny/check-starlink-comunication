# 0003 · Coleta em segundo plano com histórico em memória no MVP

**Status:** aceita; a substituir pela SPEC-005 (persistência) e SPEC-008 (agente)

## Contexto

A coluna lateral mostra média e maior pico de cada ponto desde que a tela foi aberta.
Calcular no navegador perderia amostras com a aba em segundo plano (o navegador
desacelera timers).

## Decisão

Um coletor dentro da API (`lifespan` do FastAPI) grava uma amostra por ponto a cada
2 s num `InMemorySampleStore` com retenção de 24 h. A tela envia o horário em que foi
aberta (`?since=`) e a API calcula média e pico a partir dele.

## Alternativas

- **Cálculo no frontend:** simples, mas perde picos em abas em segundo plano.
- **Banco de dados já no MVP:** mais infraestrutura do que o MVP precisava.

## Consequências

- Nenhum pico se perde enquanto a API estiver de pé.
- O histórico some ao reiniciar a API, e escalar a API para várias réplicas duplicaria a
  coleta. Os dois pontos são resolvidos pelas SPECs 005 e 008, trocando o adaptador
  de `SampleStore` e movendo o coletor para o agente.
