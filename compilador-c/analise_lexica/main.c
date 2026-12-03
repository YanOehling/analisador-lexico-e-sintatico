/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Ponto de entrada só da análise léxica (sem o parser).
 */

#include <stdio.h>
#include <stdlib.h>

#include "../comum.h"
#include "lexer.h"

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

    Lexer lex;
    lexer_iniciar(&lex, codigo);

    Token *tokens;
    int quantidade_tokens;
    ErroLexico erro_lexico;
    if (!lexer_tokens(&lex, &tokens, &quantidade_tokens, &erro_lexico)) {
        printf("Erro léxico: linha %d, coluna %d: %s\n",
               erro_lexico.linha, erro_lexico.coluna, erro_lexico.mensagem);
        lexer_destruir(&lex);
        free(codigo);
        return 1;
    }

    TokenAdaptado *adaptados = adaptar_tokens(tokens, quantidade_tokens);
    imprimir_tokens(adaptados, quantidade_tokens);
    imprimir_tabela_simbolos(&lex.tabela_simbolos);

    free(adaptados);
    tokens_destruir(tokens, quantidade_tokens);
    lexer_destruir(&lex);
    free(codigo);
    return 0;
}
