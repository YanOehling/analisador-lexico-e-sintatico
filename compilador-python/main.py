# Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
# Ponto de entrada unificado: executa a análise léxica e a análise sintática
# (LCC-2026-2) sobre um arquivo .lcc em um único processo.

import os
import sys

DIRETORIO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(DIRETORIO, "analise_lexica"))
sys.path.insert(0, os.path.join(DIRETORIO, "analise_sintatica"))

from analisador_sintatico import Analisador
from lexer import ErroLexico, Lexer

TIPOS_LITERAIS = {"KEYWORD", "OPERADOR_1CHAR", "OPERADOR_2CHAR"}

TERMINAL_POR_TIPO = {
    "IDENT": "ident",
    "INT_CONSTANT": "int_constant",
    "FLOAT_CONSTANT": "float_constant",
    "STRING": "string_constant",
}


def adaptar_tokens(tokens_lexico):
    return [
        (
            t["lexema"] if t["tipo"] in TIPOS_LITERAIS else TERMINAL_POR_TIPO[t["tipo"]],
            t["lexema"],
            t["linha"],
            t["coluna"],
        )
        for t in tokens_lexico
    ]


def imprimir_saida_lexica(tokens_adaptados, tabela_simbolos):
    print("Tokens:")
    print(f"[{', '.join(t[0] for t in tokens_adaptados)}]")

    print("\nTabela de símbolos:")
    if not tabela_simbolos:
        print("(vazia)")
        return
    for simbolo, ocorrencias in tabela_simbolos.items():
        posicoes = ", ".join(f"({linha},{coluna})" for linha, coluna in ocorrencias)
        print(f"{simbolo}: {posicoes}")


def main():
    if len(sys.argv) != 2:
        print("Uso: python3 main.py <arquivo.lcc>")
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

    tokens_adaptados = adaptar_tokens(tokens)
    imprimir_saida_lexica(tokens_adaptados, lexer.tabela_simbolos)

    analisador = Analisador()
    ok, mensagem = analisador.analisar(tokens_adaptados)
    print(f"\n{mensagem}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
