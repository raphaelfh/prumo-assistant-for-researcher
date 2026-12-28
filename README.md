# PAR: prumo-assistant-for-researcher

Plugin de pesquisa em saúde para **Claude** e **Antigravity**. Leva um estudo da pergunta ao
manuscrito, no fluxo próprio do tipo de estudo, com cada afirmação ligada a uma fonte e cada decisão
nas mãos do pesquisador.

## O que faz

<!-- prumo:skills-table:begin -->
| Você diz | Invocação | Resultado |
|---|---|---|
| "resuma o paper X" | `/par:paper extract` | Resumo estruturado de um PDF do acervo, com página e trecho de cada afirmação central. |
| "sincroniza minha bibliografia" | `/par:paper library` | Acervo do projeto em dia com o Zotero: notas, PDFs, busca, grafo de citações e auditoria. |
| "as referências batem com o que eu afirmo?" | `/par:paper support` | Diz se cada citação de uma página sustenta a frase que a cita, lendo o PDF. Só sinaliza. |
| "gera o projeto CEP" | `/par:protocol cep` | Rascunho do projeto para CEP (Plataforma Brasil) ou CEUA, com o que o pesquisador informou. |
| "quais lacunas existem sobre X" | `/par:protocol gaps` | Lacunas e tendências de um tema, com fonte, e de 2 a 4 perguntas candidatas comparadas pelo FINER. |
| "fecha a pergunta do estudo" | `/par:protocol question` | Pergunta do estudo fechada, versionada e igual no protocolo e no guia do projeto, em qualquer desenho. |
| "gera o plano de análise estatística" | `/par:protocol sap` | Rascunho do plano de análise estatística, com as seções que o tipo de estudo pede. |
| "revisa este draft" | `/par:review critique` | Parecer estruturado sobre um draft (paper, capítulo, projeto): forças, fraquezas com correção, afirmações sem evidência e citações conferidas. |
| "reconcilia os eventos ambíguos da revisão" | `/par:review reconcile` | Propõe no worklist da revisão as mudanças do Word que o CLI não conseguiu posicionar. Quem aceita é o pesquisador. |
| "por onde eu começo?" | `/par:start` | Porta de entrada do PAR: confere a instalação, cria ou diagnostica o projeto pj_* e indica o próximo passo. Use para "por onde eu começo?", "o que dá pra fazer aqui?", "que skill eu uso pra X?", "conecta minha base de conhecimento". Não executa a tarefa: encaminha para paper, wiki, protocol, write ou review. |
| "adiciona esta fonte ao wiki" | `/par:wiki ingest` | Fonte nova (blog, tutorial, vídeo, relatório, decisão) guardada no wiki e ligada às páginas existentes. |
| "audita o wiki" | `/par:wiki lint` | Relatório de saúde do wiki: links e citekeys quebrados, páginas órfãs, contradições e afirmações desatualizadas. |
| "o que a literatura diz sobre X" | `/par:wiki query` | Resposta a uma pergunta a partir do wiki e do acervo, com citação em cada afirmação. |
| "me ensina X" | `/par:wiki study` | Sessão de estudo socrática de 15 a 25 minutos, ancorada nas fontes do projeto e registrada em log. |
| "gera a declaração de uso de IA" | `/par:write disclosure` | Declaração de uso de IA do projeto, montada a partir da proveniência gravada nos artefatos. |
| "exporta o docx para o coautor revisar" | `/par:write export` | Docx do manuscrito com citações vivas do Zotero, travado para a revisão do coautor ou final para editar no Word. |
| "escreve um draft do meu paper" | `/par:write manuscript` | Rascunho do manuscrito na estrutura do tipo de estudo, com citação só do acervo. |
| "escreve essa seção" | `/par:write section` | Uma seção ou um parágrafo avulso, a partir do texto-base do autor. |
| "aplica as convenções de escrita científica" | `/par:write style` | Passe editorial de forma num draft em Markdown: citação, pontuação, léxico, voz e inglês americano, sem mudar o que o texto afirma. |
<!-- prumo:skills-table:end -->

Não é preciso decorar comando: peça em português e o agente escolhe a skill. No Antigravity, a
invocação é `/<skill>`, sem o `par:`.

## O que não faz

- Não inventa fonte, número ou resultado: o que falta aparece como `[REF FALTANTE]`.
- Não decide pelo pesquisador nem edita o texto dele sem pedir.
- Não envia dado de paciente para fora do computador.
- Não orienta sobre ética em pesquisa.

## Instalar

| Agente | Instalar | Começar | Atualizar |
|---|---|---|---|
| **Claude** (app na aba Code, terminal, Zed ou JetBrains) | `/plugin marketplace add raphaelfh/prumo-assistant-for-researcher` e `/plugin install par@prumo-assistant-for-researcher` | `/par:start` | automático nos projetos `pj_*`; senão, `/plugin` → Marketplaces |
| **Antigravity** | `git clone https://github.com/raphaelfh/prumo-assistant-for-researcher ~/.gemini/config/plugins/par` | `/start` | `git -C ~/.gemini/config/plugins/par pull` |

Abra uma sessão nova depois de instalar ou atualizar. No Antigravity, mantenha a pasta com o nome
`par`: dele sai o prefixo das ferramentas.

O `start` confere o que falta e pede um "sim" antes de cada instalação. `prumo doctor` mostra o estado
de tudo:

| Dependência | Para quê |
|---|---|
| [uv](https://docs.astral.sh/uv/) | rodar o CLI (na primeira vez, baixa cerca de 60 MB em `~/.cache/prumo`) |
| Zotero 9 e [Better BibTeX](https://retorque.re/zotero-better-bibtex/) 9.0.65, ou mais novos | ligar a coleção e vincular as citações no Word |
| Pandoc 3.8.2 ou mais novo | exportar docx |
| [qmd](https://github.com/tobi/qmd) (opcional) | busca semântica no wiki |

## Projeto

O PAR trabalha dentro de um projeto `pj_<nome>`, criado por `prumo init`. A estrutura está em
[docs/estrutura-pj.md](docs/estrutura-pj.md).

## Desenvolver

[AGENTS.md](AGENTS.md) tem o mapa e as armadilhas; [docs/decisoes.md](docs/decisoes.md), o porquê.
Mudanças por versão no [CHANGELOG.md](CHANGELOG.md). Licença [MIT](LICENSE).
