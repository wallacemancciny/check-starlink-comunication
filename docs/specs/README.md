# Specs

Cada spec descreve **uma** evolução do NetMap, pequena o bastante para caber num
conjunto de PRs e grande o bastante para ensinar um pilar inteiro. A ordem
recomendada está no [roadmap](../roadmap.md).

| # | Spec | Fase |
|---|---|---|
| 001 | [Containers e ambiente de desenvolvimento](SPEC-001-containers-ambiente.md) | Fundação |
| 002 | [CI/CD](SPEC-002-ci-cd.md) | Fundação |
| 003 | [Estratégia de testes](SPEC-003-testes.md) | Fundação |
| 004 | [Governança de API](SPEC-004-governanca-api.md) | Fundação |
| 005 | [Persistência e histórico permanente](SPEC-005-persistencia.md) | Dados |
| 006 | [Dados e analytics](SPEC-006-dados-analytics.md) | Dados |
| 007 | [Mensageria e eventos de domínio](SPEC-007-mensageria-eventos.md) | Eventos |
| 008 | [Processamento assíncrono: agente, workers e jobs](SPEC-008-processamento-assincrono.md) | Eventos |
| 009 | [Tempo real](SPEC-009-tempo-real.md) | Eventos |
| 010 | [Notificações](SPEC-010-notificacoes.md) | Eventos |
| 011 | [Cache e resiliência](SPEC-011-cache-resiliencia.md) | Operação |
| 012 | [Observabilidade](SPEC-012-observabilidade.md) | Operação |
| 013 | [Segurança](SPEC-013-seguranca.md) | Operação |
| 014 | [Engenharia de frontend](SPEC-014-frontend.md) | Produção |
| 015 | [Nuvem e infraestrutura como código](SPEC-015-nuvem-iac.md) | Produção |

## Modelo

```markdown
# SPEC-NNN · Título

| Status | Fase | Depende de |
|---|---|---|

## Contexto        — o problema hoje, com referência ao código atual
## Objetivo        — o resultado, em uma ou duas frases
## Escopo          — dentro / fora
## Requisitos      — funcionais (RF) e não funcionais (RNF), numerados
## Desenho         — decisões, diagrama e mudanças por camada (domain, application,
                     infrastructure, presentation, frontend)
## Critérios de aceite — verificáveis, um por linha
## Tarefas         — passos em ordem, cada um entregável
## O que se aprende
```

Status possíveis: 📝 proposta · 🚧 em andamento · ✅ feita.
