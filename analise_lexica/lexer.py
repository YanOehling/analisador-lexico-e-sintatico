# Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
# Analisador léxico baseado em diagramas de transição para a linguagem LCC-2026-2.
#
# Modificações em relação à CC-2026-2 original (sem adição de novos terminais):
# 1. IFSTAT exige bloco { STATELIST } no ramo if, e ELSEPART aceita { STATELIST } ou
#    outro IFSTAT (else if), eliminando o conflito de dangling else para manter LL(1).
# 2. PARAMLIST e PARAMLISTCALL não aceitam vírgula final pendente.

from afds import (
    afd_ident,
    afd_whitespace,
    afd_newline,
    afd_int_constant,
    afd_float_constant,
    afd_string,
    afd_operador_1char,
    afd_operador_2char,
)

AFDS = [
    ('IDENT', afd_ident),
    ('WHITESPACE', afd_whitespace),
    ('NEWLINE', afd_newline),
    ('INT_CONSTANT', afd_int_constant),
    ('FLOAT_CONSTANT', afd_float_constant),
    ('STRING', afd_string),
    ('OPERADOR_1CHAR', afd_operador_1char),
    ('OPERADOR_2CHAR', afd_operador_2char),
]

PALAVRAS_RESERVADAS = {
    'def', 'int', 'float', 'string', 'if', 'else', 'for', 'print', 'read',
    'return', 'break', 'null', 'new',
}


class ErroLexico(Exception):
    def __init__(self, linha, coluna, mensagem):
        self.linha = linha
        self.coluna = coluna
        super().__init__(f'linha {linha}, coluna {coluna}: {mensagem}')


class Lexer:
    def __init__(self, codigo):
        self.codigo = codigo
        self.posicao = 0
        self.linha = 1
        self.coluna = 1
        self.tabela_simbolos = {}

    def _avanca_posicao(self, tamanho):
        self.posicao += tamanho
        trecho = self.codigo[self.posicao - tamanho : self.posicao]
        novas_linhas = trecho.count('\n')
        self.linha += novas_linhas
        if novas_linhas > 0:
            self.coluna = tamanho - trecho.rfind('\n')
        else:
            self.coluna += tamanho

    def _reconhece_proximo_token(self):
        resto = self.codigo[self.posicao:]
        melhor_tipo = None
        melhor_tamanho = 0

        for tipo, func in AFDS:
            retorno = func(resto)
            if retorno is not None and retorno > melhor_tamanho:
                melhor_tipo = tipo
                melhor_tamanho = retorno

        if melhor_tipo is None:
            return None

        return melhor_tipo, melhor_tamanho

    def proximo_token(self):
        """Retorna o próximo token ou None ao fim do arquivo.

        Token: dict com chaves 'tipo', 'lexema', 'linha', 'coluna'.
        Retorna None para EOF; levanta ErroLexico em caractere não reconhecido.
        """
        if self.posicao >= len(self.codigo):
            return None

        resultado = self._reconhece_proximo_token()
        if resultado is None:
            caractere = self.codigo[self.posicao]
            if caractere == '"':
                mensagem = 'string não fechada'
            else:
                mensagem = f'caractere não reconhecido: {caractere!r}'
            raise ErroLexico(self.linha, self.coluna, mensagem)

        tipo, tamanho = resultado
        lexema = self.codigo[self.posicao:self.posicao + tamanho]

        if tipo == 'IDENT' and lexema in PALAVRAS_RESERVADAS:
            tipo = 'KEYWORD'

        token = {
            'tipo': tipo,
            'lexema': lexema,
            'linha': self.linha,
            'coluna': self.coluna,
        }

        if tipo == 'IDENT':
            self._registra_identificador(lexema)

        self._avanca_posicao(tamanho)
        return token

    def _registra_identificador(self, lexema):
        if lexema not in self.tabela_simbolos:
            self.tabela_simbolos[lexema] = []
        self.tabela_simbolos[lexema].append((self.linha, self.coluna))

    def tokens(self):
        lista = []
        while True:
            token = self.proximo_token()
            if token is None:
                break
            if token['tipo'] not in ('WHITESPACE', 'NEWLINE'):
                lista.append(token)
        return lista
