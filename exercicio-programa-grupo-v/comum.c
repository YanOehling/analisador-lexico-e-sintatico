/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Funções comuns usadas pelos três pontos de entrada e pelos analisadores.
 */

#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "comum.h"

char *ler_arquivo(const char *caminho) {
    FILE *arquivo = fopen(caminho, "rb");
    if (arquivo == NULL) {
        printf("Não foi possível abrir o arquivo: %s\n", strerror(errno));
        return NULL;
    }

    if (fseek(arquivo, 0, SEEK_END) != 0) {
        printf("Não foi possível ler o arquivo: %s\n", caminho);
        fclose(arquivo);
        return NULL;
    }
    long tamanho = ftell(arquivo);
    if (tamanho < 0 || fseek(arquivo, 0, SEEK_SET) != 0) {
        printf("Não foi possível ler o arquivo: %s\n", caminho);
        fclose(arquivo);
        return NULL;
    }

    char *codigo = malloc((size_t)tamanho + 1);
    if (codigo == NULL) {
        printf("Não foi possível ler o arquivo: memória insuficiente\n");
        fclose(arquivo);
        return NULL;
    }
    size_t lido = fread(codigo, 1, (size_t)tamanho, arquivo);
    if (ferror(arquivo)) {
        printf("Não foi possível ler o arquivo: %s\n", strerror(errno));
        free(codigo);
        fclose(arquivo);
        return NULL;
    }
    codigo[lido] = '\0';
    fclose(arquivo);
    return codigo;
}

char *duplicar_string(const char *inicio, size_t tamanho) {
    char *copia = malloc(tamanho + 1);
    memcpy(copia, inicio, tamanho);
    copia[tamanho] = '\0';
    return copia;
}

char *dup_str(const char *s) {
    return duplicar_string(s, strlen(s));
}

void *array_crescer(void *dados, int *capacidade, int quantidade, size_t tamanho_item) {
    if (quantidade < *capacidade) {
        return dados;
    }
    *capacidade = *capacidade == 0 ? 8 : *capacidade * 2;
    return realloc(dados, (size_t)(*capacidade) * tamanho_item);
}

static const char *TIPOS_LITERAIS[] = {"KEYWORD", "OPERADOR_1CHAR", "OPERADOR_2CHAR"};
#define QUANTIDADE_TIPOS_LITERAIS \
    (int)(sizeof(TIPOS_LITERAIS) / sizeof(TIPOS_LITERAIS[0]))

int eh_tipo_literal(const char *tipo) {
    for (int i = 0; i < QUANTIDADE_TIPOS_LITERAIS; i++) {
        if (strcmp(tipo, TIPOS_LITERAIS[i]) == 0) {
            return 1;
        }
    }
    return 0;
}

const char *terminal_por_tipo(const char *tipo) {
    if (strcmp(tipo, "IDENT") == 0) return "ident";
    if (strcmp(tipo, "INT_CONSTANT") == 0) return "int_constant";
    if (strcmp(tipo, "FLOAT_CONSTANT") == 0) return "float_constant";
    if (strcmp(tipo, "STRING") == 0) return "string_constant";
    return NULL; /* não deveria acontecer para os tipos restantes */
}

TokenAdaptado *adaptar_tokens(Token *tokens, int quantidade) {
    TokenAdaptado *adaptados = malloc((size_t)quantidade * sizeof(TokenAdaptado));
    for (int i = 0; i < quantidade; i++) {
        const char *terminal = eh_tipo_literal(tokens[i].tipo)
                                    ? tokens[i].lexema
                                    : terminal_por_tipo(tokens[i].tipo);
        adaptados[i].terminal = (char *)terminal;
        adaptados[i].lexema = tokens[i].lexema;
        adaptados[i].linha = tokens[i].linha;
        adaptados[i].coluna = tokens[i].coluna;
    }
    return adaptados;
}

void imprimir_tokens(const TokenAdaptado *tokens, int quantidade) {
    printf("Tokens:\n[");
    for (int i = 0; i < quantidade; i++) {
        if (i > 0) printf(", ");
        printf("%s", tokens[i].terminal);
    }
    printf("]\n");
}

void imprimir_tabela_simbolos(const TabelaSimbolos *tabela) {
    printf("\nTabela de símbolos:\n");
    if (tabela->quantidade == 0) {
        printf("(vazia)\n");
        return;
    }
    for (int i = 0; i < tabela->quantidade; i++) {
        const EntradaSimbolo *entrada = &tabela->entradas[i];
        printf("%s: ", entrada->lexema);
        for (int k = 0; k < entrada->quantidade; k++) {
            if (k > 0) printf(", ");
            printf("(%d,%d)", entrada->ocorrencias[k].linha, entrada->ocorrencias[k].coluna);
        }
        printf("\n");
    }
}
