/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Gramática LCC-2026-2 na forma convencional, sem recursão à esquerda, fatorada e em LL(1).
 *
 * Modificações em relação à CC-2026-2 original:
 * 1. IFSTAT exige bloco delimitado por chaves ({ STATELIST }) no ramo if, e ELSEPART aceita
 *    { STATELIST } ou outro IFSTAT (else if). Isso elimina a ambiguidade do dangling else
 *    e torna a gramática estritamente LL(1) sem introduzir novos terminais.
 * 2. PARAMLIST e PARAMLISTCALL não permitem vírgula final pendente (ex.: def f(int a,)).
 */

#include "gramatica.h"

const char *SIMBOLO_INICIAL = "PROGRAM";

const char *GRAMATICA_TEXTO =
"PROGRAM         -> STATEMENT | FUNCLIST | \xce\xb5\n"
"\n"
"FUNCLIST        -> FUNCDEF FUNCLIST1\n"
"FUNCLIST1       -> FUNCDEF FUNCLIST1 | \xce\xb5\n"
"FUNCDEF         -> def ident ( PARAMLIST ) { STATELIST }\n"
"\n"
"PARAMLIST       -> TYPE ident PARAMLIST1 | \xce\xb5\n"
"PARAMLIST1      -> , TYPE ident PARAMLIST1 | \xce\xb5\n"
"TYPE            -> int | float | string\n"
"\n"
"STATEMENT       -> VARDECL ; | ATRIBSTAT ; | PRINTSTAT ; | READSTAT ; | RETURNSTAT ; | IFSTAT | FORSTAT | { STATELIST } | break ; | ;\n"
"STATELIST       -> STATEMENT STATELIST1\n"
"STATELIST1      -> STATELIST | \xce\xb5\n"
"\n"
"VARDECL         -> TYPE ident VARDIMS\n"
"VARDIMS         -> [ int_constant ] VARDIMS | \xce\xb5\n"
"\n"
"ATRIBSTAT       -> LVALUE = ATRIBRHS\n"
"ATRIBRHS        -> ALLOCEXPRESSION | ident IDENTRHS | NOIDENTUNARY TERMTAIL NUMTAIL EXPRTAIL\n"
"IDENTRHS        -> ( PARAMLISTCALL ) | LVALUEREST TERMTAIL NUMTAIL EXPRTAIL\n"
"NOIDENTUNARY    -> + FACTOR | - FACTOR | int_constant | float_constant | string_constant | null | ( NUMEXPRESSION )\n"
"\n"
"PARAMLISTCALL   -> ident PARAMLISTCALL1 | \xce\xb5\n"
"PARAMLISTCALL1  -> , ident PARAMLISTCALL1 | \xce\xb5\n"
"\n"
"PRINTSTAT       -> print EXPRESSION\n"
"READSTAT        -> read LVALUE\n"
"RETURNSTAT      -> return\n"
"\n"
"IFSTAT          -> if ( EXPRESSION ) { STATELIST } ELSEPART\n"
"ELSEPART        -> else ELSETARGET | \xce\xb5\n"
"ELSETARGET      -> { STATELIST } | IFSTAT\n"
"FORSTAT         -> for ( ATRIBSTAT ; EXPRESSION ; ATRIBSTAT ) STATEMENT\n"
"\n"
"ALLOCEXPRESSION -> new TYPE ALLOCDIMS\n"
"ALLOCDIMS       -> [ NUMEXPRESSION ] ALLOCDIMS1\n"
"ALLOCDIMS1      -> ALLOCDIMS | \xce\xb5\n"
"\n"
"EXPRESSION      -> NUMEXPRESSION EXPRTAIL\n"
"EXPRTAIL        -> RELOP NUMEXPRESSION | \xce\xb5\n"
"RELOP           -> < | > | <= | >= | == | !=\n"
"\n"
"NUMEXPRESSION   -> TERM NUMTAIL\n"
"NUMTAIL         -> + TERM NUMTAIL | - TERM NUMTAIL | \xce\xb5\n"
"\n"
"TERM            -> UNARYEXPR TERMTAIL\n"
"TERMTAIL        -> * UNARYEXPR TERMTAIL | / UNARYEXPR TERMTAIL | % UNARYEXPR TERMTAIL | \xce\xb5\n"
"\n"
"UNARYEXPR       -> + FACTOR | - FACTOR | FACTOR\n"
"\n"
"FACTOR          -> int_constant | float_constant | string_constant | null | LVALUE | ( NUMEXPRESSION )\n"
"\n"
"LVALUE          -> ident LVALUEREST\n"
"LVALUEREST      -> [ NUMEXPRESSION ] LVALUEREST | \xce\xb5\n";
