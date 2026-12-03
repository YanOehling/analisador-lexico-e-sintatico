# Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
# Gramática LCC-2026-2 na forma convencional, sem recursão à esquerda, fatorada e em LL(1).
#
# Modificações em relação à CC-2026-2 original:
# 1. IFSTAT exige bloco delimitado por chaves ({ STATELIST }) no ramo if, e ELSEPART aceita
#    { STATELIST } ou outro IFSTAT (else if). Isso elimina a ambiguidade do dangling else
#    e torna a gramática estritamente LL(1) sem introduzir novos terminais.
# 2. PARAMLIST e PARAMLISTCALL não permitem vírgula final pendente (ex.: def f(int a,)).

SIMBOLO_INICIAL = "PROGRAM"

GRAMATICA_TEXTO = """
PROGRAM         -> STATEMENT | FUNCLIST | ε

FUNCLIST        -> FUNCDEF FUNCLIST1
FUNCLIST1       -> FUNCDEF FUNCLIST1 | ε
FUNCDEF         -> def ident ( PARAMLIST ) { STATELIST }

# Sem vírgula final pendente após o último parâmetro
PARAMLIST       -> TYPE ident PARAMLIST1 | ε
PARAMLIST1      -> , TYPE ident PARAMLIST1 | ε
TYPE            -> int | float | string

STATEMENT       -> VARDECL ; | ATRIBSTAT ; | PRINTSTAT ; | READSTAT ; | RETURNSTAT ; | IFSTAT | FORSTAT | { STATELIST } | break ; | ;
STATELIST       -> STATEMENT STATELIST1
STATELIST1      -> STATELIST | ε

VARDECL         -> TYPE ident VARDIMS
VARDIMS         -> [ int_constant ] VARDIMS | ε

# Fatoração à esquerda de ident para separar FUNCCALL de EXPRESSION (LVALUE) sem novo terminal
ATRIBSTAT       -> LVALUE = ATRIBRHS
ATRIBRHS        -> ALLOCEXPRESSION | ident IDENTRHS | NOIDENTUNARY TERMTAIL NUMTAIL EXPRTAIL
IDENTRHS        -> ( PARAMLISTCALL ) | LVALUEREST TERMTAIL NUMTAIL EXPRTAIL
NOIDENTUNARY    -> + FACTOR | - FACTOR | int_constant | float_constant | string_constant | null | ( NUMEXPRESSION )

PARAMLISTCALL   -> ident PARAMLISTCALL1 | ε
PARAMLISTCALL1  -> , ident PARAMLISTCALL1 | ε

PRINTSTAT       -> print EXPRESSION
READSTAT        -> read LVALUE
RETURNSTAT      -> return

# Chaves obrigatórias no if/else (com suporte a else if) eliminam o conflito de dangling else
IFSTAT          -> if ( EXPRESSION ) { STATELIST } ELSEPART
ELSEPART        -> else ELSETARGET | ε
ELSETARGET      -> { STATELIST } | IFSTAT
FORSTAT         -> for ( ATRIBSTAT ; EXPRESSION ; ATRIBSTAT ) STATEMENT

ALLOCEXPRESSION -> new TYPE ALLOCDIMS
ALLOCDIMS       -> [ NUMEXPRESSION ] ALLOCDIMS1
ALLOCDIMS1      -> ALLOCDIMS | ε

EXPRESSION      -> NUMEXPRESSION EXPRTAIL
EXPRTAIL        -> RELOP NUMEXPRESSION | ε
RELOP           -> < | > | <= | >= | == | !=

NUMEXPRESSION   -> TERM NUMTAIL
NUMTAIL         -> + TERM NUMTAIL | - TERM NUMTAIL | ε

TERM            -> UNARYEXPR TERMTAIL
TERMTAIL        -> * UNARYEXPR TERMTAIL | / UNARYEXPR TERMTAIL | % UNARYEXPR TERMTAIL | ε

UNARYEXPR       -> + FACTOR | - FACTOR | FACTOR

FACTOR          -> int_constant | float_constant | string_constant | null | LVALUE | ( NUMEXPRESSION )

LVALUE          -> ident LVALUEREST
LVALUEREST      -> [ NUMEXPRESSION ] LVALUEREST | ε
"""