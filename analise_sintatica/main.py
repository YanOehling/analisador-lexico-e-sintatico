# Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling

import os
import sys

DIRETORIO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, DIRETORIO)
sys.path.insert(0, os.path.join(DIRETORIO, "..", "analise_lexica"))

from analisador_sintatico import Analisador  # noqa: E402
from analise_lexica.lexer import ErroLexico, Lexer  # noqa: E402

TIPOS_LITERAIS = {"KEYWORD", "OPERADOR_1CHAR", "OPERADOR_2CHAR"}

TERMINAL_POR_TIPO = {
    "IDENT": "ident",
    "INT_CONSTANT": "int_constant",
    "FLOAT_CONSTANT": "float_constant",
    "STRING": "string_constant",
}

def adaptar_tokens(tokens_lexico):
    """Converte os tokens do Lexer (dicts) em tuplas (terminal, lexema, linha, coluna)."""
    resultado = []
    for token in tokens_lexico:
        tipo = token["tipo"]
        terminal = token["lexema"] if tipo in TIPOS_LITERAIS else TERMINAL_POR_TIPO[tipo]
        resultado.append((terminal, token["lexema"], token["linha"], token["coluna"]))
    return resultado

def analisar_codigo(codigo, analisador):
    """Executa léxico e sintático. Devolve (código_de_saída, mensagem)."""
    try:
        tokens = Lexer(codigo).tokens()
    except ErroLexico as erro:
        return 1, f"Erro léxico: {erro}"
    ok, mensagem = analisador.analisar(adaptar_tokens(tokens))
    return (0 if ok else 1), mensagem

def main():
    if len(sys.argv) != 2:
        print("Uso: python3 analise_sintatica/main.py <arquivo.lcc>")
        return 2
    try:
        with open(sys.argv[1], "r", encoding="utf-8") as arquivo:
            codigo = arquivo.read()
    except OSError as erro:
        print(f"Não foi possível abrir o arquivo: {erro}")
        return 2

    analisador = Analisador()
    codigo_saida, mensagem = analisar_codigo(codigo, analisador)
    print(mensagem)
    return codigo_saida


if __name__ == "__main__":
    sys.exit(main())