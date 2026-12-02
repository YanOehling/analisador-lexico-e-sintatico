# Grupo V - Integrantes: Gabriel Pessi, Vitor Schweitzer, Yan Oehling

import os
import statistics
import subprocess
import sys
import time

REPETICOES = 100
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAIN_UNIFICADO = os.path.join(RAIZ, "main.py")
PROGRAMAS = [
    os.path.join(RAIZ, "codigos_fonte", nome)
    for nome in (
        "arvore-binaria-de-busca.lcc",
        "ordenacao-e-busca.lcc",
        "algebra-de-matrizes.lcc",
    )
]


def medir_execucao(caminho_programa):
    comando = [sys.executable, "-S", MAIN_UNIFICADO, caminho_programa]

    tempos = []
    for _ in range(REPETICOES):
        inicio = time.perf_counter()
        resultado = subprocess.run(comando, cwd=RAIZ, capture_output=True, text=True)
        fim = time.perf_counter()

        if resultado.returncode != 0:
            raise RuntimeError(
                f"Falha ao compilar {caminho_programa}: {resultado.stdout}{resultado.stderr}"
            )
        tempos.append(fim - inicio)

    return tempos


def main():
    print(f"Medindo {REPETICOES} execucoes por programa (lexico + sintatico)\n")
    linha_formato = "{:<34}{:>14}{:>14}{:>14}{:>14}"
    print(linha_formato.format("Programa", "Media (ms)", "Desvio (ms)", "Min (ms)", "Max (ms)"))

    todos_os_tempos = []
    for caminho_programa in PROGRAMAS:
        tempos = medir_execucao(caminho_programa)
        todos_os_tempos.extend(tempos)
        tempos_ms = [t * 1000 for t in tempos]
        media = statistics.mean(tempos_ms)
        desvio = statistics.stdev(tempos_ms)
        minimo = min(tempos_ms)
        maximo = max(tempos_ms)
        nome_programa = os.path.basename(caminho_programa)
        print(linha_formato.format(
            nome_programa, f"{media:.2f}", f"{desvio:.2f}", f"{minimo:.2f}", f"{maximo:.2f}"
        ))

    media_geral = statistics.mean(t * 1000 for t in todos_os_tempos)
    print(f"\nMedia geral (t, usada na formula T3): {media_geral:.2f} ms")


if __name__ == "__main__":
    main()
