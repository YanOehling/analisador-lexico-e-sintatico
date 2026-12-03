#!/bin/sh
# Grupo V - Integrantes: Gabriel Pessi, Vitor Schweitzer, Yan Oehling
# Atalho para rodar o benchmark de desempenho (T3) a partir de qualquer diretorio.

DIRETORIO=$(cd "$(dirname "$0")" && pwd)
PYTHON="${PYTHON:-python3}"

exec "$PYTHON" "$DIRETORIO/benchmark.py"
