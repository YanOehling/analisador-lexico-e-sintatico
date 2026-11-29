# Grupo V - Integrantes: Gabriel Pessi, Vitor Schweitzer, Yan Oehling

import sys
from lexer import ErroLexico, Lexer

ARQUIVO_PADRAO = 'codigos_fonte/codigo_teste_sintatica.txt'


def imprime_tokens(tokens):
    for token in tokens:
        print(f"{token['tipo']}('{token['lexema']}')")


def imprime_tabela_simbolos(tabela):
    print()
    for simbolo in tabela:
        ocorrencias = tabela[simbolo]
        posicoes = ', '.join(f'({linha},{coluna})'
                             for linha, coluna in ocorrencias)
        print(f'{simbolo}: {posicoes}')


def main():
    caminho = sys.argv[1] if len(sys.argv) > 1 else ARQUIVO_PADRAO

    with open(caminho, 'r', encoding='utf-8') as arquivo:
        codigo = arquivo.read()

    lexer = Lexer(codigo)
    try:
        tokens = lexer.tokens()
    except ErroLexico as erro:
        print(f'Erro léxico: {erro}')
        return 1

    imprime_tokens(tokens)
    imprime_tabela_simbolos(lexer.tabela_simbolos)
    return 0


if __name__ == '__main__':
    sys.exit(main())
