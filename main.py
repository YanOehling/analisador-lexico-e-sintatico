from afds import *
    
    
with open('codigo.txt', 'r', encoding='utf-8') as arquivo:
    chars = arquivo.read() 

p = 0
while p < len(chars):
    ident = ident(chars)
    branco = branco(chars)
    inteiro = inteiro(chars)
    flut = flut(chars)
    if ident:
        desloc = ident
        msg = 'IDENT'
    elif branco:
        desloc = branco
        msg = 'BRANCO'
    elif inteiro:
        desloc = inteiro
        msg = 'INT'
    elif flut:
        desloc = flut
        msg = 'FLOAT'

    print(res['msg'])
    p += desloc