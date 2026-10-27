from afds import *
    
    
def testaAFDS(secao_chars):
    pos_ident = ident(secao_chars)
    pos_branco = branco(secao_chars)
    pos_quebra = quebra(secao_chars)
    pos_inteiro = inteiro(secao_chars)
    pos_flut = flutuante(secao_chars)
    
    if pos_ident:
        desloc = pos_ident
        msg = 'IDENT'
    elif pos_branco:
        desloc = pos_branco
        msg = ''
    elif pos_quebra:
        desloc = pos_quebra
        msg = '\n'
    elif pos_flut:
        desloc = pos_flut
        msg = 'NPF'
    elif pos_inteiro:
        desloc = pos_inteiro
        msg = 'NI'
    else:
        desloc = 1
        msg = 'OUTRO'
        
    return {'desloc': desloc, 'msg': msg}

    
def main():
    with open('codigo.txt', 'r', encoding='utf-8') as arquivo:
        codigo = arquivo.read() 

    tabela_simbolos = {}
    p = 0
    linha = 1
    while p < len(codigo):
        res = testaAFDS(codigo[p:])
        if res:
            desloc = res['desloc']
            if res['msg'] == 'IDENT':
                simbolo = codigo[p:p+desloc]
                if simbolo in tabela_simbolos:
                    if linha not in tabela_simbolos[simbolo]:
                        tabela_simbolos[simbolo].append(linha)
                else:
                    tabela_simbolos[simbolo] = [linha]
                end=' '
            elif res['msg'] == '\n':
                linha += 1
                end = ''
            print(res['msg'], end=end)
            p += desloc

        else:
            print("ERRO")
            break

    print("\n")
    for simbolo, valor in tabela_simbolos.items():
        print(f'{simbolo} {valor}')


main()
