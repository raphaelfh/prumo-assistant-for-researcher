---
title: Índice de ADRs
tags: [adr, index]
---

# Decisões registradas (ADRs)

Formato [MADR 4.0](https://adr.github.io/madr/) minimal: Contexto / Decisão / Consequências. ADR aceito é imutável — revisão = ADR novo. Decisão estrutural nova em PR = ADR novo aqui.

<!-- prumo:adr-index:begin -->
- [[adr/adr-0001-adr-log-em-docs-adr]] — ADR log do repo em `docs/adr/`; produto continua gerando `docs/decisions/` · aceito
- [[adr/adr-0002-skills-e-templates-fora-de-src]] — `skills/` e `templates/` fora de `src/`, force-included no wheel · aceito
- [[adr/adr-0003-skill-md-unica-fonte-de-metadata]] — SKILL.md é a única fonte de metadata por skill · aceito
- [[adr/adr-0004-pacote-livre-de-llm]] — O pacote Python é 100% livre de LLM · aceito
- [[adr/adr-0005-layering-core-domains]] — Layering: core ← domains ← fachadas finas · aceito
- [[adr/adr-0006-schemas-forward-only]] — Schemas versionados forward-only · aceito
- [[adr/adr-0007-zotero-stdlib-urllib]] — Zotero/BBT via stdlib urllib, endpoint 127.0.0.1:23119 · aceito
- [[adr/adr-0008-layout-alfa-de-notas]] — Layout α para notas de referência · aceito
- [[adr/adr-0009-blocos-delimitados]] — Blocos delimitados HTML-comment como contrato humano/máquina · aceito
- [[adr/adr-0010-plugin-root-na-raiz]] — Plugin root = raiz do repo; marketplace self-hosting; schemas vivos do validador · aceito
- [[adr/adr-0011-semver-por-visibilidade]] — SemVer por visibilidade ao consumidor; deferrals com trigger · aceito
- [[adr/adr-0012-remocao-agents-ml]] — Remoção dos agents ML pré-pivot · aceito
- [[adr/adr-0013-pdf-via-read-nativo]] — PDFs lidos com a tool Read nativa; sem MCP pdf-reader · aceito
- [[adr/adr-0014-findings-canonico]] — Caminho canônico de findings: `docs/wiki/findings/` com fallback · substituído por [ADR-0023](adr-0023-finding-como-type.md)
- [[adr/adr-0015-pre-1-0-patch-para-releasavel]] — Pré-1.0: PATCH para todo release; MINOR reservado a breaking/marco · aceito
- [[adr/adr-0016-criticmarkup-conservacao-ooxml]] — CriticMarkup como representação de revisão + conservação de citações contada no OOXML · aceito
- [[adr/adr-0017-prumo-mcp-reconciliador]] — prumo-MCP local e reconciliador que propõe marcas · aceito
- [[adr/adr-0018-verificacao-referencias-apis-publicas]] — Verificação de referências via APIs públicas, gate determinístico + enriquecimento opcional · aceito
- [[adr/adr-0019-preflight-uniforme-skills]] — Preflight uniforme gerado nas skills a partir de `requires:` · aceito
- [[adr/adr-0020-connect-autoexport-bbt]] — `prumo paper connect` via `autoexport.add` do Better BibTeX, guardas anti-fantasma · aceito
- [[adr/adr-0021-idioma-de-escrita-cascata-e-default]] — Idioma de escrita por cascata, default `en-US`, e contrato de prosa gerado · aceito
- [[adr/adr-0022-layout-por-escopo]] — Layout por escopo: `docs/` como raiz única de leitura · aceito
- [[adr/adr-0023-finding-como-type]] — Finding como `type: finding` em `notes/`, não diretório próprio · aceito
- [[adr/adr-0024-escopo-desde-o-init]] — Escopo presente desde o `init`; sem máquina de promoção · aceito
- [[adr/adr-0025-tipo-de-pagina-no-frontmatter]] — Tipo de página é campo do frontmatter, não diretório · aceito
- [[adr/adr-0026-mcp-prumo-dominio-paper]] — Servidor MCP cobre o domínio `paper` e passa a se chamar `prumo` · aceito
- [[adr/adr-0027-pj-instalavel]] — O `pj_*` é pacote instalável; código compartilhado tem nome · aceito
- [[adr/adr-0028-criacao-de-colecao-opt-in]] — Criação de coleção do Zotero como opt-in explícito de `prumo paper connect --create` · aceito
- [[adr/adr-0029-update-reflui-o-template]] — `prumo update` reflui o `pj_base` num projeto vivo, comparando ao vivo · aceito
- [[adr/adr-0030-tipo-decision]] — `decision` é o quinto tipo de página do wiki · aceito
- [[adr/adr-0031-casa-das-rodadas-de-ml]] — Rodadas persistidas de ML vivem em `experiments/<run_id>/` na raiz · aceito
- [[adr/adr-0032-superficie-por-dominio-e-modos]] — Superfície por domínio: start + 5 skills com modos · aceito
- [[adr/adr-0033-subagents-nomeados]] — Três subagents read-only com contrato verificado pelo CLI · aceito
- [[adr/adr-0034-renomeia-para-par]] — Renomeia o projeto para prumo-assistant-for-researcher (PAR) · aceito
- [[adr/adr-0035-figuras-e-tabelas-por-filtro-lua]] — Figuras e tabelas numeradas por filtro Lua vendorizado · aceito
- [[adr/adr-0036-meta-embutido-sem-trace]] — Proveniência só no `_meta` embutido; trace JSONL adiado · aceito
- [[adr/adr-0037-ponte-zotero-minima]] — Ponte Zotero mínima: anotações e notas saem do PAR; Better BibTeX só no connect e no lookup do docx · aceito
- [[adr/adr-0038-plugin-unica-distribuicao]] — O plugin é a única distribuição: launcher roda o CLI desta raiz, travado no uv.lock · aceito
- [[adr/adr-0039-mods-no-plugin]] — Mods de Claude Code no plugin: módulo TypeScript em `hooks/mods/` · proposto
- [[adr/adr-0040-multi-host-por-manifesto-nativo]] — Antigravity e ChatGPT (Codex) por manifesto nativo na mesma raiz · proposto
- [[adr/adr-0041-pergunta-do-estudo]] — A pergunta do estudo é o artefato principal; PICOT e os demais frameworks são opcionais · proposto
- [[adr/adr-0042-modulo-protocol]] — Módulo `protocol` substitui `clinical`, que vira apelido · proposto
- [[adr/adr-0043-painel-de-etapas]] — Painel "Projeto": etapas do estudo calculadas no Python, desenhadas pelo mod · proposto
- [[adr/adr-0044-vinculo-zotero-gravado]] — O `connect` grava qual coleção do Zotero alimenta o projeto · proposto
- [[adr/adr-0045-pasta-do-usuario]] — Conteúdo pessoal fora do repo: base de conhecimento na pasta do usuário · proposto
- [[adr/adr-0046-regras-do-projeto-no-agents-md]] — Regras do projeto num bloco gerado do `AGENTS.md`, com valores do `pj_config.toml` · proposto
- [[adr/adr-0047-notebooks-indexados-e-rodadas]] — Notebooks numerados com índice gerado e rodada de modelo por helper do projeto · proposto
- [[adr/adr-0048-editores-acp-pelo-agente-hospedeiro]] — Zed e JetBrains pelo agente que roda via ACP, sem integração por editor · proposto
- [[adr/adr-0049-bib-versionado-sem-caminho-de-anexo]] — `.bib` versionado sem o caminho de anexo, por filtro `clean` do git · proposto
- [[adr/adr-0050-antigravity-primeira-classe]] — Antigravity em primeira classe: regras geradas, sem hooks, prefixo dito pelo doctor · proposto
- [[adr/adr-0051-wsl2-como-superficie]] — WSL2 como superfície, com o Zotero no Windows · proposto
- [[adr/adr-0052-feedback-e-submissions]] — `feedback/` e `submissions/` no escopo · aceito
- [[adr/adr-0053-repo-publico-gerado]] — Repositório público gerado como fatia do privado · proposto
- [[adr/adr-0054-fluxo-por-tipo-de-estudo]] — O fluxo segue o tipo de estudo, por um cartão por tipo · proposto
- [[adr/adr-0055-dado-identificavel-por-escolha]] — Restrição de exposição só com dado identificável, por escolha do projeto · proposto
<!-- prumo:adr-index:end -->
