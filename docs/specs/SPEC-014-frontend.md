# SPEC-014 · Engenharia de frontend

| Status | Fase | Depende de |
|---|---|---|
| 📝 proposta | Produção | SPEC-004, SPEC-009 |

## Contexto

O frontend já separa domínio, infraestrutura, aplicação e apresentação, mas os hooks
de dados são feitos à mão (polling com `setTimeout`), não há testes, roteamento,
acessibilidade revisada nem funcionamento offline.

## Objetivo

Um frontend com os padrões que o mercado espera: dados com cache, componentes
documentados e testados, acessível, instalável e pronto para outros idiomas.

## Requisitos

- **RF1** **TanStack Query** para estado do servidor (cache, revalidação, retry), usando o
  cliente gerado da SPEC-004; SSE (SPEC-009) atualiza o cache.
- **RF2** Rotas com **React Router**: `/` (mapa), `/historico` (SPEC-006),
  `/aparelhos/:id`, `/configuracoes` (alertas, apelidos).
- **RF3** **Storybook** com os componentes (cena, cartões, alerta, tabela) e estados
  (carregando, erro, offline, sinal fraco).
- **RF4** **Acessibilidade:** navegação por teclado na cena, `aria` nos elementos SVG,
  contraste AA, alternativa em tabela para leitores de tela; `axe` no CI.
- **RF5** **PWA:** instalável, funciona offline com o último snapshot, recebe Web Push (SPEC-010).
- **RF6** **i18n** (pt-BR padrão, en) com `react-i18next`; números e datas com `Intl`.
- **RF7** Tema claro além do escuro, respeitando `prefers-color-scheme`.
- **RNF1** Lighthouse ≥ 90 em performance e acessibilidade.
- **RNF2** Bundle inicial < 200 KB gzip, com divisão por rota.
- **RNF3** ESLint + Prettier + `tsc --noEmit` no CI; testes com Vitest + RTL (SPEC-003).

## Critérios de aceite

- [ ] Dá para navegar pela cena só com o teclado e ouvir os dados de cada ligação num leitor de tela.
- [ ] Sem internet, o app instalado abre com o último estado e um aviso de offline.
- [ ] Trocar o idioma para inglês traduz toda a interface.
- [ ] O Storybook publicado na CI mostra todos os estados dos componentes.

## O que se aprende

Gerência de estado do servidor, design system com Storybook, acessibilidade real em
SVG, PWA e service workers, internacionalização, orçamento de performance.
