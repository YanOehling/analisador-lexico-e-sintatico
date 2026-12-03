/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Ponto de entrada só da análise sintática (léxico + parser, sem imprimir
 * tokens/tabela de símbolos).
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../comum.h"
#include "analisador_sintatico.h"

/* Roda o léxico e o parser sobre o código; devolve o código de saída (0 ou 1)
 * e preenche *mensagem_saida (malloc'd). */
static int analisar_codigo(const char *codigo, Analisador *analisador, char **mensagem_saida) {
    Lexer lex;
    lexer_iniciar(&lex, codigo);

    Token *tokens;
    int quantidade_tokens;
    ErroLexico erro_lexico;
    if (!lexer_tokens(&lex, &tokens, &quantidade_tokens, &erro_lexico)) {
        char buffer[320];
        int tamanho = snprintf(buffer, sizeof(buffer), "Erro léxico: linha %d, coluna %d: %s",
                                erro_lexico.linha, erro_lexico.coluna, erro_lexico.mensagem);
        *mensagem_saida = malloc((size_t)tamanho + 1);
        memcpy(*mensagem_saida, buffer, (size_t)tamanho + 1);
        lexer_destruir(&lex);
        return 1;
    }

    TokenAdaptado *adaptados = adaptar_tokens(tokens, quantidade_tokens);
    int ok = analisador_analisar(analisador, adaptados, quantidade_tokens, mensagem_saida);

    free(adaptados);
    tokens_destruir(tokens, quantidade_tokens);
    lexer_destruir(&lex);
    return ok ? 0 : 1;
}

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IOFBF, 1 << 16);

    if (argc != 2) {
        printf("Uso: %s <arquivo.lcc>\n", argv[0]);
        return 2;
    }

    char *codigo = ler_arquivo(argv[1]);
    if (codigo == NULL) {
        return 2;
    }

    Analisador analisador;
    analisador_criar(&analisador);

    char *mensagem;
    int codigo_saida = analisar_codigo(codigo, &analisador, &mensagem);
    printf("%s\n", mensagem);

    free(mensagem);
    analisador_destruir(&analisador);
    free(codigo);
    return codigo_saida;
}
