---
name: word
description: "Aplica no Markdown o que o coautor mudou e comentou no Word, com o sim do pesquisador e conferência no fim."
allowed-tools: Read Edit Grep Bash(prumo write returned *) Bash(prumo write extract-comments *)
prumo:
  phrases:
    - "o coautor devolveu o Word, aplica as mudanças"
    - "o que o coautor mudou no docx?"
    - "responde os comentários do Word"
---

# word: o docx que voltou do coautor

**Pronto quando** cada mudança do coautor foi aplicada ou recusada pelo pesquisador, e o `--check` só
lista o que ele recusou ou reescreveu.

## 1. Ler

```bash
prumo write returned <devolvido.docx> --page <página.md>     # na raiz do pj_*
```

O comando grava o docx em Markdown, com `{.insertion}`, `{.deletion}` e `{.comment-start}`, autor e
data. Leia o arquivo inteiro. Ele também lista o que foi mudado **sem** controle de alterações: mostre
essa lista primeiro, porque no Word ninguém a vê. Se a página foi editada depois do export, essas
edições aparecem ali no sentido contrário. Não são do coautor. Equação que sumiu pode ter sido perdida
pelo programa que salvou o arquivo (o LibreOffice faz isso): confirme antes de tirar.

## 2. Decidir

Resuma as mudanças por seção. Forma e gramática vão num bloco só. Peça decisão item a item para o que
muda número, resultado, método, conclusão ou citação. Número trocado se confere na fonte (tabela,
código ou paper) antes de aceitar.

Comentário não é ordem: proponha a resposta ou o novo texto. Se forem muitos,
`prumo write extract-comments <devolvido.docx> --target <página.md>` cria a tabela ponto a ponto em
`feedback/`.

## 3. Aplicar

Edite a página com o que ele aceitou. Conserve `[@citekey]`, `@tbl:`, `@fig:` e a sintaxe de tabela: no
docx eles aparecem já resolvidos. Parágrafo movido aparece apagado num lugar e inserido no outro.

Citação apagada aparece como texto, "(Silva, 2020)"; tire o `[@...]` correspondente.
`{.edited-citation keys="@silva2020"}` é citação que o coautor mudou por dentro: veja se ele quis tirar
ou trocar, e pergunte se não estiver claro. Citação nova escrita à mão vira `[@citekey]` se o paper
estiver no acervo; se não, `[REF FALTANTE: ...]`.

## 4. Conferir

```bash
prumo write returned <devolvido.docx> --page <página.md> --check
```

Compara a página com o docx de tudo aceito. Só pode sobrar o que o pesquisador recusou, o texto novo em
resposta a comentário e `[REF FALTANTE]`; o resto é erro seu: corrija e rode de novo. Mudança só de
negrito ou itálico aparece aqui, não na leitura. Mostre o que ficou de fora e a frase que perdeu a
única citação.
