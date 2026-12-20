---
title: Antigravity em primeira classe e WSL2 com Zotero no Windows
date: 2026-12-20
status: approved
tags: [antigravity, wsl2, windows, zotero, launcher, doctor, adr-0050, adr-0051, adr-0040]
---

# Antigravity em primeira classe e WSL2 com Zotero no Windows

## Problema

Uma equipe em macOS e Windows quer usar o PAR no Claude Code, no Codex e no Antigravity.
Duas lacunas:

- **Antigravity.** O plugin carrega (ADR-0040), mas o texto das skills trata o host como caso de
  borda: forma `sh` como fallback, prefixo MCP sem nome e subagent só pela tool `Agent` do
  Claude. As regras do plugin (`rules/`) não existiam.
- **Windows.** O lançador recusava o WSL2 (saída 71). Com o WSL2 liberado, sobram três fronteiras
  com o Zotero do Windows: a rede (NAT), os caminhos (`C:\...` no `.bib`, `/home/...` no destino
  do auto-export) e a configuração (variável de ambiente que o MCP aberto pelo app não herda).

## Decisões

As decisões estão nas ADRs:

- ADR-0050: `rules/AGENTS.md` gerado, nenhum `hooks.json` na raiz, forma `sh` como caminho
  normal, prefixo `<pasta>_prumo` dito pelo `prumo doctor`, subagent opcional
  (`define_subagent`/`invoke_subagent`) e CI do contrato do Antigravity.
- ADR-0051: lançador recusa só o Windows nativo e o WSL1; `core/wsl.py` traduz caminhos;
  `paper pdfs` e `paper connect` cruzam a fronteira; `[zotero].base` em
  `~/.config/prumo/config.toml`; dica de rede espelhada e aviso `[wsl_disco_windows]` no doctor.

## Setup mínimo no Windows

1. No PowerShell: `wsl --install` (instala o WSL2 com Ubuntu).
2. Em `%USERPROFILE%\.wslconfig`:

   ```ini
   [wsl2]
   networkingMode=mirrored
   ```

   e `wsl --shutdown` (Windows 11 22H2 ou mais novo).
3. Zotero 9 e Better BibTeX instalados **no Windows**.
4. No terminal do Ubuntu: o agente (Claude Code ou Codex no terminal; o Antigravity se ele
   rodar o MCP no WSL) e os projetos em `~/`, nunca em `/mnt/c/`.

Sem rede espelhada (Windows 10): um túnel para o Zotero do Windows e
`[zotero] base = "http://<endereço>:23119"` em `~/.config/prumo/config.toml`.

## Roteiro de medição (piloto)

O que esta entrega não mediu, para rodar numa máquina da equipe. Cada linha que falhar vira
issue; nenhuma derruba o desenho.

Antigravity:

- [ ] O `rules/AGENTS.md` aparece nas regras ativas de uma conversa nova?
- [ ] Um `${PLUGIN_ROOT}` dentro de `rules/` é expandido? (Hoje o texto não depende disso.)
- [ ] As tools `define_subagent` e `invoke_subagent` existem na versão instalada? O subagent lê
      o PDF do `pj_*` e devolve o JSON inteiro do `SupportReport`?
- [ ] O `prumo doctor` mostra a linha `Antigravity:` com o prefixo certo?
- [ ] Qual é o comando de atualizar pelo `agy`?
- [ ] No Windows, o Antigravity sobe o servidor MCP dentro do WSL2?

WSL2:

- [ ] `prumo --version` no Ubuntu do WSL2 prepara o venv e responde.
- [ ] Com rede espelhada, `prumo doctor` mostra o Better BibTeX respondendo.
- [ ] No modo NAT, a dica da linha `zotero` fala de `networkingMode=mirrored`.
- [ ] `prumo paper connect "<coleção>"`: o Better BibTeX grava o `.bib` em
      `\\wsl.localhost\<distro>\...`? E com a VM do WSL desligada, o que acontece?
- [ ] `prumo paper pdfs`: os links em `docs/references/pdfs/` abrem o PDF de `/mnt/c/...`.
- [ ] Um projeto em `/mnt/c/...` recebe o aviso `[wsl_disco_windows]`.
- [ ] No WSL1, o lançador sai com 71 e o remédio `wsl --set-version`.

## Fora do escopo

- Windows nativo (Git Bash, PowerShell): continua com a saída 71.
- Zotero instalado dentro do WSL.
- `[automount] root` customizado no `/etc/wsl.conf`.
- WSL real no CI: os testes simulam o kernel e o ambiente.
