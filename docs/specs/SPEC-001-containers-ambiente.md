# SPEC-001 · Containers e ambiente de desenvolvimento

| Status | Fase | Depende de |
|---|---|---|
| 📝 proposta | Fundação | — |

## Contexto

Hoje o projeto roda com `./dev.sh`, que pressupõe `uv` e Node instalados na máquina.
As próximas specs trazem PostgreSQL, RabbitMQ, Redis e a stack de observabilidade:
instalar tudo à mão não escala e cada máquina vira um ambiente diferente.

## Objetivo

Subir o sistema inteiro com um comando (`make up`), igual em qualquer máquina, e com
imagens prontas para produção.

## Escopo

- **Dentro:** Dockerfiles do backend e do frontend, `compose.yaml` com perfis, Makefile,
  pre-commit, devcontainer, `.env.example` completo.
- **Fora:** orquestração em nuvem (SPEC-015).

## Requisitos

- **RF1** `make up` sobe API, frontend e dependências; `make down` derruba.
- **RF2** Perfis do Compose: `core` (api + web), `data` (+ postgres), `events`
  (+ rabbitmq, redis, workers), `obs` (+ observabilidade).
- **RF3** `make test`, `make lint`, `make fmt` funcionam sem nada instalado além do Docker.
- **RNF1** Imagem do backend multi-stage, usuário não-root, menor que 200 MB.
- **RNF2** Frontend servido por nginx com cache de assets e fallback para SPA.
- **RNF3** `HEALTHCHECK` em todas as imagens; `depends_on` com `condition: service_healthy`.
- **RNF4** O modo real precisa de acesso à rede de casa: o agente roda com
  `network_mode: host` (ver SPEC-008).

## Desenho

```
.
├── backend/Dockerfile           # uv sync --frozen em estágio de build; runtime python:3.12-slim
├── frontend/Dockerfile          # build com node:22, runtime nginx:alpine
├── compose.yaml                 # serviços e perfis
├── compose.override.yaml        # dev: bind mount + reload
├── Makefile
├── .pre-commit-config.yaml      # ruff, ruff-format, prettier, eslint, detect-secrets
└── .devcontainer/devcontainer.json
```

- **Por que multi-stage:** a imagem final só leva o `.venv` e o código, sem
  compiladores nem cache do uv.
- **Por que perfis:** cada fase do roadmap liga um perfil novo sem quebrar quem só quer
  rodar o básico.

## Critérios de aceite

- [ ] Numa máquina só com Docker, `make up` deixa a tela em http://localhost:5173 com dados simulados.
- [ ] `docker image ls` mostra a imagem da API com menos de 200 MB.
- [ ] `docker compose ps` mostra todos os serviços `healthy`.
- [ ] `pre-commit run --all-files` passa.
- [ ] Abrir o repositório no VS Code oferece "Reopen in Container" e os testes rodam lá dentro.

## Tarefas

1. Dockerfile do backend (multi-stage, não-root, healthcheck em `/api/v1/health`).
2. Dockerfile do frontend (build + nginx, proxy `/api` para a API).
3. `compose.yaml` com o perfil `core`; override de dev com reload.
4. Makefile (`up`, `down`, `logs`, `test`, `lint`, `fmt`, `shell`).
5. pre-commit e devcontainer.
6. Atualizar o README (seção "Rodando").

## O que se aprende

Imagens enxutas e seguras, Compose com perfis e healthchecks, paridade entre ambientes,
automação de qualidade local com pre-commit.
