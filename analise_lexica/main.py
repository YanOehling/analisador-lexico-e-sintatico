# Grupo V - Integrantes: Gabriel Pessi, Vitor Schweitzer, Yan Oehling

from diagramas_de_transicao import *
    
    
def testaAFDS(secao_chars):
    retornos = {
        'IDENT': ident(secao_chars), 
        '': branco(secao_chars), 
        '\n': quebra(secao_chars), 
        'NI': inteiro(secao_chars), 
        'NPF': flutuante(secao_chars)
    }
    validos = {k: v for k, v in retornos.items() if v is not None}
    if validos:
        afd_selecionado = max(validos, key=validos.get)
        return {'desloc': retornos[afd_selecionado], 'msg': afd_selecionado}
    else:
        return {'desloc': 1, 'msg': "OUTRO"}

    
def main():
    with open('codigos-fonte/codigo1.txt', 'r', encoding='utf-8') as arquivo:
        codigo = arquivo.read() 

    tabela_simbolos = {}
    p = 0
    linha = 1
    while p < len(codigo):
        res = testaAFDS(codigo[p:])
        if res:
            desloc = res['desloc']
            end = ' '
            if res['msg'] == 'IDENT':
                simbolo = codigo[p:p+desloc]
                if simbolo in tabela_simbolos:
                    if linha not in tabela_simbolos[simbolo]:
                        tabela_simbolos[simbolo].append(linha)
                else:
                    tabela_simbolos[simbolo] = [linha]
            elif res['msg'] == '\n':
                linha += 1
                end=''
            elif res['msg'] == '':
                end=''
            print(res['msg'], end=end)
            p += desloc

        else:
            print("ERRO")
            break

    print("\n")
    for simbolo, valor in tabela_simbolos.items():
        print(f'{simbolo} {valor}')


main()
