/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Diagramas de transição (AFDs) para os tokens da linguagem LCC-2026-2.
 */
#ifndef AFDS_H
#define AFDS_H

long afd_ident(const char *resto);
long afd_whitespace(const char *resto);
long afd_newline(const char *resto);
long afd_int_constant(const char *resto);
long afd_float_constant(const char *resto);
long afd_string(const char *resto);
long afd_operador_1char(const char *resto);
long afd_operador_2char(const char *resto);

#endif
