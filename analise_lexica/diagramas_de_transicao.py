# Grupo V - Integrantes: Gabriel Pessi, Vitor Schweitzer, Yan Oehling

def ident(possivel_lexema):
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if char.isalpha():
                estado = 1
            else:
                return
        elif estado == 1:
            if char.isalpha() or char.isnumeric():
                estado = 1
            else:
                return pos
    return pos    


def branco(possivel_lexema):
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if char == ' ':
                estado = 1
            else:
                return
        elif estado == 1:
            if char == ' ':
                estado = 1
            else:
                return pos
    return pos 


def quebra(possivel_lexema):
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if char == '\n':
                estado = 1
            else:
                return
        elif estado == 1:
            if char == '\n':
                estado = 1
            else:
                return pos
    return pos    


def inteiro(possivel_lexema):
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if char.isnumeric():
                estado = 1
            else:
                return
        elif estado == 1:
            if char.isnumeric():
                estado = 1
            else:
                return pos
    return pos


def flutuante(possivel_lexema):
    estado = 0
    for pos, char in enumerate(possivel_lexema):
        if estado == 0:
            if char.isnumeric():
                estado = 1
            else:
                return
        elif estado == 1:
            if char.isnumeric():
                estado = 1
            elif char == '.':
                estado = 2
            else:
                return
        elif estado == 2:
            if char.isnumeric():
                estado = 3
            else:
                return
        elif estado == 3:
            if char.isnumeric():
                estado = 3
            else:
                return pos
    return pos