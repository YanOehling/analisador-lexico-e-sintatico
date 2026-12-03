# Compilador LCC-2026-2 - INE5622

Grupo V - Gabriel Pessi, Vitor Schweitzer, Yan Oehling

Analisador léxico e analisador sintático preditivo LL(1) para a linguagem LCC-2026-2.

## Requisitos

- Linux/Unix
- gcc compatível com a versão 12.2.0 (padrão C11)

## Compilação e Execução com o Makefile

Execute os comandos a partir da raiz do projeto (`compilador-c/`):

```
make                                       # compila o binário principal (lcc)
make executar ARQ=<caminho/arquivo.lcc>    # executa AL e AS juntos (entrada única)
make lexico ARQ=<caminho/arquivo.lcc>      # executa apenas o analisador léxico
make sintatico ARQ=<caminho/arquivo.lcc>   # executa apenas o analisador sintático
make relatorio                             # mostra a gramática LL(1), First/Follow,
                                            # a verificação pelo teorema e a tabela sintática
make limpar                                # remove os binários gerados
```

- Exemplo com caminho externo: `make executar ARQ=/tmp/arvore-binaria-de-busca.lcc`
- Para especificar outro compilador C: `make CC=gcc-12 executar ARQ=<arquivo.lcc>`

## Programas de Exemplo (codigos_fonte/)

- `codigos_fonte/arvore-binaria-de-busca.lcc`: Árvore binária de busca em vetores paralelos.
- `codigos_fonte/ordenacao-e-busca.lcc`: Bubble sort, insertion sort, busca binária e estatísticas.
- `codigos_fonte/algebra-de-matrizes.lcc`: Soma, multiplicação, transposta e análise de matrizes 2D.

## Modificações em Relação à CC-2026-2 Original

Sem adição de novos terminais:

- Eliminação do "dangling else": IFSTAT exige bloco { STATELIST } no ramo if, e ELSEPART aceita { STATELIST } ou outro IFSTAT (else if).
- Listas de parâmetros e argumentos: PARAMLIST e PARAMLISTCALL não aceitam vírgula final pendente (ex.: `def f(int a,)`).
