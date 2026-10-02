def ident(chars):
    state = 0
    for pos, c in enumerate(chars):
        match state:
            case 0:
                if not c.isalpha():
                    return False
                else:
                    state = 1
            case 1:
                if c.isalpha() or c.isnumeric():
                    state = 1
                else:
                    return pos
    return len(chars)    


def branco(chars):
    state = 0
    for pos, c in enumerate(chars):
        match state:
            case 0:
                if not (c.isspace() or c == '\n'):
                    return False
                else:
                    state = 1
            case 1:
                if c.isspace() or c == '\n':
                    state = 1
                else:
                    return pos
    return len(chars)    
