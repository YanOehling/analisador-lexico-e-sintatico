/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Funções comuns usadas pelos três pontos de entrada (main.c,
 * analise_lexica/main.c e analise_sintatica/main.c) e pelos analisadores.
 */
#ifndef COMUM_H
#define COMUM_H

#include <stddef.h>

#include "analise_lexica/lexer.h"
#include "analise_sintatica/analisador_sintatico.h"

char *ler_arquivo(const char *caminho);

char *duplicar_string(const char *inicio, size_t tamanho);
char *dup_str(const char *s);

void *array_crescer(void *dados, int *capacidade, int quantidade, size_t tamanho_item);

const char *terminal_por_tipo(const char *tipo);
int eh_tipo_literal(const char *tipo);

TokenAdaptado *adaptar_tokens(Token *tokens, int quantidade);

void imprimir_tokens(const TokenAdaptado *tokens, int quantidade);
void imprimir_tabela_simbolos(const TabelaSimbolos *tabela);

#endif
