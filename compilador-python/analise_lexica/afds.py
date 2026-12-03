# Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
# Diagramas de transição (AFDs) para os tokens da linguagem LCC-2026-2.
#
# Modificações em relação à CC-2026-2 original (sem adição de novos terminais):
# 1. IFSTAT exige bloco { STATELIST } no ramo if, e ELSEPART aceita { STATELIST } ou
#    outro IFSTAT (else if), eliminando o conflito de dangling else para manter LL(1).
# 2. PARAMLIST e PARAMLISTCALL não aceitam vírgula final pendente.


def _eh_letra(char):
    return "A" <= char <= "Z" or "a" <= char <= "z"

def _eh_digito(char):
    return "0" <= char <= "9"


def afd_ident(possivel_lexema):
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
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if char in (" ", "\t", "\r"):
                estado = 1
            else:
                return None
        elif estado == 1:
            if char not in (" ", "\t", "\r"):
                return pos
    if estado == 1:
        return len(possivel_lexema)
    return None

def afd_newline(possivel_lexema):
    estado = 0
    pos_r_pendente = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if char == "\r":
                estado = 2
            elif char == "\n":
                estado = 1
            else:
                return None
        elif estado == 1:
            if char == "\r":
                # \r pendente: se não vier \n em seguida, "recua" para pos_r_pendente
                # (a quebra já confirmada antes dele continua válida).
                estado = 3
                pos_r_pendente = pos
            elif char == "\n":
                estado = 1
            else:
                return pos
        elif estado == 2:
            if char == "\n":
                estado = 1
            else:
                return None
        elif estado == 3:
            if char == "\n":
                estado = 1
            else:
                return pos_r_pendente

    if estado == 1:
        return len(possivel_lexema)
    if estado == 3:
        return pos_r_pendente
    return None


def afd_int_constant(possivel_lexema):
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if _eh_digito(char):
                estado = 1
            else:
                return None
        elif estado == 1:
            if not _eh_digito(char):
                return pos
    if estado == 1:
        return len(possivel_lexema)
    return None


def afd_float_constant(possivel_lexema):
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if _eh_digito(char):
                estado = 1
            else:
                return None
        elif estado == 1:
            if _eh_digito(char):
                pass
            elif char == ".":
                estado = 2
            else:
                return None
        elif estado == 2:
            if _eh_digito(char):
                estado = 3
            else:
                return None
        elif estado == 3:
            if not _eh_digito(char):
                return pos
    if estado == 3:
        return len(possivel_lexema)
    return None

def afd_string(possivel_lexema):
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if char != '"':
                return None
            estado = 1
        elif estado == 1:
            if char == '"':
                return pos + 1
            if char in ("\n", "\r"):
                return None
    return None


def afd_operador_1char(possivel_lexema):
    simbolos = "+-*/%=<>(){}[];,"
    estado = 0
    for char in possivel_lexema:
        if estado == 0:
            return 1 if char in simbolos else None
    return None


def afd_operador_2char(possivel_lexema):
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if char in ("<", ">", "=", "!"):
                estado = 1
            else:
                return None
        elif estado == 1:
            if char == "=":
                return pos + 1
            return None
    return None
