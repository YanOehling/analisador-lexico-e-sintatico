# Compilador LCC-2026-2 - INE5622

Grupo V - Gabriel Pessi, Vitor Schweitzer, Yan Oehling

Analisador léxico e analisador sintático preditivo LL(1) para a linguagem LCC-2026-2.

## Requisitos

- Linux/Unix
- Python 3 compatível com 3.11.2 (apenas biblioteca padrão)

## Compilação e Execução com o Makefile

Execute os comandos a partir da raiz do projeto:

```
make                                       # compila/verifica os módulos 
make executar ARQ=<caminho/arquivo.lcc>    # executa AL e AS juntos (entrada única)
make lexico ARQ=<caminho/arquivo.lcc>      # executa apenas o analisador léxico
make sintatico ARQ=<caminho/arquivo.lcc>   # executa apenas o analisador sintático
make desempenho                            # roda o benchmark T3 (100x por programa)
make testes                                # roda as suites de testes do AL e do AS
make pacote                                # gera o .zip de entrega (sem arquivos internos de apoio)
make limpar                                # remove caches e o pacote gerado
```
- Exemplo com caminho externo: `make executar ARQ=/tmp/arvore-binaria-de-busca.lcc`
- Para especificar o binário do Python: `make PYTHON=python3.11 executar ARQ=<arquivo.lcc>`
- Para inspecionar a gramática LL(1), os conjuntos First/follow, a verificação pelo teorema e a tabela sintática:
  `python3 analise_sintatica/analisador_sintatico.py --relatorio`

## Programas de Exemplo (codigos_fonte/)

- `codigos_fonte/arvore-binaria-de-busca.lcc`: Árvore binária de busca em vetores paralelos.
- `codigos_fonte/ordenacao-e-busca.lcc`: Bubble sort, insertion sort, busca binária e estatísticas.
- `codigos_fonte/algebra-de-matrizes.lcc`: Soma, multiplicação, transposta e análise de matrizes 2D.

## Modificações em Relação à CC-2026-2 Original

Sem adição de novos terminais:

- Eliminação do "dangling else": IFSTAT exige bloco { STATELIST } no ramo if, e ELSEPART aceita { STATELIST } ou outro IFSTAT (else if).
- Listas de parâmetros e argumentos: PARAMLIST e PARAMLISTCALL não aceitam vírgula final pendente (ex.: `def f(int a,)`).
