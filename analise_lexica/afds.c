/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Diagramas de transição (AFDs) para os tokens da linguagem LCC-2026-2.
 *
 * Modificações em relação à CC-2026-2 original:
 * 1. IFSTAT exige bloco delimitado por chaves ({ STATELIST }) no ramo if, e ELSEPART aceita
 *    { STATELIST } ou outro IFSTAT (else if), eliminando o conflito de dangling else em LL(1)
 *    sem introduzir novos terminais.
 * 2. PARAMLIST e PARAMLISTCALL não permitem vírgula final pendente (ex.: def f(int a,)).
 *
 * Cada AFD recebe um ponteiro para dentro do buffer de entrada (terminado em
 * '\0'), a partir da posição atual, e devolve o tamanho do maior prefixo
 * encontrado, ou -1 se não houver nenhum.
 */

#include "afds.h"

static int eh_letra(char c) {
    return (c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z');
}

static int eh_digito(char c) {
    return c >= '0' && c <= '9';
}

long afd_ident(const char *resto) {
    int estado = 0;
    long pos = 0;
    for (; resto[pos] != '\0'; pos++) {
        char c = resto[pos];
        if (estado == 0) {
            if (eh_letra(c)) {
                estado = 1;
            } else {
                return -1;
            }
        } else {
            if (!(eh_letra(c) || eh_digito(c))) {
                return pos;
            }
        }
    }
    if (estado == 1) {return pos;}
    return -1;
}

long afd_whitespace(const char *resto) {
    int estado = 0;
    long pos = 0;
    for (; resto[pos] != '\0'; pos++) {
        char c = resto[pos];
        if (estado == 0) {
            if (c == ' ' || c == '\t' || c == '\r') {
                estado = 1;
            } else {
                return -1;
            }
        } else {
            if (!(c == ' ' || c == '\t' || c == '\r')) {
                return pos;
            }
            /* senão, mantém o estado */
        }
    }
    if (estado == 1) {return pos;}
    return -1;
}

long afd_newline(const char *resto) {
    int estado = 0;
    long pos_r_pendente = 0;
    long pos = 0;
    for (; resto[pos] != '\0'; pos++) {
        char c = resto[pos];
        if (estado == 0) {
            if (c == '\r') {
                estado = 2;
            } else if (c == '\n') {
                estado = 1;
            } else {
                return -1;
            }
        } else if (estado == 1) {
            if (c == '\r') {
                estado = 3;
                pos_r_pendente = pos;
            } else if (c == '\n') {
                estado = 1;
            } else {
                return pos;
            }
        } else if (estado == 2) {
            if (c == '\n') {
                estado = 1;
            } else {
                return -1;
            }
        } else { /* estado == 3 */
            if (c == '\n') {
                estado = 1;
            } else {
                return pos_r_pendente;
            }
        }
    }
    if (estado == 1) {
        return pos;
    }
    if (estado == 3) {
        return pos_r_pendente;
    }
    return -1;
}

long afd_int_constant(const char *resto) {
    int estado = 0;
    long pos = 0;
    for (; resto[pos] != '\0'; pos++) {
        char c = resto[pos];
        if (estado == 0) {
            if (eh_digito(c)) {
                estado = 1;
            } else {
                return -1;
            }
        } else {
            if (!eh_digito(c)) {
                return pos;
            }
        }
    }
    if (estado == 1) {
        return pos;
    }
    return -1;
}

long afd_float_constant(const char *resto) {
    int estado = 0;
    long pos = 0;
    for (; resto[pos] != '\0'; pos++) {
        char c = resto[pos];
        if (estado == 0) {
            if (eh_digito(c)) {
                estado = 1;
            } else {
                return -1;
            }
        } else if (estado == 1) {
            if (eh_digito(c)) {
                /* continua em estado 1 */
            } else if (c == '.') {
                estado = 2;
            } else {
                return -1;
            }
        } else if (estado == 2) {
            if (eh_digito(c)) {
                estado = 3;
            } else {
                return -1;
            }
        } else { /* estado == 3 */
            if (!eh_digito(c)) {
                return pos;
            }
            /* senão, continua em estado 3 */
        }
    }
    if (estado == 3) {return pos;}
    return -1;
}

long afd_string(const char *resto) {
    int estado = 0;
    for (long pos = 0; resto[pos] != '\0'; pos++) {
        char c = resto[pos];
        if (estado == 0) {
            if (c != '"') {
                return -1;
            }
            estado = 1;
        } else {
            if (c == '"') {
                return pos + 1;
            }
            if (c == '\n' || c == '\r') {
                return -1;
            }
        }
    }
    return -1; /* string não fechada */
}

long afd_operador_1char(const char *resto) {
    static const char simbolos[] = "+-*/%=<>(){}[];,";
    int estado = 0;
    long pos = 0;
    for (; resto[pos] != '\0'; pos++) {
        char c = resto[pos];
        if (estado == 0) {
            int achou = 0;
            for (int i = 0; simbolos[i] != '\0'; i++) {
                if (c == simbolos[i]) {
                    achou = 1;
                    break;
                }
            }
            if (!achou) {
                return -1;
            }
            estado = 1;
        } else {
            return pos;
        }
    }
    if (estado == 1) {
        return pos;
    }
    return -1;
}

long afd_operador_2char(const char *resto) {
    int estado = 0;
    for (long pos = 0; resto[pos] != '\0'; pos++) {
        char c = resto[pos];
        if (estado == 0) {
            if (c == '<' || c == '>' || c == '=' || c == '!') {
                estado = 1;
            } else {
                return -1;
            }
        } else {
            if (c == '=') {
                return pos + 1;
            }
            return -1;
        }
    }
    return -1;
}
