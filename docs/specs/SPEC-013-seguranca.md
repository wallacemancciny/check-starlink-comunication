# SPEC-013 · Segurança

| Status | Fase | Depende de |
|---|---|---|
| 📝 proposta | Operação | SPEC-001, SPEC-002 |

## Contexto

A API não tem autenticação: qualquer um na rede vê todos os aparelhos da casa. Isso é
aceitável num MVP local, mas não com a plataforma na nuvem (SPEC-015). Os dados também
são pessoais: nomes de aparelhos, MACs e hábitos de uso.

## Objetivo

Só quem pode vê e altera os dados; segredos protegidos; a cadeia de build verificada;
dados pessoais minimizados.

## Requisitos

- **RF1** Login via **OIDC** (Keycloak no Compose; Auth0/Cognito em produção); a API
  valida **JWT** (assinatura, `aud`, `exp`) com JWKS em cache.
- **RF2** **RBAC:** `viewer` (vê), `admin` (configura alertas, apelidos, roda jobs).
- **RF3** Agente autenticado por credencial própria (mTLS ou usuário AMQP dedicado com
  permissão só de publicação no seu vhost).
- **RF4** Segredos fora do repositório: `.env` local; em nuvem, Secrets Manager/SSM.
  `detect-secrets` no pre-commit e no CI.
- **RF5** **Privacidade:** MAC guardado como hash com sal; opção de anonimizar nomes;
  exportação e exclusão dos dados (LGPD).
- **RF6** Cabeçalhos de segurança (CSP, HSTS, `X-Content-Type-Options`), CORS restrito, HTTPS.
- **RNF1** **SAST** (Semgrep, Bandit), **SCA** (pip-audit, npm audit, Trivy nas imagens),
  **DAST** (OWASP ZAP baseline na homologação), no CI.
- **RNF2** Revisão do OWASP API Security Top 10 documentada em `docs/security.md`.
- **RNF3** Imagens não-root e com sistema de arquivos somente leitura.

## Critérios de aceite

- [ ] Sem token, `/api/v1/network/snapshot` retorna `401`; com `viewer`, `POST /jobs` retorna `403`.
- [ ] Um segredo commitado por engano é barrado no pre-commit e no CI.
- [ ] Trivy não encontra vulnerabilidade crítica nas imagens publicadas.
- [ ] O banco não contém nenhum MAC em claro.
- [ ] ZAP baseline sem alertas altos.

## O que se aprende

OAuth 2.0 / OIDC na prática, JWT, autorização por papéis, gestão de segredos,
segurança da cadeia de suprimentos, privacidade por design (LGPD), OWASP.
