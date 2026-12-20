---
title: Vault de documentação do PAR
tags: [index]
---

# PAR · vault de documentação

Vault Markdown de orientação de uso do plugin/CLI. Material complementar ao [README](../README.md), [ARCHITECTURE](../ARCHITECTURE.md) e [ROADMAP](../ROADMAP.md) — focado em **didática** e **decisão de uso**, não em referência exaustiva.

## Por onde começar

| Pergunta | Documento |
|---|---|
| Sou pesquisador — como começo pelo app Claude (aba Code)? | [[onboarding-pesquisador\|Trilha do pesquisador]] |
| Como devo estruturar um novo `pj_*`? | [[Research Project Structure\|Estrutura de Projeto de Pesquisa]] |
| Quais são os princípios não-negociáveis do projeto? | [[constitution\|Constitution]] |
| Por que essa decisão estrutural foi tomada? | [[adr/_index\|Índice de ADRs]] |
| Spec da família de skills de escrita (`write-*`) | [[superpowers/specs/2026-05-03-write-family-design]] |
| Spec da integração de notas Zotero (B1 + qmd) | [[superpowers/specs/2026-05-03-zotero-notes-integration-design]] |

## Como o vault está organizado

- `Research Project Structure.md` — modelo "núcleo mínimo + módulos opcionais" pros `pj_*`.
- `constitution.md` — rule do projeto (princípios, restrições, governança).
- `superpowers/specs/` — specs vivas de design (não-perecíveis; `status: approved | superseded`).
- `superpowers/plans/` — planos ativos; implementados movem pra `plans/archive/` com `status/verified/release`.
- `adr/` — decisões registradas (MADR minimal, imutáveis). Índice: [[adr/_index]].
- `onboarding-pesquisador.md` — trilha do pesquisador pelo app Claude (aba Code) + kit do piloto da Fase 2.

## Convenções

- Citação interna via wikilink: `[[constitution]]`, `[[constitution#I · Lógica em um lugar só]]`.
- Português técnico no corpo; identificadores e comandos podem permanecer em inglês.
- Documento que não cabe em uma tela é candidato a ser dividido — coerência com o princípio I da [[constitution]].

## Catálogo vivo (gerado — não editar à mão)

<!-- prumo:kb-index:begin -->
**Guias:**

- [[Research Project Structure]] · Estrutura de Projeto de Pesquisa
- [[constitution]] · PAR Constitution
- [[onboarding-pesquisador]] · Trilha do pesquisador — Claude, ChatGPT ou Antigravity
- [[positioning]] · Posicionamento e claims do PAR

**Specs** (não-perecíveis):

- [[superpowers/specs/2026-04-29-prumo-scientific-writer-design]] · superseded
- [[superpowers/specs/2026-05-03-active-learning-design]] · approved
- [[superpowers/specs/2026-05-03-formulate-picot-design]] · approved
- [[superpowers/specs/2026-05-03-write-family-design]] · approved
- [[superpowers/specs/2026-05-03-zotero-notes-integration-design]] · superseded
- [[superpowers/specs/2026-05-30-pj-base-simplification-design]] · approved
- [[superpowers/specs/2026-06-11-repo-organization-redesign-design]] · approved
- [[superpowers/specs/2026-06-13-researcher-pipeline-design]] · approved
- [[superpowers/specs/2026-07-05-review-docx-criticmarkup-design]] · approved
- [[superpowers/specs/2026-07-22-zero-friction-onboarding-design]] · approved
- [[superpowers/specs/2026-07-22-zettlr-front-design]] · draft
- [[superpowers/specs/2026-07-26-citacao-pandoc-cidada-primeira-classe-design]] · draft
- [[superpowers/specs/2026-07-26-domain-errors-prumoerror-design]] · draft
- [[superpowers/specs/2026-07-26-prosa-idioma-citacao-design]] · approved
- [[superpowers/specs/2026-08-08-layout-por-escopo-design]] · approved
- [[superpowers/specs/2026-08-23-ponte-zotero-auditoria-design]] · approved
- [[superpowers/specs/2026-08-24-pj-instalavel-design]] · approved
- [[superpowers/specs/2026-09-12-critique-citation-grounding-design]] · implemented
- [[superpowers/specs/2026-09-12-critique-devils-advocate-design]] · implemented
- [[superpowers/specs/2026-09-12-critique-quote-anchors-design]] · implemented
- [[superpowers/specs/2026-09-12-drift-manuscrito-protocolo-design]] · —
- [[superpowers/specs/2026-09-12-figuras-e-tabelas-design]] · —
- [[superpowers/specs/2026-09-12-perfis-disclosure-por-periodico-design]] · —
- [[superpowers/specs/2026-09-12-proveniencia-ligada-design]] · implemented
- [[superpowers/specs/2026-09-12-recalculo-estatisticas-lint-design]] · approved
- [[superpowers/specs/2026-09-12-safe-outputs-design]] · accepted
- [[superpowers/specs/2026-09-12-superficie-de-skills-design]] · approved
- [[superpowers/specs/2026-10-02-plugin-distribuicao-unica-design]] · approved
- [[superpowers/specs/2026-10-02-ponte-zotero-minima-design]] · approved
- [[superpowers/specs/2026-11-12-pergunta-do-estudo-pesquisa-em-saude-design]] · approved
- [[superpowers/specs/2026-11-14-painel-de-etapas-do-projeto-design]] · approved
- [[superpowers/specs/2026-11-16-conteudo-pessoal-fora-do-repo-design]] · approved
- [[superpowers/specs/2026-11-16-idioma-e-safe-outputs-por-projeto-design]] · approved
- [[superpowers/specs/2026-11-16-vinculo-zotero-design]] · approved
- [[superpowers/specs/2026-11-18-notebooks-e-rodadas-de-modelo-design]] · approved
- [[superpowers/specs/2026-12-20-antigravity-e-wsl2-design]] · approved

**Plans ativos:**

- (nenhum)

**Plans arquivados:** 51 em `superpowers/plans/archive/`

**ADRs:** ver [[adr/_index|índice de ADRs]]
<!-- prumo:kb-index:end -->
