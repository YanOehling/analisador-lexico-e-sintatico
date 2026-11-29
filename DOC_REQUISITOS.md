# DOC_REQUISITOS.md — Requisitos Técnicos LCC-2026-2

**Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling**
**Disciplina:** INE5622 — Introdução a Compiladores
**Entrega:** 30 de novembro de 2026 (23:55h via Moodle)

---

## 1. Visão Geral do Projeto

Implementar um **analisador léxico** (AL) e um **analisador sintático** (AS) para a linguagem **LCC-2026-2**, baseada na gramática CC-2026-2 (fortemente inspirada na gramática X++ de Delamaro).

### Nota Final
**T = T1 + T2 + T3**
- **T1 (0–3,0):** Avaliação da análise léxica (tabela de símbolos, diagramas de transição, detecção de erros)
- **T2 (0–4,0):** Avaliação da análise sintática (tabela de reconhecimento, execução LL(1), detecção de erros)
- **T3 (0–3,0):** Desempenho — grupo mais rápido tem T3 = 3,0; outros grupos têm T3 = 3,0 × (t / tg)

**Condições de nota zero:** faltar .lcc, Makefile, README ou falhar na compilação/execução do Makefile.

---

## 2. Tokens da Linguagem LCC-2026-2

Os terminais da gramática CC-2026-2 (tokens) são:

### Terminais Simples (palavras-chave e símbolos)
| Token | Descrição |
|---|---|
| `def` | Palavra-chave de definição de função |
| `int` | Tipo inteiro |
| `float` | Tipo flutuante |
| `string` | Tipo string |
| `if` | Palavra-chave condicional |
| `else` | Palavra-chave else |
| `for` | Palavra-chave de loop |
| `print` | Palavra-chave de impressão |
| `read` | Palavra-chave de leitura |
| `return` | Palavra-chave de retorno |
| `break` | Palavra-chave de quebra de loop |
| `null` | Literal null |
| `new` | Palavra-chave de alocação |

**Símbolos de pontuação/operadores:** `(`, `)`, `{`, `}`, `[`, `]`, `,`, `;`, `=`, `+`, `-`, `*`, `/`, `%`, `<`, `>`, `<=`, `>=`, `==`, `!=`

### Terminais Não-Triviais (reconhecidos pelo analisador léxico)
| Token | Descrição | Exemplo |
|---|---|---|
| `ident` | Identificador (inicia com letra, seguidos por letras/dígitos) | `func1`, `A`, `SM` |
| `int constant` | Literal inteiro (sequência de dígitos) | `4`, `5`, `2` |
| `float constant` | Literal flutuante (dígitos, ponto, dígitos) | `3.14`, `0.5` |
| `string constant` | Literal string | `"texto"` |

---

## 3. Tarefa AL — Analisador Léxico

### 3.1 Requisitos de Implementação
- **Leitura caractere por caractere** da entrada (arquivo `.lcc`)
- **Baseado em diagramas de transição** (AFDs) — um AFD por padrão de token
- **Tabela de símbolos:**
  - Uma entrada por token `ident`
  - Manter lista de ocorrências: linha e coluna onde o identificador aparece
- Captura e reporte de **erros léxicos** com linha e coluna

### 3.2 Saída Esperada (sem erros léxicos)
- Lista de tokens na ordem de ocorrência no arquivo
- Tabela de símbolos com identificadores e suas ocorrências

### 3.3 Saída Esperada (com erros léxicos)
- Exceção `ErroLexico` com linha, coluna e mensagem; o CLI imprime o erro e encerra com código 1

### 3.4 Diagramas de Transição Necessários
Documentar (ou implementar) diagramas de transição para:
1. `ident` — reconhece identificadores
2. `int constant` — reconhece inteiros
3. `float constant` — reconhece flutuantes
4. `string constant` — reconhece strings
5. `whitespace` — ignora espaço, tabulação e `\r`
6. `newline` — lida com `\n` e `\r\n` (contagem de linha/coluna)
7. Demais tokens literais (`def`, `int`, `float`, etc.) — implementados como `ident` seguido de verificação em `PALAVRAS_RESERVADAS` (`lexer.py`)
8. Operadores e símbolos (`+`, `-`, `*`, `/`, `%`, `=`, `<`, `>`, `<=`, `>=`, `==`, `!=`, `(`, `)`, `{`, `}`, `[`, `]`, `,`, `;`) — implementados por AFDs de 1 e 2 caracteres em `afds.py`

### 3.5 Estado Atual do Código (analise_lexica/)
| Arquivo | Status |
|---|---|
| `afds.py` | **Implementado** — AFDs ASCII de `ident`, `whitespace`, `newline`, `int constant`, `float constant`, `string constant` e operadores de 1/2 caracteres (com `[`/`]` e `!=`; sem `!`/`.` isolados) |
| `lexer.py` | **Implementado** — classe `Lexer`, varredura pelo maior lexema, palavras reservadas, tabela de símbolos com linha/coluna, tokens e exceção `ErroLexico` |
| `main.py` | **Implementado** — programa independente: `python3 analise_lexica/main.py <arquivo.lcc>` imprime tokens/tabela e trata `ErroLexico` (padrão: `codigos_fonte/codigo_teste_sintatica.txt`) |
| `testes/test_analise_lexica.py` | **Implementado localmente (ignorado pelo Git)** — testes gerais de entrada→saída: 8 casos válidos, 6 de erro e 2 de CLI (`unittest`) |
| `testes/executar_testes.sh` | **Implementado localmente (ignorado pelo Git)** — script executável que roda a suíte de qualquer diretório |

Nomes emitidos pelo léxico: `IDENT`, `KEYWORD`, `INT_CONSTANT`, `FLOAT_CONSTANT`, `STRING`, `OPERADOR_1CHAR`, `OPERADOR_2CHAR`; `WHITESPACE` e `NEWLINE` são filtrados da saída. `.` é aceito somente dentro de `float constant`; `[` e `]` são `OPERADOR_1CHAR` e `!=` é `OPERADOR_2CHAR`. Caracteres não reconhecidos e strings não fechadas levantam `ErroLexico`. A suíte em `analise_lexica/testes/` é verificação local, não artefato versionado.

---

## 4. Tarefa AS — Analisador Sintático

### 4.1 Gramática CC-2026-2 (forma BNF — origem)

```
PROGRAM → (STATEMENT | FUNCLIST)?
FUNCLIST → FUNCDEF FUNCLIST | FUNCDEF
FUNCDEF → def ident(PARAMLIST){STATEMENTLIST}
PARAMLIST → ((int|float|string) ident, PARAMLIST | (int|float|string) ident)?
STATEMENT → (VARDECL; |
             ATTRIBSTAT; |
             PRINTSTAT; |
             READSTAT; |
             RETURNSTAT; |
             IFSTAT |
             FORSTAT |
             {STATEMENTLIST} |
             break; |
             ;)
VARDECL → (int|float|string) ident ([int constant])*
ATTRIBSTAT → LVALUE = (EXPRESSION | ALLOCEXPRESSION | FUNCCALL)
FUNCCALL → ident(PARAMLISTCALL)
PARAMLISTCALL → (ident, PARAMLISTCALL | ident)?
PRINTSTAT → print EXPRESSION
READSTAT → read LVALUE
RETURNSTAT → return
IFSTAT → if (EXPRESSION) STATEMENT (else STATEMENT)?
FORSTAT → for(ATTRIBSTAT; EXPRESSION; ATTRIBSTAT) STATEMENT
STATEMENTLIST → STATEMENT (STATEMENTLIST)?
ALLOCEXPRESSION → new (int|float|string) ([NUMEXPRESSION])+
EXPRESSION → NUMEXPRESSION ((<|>|<=|>=|==|!=) NUMEXPRESSION)?
NUMEXPRESSION → TERM ((+|−) TERM)*
TERM → UNARYEXPR ((∗|/|%) UNARYEXPR)*
UNARYEXPR → ((+|−))? FACTOR
FACTOR → (int constant | float constant | string constant | null |
          LVALUE | (NUMEXPRESSION))
LVALUE → ident([NUMEXPRESSION])*
```

### 4.2 Pipeline de Transformação para LL(1)

1. **Convertida para forma convencional de gramática** → esta é a **LCC-2026-2**
2. **Remoção de recursão à esquerda** (se existir)
3. **Fatoração à esquerda** (se não estiver fatorada)
4. **Verificação/transformação para LL(1)** — pode-se adicionar novos terminais se necessário
5. **Prova de LL(1)** usando o teorema da disciplina (FIRST/FOLLOW)
6. **Construção da tabela de reconhecimento sintático** (uma única vez)

### 4.3 Saída Esperada (sem erros sintáticos)
- Mensagem de sucesso

### 4.4 Saída Esperada (com erros sintáticos)
- Mensagem de insucesso indicando:
  - Qual forma sentencial α
  - Qual símbolo não-terminal mais à esquerda de α
  - Qual token da entrada causou o erro

### 4.5 Status Atual (analise_sintatica/)
| Arquivo | Status |
|---|---|
| `gramatica.py` | **Implementado** — LCC-2026-2 na forma convencional, sem recursão à esquerda e fatorada (ex.: `ATTRIBRHS`/`IDENTRHS` separam `FUNCCALL` de `LVALUE`, que começam com `ident`) |
| `analisador_sintatico.py` | **Implementado** — calcula FIRST/FOLLOW, verifica o teorema LL(1), constrói a tabela de reconhecimento uma única vez (224 entradas) e executa o parser preditivo com pilha; `--relatorio` imprime gramática, FIRST, FOLLOW, verificação LL(1) e tabela |
| `main.py` | **Implementado** — `python3 analise_sintatica/main.py <arquivo.lcc>` executa léxico + sintático e imprime sucesso ou o erro (léxico ou sintático) |

Decisões e observações:
- Terminais não-triviais nomeados `ident`, `int_constant`, `float_constant`, `string_constant` (o `main.py` converte os tipos do léxico para esses nomes).
- **Dangling else:** `IFSTAT` da gramática original é ambígua; o teorema LL(1) acusa violação da condição 2 em `ELSEPART`. O conflito em `M[ELSEPART, else]` é resolvido associando o `else` ao `if` mais próximo (`CONFLITOS_PERMITIDOS`). Alternativa em discussão no grupo: adicionar o terminal `endif` para tornar a gramática estritamente LL(1).
- Mensagens de erro: entrada vazia `M[A, a]` (topo não-terminal) ou terminal esperado diferente do token (topo terminal); ambas mostram forma sentencial α, não-terminal mais à esquerda e token.

---

## 5. Entrega Obrigatória

### 5.1 Arquivos a Entregar
1. **Analisador léxico** (arquivo(s) Python que definem o analisador)
2. **Analisador sintático** (arquivo(s) Python que definem o analisador)
3. **3 programas `.lcc`**, cada um com **≥ 100 linhas**, sem erros léxicos e sem erros sintáticos
4. **Makefile** para compilação/interpretação/execução
5. **README.md** com instruções de execução

### 5.2 Especificações de Entrada/Saída
- **Entrada única:** caminho de um arquivo `.lcc` (ex: `/tmp/programa.lcc`)
- O analisador léxico e sintático são executados sobre essa entrada

---

## 6. Requisitos de Execução e Ambiente

- **Linguagem:** Python 3 (versão 3.11.2 compatível) — **versão deve ser especificada no Makefile**
- **Compatibilidade:** Linux/Unix
- **Biblioteca:** somente biblioteca padrão do Python (zero dependências externas)
- **Compilação sem warnings:** zero warnings (penalização na nota)

---

## 7. Checklist de Documentação/Desenvolvimento Pendente

### 7.1 Documentação (arquivos a criar/editar)
| Item | Status | Caminho |
|---|---|---|
| DOC_REQUISITOS.md completo | **Parcial** — seção da análise léxica sincronizada; pendente a análise sintática | `DOC_REQUISITOS.md` |
| README.md com instruções de execução | A editar | `README.md` |
| Cabeçalho com integrantes em cada arquivo | **Implementado** nos arquivos do AL e do AS; `analisador_sintatico.py` também detalha as decisões sobre a gramática | Todos os arquivos de fonte |

### 7.2 Analisador Léxico
| Item | Status |
|---|---|
| Diagramas de transição dos terminais definidos | **Implementado** — `afds.py` cobre os AFDs listados em 3.4; palavras-chave via `ident` + `PALAVRAS_RESERVADAS` |
| Tabela de símbolos completa (linha + coluna) | **Implementado** — ocorrências registradas em `Lexer._registra_identificador` |
| Reconhecimento dos terminais definidos | **Implementado** — ASCII, colchetes, `!=`, `\t`/`\r`/`\r\n`; sem `!`/`.` isolados; `WHITESPACE`/`NEWLINE` filtrados da saída |
| Detecção de erros léxicos com linha/coluna | **Implementado** — `ErroLexico` é levantado pelo `Lexer` e tratado no CLI |
| Estrutura de execução como programa independente | **Implementado** — `python3 analise_lexica/main.py <arquivo.lcc>` |
| Testes gerais de entrada→saída | **Implementado localmente (fora do controle de versão)** — `python3 -m unittest discover -s analise_lexica/testes -p 'test_*.py' -v` |

### 7.3 Analisador Sintático
| Item | Status |
|---|---|
| Diretório `analise_sintatica/` | **Criado** |
| Gramática na forma convencional (LCC-2026-2) | **Implementado** — `gramatica.py` |
| Remoção de recursão à esquerda | **Feita** — repetições `( )*` viraram recursão à direita (`NUMTAIL`, `TERMTAIL`, `LVALUEREST`, ...) |
| Fatoração à esquerda | **Feita** — ex.: `PARAMLIST1`, `ATTRIBRHS`/`IDENTRHS` |
| Verificação de LL(1) + prova | **Parcial** — verificação automática pelo teorema (`--relatorio`); única violação: dangling else em `ELSEPART`, resolvida por convenção (ver 4.5) |
| Construção da tabela de reconhecimento sintático | **Implementado** — construída uma única vez em `Analisador.__init__` |
| Implementação do parser LL(1) | **Implementado** — `Analisador.analisar` |
| Detecção de erros sintáticos com diagnóstico | **Implementado** — forma sentencial α, não-terminal mais à esquerda e token |

### 7.4 Programas de Teste (.lcc)
| Item | Status |
|---|---|
| `programa1.lcc` (≥ 100 linhas) | **Não desenvolvido** |
| `programa2.lcc` (≥ 100 linhas) | **Não desenvolvido** |
| `programa3.lcc` (≥ 100 linhas) | **Não desenvolvido** |

### 7.5 Makefile
| Item | Status |
|---|---|
| Makefile com alvos para compilar/interpreter/executar | **Não criado** |
| Especificação da versão Python | **Não especificado** |

### 7.6 Performance (T3)
| Item | Status |
|---|---|
| Otimização de tempo de execução (análise léxica + sintática) | **Não considering** |

---

## 8. Observações Importantes

1. **Modificações na linguagem:** permitidas, mas devem ser detalhadas no cabeçalho dos arquivos do analisador léxico e sintático
2. **Dominância:** todos os integrantes devem dominar qualquer questão de AL e AS
3. **Plágio:** nota zero para qualquer grupo envolvido em cópia
4. **Tardiness:** exercícios atrasados não serão aceitos
5. **Presença:** pode ser necessária na avaliação de desempenho (T3)
6. **Comentários:** código deve ter comentários claros em pontos convenientes
7. **Saída clara:** os analisadores devem produzir saída clara e formatada
