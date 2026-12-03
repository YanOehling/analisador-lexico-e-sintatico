# Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling

import sys

from lexer import ErroLexico, Lexer

TIPOS_LITERAIS = {"KEYWORD", "OPERADOR_1CHAR", "OPERADOR_2CHAR"}

TERMINAL_POR_TIPO = {
    "IDENT": "ident",
    "INT_CONSTANT": "int_constant",
    "FLOAT_CONSTANT": "float_constant",
    "STRING": "string_constant",
}


def imprime_tokens(tokens):
    nomes = [
        token["lexema"] if token["tipo"] in TIPOS_LITERAIS else TERMINAL_POR_TIPO[token["tipo"]]
        for token in tokens
    ]
    print("Tokens:")
    print(f"[{', '.join(nomes)}]")


def imprime_tabela_simbolos(tabela):
    print("\nTabela de símbolos:")
    if not tabela:
        print("(vazia)")
        return
    for simbolo, ocorrencias in tabela.items():
        posicoes = ", ".join(f"({linha},{coluna})" for linha, coluna in ocorrencias)
        print(f"{simbolo}: {posicoes}")


def main():
    if len(sys.argv) != 2:
        print("Uso: python3 analise_lexica/main.py <arquivo.lcc>")
        return 2

    try:
        with open(sys.argv[1], "r", encoding="utf-8") as arquivo:
            codigo = arquivo.read()
    except OSError as erro:
        print(f"Não foi possível abrir o arquivo: {erro}")
        return 2

    lexer = Lexer(codigo)
    try:
        tokens = lexer.tokens()
    except ErroLexico as erro:
        print(f"Erro léxico: {erro}")
        return 1

    imprime_tokens(tokens)
    imprime_tabela_simbolos(lexer.tabela_simbolos)
    return 0


if __name__ == "__main__":
    sys.exit(main())
