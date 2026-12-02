# Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
# Makefile do Compilador LCC-2026-2 (INE5622)
# Linguagem / Versão: Python 3 (compatível com Python 3.11.2, biblioteca padrão)

PYTHON        ?= python3
PYTHON_VERSAO := 3.11.2
PYFLAGS       := -S -W error

FONTES := \
	main.py \
	analise_lexica/afds.py \
	analise_lexica/lexer.py \
	analise_lexica/main.py \
	analise_sintatica/gramatica.py \
	analise_sintatica/analisador_sintatico.py \
	analise_sintatica/main.py

ARQ ?= codigos_fonte/arvore-binaria-de-busca.lcc

NOME_PACOTE  := compilador-lcc-2026-2-grupo-v.zip
DIR_PACOTE   := .pacote-moodle

.PHONY: compilar executar lexico sintatico desempenho desempenho/ testes pacote limpar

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

desempenho desempenho/:
	$(PYTHON) desempenho/benchmark.py

testes:
	$(PYTHON) -m unittest discover -s analise_lexica/testes -p 'test_*.py' -v
	$(PYTHON) -m unittest discover -s analise_sintatica/testes -p 'test_*.py' -v

# Empacota só o que vai pro Moodle: Makefile, README, main.py, AL e AS (sem
# testes/ nem __pycache__) e os 3 .lcc de codigos_fonte/ (sem testes/).
pacote:
	rm -rf $(DIR_PACOTE) $(NOME_PACOTE)
	mkdir -p $(DIR_PACOTE)/analise_lexica $(DIR_PACOTE)/analise_sintatica $(DIR_PACOTE)/codigos_fonte
	cp Makefile README.md main.py $(DIR_PACOTE)/
	cp analise_lexica/afds.py analise_lexica/lexer.py analise_lexica/main.py $(DIR_PACOTE)/analise_lexica/
	cp analise_sintatica/gramatica.py analise_sintatica/analisador_sintatico.py analise_sintatica/main.py $(DIR_PACOTE)/analise_sintatica/
	cp codigos_fonte/arvore-binaria-de-busca.lcc codigos_fonte/ordenacao-e-busca.lcc codigos_fonte/algebra-de-matrizes.lcc $(DIR_PACOTE)/codigos_fonte/
	cd $(DIR_PACOTE) && zip -r -q ../$(NOME_PACOTE) .
	rm -rf $(DIR_PACOTE)
	@echo "Pacote gerado: $(NOME_PACOTE)"
	@unzip -l $(NOME_PACOTE)

limpar:
	rm -rf __pycache__ analise_lexica/__pycache__ analise_sintatica/__pycache__ \
		analise_lexica/testes/__pycache__ analise_sintatica/testes/__pycache__ \
		$(DIR_PACOTE) $(NOME_PACOTE)
