# Grupo V - Integrantes: Gabriel Pessi, Vitor Schweitzer, Yan Oehling

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

DIRETORIO_AS = Path(__file__).resolve().parents[1]
DIRETORIO_RAIZ = DIRETORIO_AS.parent
sys.path.insert(0, str(DIRETORIO_AS))
sys.path.insert(0, str(DIRETORIO_RAIZ / "analise_lexica"))

from lexer import Lexer  # noqa: E402
from analisador_sintatico import Analisador  # noqa: E402

TIPOS_LITERAIS = {"KEYWORD", "OPERADOR_1CHAR", "OPERADOR_2CHAR"}

TERMINAL_POR_TIPO = {
    "IDENT": "ident",
    "INT_CONSTANT": "int_constant",
    "FLOAT_CONSTANT": "float_constant",
    "STRING": "string_constant",
}


def adaptar_tokens(tokens_lexico):
    """Mesma adaptação usada pelos main.py (dict do Lexer -> tupla do parser)."""
    resultado = []
    for token in tokens_lexico:
        tipo = token["tipo"]
        terminal = token["lexema"] if tipo in TIPOS_LITERAIS else TERMINAL_POR_TIPO[tipo]
        resultado.append((terminal, token["lexema"], token["linha"], token["coluna"]))
    return resultado


def analisar(codigo, analisador):
    tokens = Lexer(codigo).tokens()
    return analisador.analisar(adaptar_tokens(tokens))


PROGRAMAS_VALIDOS = [
    "arvore-binaria-de-busca.lcc",
    "ordenacao-e-busca.lcc",
    "algebra-de-matrizes.lcc",
]

# (nome, código, não-terminal mais à esquerda esperado, trecho esperado no token da entrada)
CASOS_ERRO = [
    (
        "if sem chaves",
        "def f(int x) { if (x < 0) x = 0; return; }",
        "STATELIST",
        "ident ('x')",
    ),
    (
        "virgula final em paramlist da definicao",
        "def f(int x,) { return; }",
        "TYPE",
        ") (')')",
    ),
    (
        "virgula final em paramlistcall",
        "def f(int x) { int y; y = f(x,); return; }",
        "PARAMLISTCALL1",
        ") (')')",
    ),
    (
        "atribuicao sem lado direito",
        "def f(int x) { x = ; return; }",
        "ATRIBRHS",
        "; (';')",
    ),
    (
        "eof prematuro dentro de bloco aberto",
        "def f(int x) { if (x < 0) {",
        "STATELIST",
        "$ ('$')",
    ),
    (
        "tokens extras apos o fim do programa",
        "def f() { return; } x",
        "FUNCLIST1",
        "ident ('x')",
    ),
]


class TestConstrucaoAnalisador(unittest.TestCase):
    def test_gramatica_e_ll1_sem_colisoes(self):
        analisador = Analisador()
        self.assertEqual(analisador.violacoes_ll1, [])
        self.assertEqual(len(analisador.tabela), 226)


class TestProgramasValidos(unittest.TestCase):
    def test_os_tres_lcc_de_entrega_sao_aceitos(self):
        analisador = Analisador()
        for nome in PROGRAMAS_VALIDOS:
            with self.subTest(programa=nome):
                caminho = DIRETORIO_RAIZ / "codigos_fonte" / nome
                codigo = caminho.read_text(encoding="utf-8")
                ok, mensagem = analisar(codigo, analisador)
                self.assertTrue(ok, msg=mensagem)
                self.assertIn("concluída com sucesso", mensagem)


class TestErrosSintaticos(unittest.TestCase):
    def test_casos_de_erro(self):
        analisador = Analisador()
        for nome, codigo, nt_esperado, token_esperado in CASOS_ERRO:
            with self.subTest(caso=nome):
                ok, mensagem = analisar(codigo, analisador)
                self.assertFalse(ok)
                self.assertIn("Erro sintático na linha", mensagem)
                self.assertIn(f"não-terminal mais à esquerda  : {nt_esperado}", mensagem)
                self.assertIn(f"token da entrada              : {token_esperado}", mensagem)


class TestSaidaCLI(unittest.TestCase):
    def executa_cli(self, caminho_script, codigo, cwd):
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".lcc", delete=False) as arquivo:
            arquivo.write(codigo)
            caminho = arquivo.name

        try:
            return subprocess.run(
                [sys.executable, str(caminho_script), caminho],
                capture_output=True,
                text=True,
                cwd=cwd,
            )
        finally:
            Path(caminho).unlink()

    def test_analise_sintatica_main_sucesso(self):
        codigo = (DIRETORIO_RAIZ / "codigos_fonte" / PROGRAMAS_VALIDOS[0]).read_text(encoding="utf-8")
        resultado = self.executa_cli(DIRETORIO_AS / "main.py", codigo, cwd=DIRETORIO_RAIZ)

        self.assertEqual(resultado.returncode, 0)
        self.assertIn("concluída com sucesso", resultado.stdout)

    def test_analise_sintatica_main_erro_lexico(self):
        resultado = self.executa_cli(DIRETORIO_AS / "main.py", "int x@;", cwd=DIRETORIO_RAIZ)

        self.assertEqual(resultado.returncode, 1)
        self.assertIn("Erro léxico:", resultado.stdout)

    def test_analise_sintatica_main_erro_sintatico(self):
        codigo = "def f(int x) { if (x < 0) x = 0; return; }"
        resultado = self.executa_cli(DIRETORIO_AS / "main.py", codigo, cwd=DIRETORIO_RAIZ)

        self.assertEqual(resultado.returncode, 1)
        self.assertIn("Erro sintático na linha", resultado.stdout)

    def test_main_unificado_sucesso(self):
        codigo = (DIRETORIO_RAIZ / "codigos_fonte" / PROGRAMAS_VALIDOS[0]).read_text(encoding="utf-8")
        resultado = self.executa_cli(DIRETORIO_RAIZ / "main.py", codigo, cwd=DIRETORIO_RAIZ)

        self.assertEqual(resultado.returncode, 0)
        self.assertIn("Tokens:", resultado.stdout)
        self.assertIn("Tabela de símbolos:", resultado.stdout)
        self.assertIn("concluída com sucesso", resultado.stdout)

    def test_main_unificado_erro_lexico(self):
        resultado = self.executa_cli(DIRETORIO_RAIZ / "main.py", "int x@;", cwd=DIRETORIO_RAIZ)

        self.assertEqual(resultado.returncode, 1)
        self.assertIn("Erro léxico:", resultado.stdout)

    def test_main_unificado_erro_sintatico(self):
        codigo = "def f(int x) { if (x < 0) x = 0; return; }"
        resultado = self.executa_cli(DIRETORIO_RAIZ / "main.py", codigo, cwd=DIRETORIO_RAIZ)

        self.assertEqual(resultado.returncode, 1)
        self.assertIn("Tokens:", resultado.stdout)
        self.assertIn("Erro sintático na linha", resultado.stdout)

    def test_main_unificado_sem_argumentos(self):
        resultado = subprocess.run(
            [sys.executable, str(DIRETORIO_RAIZ / "main.py")],
            capture_output=True, text=True, cwd=DIRETORIO_RAIZ,
        )
        self.assertEqual(resultado.returncode, 2)

    def test_main_unificado_arquivo_inexistente(self):
        resultado = subprocess.run(
            [sys.executable, str(DIRETORIO_RAIZ / "main.py"), "/tmp/arquivo_que_nao_existe_xyz.lcc"],
            capture_output=True, text=True, cwd=DIRETORIO_RAIZ,
        )
        self.assertEqual(resultado.returncode, 2)


if __name__ == "__main__":
    unittest.main()
