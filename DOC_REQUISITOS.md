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
> - A linguagem CC-2026-2 **não define comentários** (`#`, `//`, `/* */`). Portanto, os programas `.lcc` não devem conter comentários, salvo se o grupo optar por adicioná-los e documentar a modificação nos cabeçalhos do AL e do AS.
> - **Decisões léxicas em aberto:** (a) permitir ou não `_` em `ident`; (b) suportar ou não escape `\"` em `string_constant`; (c) emitir diretamente os nomes dos terminais no `Lexer` (alinhado aos slides e à p. 5 do enunciado) em vez de `KEYWORD`/`OPERADOR_1CHAR`/`OPERADOR_2CHAR`.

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
| `afds.py` | **Implementado (com ajustes pendentes)** | `afd_string` ainda permite `\n` dentro de string; `afd_operador_2char` e `afd_newline` fazem fatiamento de 2 chars em vez de transições de estado 1-a-1; `afd_string`/`afd_operador_*` sem variável `estado`. |
| `lexer.py` | **Implementado (com bugs/gargalo)** | Bug em `_avanca_posicao` (zera `coluna = 1` após lexema multilinha); gargalo $O(N^2)$ em `_reconhece_proximo_token` (`self.codigo[self.posicao:]` copia o sufixo a cada token e testa todos os 8 AFDs). |
| `main.py` | **Implementado (com ajuste pendente)** | `ARQUIVO_PADRAO` aponta para `codigos_fonte/codigo_teste_sintatica.txt` (arquivo movido para `codigos_fonte/testes/codigo_teste_lexica.txt`); falta tratar `OSError` e rotular seções da saída. |

> **Tipos emitidos atualmente pelo `Lexer`:** `IDENT`, `KEYWORD`, `INT_CONSTANT`, `FLOAT_CONSTANT`, `STRING`, `OPERADOR_1CHAR`, `OPERADOR_2CHAR` (`WHITESPACE` e `NEWLINE` são filtrados). `.` e `!` isolados geram `ErroLexico`.
> **Observação:** a pasta `analise_lexica/testes/` está no `.gitignore` (não é versionada no repositório).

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

### 4.5 Estado Atual do Código (`analise_sintatica/`)
| Arquivo | Status | Pendências conhecidas |
|---|---|---|
| `gramatica.py` | **Implementado** | Usa `ATTRIBSTAT` (PDF: `ATRIBSTAT` — opcional alinhar nome); herdou da BNF literal a aceitação de vírgula final em `PARAMLIST`/`PARAMLISTCALL` (`int x,`); sem comentários explicando as fatorações; decisão do *dangling else* em aberto. |
| `analisador_sintatico.py` | **Implementado (com ajustes pendentes)** | Bug teórico em `verificar_teorema_ll1` (L131 subtrai `{EPSILON}` na Condição 1, contrariando `slides_4`, p. 20); cabeçalho (L5–7) cita incorretamente que o enunciado usa `int constant` sem underscore; `verificar_teorema_ll1` roda mesmo fora de `--relatorio`. |
| `main.py` | **Quebrado (correção prioritária)** | L11 faz `from analise_lexica.lexer import ErroLexico, Lexer` com `../analise_lexica` no `sys.path`, causando `ModuleNotFoundError: No module named 'analise_lexica'` ao executar `python3 analise_sintatica/main.py <arquivo.lcc>`. |

### 4.6 Decisões de Gramática e Arquitetura em Aberto
1. ***Dangling else* (`IFSTAT` / `ELSEPART`):**
   - A gramática original é ambígua e gera violação da Condição 2 do Teorema LL(1) em `M[ELSEPART, else]`.
   - Atualmente, `analisador_sintatico.py` permite explicitamente apenas `CONFLITOS_PERMITIDOS = {("ELSEPART", "else")}` e resolve associando `else` ao `if` mais próximo (convenção clássica de C/Java e `slides_2`, p. 16), mantendo 100% de compatibilidade com programas CC-2026-2.
   - **Atenção:** como o enunciado exige que a gramática **esteja em LL(1)** (e autoriza adicionar terminais justamente por isso), o grupo deve confirmar se mantém essa resolução na tabela ou se altera a linguagem (ex.: adicionar `endif` ou exigir `{ STATELIST }` no `if`) para atingir 0 violações no teorema LL(1).
2. **Vírgula final em `PARAMLIST` / `PARAMLISTCALL`:** decidir se mantém a equivalência estrita à BNF literal (que aceita `def f(int x,)`) ou se proíbe vírgula pendente.
3. **Contrato de CLI e entrada única (`Makefile` + $T_3$):** decidir se haverá um ponto de entrada único (rodando AL uma vez, imprimindo tokens/tabela e seguindo direto para o AS no mesmo processo) ou dois alvos/scripts separados. Evitar rodar o lexer duas vezes é relevante para $T_3$.

---

## 5. Entrega Obrigatória

### 5.1 Arquivos a Entregar (Moodle)
1. **Arquivos-fonte do analisador léxico e do analisador sintático** (somente código entregável — não incluir `AGENTS.md`, `DOC_REQUISITOS.md`, `PLANO_ANALISE_LEXICA.md`, PDFs de apoio, `.git/` ou `__pycache__/`).
2. **3 programas `.lcc`** (`programa1.lcc`, `programa2.lcc`, `programa3.lcc`), cada um com **$\ge 100$ linhas**, sem erros léxicos e sem erros sintáticos.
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
| Corrigir `import` quebrado (`ModuleNotFoundError`) | **Pendente (Crítico)** | `analise_sintatica/main.py` |
| Fechar decisões da linguagem (*dangling else*, `_`/comentários, vírgula final) | **Pendente** | `gramatica.py`, `afds.py`, `analisador_sintatico.py` |
| Corrigir `afd_string` (rejeitar `\n`) e `_avanca_posicao` (coluna correta) | **Pendente** | `analise_lexica/afds.py`, `analise_lexica/lexer.py` |
| Corrigir `ARQUIVO_PADRAO`, `OSError` e clareza da saída do AL | **Pendente** | `analise_lexica/main.py` |
| Corrigir Condição 1 em `verificar_teorema_ll1` (remover `- {EPSILON}`) | **Pendente** | `analise_sintatica/analisador_sintatico.py` |
| Definir contrato de execução (CLI unificado vs. dois comandos) | **Pendente** | `main.py` / `analise_*/main.py` |

### 7.2 Fase 2 — Entregáveis Obrigatórios ($T = 0$ se faltarem)
| Item | Status | Arquivo(s) |
|---|---|---|
| `programa1.lcc` ($\ge 100$ linhas, sem erros) | **Stub inválido (2 linhas com `#`)** | `codigos_fonte/programa1.lcc` |
| `programa2.lcc` ($\ge 100$ linhas, sem erros) | **Stub inválido (2 linhas com `#`)** | `codigos_fonte/programa2.lcc` |
| `programa3.lcc` ($\ge 100$ linhas, sem erros) | **Stub inválido (2 linhas com `#`)** | `codigos_fonte/programa3.lcc` |
| `Makefile` (com versão Python 3.11.2 e `LF`) | **Não criado** | `Makefile` |

### 7.3 Fase 3 — Melhorias de Nota ($T_1$, $T_2$, $T_3$)
| Item | Status | Arquivo(s) |
|---|---|---|
| AFDs 100% caractere por caractere com estados (`operador_2char`, `operador_1char`, `string`, `newline`) | **Pendente** | `analise_lexica/afds.py` |
| Avaliar emissão direta dos nomes dos terminais no `Lexer` (eliminar `adaptar_tokens`) | **Pendente** | `analise_lexica/lexer.py`, `analise_sintatica/main.py` |
| Otimização $T_3$: eliminar slicing $O(N^2)$ no `Lexer`, despacho pelo 1º caractere, tuplas, pré-reversão na tabela e I/O em bloco | **Pendente** | `analise_lexica/`, `analise_sintatica/` |

### 7.4 Fase 4 — Acabamento, Testes e Entrega Final
| Item | Status | Arquivo(s) |
|---|---|---|
| Limpeza de estilo, cabeçalhos sincronizados (corrigir nota de `int_constant`) e comentários em `gramatica.py` | **Pendente** | Todos os `.py` |
| Converter quebras de linha de `CRLF` para `LF` e testar em Linux / Python 3.11.2 sem warnings | **Pendente** | Todos os arquivos |
| Suíte de testes de regressão (entradas válidas, erros léxicos e erros sintáticos) | **Pendente** | Local / testes |
| `README.md` completo com instruções de execução | **Stub de 1 linha** | `README.md` |
| `DOC_REQUISITOS.md` sincronizado com enunciado e código | **Sincronizado** | `DOC_REQUISITOS.md` |
| Pacote final do Moodle sem arquivos internos de apoio | **Pendente** | Entrega |

---

## 8. Observações Importantes

1. **Modificações na linguagem:** permitidas se pequenas, mas **devem** ser detalhadas no cabeçalho dos arquivos que definem **tanto** o analisador léxico **quanto** o analisador sintático.
2. **Cabeçalho obrigatório:** todos os arquivos de programa e o `README` devem iniciar com cabeçalho contendo os nomes de todos os integrantes do grupo.
3. **Domínio do trabalho:** todos os integrantes devem dominar qualquer questão de AL e AS.
4. **Plágio:** nota zero ($T = 0$) para todos os grupos envolvidos.
5. **Atrasos:** não serão aceitos.
6. **Presença:** pode ser necessária na avaliação de desempenho ($T_3$).
7. **Estrutura, comentários e saída:** destacar a estrutura do programa, inserir comentários úteis em pontos convenientes e gerar saída clara.
