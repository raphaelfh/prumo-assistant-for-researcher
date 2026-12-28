# Redação: fluxo comum e contrato de prosa

Vale para `write manuscript`, `write section`, `protocol sap` e `protocol cep`.

## Fluxo

1. **Contexto.** `prumo write prep --kind <paper|projeto-cep|statistics|scientific> --json`. Do JSON:
   - `language`, `language_source`: idioma já resolvido. Diga qual é e de onde veio. Para outro, repita
     com `--lang pt-BR|en-US`. Não traduza texto existente;
   - `study_card`: cartão do tipo de estudo. Leia antes de escrever; *Não cabe* diz o que deixar fora;
   - `template_path`, `template_source`: estrutura e instruções, em comentários HTML. O template do
     projeto (`.claude/writing_templates/`) vence o pessoal (`~/.config/prumo/templates/`), que vence o
     cartão, que vence o do plugin;
   - `guides`: guias pessoais para este tipo de texto. Leia todas;
   - `knowledge`: índice da base pessoal. Leia só o que servir e diga o que usou;
   - `inputs`: `question`, `citekeys`, `papers` (com o conteúdo do extract), `protocol`, `project`,
     `findings`.
2. **Citação.** Só `[@citekey]` presente em `inputs.citekeys`. Sem fonte, `[REF FALTANTE: <o quê>]`.
   Guia pessoal nunca autoriza citar fora do acervo.
3. **Dado.** Resultado ainda não calculado fica como `[RESULTADO N=...]`.
4. **Gravar.** O CLI escreve o arquivo e a proveniência:

   ```bash
   cat <<'DRAFT' | prumo write draft --kind <kind> --date <AAAA-MM-DD> --slug <slug> \
       --sections '["Methods"]' --json
   <texto>
   DRAFT
   ```

   O padrão cria um draft em `writing/`. `--mode into --into <arquivo> --section <nome>` insere um
   bloco num arquivo existente; `--mode out --out <arquivo>` grava em outro lugar.
5. **Entregar.** Caminho do arquivo, lista de `[REF FALTANTE]` e o que ficou em aberto. Exportar,
   revisar estilo e criticar são outros modos.

## Contrato de prosa

- **Citação no fim do período**, imediatamente antes do ponto. Citação narrativa é reescrita:
  `Liang et al. [@a] propõem X.` vira `X foi proposto por Liang et al. [@a].` Fontes de uma mesma
  afirmação vão num colchete só, `[@a; @b]`; afirmações distintas viram períodos distintos.
- **Pontuação.** Texto corrido sem travessão, dois-pontos ou ponto e vírgula. Não vale para YAML,
  tabela, URL, título de referência e notação.
- **Sem superlativo.** Intensificador vira número ou sai. `significant` só no sentido estatístico,
  com p ou IC no mesmo período.
- **Afirmação descalibrada** (causa em desenho associativo, modelo que "entende") é sinalizada ao
  autor, não reescrita em silêncio.
- **Voz e tempo.** Métodos e resultados no passado, estado da arte no presente. Em pt-BR, impessoal ou
  passiva. Em en-US, `we` é aceito em Methods e Results.
- **en-US.** Grafia americana, vírgula serial, `0.89` e `1,200`, pontuação final dentro das aspas.
  Termo em inglês só leva itálico em texto pt-BR.
- **Figura e tabela sem número digitado.** `![Legenda](figures/x.png){#fig:x}` e `: Legenda {#tbl:x}`;
  no texto, `@fig:x` e `@tbl:x`, fora de colchetes. O export numera.
