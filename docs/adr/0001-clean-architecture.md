# 0001 · Clean Architecture no backend e no frontend

**Status:** aceita

## Contexto

O projeto começa pequeno, mas vai trocar de fonte de dados várias vezes (simulador,
antena e roteador Starlink, agente remoto) e de armazenamento (memória, PostgreSQL).
Também é um caso de estudo: a estrutura precisa mostrar com clareza onde cada coisa mora.

## Decisão

Camadas `domain`, `application`, `infrastructure` e `presentation`, com dependências
apontando só para dentro. O domínio define **portas** (`TopologyProvider`,
`InternetStatusProvider`, `SampleStore`) e a infraestrutura as implementa. Um único
**composition root** (`container.py`) escolhe as implementações. O frontend segue a
mesma divisão em escala menor.

## Alternativas

- **Estrutura por camadas técnicas simples (routers/services/models):** menos arquivos,
  mas a troca de fonte de dados espalharia condicionais pelo código.
- **Hexagonal "pura" com um pacote por adaptador:** equivalente em ideia; mais cerimônia
  do que o tamanho atual pede.

## Consequências

- Trocar o simulador pelos equipamentos reais e juntar antena e roteador num nó só
  mexeram só na infraestrutura e no `container.py`.
- Regras de negócio (qualidade do sinal, alertas, média e pico) são funções puras,
  testadas sem banco, rede ou framework.
- Custo: mais arquivos e mapeamentos (entidade → DTO) do que um CRUD simples precisaria.
