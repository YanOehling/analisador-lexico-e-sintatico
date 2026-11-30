# Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
# Makefile do Compilador LCC-2026-2 (INE5622)
# Linguagem / Versão: Python 3 (compatível com Python 3.11.2, biblioteca padrão)

PYTHON        ?= python3
PYTHON_VERSAO := 3.11.2
PYFLAGS       := -W error

FONTES := \
	main.py \
	analise_lexica/afds.py \
	analise_lexica/lexer.py \
	analise_lexica/main.py \
	analise_sintatica/gramatica.py \
	analise_sintatica/analisador_sintatico.py \
	analise_sintatica/main.py

ARQ ?= codigos_fonte/arvore-binaria-de-busca.lcc

.PHONY: compilar executar lexico sintatico limpar

compilar:
	@echo "Compilando módulos (alvo: Python $(PYTHON_VERSAO), executável: $(PYTHON))..."
	@$(PYTHON) --version
	$(PYTHON) $(PYFLAGS) -m py_compile $(FONTES)
	@echo "Compilação concluída sem erros nem warnings."

executar:
	$(PYTHON) $(PYFLAGS) main.py "$(ARQ)"

lexico:
	$(PYTHON) $(PYFLAGS) analise_lexica/main.py "$(ARQ)"

sintatico:
	$(PYTHON) $(PYFLAGS) analise_sintatica/main.py "$(ARQ)"

limpar:
	rm -rf __pycache__ analise_lexica/__pycache__ analise_sintatica/__pycache__
