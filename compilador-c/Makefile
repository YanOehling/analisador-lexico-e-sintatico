# Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
# Makefile do compilador LCC-2026-2 em C.

CC      ?= gcc
CFLAGS  := -std=c11 -O2 -Wall -Wextra -Werror

FONTES := \
	main.c \
	comum.c \
	analise_lexica/afds.c \
	analise_lexica/lexer.c \
	analise_sintatica/gramatica.c \
	analise_sintatica/analisador_sintatico.c

FONTES_LEXICO := \
	analise_lexica/main.c \
	comum.c \
	analise_lexica/afds.c \
	analise_lexica/lexer.c

FONTES_SINTATICO := \
	analise_sintatica/main.c \
	comum.c \
	analise_lexica/afds.c \
	analise_lexica/lexer.c \
	analise_sintatica/gramatica.c \
	analise_sintatica/analisador_sintatico.c

FONTES_RELATORIO := \
	analise_sintatica/main_relatorio.c \
	comum.c \
	analise_sintatica/gramatica.c \
	analise_sintatica/analisador_sintatico.c

ARQ ?= codigos_fonte/arvore-binaria-de-busca.lcc

.PHONY: compilar executar lexico sintatico relatorio limpar

compilar: lcc

lcc: $(FONTES)
	$(CC) $(CFLAGS) -o lcc $(FONTES)

lcc-lexico: $(FONTES_LEXICO)
	$(CC) $(CFLAGS) -o lcc-lexico $(FONTES_LEXICO)

lcc-sintatico: $(FONTES_SINTATICO)
	$(CC) $(CFLAGS) -o lcc-sintatico $(FONTES_SINTATICO)

lcc-relatorio: $(FONTES_RELATORIO)
	$(CC) $(CFLAGS) -o lcc-relatorio $(FONTES_RELATORIO)

executar: lcc
	./lcc "$(ARQ)"

lexico: lcc-lexico
	./lcc-lexico "$(ARQ)"

sintatico: lcc-sintatico
	./lcc-sintatico "$(ARQ)"

relatorio: lcc-relatorio
	./lcc-relatorio --relatorio

limpar:
	rm -f lcc lcc-lexico lcc-sintatico lcc-relatorio
