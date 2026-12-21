# ADR-0053 — Repositório público gerado como fatia do privado

- Status: proposto
- Data: 2026-12-21
- Origem: pedido do mantenedor; complementa a [ADR-0052](adr-0052-feedback-e-submissions.md)

## Contexto

O `pj_*` guarda no mesmo repo o que o leitor do artigo precisa (código, notebooks, dicionário de dados) e o que não pode sair (feedback com nomes, pareceres, drafts, PDFs de papers). Tornar esse repo público expõe tudo. Apagar arquivos antes não resolve, porque os commits antigos continuam lá. Manter o repo privado limpo para um dia publicar obriga a deixar de versionar documentos de registro.

## Decisão

1. **O repo do projeto é privado e continua privado.** O público é outro repo, com histórico próprio, gerado a partir de um commit do privado.
2. **Lista de permissão.** Só sai o que está listado em `[publish].include` no `pj_config.toml`. O que não está listado não sai, inclusive arquivo novo.

   | Padrão: entra | Nunca entra, mesmo listado |
   |---|---|
   | `src/`, `tests/`, `pyproject.toml`, `uv.lock` | `content/`, `.env*`, `.prumo/` |
   | `notebooks/` | `feedback/`, `submissions/`, `reviews/` |
   | README público, licença, `CITATION.cff` | `docs/references/pdfs/` e papers extraídos |

   Entram por escolha explícita: dicionário de dados, dados sintéticos, plano de análise, tabelas e figuras finais. Modelo treinado também exige escolha explícita, porque pode revelar dado de treino.
3. **Notebook sai sem outputs.** Tabela impressa numa célula pode ter linha de paciente. A limpeza é na cópia; o arquivo do projeto não muda.
4. **Geração determinística** (Princípio II): um comando do CLI lê os arquivos **do commit**, não da pasta de trabalho, e escreve em `build/public/`, que já é ignorado pelo git. Grava o commit de origem num manifesto que fica no repo privado.
5. **Checagens que barram a geração:** segredo, caminho absoluto de máquina, planilha ou tabela de dados não listada nominalmente, link simbólico que aponta para fora da fatia. Contagem abaixo da célula mínima ([ADR-0046](adr-0046-regras-do-projeto-no-agents-md.md)) gera aviso.
6. **O CLI nunca publica.** Não cria repo, não faz push e não muda visibilidade. Ele mostra a lista do que saiu e os próximos passos; a pessoa confere e publica.
7. **Atualização** (nova rodada, versão aceita): gera de novo e vira um commit a mais no repo público. A versão citada no artigo é uma tag, que pode ser arquivada com DOI.

## Gatilho

Implementar quando o primeiro projeto for compartilhar código com um artigo (Princípio VI). Até lá esta ADR orienta a cópia feita à mão. O mesmo gatilho atende ao item do ROADMAP sobre licença e `CITATION.cff` no `pj_base`.

## Alternativas rejeitadas

- **Tornar o repo do projeto público:** expõe o histórico inteiro.
- **Reescrever o histórico (`git filter-repo`):** é lista de bloqueio, então o que for esquecido vaza, e quebra os clones dos coautores.
- **Branch público no mesmo repo:** a visibilidade no GitHub é do repo, não do branch.
- **Submódulo ou repo de código separado desde o início:** dois repos para todo projeto, inclusive os que nunca publicam (Princípio VIII).

## Consequências

- O leitor não vê o histórico de desenvolvimento, só as versões publicadas.
- As checagens reduzem o risco e não provam anonimização. A conferência humana antes de publicar continua obrigatória.
- O código publicado pode não rodar sem os dados; o README público precisa dizer como obtê-los ou usar os sintéticos.
- Periódico com avaliação duplo-cega pede uma fatia sem nomes de autores, caso não coberto aqui.
