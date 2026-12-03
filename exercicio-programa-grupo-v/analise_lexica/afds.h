/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Diagramas de transição (AFDs) para os tokens da linguagem LCC-2026-2.
 *
 * Modificações em relação à CC-2026-2 original:
 * 1. IFSTAT exige bloco delimitado por chaves ({ STATELIST }) no ramo if, e ELSEPART aceita
 *    { STATELIST } ou outro IFSTAT (else if), eliminando o conflito de dangling else em LL(1)
 *    sem introduzir novos terminais.
 * 2. PARAMLIST e PARAMLISTCALL não permitem vírgula final pendente (ex.: def f(int a,)).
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
