# ADR-0052 — `feedback/` e `submissions/` no escopo

- Status: proposto
- Data: 2026-12-21
- Origem: pedido do mantenedor; estende a [ADR-0022](adr-0022-layout-por-escopo.md) (layout do escopo), a [ADR-0023](adr-0023-finding-como-type.md) e a [ADR-0025](adr-0025-tipo-de-pagina-no-frontmatter.md) (`type:` no frontmatter)

## Contexto

O retorno sobre um texto não tem casa. O relatório do `review critique` ia para `notes/` como `type: finding` e podia entrar no manuscrito composto. O checklist do `extract-comments` vai para `docs/comments/`, sem escopo. O estado de máquina do ciclo docx fica em `reviews/<slug>/`, na raiz. Parecer de comitê de ética, decisão de periódico, ata de banca e comentário de orientador não têm lugar, nem a resposta ponto a ponto que eles pedem. Projetos reais já criaram por conta própria pastas de revisão e de submissão, cada um com um nome.

São duas coisas diferentes: uma **submissão** é um pacote formal que um órgão externo decide, em rodadas; o resto é **feedback**, informal e sem decisão.

## Decisão

1. **`docs/studies/<slug>/submissions/<destino>/`** quando um pacote formal foi enviado e um órgão externo decide: periódico, CEP ou CEUA, registro de protocolo, banca, agência de fomento.

   ```
   submissions/periodico-x/
   ├── README.md      # type: submission; identificador, status, prazo
   ├── r0/sent/       # o pacote enviado, congelado
   └── r1/            # decision.*, response.md, sent/
   ```

2. **`docs/studies/<slug>/feedback/<AAAA-MM-DD>_<origem>.md`** para todo o resto: coautor, orientador, colega, IA, revisão de código. Vira pasta de mesmo nome só quando há anexo. Segundo feedback da mesma origem no mesmo dia ganha sufixo `-2`.
3. **Definição de feedback:** opinião sobre um produto nosso, que pede resposta. Resposta de participante, entrevista e questionário são dado de pesquisa e nunca entram aqui. Crítica simulada "para o periódico X" é feedback: o periódico não decidiu nada. Decisão tomada numa reunião vai para `decisions/`.
4. **Frontmatter de feedback:** `type: feedback`, `source` (`coauthor`, `advisor`, `peer`, `ai`), `targets` (caminhos do que foi comentado, inclusive em `src/` e `notebooks/`) e `status` (`open`, `closed`). Com `source: ai`, também `_meta` (Princípio V) e `human_reviewed`.
5. **Resposta ponto a ponto**, igual nos dois lugares: tabela com ID estável (`R2.3`), comentário, resposta, mudança, local e status (`open`, `done`, `declined`). Em `submissions/` é o `response.md` da rodada; em `feedback/` fica no próprio arquivo.
6. **Lugar sem pergunta.** Alvos num escopo só: a pasta do escopo. Alvos em mais de um escopo, ou fora de `docs/studies/`: `docs/feedback/` ou `docs/submissions/`.
7. **Criadas sob demanda.** Não entram em `SCOPE_DIRS`, que o `add study` cria em todo escopo. O lint ganha uma lista própria para cobrar o frontmatter das duas e as isenta de `orphan_page`, `concept_candidate` e `stat_mismatch`.
8. **Uso como fonte.** A composição do manuscrito não lê nenhuma das duas. O `wiki query` pode citar um feedback, sempre atribuído a quem o fez e nunca como evidência.
9. **`reviews/<slug>/` na raiz não muda:** continua sendo estado de máquina do ciclo docx, fora de `docs/`.
10. **Tudo versionado, com o repo privado.** Isso inclui docx e PDF recebidos. Dado de paciente continua fora do git, inclusive dentro de anexo: confira antes de commitar. O que vai a público é uma fatia gerada ([ADR-0053](adr-0053-repo-publico-gerado.md)).

## Migração

Nada é movido à força. Pastas que o projeto já criou continuam onde estão. Quando os produtores passarem a gravar no lugar novo, `notes/_peer_review_*` e `docs/comments/` seguem legíveis, e o `doctor` sugere o destino sem mudar o exit code.

## Implementação

- **Formato** em `core/feedback.py`, a única fonte de quem grava e de quem confere. O guia para o agente é `skills/review/references/feedback.md`.
- **Lint:** `feedback_format` cobra os campos do item 4, a tabela do item 5 e, em submissão, `README.md` com `type: submission` e `status` (`draft`, `submitted`, `revision`, `accepted`, `rejected`, `withdrawn`). A cópia em `sent/` não é lida nem conta na declaração de uso de IA.
- **Produtores:** `review critique` grava em `feedback/<data>_ia.md`; `extract-comments` grava em `feedback/`, com um `R<n>` por autor do docx, e as alterações sugeridas ficam como checklist, fora da tabela.
- **`prumo write open-points`** lista os pontos em aberto dos dois lugares.
- **`doctor`:** aviso `[feedback_antigo]` para o que ficou em `notes/_peer_review_*` e `docs/comments/`.

## Alternativas rejeitadas

- **Só `type: feedback` em `notes/`:** mais simples e coerente com a ADR-0023, mas uma submissão é um pacote de vários arquivos em rodadas, não uma página de conhecimento. `writing/` e `decisions/` já são pastas pelo mesmo motivo.
- **`reviews/` no escopo:** mesmo nome da pasta de máquina da raiz, e em revisão sistemática "review" é o próprio estudo.
- **`comments/`, `revisions/`, `peer-review/`:** o primeiro é estreito, o segundo sugere versões do texto, o terceiro exclui orientador e coautor.
- **Nome configurável:** cada consumidor (lint, skills, agentes) teria de resolver o nome, sem ganho observado (Princípio VI).
- **Parecer de periódico em `feedback/`:** separa a decisão do pacote que ela julgou.
- **Anexos recebidos fora do git por padrão:** protege um repo que venha a ser público, mas perde o documento de registro. A ADR-0053 resolve a exposição na publicação.

## Consequências

- `feedback` e `submission` passam a ser tipos nomeados. O lint segue sem validar o valor de `type:` ([ADR-0030](adr-0030-tipo-decision.md)).
- `feedback/` pode virar gaveta de tudo; `source`, `targets` e `status` são o que evita isso.
- Repo privado não dispensa cuidado com dado pessoal: quem tem acesso ao repo vê nomes e comentários de quem revisou.
- Docx e PDF pesam no histórico do git, que não encolhe.
