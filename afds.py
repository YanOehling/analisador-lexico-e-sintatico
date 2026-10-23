def ident(chars):
    q = 0
    for pos, c in enumerate(chars):
        if q == 0:
            if c.isalpha():
                q = 1
            else:
                return
        elif q == 1:
            if c.isalpha() or c.isnumeric():
                q = 1
            else:
                return pos
    return pos    


def branco(chars):
    q = 0
    for pos, c in enumerate(chars):
        if q == 0:
            if c == ' ':
                q = 1
            else:
                return
        elif q == 1:
            if c == ' ':
                q = 1
            else:
                return pos
    return pos 


def quebra(chars):
    q = 0
    for pos, c in enumerate(chars):
        if q == 0:
            if c == '\n':
                q = 1
            else:
                return
        elif q == 1:
            if c == '\n':
                q = 1
            else:
                return pos
    return pos    


def inteiro(chars):
    q = 0
    for pos, c in enumerate(chars):
        if q == 0:
            if c.isnumeric():
                q = 1
            else:
                return
        elif q == 1:
            if c.isnumeric():
                q = 1
            else:
                return pos
    return pos


def flutuante(chars):
    q = 0
    for pos, c in enumerate(chars):
        if q == 0:
            if c.isnumeric():
                q = 1
            else:
                return
        elif q == 1:
            if c.isnumeric():
                q = 1
            elif c == '.':
                q = 2
            else:
                return
        elif q == 2:
            if c.isnumeric():
                q = 3
            else:
                return
        elif q == 3:
            if c.isnumeric():
                q = 3
            else:
                return pos
    return pos