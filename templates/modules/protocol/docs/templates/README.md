# Dicionário de dados

Copie os modelos para `docs/` e preencha a cópia:

```bash
cp docs/templates/data_dictionary_skeleton.md docs/data_dictionary.md
cp docs/templates/data_dictionary_example.csv docs/data_dictionary.csv
```

- `data_dictionary_skeleton.md`: a camada 1 diz o que pedir a quem fornece o dado; a camada 2, como cada
  variável derivada é calculada, por objetivo do plano de análise e com a fonte.
- `data_dictionary_example.csv`: a lista de variáveis para a equipe de TI, separada por `|`. Nomes em
  maiúsculas com até 10 caracteres, datas `YYYY-MM-DD` e decimal com ponto.

O protocolo, o plano de análise e o projeto para o comitê ficam em `docs/studies/<slug>/writing/`; o docx
sai por `/par:write export`.
