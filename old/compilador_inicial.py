    def isBranco(x):
    return x.isspace() or x == '\n'

def isIdent(x):
    return x.isapha()
    
with open('codigo.txt', 'r', encoding='utf-8') as arquivo:
    chars = arquivo.read()      

if isBranco(chars[0]):
    state = 0  # BRANCO
elif chars[0].isalpha():
    state = 1  # IDENT (alpha)
else:
    state = 2  # OUTRO

p = 0
while p < len(chars):
    c = chars[p]
    if state == 0:
        if isBranco(c):
            p += 1
        elif c.isalpha():
            state = 1
        else:
            state = 2
            
    elif state == 1:
        if c.isalpha():
            p += 1
        elif isBranco(c):
            state = 0
            end = " " if c == " " else "\n"
            print("IDENT", end=end)
        else:
            state = 2
            print("IDENT", end=" ")
        
    elif state == 2:
        if c.isalpha():
            state = 1
            print("OUTRO", end=" ")
        elif isBranco(c):
            state = 0
            end = " " if c == " " else "\n"
            print("OUTRO", end=end)
        else:
            p += 1
