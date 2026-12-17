/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Analisador léxico baseado em diagramas de transição para a linguagem LCC-2026-2.
 *
 * Modificações em relação à CC-2026-2 original:
 * 1. IFSTAT exige bloco delimitado por chaves ({ STATELIST }) no ramo if, e ELSEPART aceita
 *    { STATELIST } ou outro IFSTAT (else if), eliminando o conflito de dangling else em LL(1)
 *    sem introduzir novos terminais.
 * 2. PARAMLIST e PARAMLISTCALL não permitem vírgula final pendente (ex.: def f(int a,)).
 */
#ifndef LEXER_H
#define LEXER_H

typedef struct {
    char *tipo;   /* "IDENT", "KEYWORD", "WHITESPACE", "NEWLINE", "INT_CONSTANT","FLOAT_CONSTANT", "STRING", "OPERADOR_1CHAR", "OPERADOR_2CHAR" */
    char *lexema;
    int linha;
    int coluna;
} Token;

typedef struct {
    int linha;
    int coluna;
} Ocorrencia;


typedef struct {
    char *lexema;
    Ocorrencia *ocorrencias;
    int quantidade;
    int capacidade;
} EntradaSimbolo;

typedef struct {
    EntradaSimbolo *entradas;
    int quantidade;
    int capacidade;
} TabelaSimbolos;

typedef struct {
    int linha;
    int coluna;
    char mensagem[256];
} ErroLexico;

typedef struct {
    const char *codigo;
    long posicao;
    int linha;
    int coluna;
    TabelaSimbolos tabela_simbolos;
} Lexer;

void lexer_iniciar(Lexer *lex, const char *codigo);

int lexer_tokens(Lexer *lex, Token **tokens_saida, int *quantidade_saida, ErroLexico *erro_saida);

void lexer_destruir(Lexer *lex);
void tokens_destruir(Token *tokens, int quantidade);

#endif
