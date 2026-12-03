# DOC_REQUISITOS.md — Requisitos Técnicos LCC-2026-2

**Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling**
**Disciplina:** INE5622 — Introdução a Compiladores
**Entrega:** 30 de novembro de 2026 (até 23:55h via Moodle)

---

## 1. Visão Geral do Projeto

Implementar um **analisador léxico** (AL) e um **analisador sintático** (AS) para a linguagem **LCC-2026-2**, baseada na gramática **CC-2026-2** (inspirada na gramática X++ de Delamaro).

### Nota Final
**T = T1 + T2 + T3**
- **T1 (0–3,0):** Avaliação da análise léxica (tabela de símbolos, leitura caractere por caractere baseada em diagramas de transição, captura de erros léxicos).
- **T2 (0–4,0):** Avaliação da análise sintática (construção da tabela de reconhecimento sintático uma única vez, execução LL(1), captura de erros sintáticos).
- **T3 (0–3,0):** Desempenho — média do tempo de compilação (análise léxica + sintática em entradas sem erros). O grupo mais rápido recebe $T_3 = 3{,}0$; os demais recebem $T_3 = 3{,}0 \times (t / t_g)$, com $t_g \ge t$.

### Condições de Nota Zero ($T = 0$) e Penalizações
- **Nota zero ($T = 0$):**
  1. Não entregar **3 programas** com extensão `.lcc`, cada um com **pelo menos 100 linhas**, **sem erros léxicos e sem erros sintáticos**.
  2. Não entregar `Makefile`.
  3. O `Makefile` não executar corretamente.
  4. Não entregar `README`.
  5. Cópia/plágio (para todos os grupos envolvidos).
- **Atrasos:** não serão aceitos.
- **Descontos em $T$:** erros de compilação/interpretação e *warnings* na compilação.

---

## 2. Tokens da Linguagem LCC-2026-2

Os tokens são exatamente os **37 símbolos terminais** da gramática CC-2026-2 (`REQUISITOS-TRABALHO.pdf`, pp. 5–6):

### Palavras Reservadas (13)
| Token | Descrição |
|---|---|
| `def` | Definição de função |
| `int` | Tipo inteiro |
| `float` | Tipo ponto flutuante |
| `string` | Tipo string |
| `if` | Condicional |
| `else` | Ramo alternativo do condicional |
| `for` | Laço de repetição |
| `print` | Comando de impressão |
| `read` | Comando de leitura |
| `return` | Comando de retorno |
| `break` | Interrupção de laço |
| `null` | Literal nulo |
| `new` | Alocação de vetor/matriz |

### Símbolos de Pontuação e Operadores (20)
- **Pontuação / delimitadores (8):** `(`, `)`, `{`, `}`, `[`, `]`, `,`, `;`
- **Operadores de 1 caractere (8):** `=`, `+`, `-`, `*`, `/`, `%`, `<`, `>`
- **Operadores de 2 caracteres (4):** `<=`, `>=`, `==`, `!=`

### Terminais Não-Triviais (4)
| Token | Descrição | Exemplo |
|---|---|---|
| `ident` | Identificador ASCII: inicia com letra (`A–Z`, `a–z`), seguido por zero ou mais letras/dígitos (`0–9`) | `func1`, `A`, `SM` |
| `int_constant` | Literal inteiro ASCII: um ou mais dígitos (`0–9`) | `4`, `5`, `2` |
| `float_constant` | Literal flutuante ASCII: dígitos, `.`, dígitos | `3.14`, `0.5` |
| `string_constant` | Literal string entre aspas duplas (sem quebra de linha interna) | `"texto"` |

> **Observações léxicas importantes:**
> - Na gramática oficial (`REQUISITOS-TRABALHO.pdf`, pp. 5–6), os terminais não-triviais já possuem *underscore* (`int_constant`, `float_constant`, `string_constant`).
> - A linguagem definida pelo grupo segue a CC-2026-2 **sem comentários** (`#`, `//`, `/* */`) e **sem `_` em `ident`**. Os programas `.lcc` não devem conter comentários.
> - **Itens em avaliação para a Fase 3:** (a) suportar ou não escape `\"` em `string_constant`; (b) emitir diretamente os nomes dos terminais no `Lexer` (eliminando `KEYWORD`/`OPERADOR_1CHAR`/`OPERADOR_2CHAR` e `adaptar_tokens`).

---

## 3. Tarefa AL — Analisador Léxico

### 3.1 Requisitos de Implementação
- **Leitura caractere por caractere** da entrada (arquivo `.lcc`).
- **Baseado em diagramas de transição** (AFDs), conforme slides da disciplina (`slides_1`).
- **Tabela de símbolos:**
  - Uma entrada por token `ident` distinto (sem palavras reservadas).
  - Lista completa de ocorrências `(linha, coluna)` no arquivo de entrada.
- Captura e reporte de **erros léxicos** indicando **linha e coluna**.

### 3.2 Saída Esperada (sem erros léxicos)
- Lista de tokens na mesma ordem em que ocorrem no arquivo (similar ao formato exemplificado na p. 5 do enunciado: `[def, ident, (, int, ident, ,, ... ]`).
- Tabela de símbolos com cada `ident` e sua lista de ocorrências `(linha, coluna)`.

### 3.3 Saída Esperada (com erros léxicos)
- Mensagem simples de erro léxico indicando a **linha** e a **coluna** onde o erro ocorre (exceção `ErroLexico`; CLI imprime a mensagem e encerra com código de saída diferente de zero).

### 3.4 Diagramas de Transição Necessários
1. `ident` — reconhece identificadores ASCII (`letra (letra | dígito)*`).
2. `int_constant` — reconhece inteiros ASCII (`dígito+`).
3. `float_constant` — reconhece flutuantes ASCII (`dígito+ . dígito+`).
4. `string_constant` — reconhece strings `"..."` (rejeitando `\n` e string não fechada).
5. `whitespace` — ignora espaço, tabulação (`\t`) e `\r`.
6. `newline` — trata `\n` e `\r\n` para atualização de linha/coluna.
7. Palavras reservadas — reconhecidas via diagrama `ident` seguido de consulta $O(1)$ em `PALAVRAS_RESERVADAS` (`slides_1`, pp. 28–29).
8. Pontuação e operadores (`(`, `)`, `{`, `}`, `[`, `]`, `,`, `;`, `=`, `+`, `-`, `*`, `/`, `%`, `<`, `>`, `<=`, `>=`, `==`, `!=`) — com lookahead caractere a caractere para operadores de 1 e 2 caracteres (`slides_1`, pp. 17–25).

### 3.5 Estado Atual do Código (`analise_lexica/`)
| Arquivo | Status | Pendências conhecidas |
|---|---|---|
| `afds.py` | **Implementado (Fase 1 concluída)** | Fase 3: converter `afd_operador_2char`, `afd_operador_1char`, `afd_string` e `afd_newline` para leitura caractere por caractere com variável `estado`; limpeza de docstrings repetitivas na Fase 4. |
| `lexer.py` | **Implementado (Fase 1 concluída)** | Fase 3: eliminar gargalo $O(N^2)$ em `_reconhece_proximo_token` (`self.codigo[self.posicao:]` copia o sufixo a cada token e testa todos os 8 AFDs). |
| `main.py` | **Implementado (Fase 1 concluída)** | Exige `<arquivo.lcc>`, trata `OSError`, imprime lista de tokens no formato `[def, ident, ...]` (p. 5 do enunciado) e `Tabela de símbolos:`. |

> **Tipos emitidos atualmente pelo `Lexer`:** `IDENT`, `KEYWORD`, `INT_CONSTANT`, `FLOAT_CONSTANT`, `STRING`, `OPERADOR_1CHAR`, `OPERADOR_2CHAR` (`WHITESPACE` e `NEWLINE` são filtrados). `.` e `!` isolados e strings com quebra de linha ou não fechadas geram `ErroLexico`.
> **Observação:** a pasta `analise_lexica/testes/` está no `.gitignore` (não é versionada no repositório); localmente conta com 66 testes `unittest` passando.

---

## 4. Tarefa AS — Analisador Sintático

### 4.1 Gramática CC-2026-2 (forma BNF oficial — origem)

Transcrição fiel de `REQUISITOS-TRABALHO.pdf`, página 6:

```text
PROGRAM         -> (STATEMENT | FUNCLIST)?
FUNCLIST        -> FUNCDEF FUNCLIST | FUNCDEF
FUNCDEF         -> def ident(PARAMLIST){STATELIST}
PARAMLIST       -> ((int | float | string) ident, PARAMLIST | (int | float | string) ident)?
STATEMENT       -> (VARDECL; |
                    ATRIBSTAT; |
                    PRINTSTAT; |
                    READSTAT; |
                    RETURNSTAT; |
                    IFSTAT |
                    FORSTAT |
                    {STATELIST} |
                    break; |
                    ;)
VARDECL         -> (int | float | string) ident ([int_constant])*
ATRIBSTAT       -> LVALUE = (EXPRESSION | ALLOCEXPRESSION | FUNCCALL)
FUNCCALL        -> ident(PARAMLISTCALL)
PARAMLISTCALL   -> (ident, PARAMLISTCALL | ident)?
PRINTSTAT       -> print EXPRESSION
READSTAT        -> read LVALUE
RETURNSTAT      -> return
IFSTAT          -> if(EXPRESSION) STATEMENT (else STATEMENT)?
FORSTAT         -> for(ATRIBSTAT; EXPRESSION; ATRIBSTAT) STATEMENT
STATELIST       -> STATEMENT (STATELIST)?
ALLOCEXPRESSION -> new (int | float | string) ([NUMEXPRESSION])+
EXPRESSION      -> NUMEXPRESSION((< | > | <= | >= | == | !=) NUMEXPRESSION)?
NUMEXPRESSION   -> TERM ((+ | -) TERM)*
TERM            -> UNARYEXPR ((* | / | %) UNARYEXPR)*
UNARYEXPR       -> ((+ | -))? FACTOR
FACTOR          -> (int_constant | float_constant | string_constant | null |
                    LVALUE | (NUMEXPRESSION))
LVALUE          -> ident([NUMEXPRESSION])*
```

### 4.2 Pipeline de Transformação para LL(1)
1. **Converter para forma convencional de gramática** → **LCC-2026-2**.
2. **Remover recursão à esquerda** (direta e indireta, se existir).
3. **Fatorar à esquerda** (prefixos comuns, como `ATRIBSTAT` vs. `FUNCCALL`).
4. **Garantir que a gramática resultante seja LL(1)** (é permitido adicionar novos terminais se necessário, documentando nos cabeçalhos do AL e do AS).
5. **Demonstrar que é LL(1)** usando o teorema visto em aula (`FIRST`/`FOLLOW`, `slides_4`, p. 20).
6. **Construir a tabela de reconhecimento sintático `M[A, a]` uma única vez.**

### 4.3 Saída Esperada (sem erros sintáticos)
- Mensagem clara de sucesso indicando que a entrada pertence à linguagem LCC-2026-2.

### 4.4 Saída Esperada (com erros sintáticos)
Conforme `REQUISITOS-TRABALHO.pdf` (p. 3, Seção 8) e `slides_4` (p. 24), exibir mensagem de insucesso indicando:
- **Qual entrada da tabela de reconhecimento sintático `M[A, a]` está vazia** (ou, quando o topo da pilha for um terminal que não casa com o token atual, qual terminal era esperado);
- **Qual é a forma sentencial $\alpha$**;
- **Qual é o símbolo não-terminal mais à esquerda de $\alpha$**;
- **Qual é o token atual da entrada** (e linha/coluna para clareza).

### 4.5 Estado Atual do Código (`analise_sintatica/` e `main.py`)
| Arquivo | Status | Observações / pendências |
|---|---|---|
| `analise_sintatica/gramatica.py` | **Implementado (LL(1) estrito)** | 39 não-terminais, 37 terminais, `ATRIBSTAT` alinhado ao PDF, comentários nos pontos-chave de fatoração, 0 violações no teorema LL(1). |
| `analise_sintatica/analisador_sintatico.py` | **Implementado (Fase 1 concluída)** | Tabela de 226 entradas sem colisões (`CONFLITOS_PERMITIDOS` removido); `verificar_teorema_ll1` corrigido na Condição 1; `--relatorio` comprova LL(1). Fase 3: pré-reversão das produções e mover `verificar_teorema_ll1` para fora do caminho quente. |
| `analise_sintatica/main.py` | **Implementado (Fase 1 concluída)** | `import` corrigido (`from lexer import ...`), sem `# noqa`; executa `python3 analise_sintatica/main.py <arquivo.lcc>` de qualquer diretório. |
| `main.py` (raiz) | **Implementado (Fase 1 concluída)** | Ponto de entrada unificado: `python3 main.py <arquivo.lcc>` roda AL uma única vez, imprime tokens + tabela de símbolos e passa os tokens direto ao AS no mesmo processo. |

### 4.6 Modificações Fechadas na Linguagem LCC-2026-2 (Documentadas nos Cabeçalhos do AL e do AS)
1. **Eliminação do *dangling else* sem novos terminais (`IFSTAT` / `ELSEPART` / `ELSETARGET`):**
   - `IFSTAT -> if ( EXPRESSION ) { STATELIST } ELSEPART`
   - `ELSEPART -> else ELSETARGET | ε`
   - `ELSETARGET -> { STATELIST } | IFSTAT`
   - Garante suporte a `if (...) { ... }`, `else { ... }` e `else if (...) { ... }` com **0 violações** no Teorema LL(1) e **0 colisões** na tabela (226 entradas), sem introduzir novos terminais.
2. **Proibição de vírgula final pendente (`PARAMLIST` / `PARAMLISTCALL`):**
   - `PARAMLIST1 -> , TYPE ident PARAMLIST1 | ε` e `PARAMLISTCALL1 -> , ident PARAMLISTCALL1 | ε` rejeitam listas terminadas em vírgula (ex.: `def f(int a,)`).
3. **CC-2026-2 pura no léxico:** sem `_` em `ident` e sem comentários (`#`/`//`).
4. **Contrato de CLI definido:** `python3 main.py <arquivo.lcc>` executa AL + AS em um único processo (base para o `Makefile` e $T_3$), mantendo `analise_lexica/main.py` e `analise_sintatica/main.py` funcionais isoladamente.

---

## 5. Entrega Obrigatória

### 5.1 Arquivos a Entregar (Moodle)
1. **Arquivos-fonte do analisador léxico e do analisador sintático** (somente código entregável — não incluir `AGENTS.md`, `DOC_REQUISITOS.md`, `PLANO_ANALISE_LEXICA.md`, `MELHORIAS_FINAIS.md`, `make.ps1`, PDFs de apoio, `.git/` ou `__pycache__/`).
2. **3 programas `.lcc`** (`arvore-binaria-de-busca.lcc`, `ordenacao-e-busca.lcc`, `algebra-de-matrizes.lcc`), cada um com **$\ge 100$ linhas**, sem erros léxicos e sem erros sintáticos.
3. **`Makefile`** para compilação/interpretação/execução do AL e do AS (especificando a versão do Python 3).
4. **`README.md`** completo com cabeçalho do grupo e instruções claras de execução de todos os programas desenvolvidos.

### 5.2 Especificações de Entrada/Saída
- **Entrada única por execução:** caminho de um arquivo `.lcc` escrito na linguagem LCC-2026-2 (ex.: `/tmp/arvore-binaria-de-busca.lcc`).
- **Saídas:** conforme Seções 3.2, 3.3, 4.3 e 4.4.

---

## 6. Requisitos de Execução e Ambiente

- **Linguagem:** Python 3 compatível com **versão 3.11.2** — **a versão usada deve ser especificada no `Makefile`**.
- **Compatibilidade:** **Linux/Unix**, encoding **`UTF-8`** e quebras de linha **`LF`** (especialmente críticas no `Makefile` e em eventuais scripts).
- **Biblioteca:** somente biblioteca padrão do Python (zero dependências externas).
- **Zero erros e zero warnings:** validar com `python3 -W error` (warnings diminuem a nota).
- **Cuidado no desenvolvimento local:** se o ambiente local usar Python mais novo (ex.: 3.14), evitar recursos exclusivos de 3.12+ e validar sempre a sintaxe para 3.11.

---

## 7. Checklist de Desenvolvimento e Entrega

### 7.1 Fase 1 — Correções Prévias (antes dos `.lcc` e do `Makefile`)
| Item | Status | Arquivo(s) |
|---|---|---|
| Corrigir `import` quebrado (`ModuleNotFoundError`) e remover `# noqa` | **Concluído** | `analise_sintatica/main.py` |
| Fechar decisões da linguagem (chaves obrigatórias no `if`/`else` → LL(1) estrito, sem `_`/comentários, sem vírgula final) e detalhar nos cabeçalhos do AL e do AS | **Concluído** | `gramatica.py`, `analisador_sintatico.py`, `afds.py`, `lexer.py` |
| Corrigir `afd_string` (rejeitar `\n`/`\r`) e `_avanca_posicao` (coluna correta) | **Concluído** | `analise_lexica/afds.py`, `analise_lexica/lexer.py` |
| Corrigir `ARQUIVO_PADRAO`, `OSError` e clareza da saída do AL | **Concluído** | `analise_lexica/main.py` |
| Corrigir Condição 1 em `verificar_teorema_ll1` (remover `- {EPSILON}`) | **Concluído** | `analise_sintatica/analisador_sintatico.py` |
| Definir e criar CLI unificado (`python3 main.py <arquivo.lcc>`) | **Concluído** | `main.py` |

### 7.2 Fase 2 — Entregáveis Obrigatórios ($T = 0$ se faltarem)
| Item | Status | Arquivo(s) |
|---|---|---|
| `arvore-binaria-de-busca.lcc` ($\ge 100$ linhas, sem erros) | **Implementado e validado** (Árvore Binária de Busca, 201 linhas, 0 erros) | `codigos_fonte/arvore-binaria-de-busca.lcc` |
| `ordenacao-e-busca.lcc` ($\ge 100$ linhas, sem erros) | **Implementado e validado** (Bubble/Insertion Sort + Busca Binária, 218 linhas, 0 erros) | `codigos_fonte/ordenacao-e-busca.lcc` |
| `algebra-de-matrizes.lcc` ($\ge 100$ linhas, sem erros) | **Implementado e validado** (Soma, Multiplicação, Transposta e Análise 2D, 195 linhas, 0 erros) | `codigos_fonte/algebra-de-matrizes.lcc` |
| `Makefile` (com versão Python 3.11.2 e `LF`) | **Criado e validado** (`compilar`, `executar`, `lexico`, `sintatico`, `limpar`; equivalente Windows local em `make.ps1`) | `Makefile` |

### 7.3 Fase 3 — Melhorias de Nota ($T_1$, $T_2$, $T_3$)
| Item | Status | Arquivo(s) |
|---|---|---|
| AFDs 100% caractere por caractere com estados (`operador_2char`, `operador_1char`, `string`, `newline`) | **Concluído** — equivalência validada por força bruta (até 781 strings por AFD) e pelos 66 testes locais | `analise_lexica/afds.py` |
| Coluna de erro em EOF prematuro (era a coluna de início do último token; agora é `coluna + len(lexema)`, coerente com `_avanca_posicao`) | **Concluído** | `analise_sintatica/analisador_sintatico.py` |
| Avaliar emissão direta dos nomes dos terminais no `Lexer` (eliminar `adaptar_tokens`) — tentado 2x: (1) tokens viram tupla, quebra 15 testes de `test_analise_lexica.py` que dependem de `token['tipo']`/`token['lexema']`; (2) tupla + ajuste mecânico das 104 strings de expectativa do teste (testado e validado, 66/66 passando) — em ambos os casos o grupo decidiu **não seguir adiante** e manter o `Lexer` devolvendo dict + `adaptar_tokens` duplicado nos 3 `main.py`, para não alterar o contrato de saída testado do AL | **Não será feito** (decisão do grupo) | `analise_lexica/lexer.py` |
| Otimização $T_3$ — despacho de AFD pelo 1º caractere no `Lexer` (evita testar os 8 AFDs por token) | **Concluído** | `analise_lexica/lexer.py` |
| Otimização $T_3$ — remover slice redundante em `_avanca_posicao` (reaproveita o lexema já cortado) | **Concluído** | `analise_lexica/lexer.py` |
| Otimização $T_3$ — adiar `verificar_teorema_ll1` para `property` (só roda no `--relatorio`) | **Revertido** — o grupo decidiu que o teorema deve **sempre** ser verificado, mesmo fora do `--relatorio`; `violacoes_ll1` voltou a ser calculado eagerly em `__init__` | `analise_sintatica/analisador_sintatico.py` |
| Otimização $T_3$ — `python3 -S` (pula o módulo `site` no startup) nos alvos do `Makefile` e no benchmark | **Concluído** | `Makefile`, `desempenho/benchmark.py` |
| Otimização $T_3$ — tabela pré-revertida (`self._tabela_revertida`), elimina `reversed(produção)` a cada derivação do parser; `self.tabela` (ordem natural) preservada para o `--relatorio` | **Concluído** — medido ~43% mais rápido no `analisar()` isolado (0,71 ms → 0,40 ms) | `analise_sintatica/analisador_sintatico.py` |
| Slicing $O(N)$ por token no `Lexer` (`self.codigo[self.posicao:]` a cada chamada) — tentado com janela limitada (`TAMANHO_JANELA`), revertido e **descartado**: sem ganho mensurável nos `.lcc` de entrega (pequenos demais) e adiciona complexidade; o ganho só aparece em arquivos bem maiores (~16× em ~1M de caracteres, medido) | **Não será feito** (decisão do grupo) | `analise_lexica/lexer.py` |
| Otimização $T_3$ — resultado medido no conjunto (despacho por caractere + `-S` + tabela pré-revertida): ~17,5 ms → ~12,9 ms de média geral (`make desempenho`), ~26% mais rápido | **Concluído** | `desempenho/benchmark.py` |

### 7.4 Fase 4 — Acabamento, Testes e Entrega Final
| Item | Status | Arquivo(s) |
|---|---|---|
| Limpeza de docstrings repetitivas e `# continua em estado` em `afds.py` | **Concluído** | `analise_lexica/afds.py` |
| Uniformização de aspas (simples -> duplas, padrão já majoritário no projeto) | **Concluído** | `analise_lexica/lexer.py`, `analise_lexica/afds.py` |
| Newline final faltando em 3 arquivos de `analise_sintatica/` | **Concluído** | `analise_sintatica/gramatica.py`, `analisador_sintatico.py`, `main.py` |
| Converter quebras de linha de `CRLF` para `LF` | **Já resolvido** (nenhum `\r` encontrado nos `.py` ao conferir) | Todos os arquivos |
| Testar em Linux / Python 3.11.2 sem warnings | **Parcial** — testado exaustivamente em Linux nesta sessão, mas com Python 3.13.3 local (não 3.11.2 exato) | Todos os arquivos |
| Suíte de testes de regressão do AS e do `main.py` (gramática LL(1) sem colisões, 3 `.lcc` de entrega aceitos, 6 casos de erro sintático — if sem chaves, vírgula final em def/call, token inesperado, EOF prematuro, tokens extras após o programa — e saída via CLI de `analise_sintatica/main.py` e `main.py`) | **Concluído** — 11 testes locais, `make testes` ou `./analise_sintatica/testes/executar_testes.sh` | `analise_sintatica/testes/test_analise_sintatica.py` |
| `README.md` completo com instruções de execução | **Implementado (pronto para entrega)** | `README.md` |
| `DOC_REQUISITOS.md` sincronizado com enunciado e código | **Sincronizado** | `DOC_REQUISITOS.md` |
| Script de benchmark $T_3$ (100 execuções por `.lcc`, média/desvio/mín/máx em ms) | **Implementado** — `make desempenho` ou `./desempenho/benchmark.sh` | `desempenho/benchmark.py`, `desempenho/benchmark.sh` |
| Pacote final do Moodle sem arquivos internos de apoio | **Implementado** — `make pacote` gera o `.zip` com só `Makefile`, `README.md`, `main.py`, AL e AS (sem `testes/`/`__pycache__`) e os 3 `.lcc` (sem `codigos_fonte/testes/`); testado extraindo e rodando isolado | `Makefile` (alvo `pacote`) |

### 7.5 Fase 5 — Versão de Entrega Oficial em C (`exercicio-programa-grupo-v/`)
| Item | Status | Arquivo(s) |
|---|---|---|
| Reorganização da raiz oficial de entrega (`exercicio-programa-grupo-v/`) e exemplos em `programas_LCC-2026-2/` | **Concluído** | `exercicio-programa-grupo-v/Makefile`, `README.md` |
| `Makefile` compatível com `gcc 12.2.0` (`-std=c11 -O2 -Wall -Wextra`, sem `-Werror` na entrega, alvos `all`, `compilar`, `executar`, `lexico`, `sintatico`, `relatorio`, `limpar`, `clean`) | **Concluído** | `exercicio-programa-grupo-v/Makefile` |
| Cabeçalhos do AL e do AS detalhando as modificações na linguagem LCC-2026-2 | **Concluído** | `afds.c/.h`, `lexer.c/.h`, `gramatica.c/.h`, `analisador_sintatico.c/.h` |
| AFDs 100% caractere por caractere com variável `estado` e comentários padronizados `/* ... */` | **Concluído** | `exercicio-programa-grupo-v/analise_lexica/afds.c`, `lexer.h`, `lexer.c` |
| Correções de coluna em EOF prematuro, liberação de memória em erro léxico, validação de leitura em `ler_arquivo` e retorno `2` em `main_relatorio.c` | **Concluído** | `analisador_sintatico.c`, `lexer.c`, `comum.c`, `main_relatorio.c` |
| Otimizações $T_3$ em C: `setvbuf` nos 4 `main*.c`, pulo de `WHITESPACE`/`NEWLINE` sem `malloc`/`free`, rejeição rápida de terminais e busca $O(1)$ por hash na tabela sintática | **Concluído** | `main*.c`, `lexer.c`, `analisador_sintatico.c` |
| Conversão de todos os 19 arquivos de `exercicio-programa-grupo-v/` para `UTF-8` sem BOM e quebras `LF` | **Concluído** (validação final com `gcc` e `make` no ambiente Linux antes do envio) | `exercicio-programa-grupo-v/**` |

---

## 8. Observações Importantes

1. **Modificações na linguagem:** permitidas se pequenas, mas **devem** ser detalhadas no cabeçalho dos arquivos que definem **tanto** o analisador léxico **quanto** o analisador sintático.
2. **Cabeçalho obrigatório:** todos os arquivos de programa e o `README` devem iniciar com cabeçalho contendo os nomes de todos os integrantes do grupo.
3. **Domínio do trabalho:** todos os integrantes devem dominar qualquer questão de AL e AS.
4. **Plágio:** nota zero ($T = 0$) para todos os grupos envolvidos.
5. **Atrasos:** não serão aceitos.
6. **Presença:** pode ser necessária na avaliação de desempenho ($T_3$).
7. **Estrutura, comentários e saída:** destacar a estrutura do programa, inserir comentários úteis em pontos convenientes e gerar saída clara.
