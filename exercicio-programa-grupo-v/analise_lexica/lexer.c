/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Analisador léxico baseado em diagramas de transição para a linguagem LCC-2026-2.
 *
 * Modificações em relação à CC-2026-2 original:
 * 1. IFSTAT exige bloco delimitado por chaves ({ STATELIST }) no ramo if, e ELSEPART aceita
 *    { STATELIST } ou outro IFSTAT (else if), eliminando o conflito de dangling else em LL(1)
 *    sem introduzir novos terminais.
 * 2. PARAMLIST e PARAMLISTCALL não permitem vírgula final pendente (ex.: def f(int a,)).
 */

#include <stdlib.h>
#include <string.h>
#include <stdio.h>

#include "../comum.h"
#include "lexer.h"
#include "afds.h"

typedef long (*FuncaoAfd)(const char *);

typedef struct {
    const char *tipo;
    FuncaoAfd funcao;
} Candidato;

#define MAX_CANDIDATOS 2

typedef struct {
    Candidato candidatos[MAX_CANDIDATOS];
    int quantidade;
} EntradaDespacho;

/* Mapa caractere inicial de AFDs que podem reconhecê-lo */
static EntradaDespacho despacho[256];
static int despacho_pronto = 0;

static void despacho_adicionar(unsigned char c, const char *tipo, FuncaoAfd funcao) {
    EntradaDespacho *entrada = &despacho[c];
    entrada->candidatos[entrada->quantidade].tipo = tipo;
    entrada->candidatos[entrada->quantidade].funcao = funcao;
    entrada->quantidade++;
}

static void construir_despacho(void) {
    static const char letras[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz";
    static const char digitos[] = "0123456789";
    static const char op1[] = "+-*/%(){}[];,";
    static const char op12[] = "<>=";

    for (int i = 0; letras[i] != '\0'; i++) {
        despacho_adicionar((unsigned char)letras[i], "IDENT", afd_ident);
    }
    for (int i = 0; digitos[i] != '\0'; i++) {
        despacho_adicionar((unsigned char)digitos[i], "INT_CONSTANT", afd_int_constant);
        despacho_adicionar((unsigned char)digitos[i], "FLOAT_CONSTANT", afd_float_constant);
    }
    despacho_adicionar((unsigned char)'"', "STRING", afd_string);
    despacho_adicionar((unsigned char)' ', "WHITESPACE", afd_whitespace);
    despacho_adicionar((unsigned char)'\t', "WHITESPACE", afd_whitespace);
    despacho_adicionar((unsigned char)'\r', "WHITESPACE", afd_whitespace);
    despacho_adicionar((unsigned char)'\r', "NEWLINE", afd_newline);
    despacho_adicionar((unsigned char)'\n', "NEWLINE", afd_newline);
    for (int i = 0; op1[i] != '\0'; i++) {
        despacho_adicionar((unsigned char)op1[i], "OPERADOR_1CHAR", afd_operador_1char);
    }
    for (int i = 0; op12[i] != '\0'; i++) {
        despacho_adicionar((unsigned char)op12[i], "OPERADOR_1CHAR", afd_operador_1char);
        despacho_adicionar((unsigned char)op12[i], "OPERADOR_2CHAR", afd_operador_2char);
    }
    despacho_adicionar((unsigned char)'!', "OPERADOR_2CHAR", afd_operador_2char);

    despacho_pronto = 1;
}

static const char *PALAVRAS_RESERVADAS[] = {
    "def", "int", "float", "string", "if", "else", "for", "print", "read",
    "return", "break", "null", "new",
};
#define QUANTIDADE_PALAVRAS_RESERVADAS \
    (int)(sizeof(PALAVRAS_RESERVADAS) / sizeof(PALAVRAS_RESERVADAS[0]))

static int eh_palavra_reservada(const char *lexema) {
    for (int i = 0; i < QUANTIDADE_PALAVRAS_RESERVADAS; i++) {
        if (strcmp(lexema, PALAVRAS_RESERVADAS[i]) == 0) {
            return 1;
        }
    }
    return 0;
}

void lexer_iniciar(Lexer *lex, const char *codigo) {
    if (!despacho_pronto) {
        construir_despacho();
    }
    lex->codigo = codigo;
    lex->posicao = 0;
    lex->linha = 1;
    lex->coluna = 1;
    lex->tabela_simbolos.entradas = NULL;
    lex->tabela_simbolos.quantidade = 0;
    lex->tabela_simbolos.capacidade = 0;
}

static void avanca_posicao(Lexer *lex, const char *lexema, long tamanho) {
    lex->posicao += tamanho;
    const char *ultima_quebra = NULL;
    int novas_linhas = 0;
    for (long i = 0; i < tamanho; i++) {
        if (lexema[i] == '\n') {
            novas_linhas++;
            ultima_quebra = &lexema[i];
        }
    }
    lex->linha += novas_linhas;
    if (novas_linhas > 0) {
        lex->coluna = (int)(tamanho - (ultima_quebra - lexema));
    } else {
        lex->coluna += (int)tamanho;
    }
}

static int reconhece_proximo_token(Lexer *lex, const char **tipo_saida, long *tamanho_saida) {
    unsigned char primeiro = (unsigned char)lex->codigo[lex->posicao];
    EntradaDespacho *entrada = &despacho[primeiro];
    if (entrada->quantidade == 0) {
        return 0;
    }

    const char *resto = lex->codigo + lex->posicao;
    const char *melhor_tipo = NULL;
    long melhor_tamanho = 0;

    for (int i = 0; i < entrada->quantidade; i++) {
        long retorno = entrada->candidatos[i].funcao(resto);
        if (retorno > melhor_tamanho) { /* > (não >=): em empate, vale o primeiro candidato */
            melhor_tipo = entrada->candidatos[i].tipo;
            melhor_tamanho = retorno;
        }
    }

    if (melhor_tipo == NULL) {
        return 0;
    }
    *tipo_saida = melhor_tipo;
    *tamanho_saida = melhor_tamanho;
    return 1;
}

static void registra_identificador(Lexer *lex, const char *lexema) {
    TabelaSimbolos *tabela = &lex->tabela_simbolos;
    EntradaSimbolo *entrada = NULL;
    for (int i = 0; i < tabela->quantidade; i++) {
        if (strcmp(tabela->entradas[i].lexema, lexema) == 0) {
            entrada = &tabela->entradas[i];
            break;
        }
    }
    if (entrada == NULL) {
        tabela->entradas = array_crescer(tabela->entradas, &tabela->capacidade,
                                          tabela->quantidade, sizeof(EntradaSimbolo));
        entrada = &tabela->entradas[tabela->quantidade++];
        entrada->lexema = duplicar_string(lexema, strlen(lexema));
        entrada->ocorrencias = NULL;
        entrada->quantidade = 0;
        entrada->capacidade = 0;
    }
    entrada->ocorrencias = array_crescer(entrada->ocorrencias, &entrada->capacidade,
                                          entrada->quantidade, sizeof(Ocorrencia));
    entrada->ocorrencias[entrada->quantidade].linha = lex->linha;
    entrada->ocorrencias[entrada->quantidade].coluna = lex->coluna;
    entrada->quantidade++;
}

static int proximo_token(Lexer *lex, Token *token_saida, ErroLexico *erro_saida) {
    for (;;) {
        if (lex->codigo[lex->posicao] == '\0') {
            return -1;
        }

        const char *tipo;
        long tamanho;
        if (!reconhece_proximo_token(lex, &tipo, &tamanho)) {
            char caractere = lex->codigo[lex->posicao];
            erro_saida->linha = lex->linha;
            erro_saida->coluna = lex->coluna;
            if (caractere == '"') {
                snprintf(erro_saida->mensagem, sizeof(erro_saida->mensagem), "string não fechada");
            } else {
                snprintf(erro_saida->mensagem, sizeof(erro_saida->mensagem),
                         "caractere não reconhecido: '%c'", caractere);
            }
            return 0;
        }

        const char *inicio = lex->codigo + lex->posicao;
        if (strcmp(tipo, "WHITESPACE") == 0 || strcmp(tipo, "NEWLINE") == 0) {
            avanca_posicao(lex, inicio, tamanho);
            continue;
        }

        char *lexema = duplicar_string(inicio, (size_t)tamanho);

        if (strcmp(tipo, "IDENT") == 0 && eh_palavra_reservada(lexema)) {
            tipo = "KEYWORD";
        }

        token_saida->tipo = (char *)tipo; /* strings estáticas, não precisam de cópia */
        token_saida->lexema = lexema;
        token_saida->linha = lex->linha;
        token_saida->coluna = lex->coluna;

        if (strcmp(tipo, "IDENT") == 0) {
            registra_identificador(lex, lexema);
        }

        avanca_posicao(lex, inicio, tamanho);
        return 1;
    }
}

int lexer_tokens(Lexer *lex, Token **tokens_saida, int *quantidade_saida, ErroLexico *erro_saida) {
    int capacidade = 64;
    int quantidade = 0;
    Token *lista = malloc((size_t)capacidade * sizeof(Token));

    for (;;) {
        Token token;
        int resultado = proximo_token(lex, &token, erro_saida);
        if (resultado == -1) {
            break;
        }
        if (resultado == 0) {
            tokens_destruir(lista, quantidade);
            return 0;
        }
        lista = array_crescer(lista, &capacidade, quantidade, sizeof(Token));
        lista[quantidade++] = token;
    }

    *tokens_saida = lista;
    *quantidade_saida = quantidade;
    return 1;
}

void tokens_destruir(Token *tokens, int quantidade) {
    for (int i = 0; i < quantidade; i++) {
        free(tokens[i].lexema);
    }
    free(tokens);
}

void lexer_destruir(Lexer *lex) {
    for (int i = 0; i < lex->tabela_simbolos.quantidade; i++) {
        free(lex->tabela_simbolos.entradas[i].lexema);
        free(lex->tabela_simbolos.entradas[i].ocorrencias);
    }
    free(lex->tabela_simbolos.entradas);
}
