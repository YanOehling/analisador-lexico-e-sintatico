# Grupo V - Integrantes: Gabriel Pessi, Vitor Schweitzer, Yan Oehling

def ident(chars):
    estado = 0
    for pos, char in enumerate(chars):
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


def branco(chars):
    estado = 0
    for pos, char in enumerate(chars):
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


def estadouebra(chars):
    estado = 0
    for pos, char in enumerate(chars):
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


def inteiro(chars):
    estado = 0
    for pos, char in enumerate(chars):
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


def flutuante(chars):
    estado = 0
    for pos, char in enumerate(chars):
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