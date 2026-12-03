/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Ponto de entrada do relatório da gramática (FIRST, FOLLOW, verificação LL(1)
 * e tabela de reconhecimento sintático), sem precisar de um arquivo .lcc.
 */

#include <stdio.h>
#include <string.h>

#include "analisador_sintatico.h"

int main(int argc, char **argv) {
    setvbuf(stdout, NULL, _IOFBF, 1 << 16);

    if (argc == 2 && strcmp(argv[1], "--relatorio") == 0) {
        Analisador analisador;
        analisador_criar(&analisador);
        analisador_imprimir_relatorio(&analisador);
        analisador_destruir(&analisador);
        return 0;
    }

    printf("Uso: %s --relatorio\n", argv[0]);
    return 0;
}
