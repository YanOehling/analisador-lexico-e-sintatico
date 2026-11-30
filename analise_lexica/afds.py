# Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
# Diagramas de transição (AFDs) para os tokens da linguagem LCC-2026-2.
#
# Modificações em relação à CC-2026-2 original (sem adição de novos terminais):
# 1. IFSTAT exige bloco { STATELIST } no ramo if, e ELSEPART aceita { STATELIST } ou
#    outro IFSTAT (else if), eliminando o conflito de dangling else para manter LL(1).
# 2. PARAMLIST e PARAMLISTCALL não aceitam vírgula final pendente.


def _eh_letra(char):
    return 'A' <= char <= 'Z' or 'a' <= char <= 'z'


def _eh_digito(char):
    return '0' <= char <= '9'


def afd_ident(possivel_lexema):
    """Reconhece identificadores: inicia com letra ASCII, seguida por letras/dígitos ASCII.

    Padrão: estado 0 (esperando primeira letra) -> estado 1 (reconhecendo).
    Retorna o tamanho do lexema se aceito, None caso contrário.
    """
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if _eh_letra(char):
                estado = 1
            else:
                return None
        elif estado == 1:
            if _eh_letra(char) or _eh_digito(char):
                estado = 1
            else:
                return pos
    if estado == 1:
        return len(possivel_lexema)
    return None


def afd_whitespace(possivel_lexema):
    """Reconhece espaços em branco: espaço, tabulação e carriage return.

    Padrão: estado 0 -> estado 1 (dentro de espaços).
    Retorna o tamanho do lexema se aceito, None caso contrário.
    """
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if char in (' ', '\t', '\r'):
                estado = 1
            else:
                return None
        elif estado == 1:
            if char in (' ', '\t', '\r'):
                pass  # continua em estado 1
            else:
                return pos
    if estado == 1:
        return len(possivel_lexema)
    return None


def afd_newline(possivel_lexema):
    """Reconhece quebras de linha LF e CRLF (uma ou mais).

    Padrão: estado 0 -> estado 1 (dentro de quebra).
    Retorna o tamanho do lexema se aceito, None caso contrário.
    """
    estado = 0
    pos = 0
    while pos < len(possivel_lexema):
        if possivel_lexema[pos] == '\r' and possivel_lexema[pos:pos + 2] == '\r\n':
            estado = 1
            pos += 2
        elif possivel_lexema[pos] == '\n':
            estado = 1
            pos += 1
        elif estado == 1:
            return pos
        else:
            return None
    if estado == 1:
        return len(possivel_lexema)
    return None


def afd_int_constant(possivel_lexema):
    """Reconhece literais inteiros (sequência de dígitos ASCII).

    Padrão: estado 0 (esperando primeiro dígito) -> estado 1 (reconhecendo).
    Retorna o tamanho do lexema se aceito, None caso contrário.
    """
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if _eh_digito(char):
                estado = 1
            else:
                return None
        elif estado == 1:
            if _eh_digito(char):
                pass  # continua em estado 1
            else:
                return pos
    if estado == 1:
        return len(possivel_lexema)
    return None


def afd_float_constant(possivel_lexema):
    """Reconhece literais flutuantes (dígitos ASCII, ponto, dígitos ASCII).

    Estados: 0 (início) -> 1 (dígitos antes do ponto) -> 2 (ponto lido) ->
             3 (dígitos após o ponto).
    Retorna o tamanho do lexema se aceito, None caso contrário.
    """
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if _eh_digito(char):
                estado = 1
            else:
                return None
        elif estado == 1:
            if _eh_digito(char):
                pass  # continua em estado 1
            elif char == '.':
                estado = 2
            else:
                return None
        elif estado == 2:
            if _eh_digito(char):
                estado = 3
            else:
                return None
        elif estado == 3:
            if _eh_digito(char):
                pass  # continua em estado 3
            else:
                return pos
    if estado == 3:
        return len(possivel_lexema)
    return None


def afd_string(possivel_lexema):
    """Reconhece string_constant entre aspas duplas na mesma linha."""
    if not possivel_lexema or possivel_lexema[0] != '"':
        return None
    for i in range(1, len(possivel_lexema)):
        char = possivel_lexema[i]
        if char == '"':
            return i + 1
        if char in ('\n', '\r'):
            return None
    return None


def afd_operador_1char(possivel_lexema):
    """Reconhece operadores de um caractere.

    Conjunto: + - * / % = < > ( ) { } [ ] , ;
    """
    simbolos = '+-*/%=<>(){}[];,'
    if possivel_lexema and possivel_lexema[0] in simbolos:
        return 1
    return None


def afd_operador_2char(possivel_lexema):
    """Reconhece operadores de dois caracteres.

    Conjunto: <= >= == !=
    """
    if len(possivel_lexema) >= 2:
        dois = possivel_lexema[:2]
        if dois in ('<=', '>=', '==', '!='):
            return 2
    return None

