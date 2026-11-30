# Grupo V - Integrantes: Gabriel Pessi, Vitor Schweitzer, Yan Oehling

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

DIRETORIO_LEXER = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIRETORIO_LEXER))

from afds import (
    afd_float_constant,
    afd_ident,
    afd_int_constant,
    afd_newline,
    afd_operador_1char,
    afd_operador_2char,
    afd_string,
    afd_whitespace,
)
from lexer import ErroLexico, Lexer

PALAVRAS_RESERVADAS = 'def int float string if else for print read return break null new'


# ---------------------------------------------------------------------------
# Testes unitários dos AFDs (afds.py)
# ---------------------------------------------------------------------------

class TestAfdIdent(unittest.TestCase):
    def test_aceita_letra_unica(self):
        self.assertEqual(afd_ident('x'), 1)

    def test_aceita_letras_e_digitos(self):
        self.assertEqual(afd_ident('abc123'), 6)

    def test_aceita_maiusculas(self):
        self.assertEqual(afd_ident('X'), 1)

    def test_para_no_primeiro_caractere_invalido(self):
        self.assertEqual(afd_ident('abc+def'), 3)

    def test_rejeita_inicio_com_digito(self):
        self.assertIsNone(afd_ident('1abc'))

    def test_rejeita_inicio_com_underscore(self):
        self.assertIsNone(afd_ident('_abc'))

    def test_rejeita_string_vazia(self):
        self.assertIsNone(afd_ident(''))

    def test_rejeita_acento_ascii(self):
        self.assertIsNone(afd_ident('á'))

    def test_para_em_acento_apos_prefixo_valido(self):
        self.assertEqual(afd_ident('caféx'), 4)  # "cafe" + acento combinante


class TestAfdWhitespace(unittest.TestCase):
    def test_aceita_espaco_unico(self):
        self.assertEqual(afd_whitespace(' '), 1)

    def test_aceita_mistura_espaco_tab_cr(self):
        self.assertEqual(afd_whitespace(' \t\r  '), 5)

    def test_para_em_caractere_nao_branco(self):
        self.assertEqual(afd_whitespace('  a'), 2)

    def test_rejeita_quando_primeiro_caractere_nao_e_branco(self):
        self.assertIsNone(afd_whitespace('a  '))

    def test_rejeita_string_vazia(self):
        self.assertIsNone(afd_whitespace(''))

    def test_nao_aceita_newline(self):
        self.assertIsNone(afd_whitespace('\n'))


class TestAfdNewline(unittest.TestCase):
    def test_aceita_lf_unico(self):
        self.assertEqual(afd_newline('\n'), 1)

    def test_aceita_crlf(self):
        self.assertEqual(afd_newline('\r\n'), 2)

    def test_aceita_multiplos_lf(self):
        self.assertEqual(afd_newline('\n\n\n'), 3)

    def test_aceita_mistura_lf_e_crlf(self):
        self.assertEqual(afd_newline('\n\r\nx'), 3)

    def test_para_em_caractere_nao_quebra(self):
        self.assertEqual(afd_newline('\nabc'), 1)

    def test_rejeita_string_vazia(self):
        self.assertIsNone(afd_newline(''))

    def test_rejeita_cr_isolado(self):
        # \r sem \n subsequente não é reconhecido como newline
        # (é tratado como whitespace pelo afd_whitespace).
        self.assertIsNone(afd_newline('\r'))

    def test_rejeita_quando_nao_comeca_com_quebra(self):
        self.assertIsNone(afd_newline('a\n'))


class TestAfdIntConstant(unittest.TestCase):
    def test_aceita_digito_unico(self):
        self.assertEqual(afd_int_constant('5'), 1)

    def test_aceita_sequencia_de_digitos(self):
        self.assertEqual(afd_int_constant('123'), 3)

    def test_aceita_zeros_a_esquerda(self):
        self.assertEqual(afd_int_constant('007'), 3)

    def test_para_em_caractere_nao_digito(self):
        self.assertEqual(afd_int_constant('123abc'), 3)

    def test_rejeita_quando_comeca_com_letra(self):
        self.assertIsNone(afd_int_constant('abc'))

    def test_rejeita_string_vazia(self):
        self.assertIsNone(afd_int_constant(''))


class TestAfdFloatConstant(unittest.TestCase):
    def test_aceita_float_simples(self):
        self.assertEqual(afd_float_constant('3.14'), 4)

    def test_aceita_varios_digitos_antes_e_depois_do_ponto(self):
        self.assertEqual(afd_float_constant('123.456'), 7)

    def test_para_apos_parte_decimal_completa(self):
        self.assertEqual(afd_float_constant('1.5+2'), 3)

    def test_rejeita_sem_digito_apos_ponto(self):
        self.assertIsNone(afd_float_constant('3.'))

    def test_rejeita_sem_digito_antes_do_ponto(self):
        self.assertIsNone(afd_float_constant('.5'))

    def test_rejeita_inteiro_sem_ponto(self):
        self.assertIsNone(afd_float_constant('123'))

    def test_rejeita_string_vazia(self):
        self.assertIsNone(afd_float_constant(''))

    def test_para_no_segundo_ponto(self):
        # "1.2.3" -> reconhece somente "1.2"; o segundo ponto não faz parte do lexema.
        self.assertEqual(afd_float_constant('1.2.3'), 3)


class TestAfdString(unittest.TestCase):
    def test_aceita_string_simples(self):
        self.assertEqual(afd_string('"oi"'), 4)

    def test_aceita_string_vazia_entre_aspas(self):
        self.assertEqual(afd_string('""'), 2)

    def test_aceita_string_com_simbolos_internos(self):
        self.assertEqual(afd_string('"a+b=1;"'), 8)

    def test_para_apos_fechamento_ignorando_resto(self):
        self.assertEqual(afd_string('"oi" ignorado'), 4)

    def test_rejeita_string_nao_fechada(self):
        self.assertIsNone(afd_string('"abc'))

    def test_rejeita_quando_nao_comeca_com_aspas(self):
        self.assertIsNone(afd_string('abc"'))

    def test_rejeita_string_vazia_de_entrada(self):
        self.assertIsNone(afd_string(''))

    def test_rejeita_apenas_aspas_de_abertura(self):
        self.assertIsNone(afd_string('"'))


class TestAfdOperador1Char(unittest.TestCase):
    def test_aceita_cada_simbolo_do_conjunto(self):
        for simbolo in '+-*/%=<>(){}[];,':
            with self.subTest(simbolo=simbolo):
                self.assertEqual(afd_operador_1char(simbolo), 1)

    def test_rejeita_simbolo_fora_do_conjunto(self):
        self.assertIsNone(afd_operador_1char('!'))
        self.assertIsNone(afd_operador_1char('.'))
        self.assertIsNone(afd_operador_1char('@'))

    def test_rejeita_string_vazia(self):
        self.assertIsNone(afd_operador_1char(''))

    def test_considera_apenas_primeiro_caractere(self):
        self.assertEqual(afd_operador_1char('+-'), 1)


class TestAfdOperador2Char(unittest.TestCase):
    def test_aceita_cada_operador_do_conjunto(self):
        for operador in ('<=', '>=', '==', '!='):
            with self.subTest(operador=operador):
                self.assertEqual(afd_operador_2char(operador), 2)

    def test_rejeita_combinacao_fora_do_conjunto(self):
        self.assertIsNone(afd_operador_2char('<>'))
        self.assertIsNone(afd_operador_2char('=!'))

    def test_rejeita_um_unico_caractere(self):
        self.assertIsNone(afd_operador_2char('<'))

    def test_rejeita_string_vazia(self):
        self.assertIsNone(afd_operador_2char(''))

    def test_considera_apenas_dois_primeiros_caracteres(self):
        self.assertEqual(afd_operador_2char('==='), 2)


# ---------------------------------------------------------------------------
# Testes de integração do Lexer (lexer.py) — entrada completa -> tokens/tabela
# ---------------------------------------------------------------------------

CASOS_VALIDOS = [
    (
        'funcao minima',
        'def f(int x){return x;}',
        [
            "KEYWORD('def')",
            "IDENT('f')",
            "OPERADOR_1CHAR('(')",
            "KEYWORD('int')",
            "IDENT('x')",
            "OPERADOR_1CHAR(')')",
            "OPERADOR_1CHAR('{')",
            "KEYWORD('return')",
            "IDENT('x')",
            "OPERADOR_1CHAR(';')",
            "OPERADOR_1CHAR('}')",
        ],
        {'f': [(1, 5)], 'x': [(1, 11), (1, 21)]},
    ),
    (
        'palavras reservadas',
        PALAVRAS_RESERVADAS,
        [f"KEYWORD('{palavra}')" for palavra in PALAVRAS_RESERVADAS.split()],
        {},
    ),
    (
        'operadores e precedencia',
        'a<=b >= c == d > e < f = g+-*/%(){}[],; != h',
        [
            "IDENT('a')",
            "OPERADOR_2CHAR('<=')",
            "IDENT('b')",
            "OPERADOR_2CHAR('>=')",
            "IDENT('c')",
            "OPERADOR_2CHAR('==')",
            "IDENT('d')",
            "OPERADOR_1CHAR('>')",
            "IDENT('e')",
            "OPERADOR_1CHAR('<')",
            "IDENT('f')",
            "OPERADOR_1CHAR('=')",
            "IDENT('g')",
            "OPERADOR_1CHAR('+')",
            "OPERADOR_1CHAR('-')",
            "OPERADOR_1CHAR('*')",
            "OPERADOR_1CHAR('/')",
            "OPERADOR_1CHAR('%')",
            "OPERADOR_1CHAR('(')",
            "OPERADOR_1CHAR(')')",
            "OPERADOR_1CHAR('{')",
            "OPERADOR_1CHAR('}')",
            "OPERADOR_1CHAR('[')",
            "OPERADOR_1CHAR(']')",
            "OPERADOR_1CHAR(',')",
            "OPERADOR_1CHAR(';')",
            "OPERADOR_2CHAR('!=')",
            "IDENT('h')",
        ],
        {
            'a': [(1, 1)],
            'b': [(1, 4)],
            'c': [(1, 9)],
            'd': [(1, 14)],
            'e': [(1, 18)],
            'f': [(1, 22)],
            'g': [(1, 26)],
            'h': [(1, 44)],
        },
    ),
    (
        'constantes e string',
        'x=123; y=3.14; z="oi";',
        [
            "IDENT('x')",
            "OPERADOR_1CHAR('=')",
            "INT_CONSTANT('123')",
            "OPERADOR_1CHAR(';')",
            "IDENT('y')",
            "OPERADOR_1CHAR('=')",
            "FLOAT_CONSTANT('3.14')",
            "OPERADOR_1CHAR(';')",
            "IDENT('z')",
            "OPERADOR_1CHAR('=')",
            'STRING(\'"oi"\')',
            "OPERADOR_1CHAR(';')",
        ],
        {'x': [(1, 1)], 'y': [(1, 8)], 'z': [(1, 16)]},
    ),
    (
        'identificadores ascii',
        'abc123 x1 X',
        ["IDENT('abc123')", "IDENT('x1')", "IDENT('X')"],
        {'abc123': [(1, 1)], 'x1': [(1, 8)], 'X': [(1, 11)]},
    ),
    (
        'declaracao de vetor',
        'int SM[2]; SM[0] = 1;',
        [
            "KEYWORD('int')",
            "IDENT('SM')",
            "OPERADOR_1CHAR('[')",
            "INT_CONSTANT('2')",
            "OPERADOR_1CHAR(']')",
            "OPERADOR_1CHAR(';')",
            "IDENT('SM')",
            "OPERADOR_1CHAR('[')",
            "INT_CONSTANT('0')",
            "OPERADOR_1CHAR(']')",
            "OPERADOR_1CHAR('=')",
            "INT_CONSTANT('1')",
            "OPERADOR_1CHAR(';')",
        ],
        {'SM': [(1, 5), (1, 12)]},
    ),
    (
        'tabulacao e crlf',
        'a\tb\r\nc',
        ["IDENT('a')", "IDENT('b')", "IDENT('c')"],
        {'a': [(1, 1)], 'b': [(1, 3)], 'c': [(2, 1)]},
    ),
    (
        'somente branco',
        '   \n\t\r\n',
        [],
        {},
    ),
    (
        'entrada vazia',
        '',
        [],
        {},
    ),
    (
        'palavra reservada como prefixo de identificador',
        'intx defx forx ifx',
        ["IDENT('intx')", "IDENT('defx')", "IDENT('forx')", "IDENT('ifx')"],
        {'intx': [(1, 1)], 'defx': [(1, 6)], 'forx': [(1, 11)], 'ifx': [(1, 16)]},
    ),
    (
        'inteiro seguido de identificador sem espaco',
        '123abc',
        ["INT_CONSTANT('123')", "IDENT('abc')"],
        {'abc': [(1, 4)]},
    ),
    (
        'inteiro com zeros a esquerda',
        'x = 007;',
        ["IDENT('x')", "OPERADOR_1CHAR('=')", "INT_CONSTANT('007')", "OPERADOR_1CHAR(';')"],
        {'x': [(1, 1)]},
    ),
    (
        'string vazia',
        'x = "";',
        ["IDENT('x')", "OPERADOR_1CHAR('=')", "STRING('\"\"')", "OPERADOR_1CHAR(';')"],
        {'x': [(1, 1)]},
    ),
    (
        'operadores de dois caracteres encadeados',
        '<=>=',
        ["OPERADOR_2CHAR('<=')", "OPERADOR_2CHAR('>=')"],
        {},
    ),
    (
        'igual triplo separa em 2char e 1char',
        '===',
        ["OPERADOR_2CHAR('==')", "OPERADOR_1CHAR('=')"],
        {},
    ),
    (
        'menor isolado no fim do arquivo',
        'a<',
        ["IDENT('a')", "OPERADOR_1CHAR('<')"],
        {'a': [(1, 1)]},
    ),
    (
        'identificador repetido em varias linhas',
        'int total;\ntotal = 1;\ntotal = total + 1;',
        [
            "KEYWORD('int')", "IDENT('total')", "OPERADOR_1CHAR(';')",
            "IDENT('total')", "OPERADOR_1CHAR('=')", "INT_CONSTANT('1')", "OPERADOR_1CHAR(';')",
            "IDENT('total')", "OPERADOR_1CHAR('=')", "IDENT('total')", "OPERADOR_1CHAR('+')",
            "INT_CONSTANT('1')", "OPERADOR_1CHAR(';')",
        ],
        {'total': [(1, 5), (2, 1), (3, 1), (3, 9)]},
    ),
    (
        'programa completo do enunciado',
        'def func1(int A, int B){\n'
        'int SM[2];\n'
        'SM[0] = A + B;\n'
        'SM[1] = B * C;\n'
        'return;\n'
        '}\n'
        'def principal(){\n'
        'int C;\n'
        'int D;\n'
        'int R;\n'
        'C = 4;\n'
        'D = 5;\n'
        'R = func1(C, D);\n'
        'return;\n'
        '}\n',
        None,  # a lista completa de tokens não é verificada, apenas a ausência de erros
        None,
    ),
]

CASOS_ERRO = [
    ('exclamacao isolada', '!', 1, 1, "caractere não reconhecido: '!'"),
    ('entre identificadores', 'a @ b', 1, 3, "caractere não reconhecido: '@'"),
    ('depois de quebra', 'a\n  @', 2, 3, "caractere não reconhecido: '@'"),
    ('unicode', 'á', 1, 1, "caractere não reconhecido: 'á'"),
    ('string aberta', 'x = "abc', 1, 5, 'string não fechada'),
    ('ponto isolado', '1.', 1, 2, "caractere não reconhecido: '.'"),
    ('ponto sem digito antes', '.5', 1, 1, "caractere não reconhecido: '.'"),
    ('float com dois pontos', '1.2.3', 1, 4, "caractere não reconhecido: '.'"),
    ('string vazia de entrada nao fechada', '"', 1, 1, 'string não fechada'),
    ('cerquilha de comentario nao suportada', '# comentario', 1, 1, "caractere não reconhecido: '#'"),
    ('underscore em identificador', '_x', 1, 1, "caractere não reconhecido: '_'"),
    (
        'erro apos varias linhas em branco',
        '\n\n\n   @',
        4, 4,
        "caractere não reconhecido: '@'",
    ),
    (
        'apenas o primeiro erro e relatado',
        'a @ # $',
        1, 3,
        "caractere não reconhecido: '@'",
    ),
]


def formata_tokens(codigo):
    return [f"{token['tipo']}('{token['lexema']}')" for token in Lexer(codigo).tokens()]


def formata_tabela(tabela):
    linhas = []
    for simbolo, ocorrencias in tabela.items():
        posicoes = ', '.join(f'({linha},{coluna})' for linha, coluna in ocorrencias)
        linhas.append(f'{simbolo}: {posicoes}')
    return linhas


class TestSaidaLexer(unittest.TestCase):
    def test_casos_validos(self):
        for nome, codigo, tokens_esperados, tabela_esperada in CASOS_VALIDOS:
            with self.subTest(caso=nome):
                if tokens_esperados is None:
                    # Caso apenas valida que a entrada inteira é lexicamente válida.
                    Lexer(codigo).tokens()
                    continue

                self.assertEqual(formata_tokens(codigo), tokens_esperados)

                lexer = Lexer(codigo)
                lexer.tokens()
                self.assertEqual(lexer.tabela_simbolos, tabela_esperada)

    def test_casos_de_erro(self):
        for nome, codigo, linha, coluna, mensagem in CASOS_ERRO:
            with self.subTest(caso=nome):
                with self.assertRaises(ErroLexico) as contexto:
                    Lexer(codigo).tokens()

                erro = contexto.exception
                self.assertEqual((erro.linha, erro.coluna), (linha, coluna))
                self.assertIn(mensagem, str(erro))


class TestTabelaSimbolos(unittest.TestCase):
    def test_ordem_de_insercao_e_pela_primeira_ocorrencia(self):
        lexer = Lexer('c = 1; a = 2; b = 3;')
        lexer.tokens()

        self.assertEqual(list(lexer.tabela_simbolos.keys()), ['c', 'a', 'b'])

    def test_whitespace_e_newline_nao_entram_na_tabela(self):
        lexer = Lexer('int\n\t a ;')
        lexer.tokens()

        self.assertEqual(list(lexer.tabela_simbolos.keys()), ['a'])

    def test_palavra_reservada_nao_gera_entrada_na_tabela(self):
        lexer = Lexer('return;')
        lexer.tokens()

        self.assertEqual(lexer.tabela_simbolos, {})

    def test_mesma_linha_duas_ocorrencias_colunas_diferentes(self):
        lexer = Lexer('a = a + 1;')
        lexer.tokens()

        self.assertEqual(lexer.tabela_simbolos, {'a': [(1, 1), (1, 5)]})


class TestSaidaCLI(unittest.TestCase):
    def executa_cli(self, codigo, cwd=None):
        with tempfile.NamedTemporaryFile('w', encoding='utf-8', suffix='.lcc', delete=False) as arquivo:
            arquivo.write(codigo)
            caminho = arquivo.name

        try:
            return subprocess.run(
                [sys.executable, str(DIRETORIO_LEXER / 'main.py'), caminho],
                capture_output=True,
                text=True,
                cwd=cwd or DIRETORIO_LEXER,
            )
        finally:
            Path(caminho).unlink()

    def test_saida_valida(self):
        _, codigo, _, tabela = CASOS_VALIDOS[0]
        resultado = self.executa_cli(codigo)
        esperado = (
            "Tokens:\n"
            "[def, ident, (, int, ident, ), {, return, ident, ;, }]\n\n"
            "Tabela de símbolos:\n"
            + "\n".join(formata_tabela(tabela))
            + "\n"
        )

        self.assertEqual(resultado.returncode, 0)
        self.assertEqual(resultado.stdout, esperado)

    def test_saida_valida_sem_identificadores(self):
        resultado = self.executa_cli('1 + 2;')

        self.assertEqual(resultado.returncode, 0)
        self.assertEqual(
            resultado.stdout,
            "Tokens:\n[int_constant, +, int_constant, ;]\n\nTabela de símbolos:\n(vazia)\n",
        )

    def test_saida_erro(self):
        resultado = self.executa_cli('a @ b')

        self.assertEqual(resultado.returncode, 1)
        self.assertEqual(
            resultado.stdout,
            "Erro léxico: linha 1, coluna 3: caractere não reconhecido: '@'\n",
        )

    def test_saida_erro_string_nao_fechada(self):
        resultado = self.executa_cli('x = "abc')

        self.assertEqual(resultado.returncode, 1)
        self.assertEqual(
            resultado.stdout,
            "Erro léxico: linha 1, coluna 5: string não fechada\n",
        )

    def test_saida_erro_string_nao_fechada_antes_de_quebra(self):
        resultado = self.executa_cli('print "ola;\nprint "mundo";\n')

        self.assertEqual(resultado.returncode, 1)
        self.assertEqual(
            resultado.stdout,
            "Erro léxico: linha 1, coluna 7: string não fechada\n",
        )

    def test_arquivo_inexistente_encerra_com_falha(self):
        resultado = subprocess.run(
            [sys.executable, str(DIRETORIO_LEXER / 'main.py'), 'arquivo_inexistente.lcc'],
            capture_output=True,
            text=True,
            cwd=DIRETORIO_LEXER,
        )

        self.assertEqual(resultado.returncode, 2)
        self.assertIn('Não foi possível abrir o arquivo', resultado.stdout)


if __name__ == '__main__':
    unittest.main()
