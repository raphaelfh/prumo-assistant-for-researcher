# ADR-0051 — WSL2 como superfície, com o Zotero no Windows

- Status: proposto
- Data: 2026-12-20
- Origem: pedido do mantenedor (equipe em Windows com WSL2 e Zotero no Windows); atinge o trigger do ROADMAP "Sem Windows… a 1ª pesquisadora real no Windows"; spec `docs/superpowers/specs/2026-12-20-antigravity-e-wsl2-design.md`; revisa o item 12 da ADR-0038, o item 6 da ADR-0040 e o item 1 da ADR-0045

## Contexto

O lançador saía com 71 em qualquer sinal de Windows, inclusive no WSL. O WSL2 é Linux de verdade: o `uv`, o venv, o `sh` e o servidor MCP funcionam iguais. O que muda é a fronteira com o Zotero, que roda no Windows:

- **Rede.** O Zotero escuta em `127.0.0.1:23119` no Windows. No modo de rede NAT do WSL2, que é o padrão, o `127.0.0.1` do WSL não é o do Windows. Com `networkingMode=mirrored` (Windows 11 22H2 ou mais novo) é. O IP do host no modo NAT não resolve sozinho: o Zotero não escuta fora do loopback.
- **Caminhos.** O Better BibTeX do Windows grava no campo `file` do `.bib` caminhos `C:\...`, que o `paper pdfs` não achava (o caminho era tratado como relativo). E o destino do auto-export que o `paper connect` registra precisa ser um caminho que o Windows alcança, não `/home/...`.
- **Variável de ambiente.** O `PRUMO_ZOTERO_BASE` não chega ao servidor MCP aberto pelo app, que não herda o perfil do shell.

## Decisão

1. **Lançador.** O WSL2 passa. A saída 71 fica para o Windows nativo (`MINGW*`, `MSYS*`, `CYGWIN*` e `OS=Windows_NT` sem `WSL_DISTRO_NAME`) e para o WSL1, que o kernel denuncia (`Microsoft` com maiúscula), cada um com o remédio (`wsl --install`; `wsl --set-version <distro> 2`). `PRUMO_OSRELEASE` existe só para teste.
2. **`core/wsl.py`, um lugar só.** Detecção (`wsl_version`) e tradução determinística de caminhos (Princípio II), sem chamar `wslpath`: `C:\x` ↔ `/mnt/c/x` e `/home/x` → `\\wsl.localhost\<distro>\home\x`. Um `[automount] root` customizado no `/etc/wsl.conf` não é seguido.
3. **`paper pdfs`** traduz o caminho do Windows antes de testar a existência e criar o link. Fora do WSL o caminho traduzido não existe e o anexo sai como "não baixado", como antes. Caminho relativo do Better BibTeX ("paths: relative", `storage\AAA\x.pdf`) ganha o separador POSIX e continua relativo ao data dir; no WSL2 esse data dir é o do Windows e precisa de `PRUMO_ZOTERO_DATA_DIR=/mnt/c/Users/<usuário>/Zotero` (o padrão do Better BibTeX, caminho absoluto, não precisa).
4. **`paper connect`** registra no Better BibTeX o destino como UNC do distro (ou `C:\...` para projeto num disco do Windows). Zotero instalado dentro do próprio WSL não é suportado.
5. **Base do Zotero por arquivo.** `[zotero].base` em `~/.config/prumo/config.toml`, na pasta do usuário (ADR-0045, cujo item 1 dizia "sem campo de configuração"). Ordem: `PRUMO_ZOTERO_BASE` > `config.toml` > `http://127.0.0.1:23119`. O arquivo guarda só o que é da máquina; o `pj_config.toml` é versionado e não serve. O caminho feliz (rede espelhada) não precisa dele (Princípio VIII). Arquivo inválido não derruba o que é melhor-esforço (a conferência do vínculo no doctor e a consulta ao Better BibTeX no export): volta como falha, e a linha `zotero` do doctor diz o remédio.
6. **`prumo doctor`.** Com o Zotero fora de alcance no WSL2, a dica da linha `zotero` (e a mensagem do `paper connect`) ensina a rede espelhada e o `config.toml`: mesma dependência, outra dica, sem issue nova. Projeto em `/mnt/<letra>/` gera o aviso `[wsl_disco_windows]` (lento, quebra links e travas do git; remédio: mover para `~/`), que não muda o exit code.
7. **Superfícies** (revisa a ADR-0038, item 12, e a ADR-0040, item 6): Claude Code, Antigravity e Codex no Mac, no Linux e no WSL2, desde que o agente rode dentro do WSL2. O app Claude na aba Code no Windows roda nativo e continua com a saída 71.

## Alternativas rejeitadas

- **`wslpath` por subprocess:** segue o `automount.root`, mas o resultado depende da máquina e o teste precisaria de mock por chamada; a conversão fixa cobre o padrão.
- **Descobrir o IP do Windows no modo NAT:** o Zotero não escuta fora do loopback, então o IP não resolve sem `netsh portproxy` no Windows (pede admin). A dica aponta a rede espelhada e deixa o `config.toml` para quem montar o túnel.
- **`[zotero].base` no `pj_config.toml`:** valor da máquina num arquivo versionado, que vai para o coautor com outro Windows.
- **Aviso de WSL1 no doctor:** o doctor só roda depois do lançador; recusar no lançador é mais cedo e diz o remédio.

## Consequências

- Mudar `shims/prumo` refaz o venv de cada pesquisadora (cerca de 60 MB, uma vez), inclusive no Mac e no Linux.
- O link em `docs/references/pdfs/` aponta para `/mnt/c/...`: funciona para o agente e para o que roda no WSL, mas um app do Windows (Zettlr instalado no Windows, abrindo o projeto por `\\wsl.localhost\...`) não segue o link.
- O auto-export grava num UNC do WSL: o Zotero só consegue gravar com a VM do WSL de pé. Não medido nesta ADR, assim como a gravação do Better BibTeX em UNC; o roteiro de medição está na spec.
- O CI não tem WSL de verdade: os testes simulam o kernel e o ambiente. A validação real é o piloto com a equipe.
- Sai da lista de adiados do ROADMAP a linha "Sem Windows (nativo e WSL)"; o Windows nativo continua fora, sem trigger novo.
