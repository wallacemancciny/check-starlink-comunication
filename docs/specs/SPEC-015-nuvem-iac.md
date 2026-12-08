# SPEC-015 · Nuvem e infraestrutura como código

| Status | Fase | Depende de |
|---|---|---|
| 📝 proposta | Produção | SPEC-001, SPEC-002, SPEC-008, SPEC-012, SPEC-013 |

## Contexto

Tudo roda na máquina de casa. Com o agente separado (SPEC-008), a plataforma pode ir
para a nuvem e ser acessada de qualquer lugar, enquanto o agente continua na rede local.

## Objetivo

Ambientes de homologação e produção criados e destruídos por código, com deploy
automático pela CI e custo previsível.

## Decisão: dois caminhos, mesmo código

| Caminho | Serviços | Para quê |
|---|---|---|
| **AWS gerenciado** (principal) | ECS Fargate (api, worker, celery), RDS PostgreSQL, Amazon MQ (RabbitMQ), ElastiCache (Redis), ALB, CloudFront + S3 (frontend), Secrets Manager, CloudWatch/OTel | menos operação, padrão de mercado |
| **Kubernetes** (exercício) | k3d local / EKS, Helm charts, KEDA (escala por fila), Argo CD (GitOps) | aprender orquestração e GitOps |

## Requisitos

- **RF1** **Terraform** com módulos (`network`, `database`, `broker`, `cache`, `service`,
  `frontend`) e ambientes `staging` e `production`; estado remoto em S3 com lock.
- **RF2** Rede: VPC com subnets privadas para dados; apenas o ALB e o CloudFront são públicos.
- **RF3** O agente de casa conecta no Amazon MQ por TLS com credencial própria (SPEC-013).
- **RF4** Deploy pela CI (SPEC-002) com OIDC do GitHub para a AWS (sem chaves de longa duração).
- **RF5** **Blue/green** ou rolling com rollback automático se o healthcheck falhar.
- **RF6** Autoscaling: API por CPU/latência; workers por tamanho da fila.
- **RF7** Backups do banco com restauração testada; RPO 24 h, RTO 1 h documentados.
- **RNF1** Custo da homologação abaixo de US$ 30/mês (desligada fora do horário); tags de
  custo em todos os recursos; `infracost` no PR.
- **RNF2** `terraform plan` no PR; `tflint` e `checkov` no CI.

## Desenho

```mermaid
flowchart LR
    user["Navegador"] --> cf["CloudFront"] --> s3["S3 (frontend)"]
    cf --> alb["ALB"] --> api["ECS: api"]
    agent["netmap-agent (casa)"] -- "AMQPS" --> mq["Amazon MQ"]
    mq --> worker["ECS: worker"] & celery["ECS: celery"]
    api & worker & celery --> rds[("RDS PostgreSQL")]
    api --> redis[("ElastiCache")]
    api & worker -.-> otel["OTel → Grafana Cloud / CloudWatch"]
```

## Critérios de aceite

- [ ] `terraform apply` num ambiente vazio cria tudo e a tela abre pelo domínio.
- [ ] Um merge na `main` faz deploy em homologação sem intervenção manual.
- [ ] Um deploy com healthcheck quebrado volta sozinho para a versão anterior.
- [ ] Restaurar um backup num banco novo funciona e está documentado.
- [ ] O PR mostra a estimativa de custo da mudança.

## O que se aprende

IaC com Terraform, desenho de rede em nuvem, serviços gerenciados, deploy sem chaves
(OIDC), estratégias de deploy, autoscaling por fila, backup e recuperação, FinOps;
e, no caminho Kubernetes, Helm, GitOps e escala orientada a eventos.
