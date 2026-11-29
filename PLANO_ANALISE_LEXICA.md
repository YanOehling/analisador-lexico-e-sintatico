# PLANO_ANALISE_LEXICA.md — Plano da Fase de Análise Léxica

**Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling**
**Disciplina:** INE5622 — Introdução a Compiladores
**Linguagem-alvo:** LCC-2026-2

---

## Como usar este documento

Este documento registra o plano da **fase de análise léxica** de forma incremental.
Cada alteração possui **objetivo**, **arquivos afetados** e **status**, para que a
execução seja feita por partes e o progresso fique rastreável.

**Legenda de status:**
- ⬜ Pendente
- 🟡 Em andamento
- ✅ Concluído
- ⏸️ Bloqueado

---

## Fase 0 — Simplificação, Limpeza e Clareza do Código Existente

**Objetivo geral:** Melhorar legibilidade e organização do código atual **sem alterar
a funcionalidade**. Serve de base para as fases seguintes, reduzindo dívida técnica
antes de adicionar recursos.

### 0.1 `afds.py` (renomeado de `diagramas_de_transicao.py`)

**Objetivo:** Tornar os AFDs autoexplicativos e padronizar sua interface.

| # | Alteração | Objetivo | Status |
|---|---|---|---|
| 0.1.1 | Renomear funções (`ident`→`afd_ident`, `branco`→`afd_whitespace`, `quebra`→`afd_newline`, `inteiro`→`afd_int_constant`, `flutuante`→`afd_float_constant`) | Nomes claros sobre o padrão reconhecido | ✅ |
| 0.1.2 | Padronizar retorno para tamanho do lexema (`int`) ou `None` | Interface única que simplifica o loop principal | ✅ |
| 0.1.3 | Adicionar docstring curta em cada AFD | Documentar padrão, estados e o que é aceito | ✅ |

### 0.2 `main.py` / `lexer.py`

**Objetivo:** Separar responsabilidades e eliminar variáveis obscuras.

| # | Alteração | Objetivo | Status |
|---|---|---|---|
| 0.2.1 | Renomear variáveis (`p`→`posicao`, `res`→`resultado`, `desloc`→`tamanho_lexema`) | Legibilidade | ✅ |
| 0.2.2 | Separar reconhecimento de token da ação (criar `reconhece_proximo_token`) | Loop principal focado só em reconhecer | ✅ |
| 0.2.3 | Remover lógica de impressão do loop principal (mover para funções) | Responsabilidade única por função | ✅ |
| 0.2.4 | Nomear tipos de token explicitamente (`IDENT`, `INT_CONSTANT`, ...) | Substituir abreviações `NI`/`NPF` | ✅ |

### 0.3 Estrutura de arquivos

**Objetivo:** Organizar o diretório `analise_lexica/` por responsabilidade.

```
analise_lexica/
  ├── __init__.py   # exports públicos (opcional)
  ├── afds.py       # todos os AFDs
  ├── lexer.py      # classe Lexer (coordena AFDs + tabela de símbolos)
  └── main.py       # programa principal (arg: arquivo .lcc)
```

| # | Alteração | Objetivo | Status |
|---|---|---|---|
| 0.3.1 | Renomear `diagramas_de_transicao.py`→`afds.py` | Nome reflete conteúdo | ✅ |
| 0.3.2 | Criar `lexer.py` com a classe `Lexer` | Centralizar orquestração | ✅ |
| 0.3.3 | (Opcional) Criar `__init__.py` | Facilitar importação | ⬜ |

---

## Fase 1 — Completar os AFDs

**Objetivo:** Cobrir os **terminais definidos** da LCC-2026-2 em `DOC_REQUISITOS.md`.

| # | AFD | Objetivo | Status |
|---|---|---|---|
| 1.1 | `string constant` | Reconhecer `"..."` (com tratamento de string mal formada) | ✅ |
| 1.2 | Operadores de 1 caractere (`+ - * / % = < > ( ) { } [ ] , ;`) | Reconhecer símbolos de pontuação/operadores | ✅ |
| 1.3 | Operadores de 2 caracteres (`<= >= == !=`) | Reconhecer com lookahead | ✅ |
| 1.4 | Palavras-chave (`def int float string if else for print read return break null new`) | Via AFD `ident` + verificação de tabela de keywords | ✅ |

---

## Fase 2 — Ajustes de Reconhecimento

**Objetivo:** Alinhar os AFDs ao uso ASCII e aos terminais exatos do documento.

| # | Alteração | Objetivo | Status |
|---|---|---|---|
| 2.1 | Restringir `ident`, `int constant` e `float constant` a letras/dígitos ASCII | Evitar aceitação acidental de Unicode (`á`, `²`) | ✅ |
| 2.2 | Remover `!` e `.` isolados de `afd_operador_1char` | Manter apenas os terminais definidos; `!=` continua em `afd_operador_2char` | ✅ |
| 2.3 | Aceitar espaço, tabulação e `\r` como whitespace; `\n` e `\r\n` como newline | Cobrir entradas com tabulação e CRLF | ✅ |
| 2.4 | Incluir `[` e `]` em `afd_operador_1char` | Atender `VARDECL`, `ALLOCEXPRESSION` e `LVALUE` da gramática | ✅ |

---

## Fase 3 — Erros Léxicos por Exceção

**Objetivo:** Reportar caracteres não reconhecidos com linha e coluna.

| # | Alteração | Objetivo | Status |
|---|---|---|---|
| 3.1 | Criar `ErroLexico(Exception)` em `lexer.py` | Carregar linha, coluna e mensagem | ✅ |
| 3.2 | Levantar `ErroLexico` em `proximo_token`, inclusive para string não fechada | Substituir o salto silencioso de 1 caractere | ✅ |
| 3.3 | Capturar a exceção em `main.py`, imprimir a mensagem e sair com código 1 | CLI com falha explícita | ✅ |

---

## Fase 4 — Testes Gerais de Saída

**Objetivo:** Validar a saída completa do léxico a partir de entradas representativas.

| # | Teste | Objetivo | Status |
|---|---|---|---|
| 4.1 | Casos válidos (`test_casos_validos`) | Conferir lista de tokens e tabela de símbolos para 8 entradas | ✅ |
| 4.2 | Casos de erro (`test_casos_de_erro`) | Conferir `ErroLexico`, linha/coluna e mensagem para 6 entradas | ✅ |
| 4.3 | CLI (`test_saida_valida`, `test_saida_erro`) | Conferir `stdout` e código de saída com arquivos temporários | ✅ |
| 4.4 | `executar_testes.sh` | Permitir rodar a suíte com um comando, independente do diretório atual | ✅ (local) |

Execução local: `./analise_lexica/testes/executar_testes.sh` (ou `python3 -m unittest discover -s analise_lexica/testes -p 'test_*.py' -v`). Toda a pasta `analise_lexica/testes/` está ignorada pelo Git, por decisão do grupo.

**Neste momento, as fases 0 a 4 estão implementadas e verificadas.** Ficam para depois:
otimização da varredura, coluna após lexema multilinha, `__init__.py`, contrato de tokens
com a análise sintática, README.md, Makefile, programas `.lcc` e análise sintática.
