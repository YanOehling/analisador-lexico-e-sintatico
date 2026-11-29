#!/usr/bin/env bash
# Grupo V - Integrantes: Gabriel Pessi, Vitor Schweitzer, Yan Oehling

set -euo pipefail

DIRETORIO="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
exec python3 -m unittest discover -s "$DIRETORIO" -p 'test_*.py' -v
