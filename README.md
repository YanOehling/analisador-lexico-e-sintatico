# Compilador LCC-2026-2 — Analisador Léxico e Sintático

**Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling**
**Disciplina:** INE5622 — Introdução a Compiladores

Implementação do analisador léxico (AL) baseado em diagramas de transição e do analisador sintático (AS) preditivo LL(1) com tabela de reconhecimento para a linguagem **LCC-2026-2**.

---

## Requisitos de Ambiente

- **Sistema operacional:** Linux/Unix
- **Linguagem:** Python 3 (compatível com **Python 3.11.2**)
- **Dependências:** apenas biblioteca padrão do Python (nenhum pacote externo)

---

## Estrutura do Projeto

```text
.
├── Makefile                                  # Compilação e execução (Linux/Unix, Python 3.11.2)
├── README.md                                 # Instruções de uso e documentação da entrega
├── main.py                                   # Ponto de entrada unificado (AL + AS no mesmo processo)
├── analise_lexica/
│   ├── afds.py                               # Diagramas de transição (AFDs) dos tokens
│   ├── lexer.py                              # Classe Lexer, palavras reservadas, tabela de símbolos e ErroLexico
│   └── main.py                               # Execução independente do analisador léxico
├── analise_sintatica/
│   ├── gramatica.py                          # Gramática LCC-2026-2 na forma convencional em LL(1)
│   ├── analisador_sintatico.py               # FIRST, FOLLOW, verificação LL(1), tabela M[A, a] e parser
│   └── main.py                               # Execução independente do analisador sintático
└── codigos_fonte/
    ├── arvore-binaria-de-busca.lcc           # 201 linhas — Árvore Binária de Busca em vetores paralelos
    ├── ordenacao-e-busca.lcc                 # 218 linhas — Bubble Sort, Insertion Sort, Busca Binária e estatísticas
    └── algebra-de-matrizes.lcc               # 195 linhas — Soma, multiplicação, transposta e análise de matrizes 2D
```

---

## Compilação e Execução via `Makefile`

Todos os comandos devem ser executados a partir da raiz do diretório do projeto.

### Compilar / verificar todos os módulos (sem warnings)
```sh
make
```
*(Equivalente a `make compilar`. Executa `python3 -W error -m py_compile` em todos os arquivos-fonte.)*

### Executar análise léxica e sintática (entrada única)
```sh
make executar ARQ=/tmp/arvore-binaria-de-busca.lcc
```
Também pode ser executado com qualquer um dos programas incluídos:
```sh
make executar ARQ=codigos_fonte/arvore-binaria-de-busca.lcc
make executar ARQ=codigos_fonte/ordenacao-e-busca.lcc
make executar ARQ=codigos_fonte/algebra-de-matrizes.lcc
```

### Executar apenas o analisador léxico
```sh
make lexico ARQ=codigos_fonte/arvore-binaria-de-busca.lcc
```

### Executar apenas o analisador sintático
```sh
make sintatico ARQ=codigos_fonte/arvore-binaria-de-busca.lcc
```

### Remover arquivos de cache (`__pycache__`)
```sh
make limpar
```

*(Caso queira escolher explicitamente o executável do Python, passe `PYTHON=python3.11`, por exemplo: `make PYTHON=python3.11 executar ARQ=...`.)*

---

## Execução Direta com Python 3 e Relatório LL(1)

- **AL + AS unificado:** `python3 -W error main.py <arquivo.lcc>`
- **Apenas AL:** `python3 -W error analise_lexica/main.py <arquivo.lcc>`
- **Apenas AS:** `python3 -W error analise_sintatica/main.py <arquivo.lcc>`
- **Prova formal LL(1), conjuntos `FIRST`/`FOLLOW` e tabela completa (`226` entradas):**
  ```sh
  python3 -W error analise_sintatica/analisador_sintatico.py --relatorio
  ```

---

## Formato das Saídas

### Analisador Léxico (AL)
- **Sem erros léxicos:** imprime a lista de tokens na ordem de ocorrência no formato `[def, ident, (, int, ident, ...]` seguida pela tabela de símbolos (uma entrada por `ident` com a lista de ocorrências `(linha,coluna)`).
- **Com erro léxico:** imprime `Erro léxico: linha <L>, coluna <C>: <motivo>` e encerra com código de saída `1`.

### Analisador Sintático (AS)
- **Sem erros sintáticos:** imprime `Análise sintática concluída com sucesso: a entrada pertence a LCC-2026-2.` e encerra com código de saída `0`.
- **Com erro sintático:** imprime linha/coluna, qual entrada `M[A, a]` da tabela está vazia (ou qual terminal era esperado no topo da pilha), a forma sentencial $\alpha$, o símbolo não-terminal mais à esquerda de $\alpha$ e o token atual da entrada, encerrando com código de saída `1`.

---

## Arquitetura e Modificações na Linguagem LCC-2026-2

- **Analisador Léxico:** lê a entrada por meio de diagramas de transição (AFDs) para os 37 terminais da linguagem (palavras reservadas reconhecidas via `ident` + consulta $O(1)$ em tabela hash) e registra as ocorrências `(linha, coluna)` de cada identificador na tabela de símbolos. Não aceita comentários nem `_` em identificadores.
- **Analisador Sintático:** a gramática `LCC-2026-2` (`analise_sintatica/gramatica.py`, 39 não-terminais e 37 terminais) não possui recursão à esquerda, está fatorada à esquerda (incluindo a separação de `ATRIBSTAT` vs. `FUNCCALL` sem adicionar novos terminais) e atende integralmente às duas condições do Teorema LL(1) (**0 violações** e **0 colisões** na tabela de 226 entradas, construída uma única vez em `Analisador.__init__`).
- **Pequenas modificações em relação à CC-2026-2 original** (também detalhadas nos cabeçalhos dos arquivos do AL e do AS, sem adição de novos terminais):
  1. `IFSTAT` exige bloco delimitado por chaves (`{ STATELIST }`) no ramo `if`, e `ELSEPART` aceita `{ STATELIST }` ou outro `IFSTAT` (`else if`), eliminando a ambiguidade do *dangling else* para tornar a gramática estritamente LL(1).
  2. `PARAMLIST` e `PARAMLISTCALL` não aceitam vírgula final pendente (ex.: `def f(int a,)`).
