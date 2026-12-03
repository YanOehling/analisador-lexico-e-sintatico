/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Gramática LCC-2026-2 na forma convencional, sem recursão à esquerda, fatorada e em LL(1).
 *
 * Modificações em relação à CC-2026-2 original:
 * 1. IFSTAT exige bloco delimitado por chaves ({ STATELIST }) no ramo if, e ELSEPART aceita
 *    { STATELIST } ou outro IFSTAT (else if), eliminando o conflito de dangling else em LL(1)
 *    sem introduzir novos terminais.
 * 2. PARAMLIST e PARAMLISTCALL não permitem vírgula final pendente (ex.: def f(int a,)).
 */
#ifndef GRAMATICA_H
#define GRAMATICA_H

extern const char *SIMBOLO_INICIAL;
extern const char *GRAMATICA_TEXTO;

#endif
