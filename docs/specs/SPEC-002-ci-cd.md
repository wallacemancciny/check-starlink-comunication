# SPEC-002 · CI/CD

| Status | Fase | Depende de |
|---|---|---|
| 🟡 CI básica feita | Fundação | SPEC-001 |

## Contexto

Já existe `.github/workflows/ci.yml` rodando lint, testes do backend e build do
frontend a cada push. Falta: gates de qualidade, versionamento, publicação de imagens
e entrega.

## Objetivo

Todo merge na `main` gera uma versão rastreável, com imagens publicadas e changelog,
sem passos manuais; nada entra na `main` sem passar pelos gates.

## Escopo

- **Dentro:** gates de PR, cobertura, varredura de segurança, Conventional Commits,
  release automática, imagens no GHCR, deploy em ambiente de homologação.
- **Fora:** infraestrutura do ambiente (SPEC-015).

## Requisitos

- **RF1** PR só pode ser mesclado com CI verde e 1 aprovação (branch protection).
- **RF2** Jobs: `lint`, `typecheck` (mypy + tsc), `test-backend` (com cobertura),
  `test-frontend`, `build-images`, `security` (SAST/SCA, ver SPEC-013).
- **RF3** Cobertura do backend ≥ 85% em `domain` e `application`; o PR comenta a variação.
- **RF4** Mensagens no padrão Conventional Commits; `release-please` abre o PR de
  release com changelog e versão SemVer.
- **RF5** Na release, imagens `ghcr.io/wallacemancciny/netmap-{api,web,agent}:{versão}`
  assinadas (cosign) com SBOM.
- **RNF1** CI do PR termina em menos de 5 minutos (cache do uv e do npm, jobs em paralelo).
- **RNF2** Dependabot (ou Renovate) para pip, npm, Docker e Actions.

## Desenho

```mermaid
flowchart LR
    pr["Pull request"] --> gates["lint · typecheck · testes · segurança · build"]
    gates -->|merge| main["main"]
    main --> rp["release-please<br/>(PR de release)"]
    rp -->|merge| tag["tag vX.Y.Z"]
    tag --> images["imagens GHCR<br/>+ SBOM + assinatura"]
    images --> stg["deploy homologação"]
    stg -->|aprovação manual| prod["deploy produção"]
```

## Critérios de aceite

- [ ] Um PR com teste quebrado não pode ser mesclado.
- [ ] Um commit `feat:` mesclado gera PR de release com versão minor e changelog.
- [ ] A tag publica as três imagens no GHCR com SBOM anexado.
- [ ] O tempo médio da CI de PR fica abaixo de 5 minutos.

## Tarefas

1. Separar a CI atual em jobs paralelos com cache.
2. Cobertura (pytest-cov) com relatório no PR.
3. mypy no backend, ESLint no frontend.
4. release-please + Conventional Commits (commitlint no pre-commit).
5. Build e push de imagens com buildx, SBOM (syft) e cosign.
6. Ambientes `staging` e `production` no GitHub com aprovação manual.

## O que se aprende

Pipelines como código, quality gates, versionamento semântico automático, cadeia de
suprimentos de software (SBOM, assinatura), estratégias de promoção entre ambientes.
