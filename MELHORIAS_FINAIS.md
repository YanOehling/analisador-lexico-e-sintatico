# Melhorias Finais — Compilador LCC-2026-2 (Grupo V)

> Documento interno do grupo para alinhamento das melhorias finais (Fases 3 e 4). Não incluir na entrega do Moodle.

O projeto já está funcional, sem warnings (`-W error`), com gramática 100% LL(1) (`0` violações, `226` entradas sem colisões), `Makefile`, `README.md` e os 3 programas `.lcc` validados (`37/37` terminais cobertos). Abaixo estão os pontos restantes para melhorar desempenho ($T_3$), aderência estrita aos slides ($T_1$/$T_2$), elegância e segurança na entrega.

---

## 1. Desempenho ($T_3$ — maior impacto)

Medição atual nos nossos `.lcc` (~200 linhas: ~`7,8–8,4 ms`) e em escala 50× (~10.000 linhas / 55.950 tokens): **`622 ms` no léxico** vs. **`48 ms` no sintático** (~92% do tempo está no léxico).

- **Slicing $O(N^2)$ no `Lexer`** (`analise_lexica/lexer.py:63`): `resto = self.codigo[self.posicao:]` copia o resto inteiro do arquivo a cada token (inclusive espaços e quebras de linha). → Passar `(codigo, pos, n)` aos AFDs sem fatiar torna o léxico $O(N)$.
- **Execução dos 8 AFDs em todo token** (`analise_lexica/lexer.py:67-71`): todos os autômatos rodam em toda posição. → Despachar pelo 1º caractere `codigo[pos]` (letra, dígito, `"`, espaço, quebra de linha, operador/símbolo).
- **Alocação de `dict` + adaptação duplicada** (`analise_lexica/lexer.py:99-107`, `main.py:25-34`, `analise_sintatica/main.py:22-29`): cada token vira `dict` e depois é copiado para outra lista de tuplas. → Emitir diretamente tuplas `(terminal, lexema, linha, coluna)` no `Lexer`.
- **Verificação do teorema LL(1) no caminho quente** (`analise_sintatica/analisador_sintatico.py:138-140`): `verificar_teorema_ll1` roda em todo `Analisador.__init__`, embora só seja exibido em `--relatorio` (`construir_tabela` já garante 0 colisões). → Executar `verificar_teorema_ll1` apenas sob demanda/`--relatorio`.
- **Reversão repetida na pilha do parser** (`analise_sintatica/analisador_sintatico.py:179`): `reversed(producao)` roda a cada derivação. → Armazenar uma tabela com os lados direitos já pré-revertidos.

---

## 2. Aderência aos Slides e ao Enunciado ($T_1$ e $T_2$)

- **Leitura caractere por caractere com estados em todos os AFDs** (`analise_lexica/afds.py:73`, `147-180`):
  - `afd_operador_2char` (`possivel_lexema[:2]`) e `afd_newline` (`possivel_lexema[pos:pos+2]`) leem fatias de 2 caracteres em vez de transições de estado 1 a 1 (`slides_1`, pp. 17–25).
  - `afd_string`, `afd_operador_1char` e `afd_operador_2char` não usam variável `estado` como os demais AFDs.
- **Nomenclatura real dos tokens no `Lexer`** (`analise_lexica/lexer.py:20-29`, `99-100`): hoje emite `KEYWORD`, `OPERADOR_1CHAR` (incluindo `;`, `,`, `(`, `{` que são pontuação, não operadores) e `OPERADOR_2CHAR`. → Emitir diretamente os terminais da gramática (`def`, `(`, `<=`, `ident`, `int_constant`, `float_constant`, `string_constant`), alinhado a `slides_1` (pp. 7–10) e à p. 5 do enunciado.
- **Coluna de erro em EOF prematuro** (`analise_sintatica/analisador_sintatico.py:150`): usa a coluna inicial do último token em vez de `coluna + len(lexema)`.
- **Escapes em string** (`analise_lexica/afds.py:147-157`): `\"` não é tratado (opcional — só adicionar se o grupo julgar necessário e documentar).

---

## 3. Coerência, Elegância e Limpeza

- **Duplicação de `TIPOS_LITERAIS` e `TERMINAL_POR_TIPO`**: repetidos em 3 arquivos (`main.py:15-22`, `analise_lexica/main.py:7-14`, `analise_sintatica/main.py:13-20`). → Eliminado automaticamente ao emitir os terminais reais direto do `Lexer`.
- **Comentários/docstrings redundantes** (`analise_lexica/afds.py`): frase `"Retorna o tamanho do lexema..."` repetida 5× e `pass  # continua em estado 1` repetido 4×. → Deixar apenas comentários breves sobre estados/transições não óbvias.
- **Estilo misto entre AL e AS**: `analise_lexica/` usa aspas simples (`'...'`); `analise_sintatica/` e `main.py` usam aspas duplas (`"..."`). → Uniformizar.
- **Quebras de linha `LF` e newline final (Linux/Unix)**:
  - Os 6 `.py` dentro de `analise_lexica/` e `analise_sintatica/` ainda estão em `CRLF`.
  - Os 3 `.py` de `analise_sintatica/` estão sem quebra de linha final (`eof_nl=False`).
  - → Converter todos os arquivos entregáveis para `UTF-8` + `LF` com quebra de linha final.

---

## 4. Verificação Final e Empacotamento (Moodle)

- **Testes automatizados do AS e do `main.py`**: hoje apenas o AL tem suíte `unittest` (66 testes locais). → Adicionar testes de regressão para erros sintáticos (célula `M[A, a]` vazia, terminal inesperado, EOF prematuro, `if` sem chaves, vírgula final, tokens extras após programa).
- **Teste real em Linux + Python 3.11.2**: validar `make`, `make executar`, `make lexico`, `make sintatico` e `make limpar` em ambiente Linux com `python3.11` (desenvolvimento atual está em Windows + Python 3.14).
- **Higienização do pacote final**: enviar no Moodle **apenas** `Makefile`, `README.md`, `main.py`, `analise_lexica/` (sem `testes/` e `__pycache__`), `analise_sintatica/` (sem `__pycache__`) e `codigos_fonte/` (apenas os 3 `.lcc`, sem `testes/`). Excluir `AGENTS.md`, `DOC_REQUISITOS.md`, `PLANO_ANALISE_LEXICA.md`, `MELHORIAS_FINAIS.md`, `make.ps1`, PDFs e `.git/`.
