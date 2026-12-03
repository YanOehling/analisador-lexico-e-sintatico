# Compilador LCC-2026-2 - INE5622

Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling

Analisador léxico e analisador sintático preditivo LL(1) para a linguagem LCC-2026-2.

## Requisitos

- Linux/Unix
- gcc compatível com a versão 12.2.0 (padrão C11)

## Compilação e Execução com o Makefile

Execute os comandos a partir da raiz do projeto (`exercicio-programa-grupo-v/`):

```
make                                        # compila todos os binários (lcc, lcc-lexico, lcc-sintatico, lcc-relatorio)
make executar ARQ=</caminho/arquivo.lcc>    # executa AL e AS juntos (entrada única)
make lexico ARQ=</caminho/arquivo.lcc>      # executa apenas o analisador léxico
make sintatico ARQ=</caminho/arquivo.lcc>   # executa apenas o analisador sintático
make relatorio                              # mostra a gramática LL(1), First/Follow,
                                            # a verificação pelo teorema e a tabela sintática
make limpar                                 # remove os binários gerados (ou make clean)
```
- Ao executar sem caminho definido (ex.: `make executar`), é utilizado o arquivo `programas_LCC-2026-2/arvore-binaria-de-busca.lcc`.
- Exemplo com caminho externo: `make executar ARQ=/tmp/arvore-binaria-de-busca.lcc`
- Execução direta após `make`: `./lcc <arquivo.lcc>`, `./lcc-lexico <arquivo.lcc>`, `./lcc-sintatico <arquivo.lcc>` e `./lcc-relatorio --relatorio`
- Para especificar outro compilador C: `make CC=gcc-12 executar ARQ=<arquivo.lcc>`

## Programas de Exemplo (programas_LCC-2026-2/)

- `programas_LCC-2026-2/arvore-binaria-de-busca.lcc`: Árvore binária de busca em vetores paralelos.
- `programas_LCC-2026-2/ordenacao-e-busca.lcc`: Bubble sort, insertion sort, busca binária e estatísticas.
- `programas_LCC-2026-2/algebra-de-matrizes.lcc`: Soma, multiplicação, transposta e análise de matrizes 2D.

## Modificações em Relação à CC-2026-2 Original

Sem adição de novos terminais:

- Eliminação do "dangling else": IFSTAT exige bloco { STATELIST } no ramo if, e ELSEPART aceita { STATELIST } ou outro IFSTAT (else if).
- Listas de parâmetros e argumentos: PARAMLIST e PARAMLISTCALL não aceitam vírgula final pendente (ex.: `def f(int a,)`).
