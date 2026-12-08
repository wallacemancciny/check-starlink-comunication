# SPEC-010 · Notificações

| Status | Fase | Depende de |
|---|---|---|
| 📝 proposta | Eventos | SPEC-007, SPEC-013 |

## Contexto

Os alertas só existem na tela. Se a internet cair de madrugada ou o PrimeiroAndar
perder sinal, ninguém fica sabendo.

## Objetivo

Avisar as pessoas certas, pelo canal certo, sem spam.

## Requisitos

- **RF1** Canais: Telegram (bot), e-mail (SMTP / Amazon SES) e Web Push (PWA, SPEC-014).
- **RF2** Regras por usuário: quais eventos, quais canais, horário de silêncio.
- **RF3** **Deduplicação e agrupamento**: o mesmo alerta não repete antes de 30 min;
  vários eventos em 1 min viram uma mensagem só.
- **RF4** Mensagem de resolução ("a internet voltou após 12 min").
- **RF5** Botão "testar notificação" na tela de configurações.
- **RNF1** Falha em um canal não afeta os outros (consumidores separados por canal).
- **RNF2** Segredos dos canais (token do bot, credenciais SMTP) fora do código (SPEC-013).

## Desenho

- Worker `notifications` consome `SignalDegraded`, `InternetWentDown`, `DeviceJoined`
  (aparelho desconhecido) e `SpeedAnomalyDetected`.
- **domain:** `NotificationRule`, política de deduplicação (função pura e testável).
- **application:** `DispatchNotification`; porta `NotificationChannel`.
- **infrastructure:** `TelegramChannel`, `EmailChannel`, `WebPushChannel`.
- Templates de mensagem com Jinja2, em português.

## Critérios de aceite

- [ ] Desligar a antena gera uma mensagem no Telegram e, ao religar, a de resolução.
- [ ] Um sinal oscilando em volta do limiar não gera mais de uma mensagem em 30 min.
- [ ] Um aparelho novo na rede gera "aparelho desconhecido conectado".
- [ ] Com o Telegram fora do ar, o e-mail continua chegando.

## O que se aprende

Consumidores por canal, deduplicação e throttling, regras configuráveis,
integração com APIs externas, templates.
