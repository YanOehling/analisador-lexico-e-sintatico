/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Analisador sintático preditivo LL(1) para a linguagem LCC-2026-2.
 *
 * Modificações em relação à CC-2026-2 original:
 * 1. IFSTAT exige bloco delimitado por chaves ({ STATELIST }) no ramo if, e ELSEPART aceita
 *    { STATELIST } ou outro IFSTAT (else if), eliminando o conflito de dangling else em LL(1)
 *    sem introduzir novos terminais.
 * 2. PARAMLIST e PARAMLISTCALL não permitem vírgula final pendente (ex.: def f(int a,)).
 */
#ifndef ANALISADOR_SINTATICO_H
#define ANALISADOR_SINTATICO_H

/* Um token já adaptado para o formato (terminal, lexema, linha, coluna) usado
 * pelo parser, produzido por adaptar_tokens() nos pontos de entrada. */
typedef struct {
    char *terminal;
    char *lexema;
    int linha;
    int coluna;
} TokenAdaptado;

typedef struct {
    char **simbolos;
    int quantidade;
} Alternativa;

typedef struct {
    char *nome;
    Alternativa *alternativas;
    int quantidade_alternativas;
} Producao;

/* Conjunto de símbolos (strings), sem duplicatas. */
typedef struct {
    char **itens;
    int quantidade;
    int capacidade;
} ConjuntoStr;

/* Entrada da tabela de reconhecimento sintático: M[nao_terminal, terminal] = produção. */
typedef struct {
    char *nao_terminal;
    char *terminal;
    Alternativa *producao;
} EntradaTabela;

/* Violação do teorema LL(1), para o relatório de diagnóstico. */
typedef struct {
    char *nao_terminal;
    int condicao;
    int i;
    int j;
    ConjuntoStr comum;
} Violacao;

typedef struct {
    Producao *producoes;
    int quantidade; /* quantidade de não-terminais (= quantidade de producoes) */

    /* first[i] / follow[i] correspondem a producoes[i] (mesmo índice). */
    ConjuntoStr *first;
    ConjuntoStr *follow;

    Violacao *violacoes;
    int quantidade_violacoes;

    EntradaTabela *tabela;
    int quantidade_tabela;

    EntradaTabela *hash_tabela;
    int capacidade_hash;
} Analisador;

/* Constrói FIRST, FOLLOW e a tabela uma única vez. */
void analisador_criar(Analisador *analisador);

/* Analisa a lista de tokens adaptados. Devolve 1 (sucesso) ou 0 (erro) e
 * preenche *mensagem_saida (malloc'd) com a mensagem correspondente. */
int analisador_analisar(Analisador *analisador, TokenAdaptado *tokens, int quantidade,
                         char **mensagem_saida);

/* Imprime o relatório da gramática (FIRST, FOLLOW, verificação LL(1), tabela). */
void analisador_imprimir_relatorio(Analisador *analisador);

void analisador_destruir(Analisador *analisador);

#endif
