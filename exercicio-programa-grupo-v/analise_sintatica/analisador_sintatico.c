/* Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
 * Analisador sintático preditivo LL(1) para a linguagem LCC-2026-2.
 *
 * Modificações em relação à CC-2026-2 original:
 * 1. IFSTAT exige bloco delimitado por chaves ({ STATELIST }) no ramo if, e ELSEPART aceita
 *    { STATELIST } ou outro IFSTAT (else if), eliminando o conflito de dangling else em LL(1)
 *    sem introduzir novos terminais.
 * 2. PARAMLIST e PARAMLISTCALL não permitem vírgula final pendente (ex.: def f(int a,)).
 */

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "../comum.h"
#include "analisador_sintatico.h"
#include "gramatica.h"

#define EPSILON "ε"
#define FIM "$"

static int eh_espaco(char c) {
    return c == ' ' || c == '\t' || c == '\n' || c == '\r' || c == '\v' || c == '\f';
}

static char *aparar(const char *s) {
    size_t inicio = 0;
    size_t fim = strlen(s);
    while (inicio < fim && eh_espaco(s[inicio])) inicio++;
    while (fim > inicio && eh_espaco(s[fim - 1])) fim--;
    return duplicar_string(s + inicio, fim - inicio);
}

static char **dividir_linhas(const char *texto, int *quantidade_saida) {
    int capacidade = 64;
    int quantidade = 0;
    char **linhas = malloc((size_t)capacidade * sizeof(char *));

    const char *inicio = texto;
    for (const char *p = texto; ; p++) {
        if (*p == '\n' || *p == '\0') {
            linhas = array_crescer(linhas, &capacidade, quantidade, sizeof(char *));
            linhas[quantidade++] = duplicar_string(inicio, (size_t)(p - inicio));
            if (*p == '\0') break;
            inicio = p + 1;
        }
    }
    *quantidade_saida = quantidade;
    return linhas;
}

static char **dividir_por(const char *s, const char *sep, int *quantidade_saida) {
    int capacidade = 8;
    int quantidade = 0;
    char **partes = malloc((size_t)capacidade * sizeof(char *));
    size_t tamanho_sep = strlen(sep);

    const char *inicio = s;
    const char *p = s;
    while (1) {
        const char *achado = strstr(p, sep);
        if (achado == NULL) {
            partes = array_crescer(partes, &capacidade, quantidade, sizeof(char *));
            partes[quantidade++] = duplicar_string(inicio, (size_t)(s + strlen(s) - inicio));
            break;
        }
        partes = array_crescer(partes, &capacidade, quantidade, sizeof(char *));
        partes[quantidade++] = duplicar_string(inicio, (size_t)(achado - inicio));
        p = achado + tamanho_sep;
        inicio = p;
    }
    *quantidade_saida = quantidade;
    return partes;
}

static char **dividir_espacos(const char *s, int *quantidade_saida) {
    int capacidade = 8;
    int quantidade = 0;
    char **partes = malloc((size_t)capacidade * sizeof(char *));

    const char *p = s;
    while (*p != '\0') {
        while (*p != '\0' && eh_espaco(*p)) p++;
        if (*p == '\0') break;
        const char *inicio = p;
        while (*p != '\0' && !eh_espaco(*p)) p++;
        partes = array_crescer(partes, &capacidade, quantidade, sizeof(char *));
        partes[quantidade++] = duplicar_string(inicio, (size_t)(p - inicio));
    }
    *quantidade_saida = quantidade;
    return partes;
}

static void destruir_array_strings(char **array, int quantidade) {
    for (int i = 0; i < quantidade; i++) free(array[i]);
    free(array);
}

static void carregar_gramatica(Analisador *a) {
    int quantidade_linhas;
    char **linhas = dividir_linhas(GRAMATICA_TEXTO, &quantidade_linhas);

    int capacidade = 16;
    int quantidade = 0;
    Producao *producoes = malloc((size_t)capacidade * sizeof(Producao));

    for (int i = 0; i < quantidade_linhas; i++) {
        char *linha = aparar(linhas[i]);
        if (linha[0] == '\0' || linha[0] == '#') {
            free(linha);
            continue;
        }

        int quantidade_lados;
        char **lados = dividir_por(linha, "->", &quantidade_lados);
        char *nome = aparar(lados[0]);

        int quantidade_alts_texto;
        char **alts_texto = dividir_por(lados[1], " | ", &quantidade_alts_texto);

        Alternativa *alternativas = malloc((size_t)quantidade_alts_texto * sizeof(Alternativa));
        for (int k = 0; k < quantidade_alts_texto; k++) {
            char *alt_aparada = aparar(alts_texto[k]);
            int quantidade_simbolos;
            char **simbolos = dividir_espacos(alt_aparada, &quantidade_simbolos);
            if (quantidade_simbolos == 1 && strcmp(simbolos[0], EPSILON) == 0) {
                destruir_array_strings(simbolos, quantidade_simbolos);
                alternativas[k].simbolos = NULL;
                alternativas[k].quantidade = 0;
            } else {
                alternativas[k].simbolos = simbolos;
                alternativas[k].quantidade = quantidade_simbolos;
            }
            free(alt_aparada);
        }

        producoes = array_crescer(producoes, &capacidade, quantidade, sizeof(Producao));
        producoes[quantidade].nome = nome;
        producoes[quantidade].alternativas = alternativas;
        producoes[quantidade].quantidade_alternativas = quantidade_alts_texto;
        quantidade++;

        destruir_array_strings(alts_texto, quantidade_alts_texto);
        destruir_array_strings(lados, quantidade_lados);
        free(linha);
    }

    destruir_array_strings(linhas, quantidade_linhas);

    a->producoes = producoes;
    a->quantidade = quantidade;
}

static int indice_nao_terminal(const Analisador *a, const char *simbolo) {
    if (simbolo[0] < 'A' || simbolo[0] > 'Z') {
        return -1;
    }
    for (int i = 0; i < a->quantidade; i++) {
        if (strcmp(a->producoes[i].nome, simbolo) == 0) {
            return i;
        }
    }
    return -1;
}

static void conjunto_inicializar(ConjuntoStr *c) {
    c->itens = NULL;
    c->quantidade = 0;
    c->capacidade = 0;
}

static int conjunto_contem(const ConjuntoStr *c, const char *valor) {
    for (int i = 0; i < c->quantidade; i++) {
        if (strcmp(c->itens[i], valor) == 0) return 1;
    }
    return 0;
}

/* Guarda o mesmo ponteiro recebido, sem duplicar o conteúdo. */
static int conjunto_adicionar(ConjuntoStr *c, const char *valor) {
    if (conjunto_contem(c, valor)) return 0;
    c->itens = array_crescer(c->itens, &c->capacidade, c->quantidade, sizeof(char *));
    c->itens[c->quantidade++] = (char *)valor;
    return 1;
}

static int conjunto_unir(ConjuntoStr *destino, const ConjuntoStr *origem) {
    int mudou = 0;
    for (int i = 0; i < origem->quantidade; i++) {
        if (conjunto_adicionar(destino, origem->itens[i])) mudou = 1;
    }
    return mudou;
}

static int conjunto_eh_subconjunto(const ConjuntoStr *a, const ConjuntoStr *b) {
    for (int i = 0; i < a->quantidade; i++) {
        if (!conjunto_contem(b, a->itens[i])) return 0;
    }
    return 1;
}

static void conjunto_intersecao(const ConjuntoStr *a, const ConjuntoStr *b, ConjuntoStr *saida) {
    conjunto_inicializar(saida);
    for (int i = 0; i < a->quantidade; i++) {
        if (conjunto_contem(b, a->itens[i])) {
            conjunto_adicionar(saida, a->itens[i]);
        }
    }
}

static void conjunto_destruir(ConjuntoStr *c) {
    free(c->itens);
    c->itens = NULL;
    c->quantidade = 0;
    c->capacidade = 0;
}

/* FIRST de uma forma sentencial; contém EPSILON se toda a sequência anula. */
static ConjuntoStr first_de_sequencia(char **sequencia, int quantidade, const Analisador *a) {
    ConjuntoStr resultado;
    conjunto_inicializar(&resultado);

    for (int k = 0; k < quantidade; k++) {
        char *simbolo = sequencia[k];
        int idx = indice_nao_terminal(a, simbolo);
        if (idx == -1) {
            conjunto_adicionar(&resultado, simbolo);
            return resultado;
        }
        for (int m = 0; m < a->first[idx].quantidade; m++) {
            if (strcmp(a->first[idx].itens[m], EPSILON) != 0) {
                conjunto_adicionar(&resultado, a->first[idx].itens[m]);
            }
        }
        if (!conjunto_contem(&a->first[idx], EPSILON)) {
            return resultado;
        }
    }
    conjunto_adicionar(&resultado, EPSILON);
    return resultado;
}

static void calcular_first(Analisador *a) {
    a->first = malloc((size_t)a->quantidade * sizeof(ConjuntoStr));
    for (int i = 0; i < a->quantidade; i++) conjunto_inicializar(&a->first[i]);

    int mudou = 1;
    while (mudou) {
        mudou = 0;
        for (int nt = 0; nt < a->quantidade; nt++) {
            Producao *p = &a->producoes[nt];
            for (int alt = 0; alt < p->quantidade_alternativas; alt++) {
                ConjuntoStr novos = first_de_sequencia(
                    p->alternativas[alt].simbolos, p->alternativas[alt].quantidade, a);
                if (!conjunto_eh_subconjunto(&novos, &a->first[nt])) {
                    conjunto_unir(&a->first[nt], &novos);
                    mudou = 1;
                }
                conjunto_destruir(&novos);
            }
        }
    }
}

static void calcular_follow(Analisador *a, const char *inicial) {
    a->follow = malloc((size_t)a->quantidade * sizeof(ConjuntoStr));
    for (int i = 0; i < a->quantidade; i++) conjunto_inicializar(&a->follow[i]);

    int idx_inicial = indice_nao_terminal(a, inicial);
    conjunto_adicionar(&a->follow[idx_inicial], FIM);

    int mudou = 1;
    while (mudou) {
        mudou = 0;
        for (int nt = 0; nt < a->quantidade; nt++) {
            Producao *p = &a->producoes[nt];
            for (int alt = 0; alt < p->quantidade_alternativas; alt++) {
                Alternativa *alternativa = &p->alternativas[alt];
                for (int i = 0; i < alternativa->quantidade; i++) {
                    char *simbolo = alternativa->simbolos[i];
                    int idx_simbolo = indice_nao_terminal(a, simbolo);
                    if (idx_simbolo == -1) continue;

                    ConjuntoStr beta = first_de_sequencia(
                        alternativa->simbolos + i + 1, alternativa->quantidade - (i + 1), a);

                    ConjuntoStr novos;
                    conjunto_inicializar(&novos);
                    for (int k = 0; k < beta.quantidade; k++) {
                        if (strcmp(beta.itens[k], EPSILON) != 0) {
                            conjunto_adicionar(&novos, beta.itens[k]);
                        }
                    }
                    if (conjunto_contem(&beta, EPSILON)) {
                        conjunto_unir(&novos, &a->follow[nt]);
                    }
                    if (!conjunto_eh_subconjunto(&novos, &a->follow[idx_simbolo])) {
                        conjunto_unir(&a->follow[idx_simbolo], &novos);
                        mudou = 1;
                    }
                    conjunto_destruir(&beta);
                    conjunto_destruir(&novos);
                }
            }
        }
    }
}

static uint32_t hash_par(const char *nao_terminal, const char *terminal) {
    uint32_t h = 2166136261u;
    for (const unsigned char *p = (const unsigned char *)nao_terminal; *p != '\0'; p++) {
        h = (h ^ *p) * 16777619u;
    }
    h = (h ^ 0xffu) * 16777619u;
    for (const unsigned char *p = (const unsigned char *)terminal; *p != '\0'; p++) {
        h = (h ^ *p) * 16777619u;
    }
    return h;
}

static void construir_tabela(Analisador *a) {
    int capacidade = 64;
    int quantidade = 0;
    EntradaTabela *tabela = malloc((size_t)capacidade * sizeof(EntradaTabela));

    for (int nt = 0; nt < a->quantidade; nt++) {
        Producao *p = &a->producoes[nt];
        for (int alt = 0; alt < p->quantidade_alternativas; alt++) {
            Alternativa *alternativa = &p->alternativas[alt];
            ConjuntoStr primeiros = first_de_sequencia(
                alternativa->simbolos, alternativa->quantidade, a);

            ConjuntoStr terminais;
            conjunto_inicializar(&terminais);
            int tem_epsilon = 0;
            for (int k = 0; k < primeiros.quantidade; k++) {
                if (strcmp(primeiros.itens[k], EPSILON) == 0) {
                    tem_epsilon = 1;
                } else {
                    conjunto_adicionar(&terminais, primeiros.itens[k]);
                }
            }
            if (tem_epsilon) {
                conjunto_unir(&terminais, &a->follow[nt]);
            }

            for (int k = 0; k < terminais.quantidade; k++) {
                const char *t = terminais.itens[k];
                for (int m = 0; m < quantidade; m++) {
                    if (strcmp(tabela[m].nao_terminal, p->nome) == 0 &&
                        strcmp(tabela[m].terminal, t) == 0) {
                        fprintf(stderr, "Gramática não é LL(1): colisão em M[%s, %s]\n", p->nome, t);
                        exit(1);
                    }
                }
                tabela = array_crescer(tabela, &capacidade, quantidade, sizeof(EntradaTabela));
                tabela[quantidade].nao_terminal = p->nome;
                tabela[quantidade].terminal = (char *)t;
                tabela[quantidade].producao = alternativa;
                quantidade++;
            }
            conjunto_destruir(&primeiros);
            conjunto_destruir(&terminais);
        }
    }

    int cap_hash = 256;
    while (cap_hash < quantidade * 4) {
        cap_hash *= 2;
    }
    EntradaTabela *hash_tabela = malloc((size_t)cap_hash * sizeof(EntradaTabela));
    for (int i = 0; i < cap_hash; i++) {
        hash_tabela[i].nao_terminal = NULL;
        hash_tabela[i].terminal = NULL;
        hash_tabela[i].producao = NULL;
    }
    uint32_t mascara = (uint32_t)(cap_hash - 1);
    for (int i = 0; i < quantidade; i++) {
        uint32_t slot = hash_par(tabela[i].nao_terminal, tabela[i].terminal) & mascara;
        while (hash_tabela[slot].nao_terminal != NULL) {
            slot = (slot + 1u) & mascara;
        }
        hash_tabela[slot] = tabela[i];
    }

    a->tabela = tabela;
    a->quantidade_tabela = quantidade;
    a->hash_tabela = hash_tabela;
    a->capacidade_hash = cap_hash;
}

static Alternativa *buscar_tabela(const Analisador *a, const char *nao_terminal, const char *terminal) {
    uint32_t mascara = (uint32_t)(a->capacidade_hash - 1);
    uint32_t slot = hash_par(nao_terminal, terminal) & mascara;
    while (a->hash_tabela[slot].nao_terminal != NULL) {
        if (strcmp(a->hash_tabela[slot].nao_terminal, nao_terminal) == 0 &&
            strcmp(a->hash_tabela[slot].terminal, terminal) == 0) {
            return a->hash_tabela[slot].producao;
        }
        slot = (slot + 1u) & mascara;
    }
    return NULL;
}

static void adicionar_violacao(Violacao **violacoes, int *quantidade, int *capacidade,
                                const char *nao_terminal, int condicao, int i, int j,
                                const ConjuntoStr *comum) {
    *violacoes = array_crescer(*violacoes, capacidade, *quantidade, sizeof(Violacao));
    Violacao *v = &(*violacoes)[(*quantidade)++];
    v->nao_terminal = (char *)nao_terminal;
    v->condicao = condicao;
    v->i = i;
    v->j = j;
    v->comum = *comum;
}

/* Para cada A -> a1 | a2 | ... exige:
 * (1) FIRST(ai) ∩ FIRST(aj) = ∅ para i != j;
 * (2) se ε ∈ FIRST(ai), então FIRST(aj) ∩ FOLLOW(A) = ∅ para j != i. */
static void verificar_teorema_ll1(Analisador *a) {
    int capacidade = 0;
    int quantidade = 0;
    Violacao *violacoes = NULL;

    for (int nt = 0; nt < a->quantidade; nt++) {
        Producao *p = &a->producoes[nt];
        int n = p->quantidade_alternativas;
        ConjuntoStr *primeiros = malloc((size_t)n * sizeof(ConjuntoStr));
        for (int alt = 0; alt < n; alt++) {
            primeiros[alt] = first_de_sequencia(
                p->alternativas[alt].simbolos, p->alternativas[alt].quantidade, a);
        }

        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) {
                if (i < j) {
                    ConjuntoStr comum;
                    conjunto_intersecao(&primeiros[i], &primeiros[j], &comum);
                    if (comum.quantidade > 0) {
                        adicionar_violacao(&violacoes, &quantidade, &capacidade, p->nome, 1, i, j, &comum);
                    } else {
                        conjunto_destruir(&comum);
                    }
                }
                if (i != j && conjunto_contem(&primeiros[i], EPSILON)) {
                    ConjuntoStr comum;
                    conjunto_intersecao(&primeiros[j], &a->follow[nt], &comum);
                    if (comum.quantidade > 0) {
                        adicionar_violacao(&violacoes, &quantidade, &capacidade, p->nome, 2, i, j, &comum);
                    } else {
                        conjunto_destruir(&comum);
                    }
                }
            }
        }

        for (int alt = 0; alt < n; alt++) conjunto_destruir(&primeiros[alt]);
        free(primeiros);
    }

    a->violacoes = violacoes;
    a->quantidade_violacoes = quantidade;
}

void analisador_criar(Analisador *a) {
    carregar_gramatica(a);
    calcular_first(a);
    calcular_follow(a, SIMBOLO_INICIAL);
    verificar_teorema_ll1(a); /* sempre executado — não é opcional */
    construir_tabela(a);
}

static char *juntar_com_espaco(char **lista, int quantidade) {
    size_t tamanho = 1; /* '\0' final */
    for (int i = 0; i < quantidade; i++) {
        tamanho += strlen(lista[i]) + (i > 0 ? 1 : 0);
    }
    char *resultado = malloc(tamanho);
    resultado[0] = '\0';
    for (int i = 0; i < quantidade; i++) {
        if (i > 0) strcat(resultado, " ");
        strcat(resultado, lista[i]);
    }
    return resultado;
}

static char **extrair_resto_pilha(char **pilha, int topo_idx, int *quantidade_saida) {
    char **resto = malloc((size_t)topo_idx * sizeof(char *));
    int quantidade = 0;
    for (int i = topo_idx - 1; i >= 0; i--) {
        if (strcmp(pilha[i], FIM) != 0) {
            resto[quantidade++] = pilha[i];
        }
    }
    *quantidade_saida = quantidade;
    return resto;
}

static char *montar_forma_sentencial(TokenAdaptado *tokens, int pos, char **resto, int quantidade_resto) {
    char **terminais_consumidos = malloc((size_t)pos * sizeof(char *));
    for (int i = 0; i < pos; i++) {
        terminais_consumidos[i] = tokens[i].terminal;
    }
    char *prefixo = juntar_com_espaco(terminais_consumidos, pos);
    free(terminais_consumidos);

    char *resto_str = juntar_com_espaco(resto, quantidade_resto);

    size_t tamanho_bruto = strlen(prefixo) + 1 + strlen(resto_str) + 1;
    char *bruto = malloc(tamanho_bruto);
    snprintf(bruto, tamanho_bruto, "%s %s", prefixo, resto_str);
    char *alfa = aparar(bruto);
    free(bruto);
    free(prefixo);
    free(resto_str);
    return alfa;
}

static const char *achar_nt_mais_esquerda(const Analisador *a, char **resto, int quantidade_resto,
                                           const char *forcado) {
    if (forcado != NULL) {
        return forcado;
    }
    for (int i = 0; i < quantidade_resto; i++) {
        if (indice_nao_terminal(a, resto[i]) != -1) {
            return resto[i];
        }
    }
    return "(nenhum)";
}

/* Monta a mensagem de erro: forma sentencial α, não-terminal mais à esquerda
 * e token atual. */
static char *montar_erro(const Analisador *a, TokenAdaptado *tokens, int pos,
                          char **pilha, int topo_idx,
                          const char *tipo, const char *lexema, int linha, int coluna,
                          const char *motivo, const char *nt_esquerda_forcado) {
    int quantidade_resto;
    char **resto = extrair_resto_pilha(pilha, topo_idx, &quantidade_resto);

    char *alfa = montar_forma_sentencial(tokens, pos, resto, quantidade_resto);
    const char *nt_esquerda = achar_nt_mais_esquerda(a, resto, quantidade_resto, nt_esquerda_forcado);
    free(resto);

    size_t capacidade_mensagem = strlen(alfa) + strlen(nt_esquerda) + strlen(tipo) +
                                  strlen(lexema) + strlen(motivo) + 512;
    char *mensagem = malloc(capacidade_mensagem);
    snprintf(mensagem, capacidade_mensagem,
             "Erro sintático na linha %d, coluna %d: %s.\n"
             "  forma sentencial α            : %s\n"
             "  não-terminal mais à esquerda  : %s\n"
             "  token da entrada              : %s ('%s')",
             linha, coluna, motivo, alfa, nt_esquerda, tipo, lexema);
    free(alfa);
    return mensagem;
}

int analisador_analisar(Analisador *a, TokenAdaptado *tokens, int n, char **mensagem_saida) {
    int ultima_linha = n > 0 ? tokens[n - 1].linha : 1;
    int ultima_coluna = n > 0 ? tokens[n - 1].coluna + (int)strlen(tokens[n - 1].lexema) : 1;

    int capacidade_pilha = 256;
    char **pilha = malloc((size_t)capacidade_pilha * sizeof(char *));
    int topo_idx = 0;
    pilha[topo_idx++] = (char *)FIM;
    pilha[topo_idx++] = (char *)SIMBOLO_INICIAL;

    int pos = 0;
    while (topo_idx > 0) {
        char *topo = pilha[topo_idx - 1];

        const char *tipo, *lexema;
        int linha, coluna;
        if (pos < n) {
            tipo = tokens[pos].terminal;
            lexema = tokens[pos].lexema;
            linha = tokens[pos].linha;
            coluna = tokens[pos].coluna;
        } else {
            tipo = FIM;
            lexema = FIM;
            linha = ultima_linha;
            coluna = ultima_coluna;
        }

        if (indice_nao_terminal(a, topo) == -1) {
            if (strcmp(topo, tipo) == 0) {
                topo_idx--;
                pos++;
                continue;
            }
            char motivo[512];
            snprintf(motivo, sizeof(motivo),
                     "a entrada M[%s, %s] da tabela de reconhecimento sintático está vazia (esperado '%s')",
                     topo, tipo, topo);
            *mensagem_saida = montar_erro(a, tokens, pos, pilha, topo_idx, tipo, lexema, linha, coluna,
                                           motivo, NULL);
            free(pilha);
            return 0;
        }

        Alternativa *producao = buscar_tabela(a, topo, tipo);
        if (producao == NULL) {
            char motivo[512];
            snprintf(motivo, sizeof(motivo),
                     "a entrada M[%s, %s] da tabela de reconhecimento sintático está vazia", topo, tipo);
            *mensagem_saida = montar_erro(a, tokens, pos, pilha, topo_idx, tipo, lexema, linha, coluna,
                                           motivo, topo);
            free(pilha);
            return 0;
        }

        topo_idx--;
        if (topo_idx + producao->quantidade > capacidade_pilha) {
            capacidade_pilha = (topo_idx + producao->quantidade) * 2;
            pilha = realloc(pilha, (size_t)capacidade_pilha * sizeof(char *));
        }
        for (int k = producao->quantidade - 1; k >= 0; k--) {
            pilha[topo_idx++] = producao->simbolos[k];
        }
    }

    free(pilha);
    *mensagem_saida = dup_str("Análise sintática concluída com sucesso: a entrada pertence a LCC-2026-2.");
    return 1;
}

static int cmp_strings(const void *a, const void *b) {
    const char *const *sa = a;
    const char *const *sb = b;
    return strcmp(*sa, *sb);
}

static void imprimir_conjunto_ordenado(const ConjuntoStr *c) {
    char **copia = malloc((size_t)c->quantidade * sizeof(char *));
    memcpy(copia, c->itens, (size_t)c->quantidade * sizeof(char *));
    qsort(copia, (size_t)c->quantidade, sizeof(char *), cmp_strings);
    for (int i = 0; i < c->quantidade; i++) {
        if (i > 0) printf(", ");
        printf("%s", copia[i]);
    }
    free(copia);
}

static void imprimir_alternativa(const Alternativa *alt) {
    if (alt->quantidade == 0) {
        printf("%s", EPSILON);
        return;
    }
    for (int i = 0; i < alt->quantidade; i++) {
        if (i > 0) printf(" ");
        printf("%s", alt->simbolos[i]);
    }
}

typedef struct {
    const char *nao_terminal;
    const char *terminal;
    const Alternativa *producao;
} ChaveTabelaOrdenada;

static int cmp_tabela(const void *a, const void *b) {
    const ChaveTabelaOrdenada *i = a;
    const ChaveTabelaOrdenada *j = b;
    int cmp = strcmp(i->nao_terminal, j->nao_terminal);
    if (cmp != 0) return cmp;
    return strcmp(i->terminal, j->terminal);
}

void analisador_imprimir_relatorio(Analisador *a) {
    printf("== Gramática LCC-2026-2 ==\n");
    for (int i = 0; i < a->quantidade; i++) {
        Producao *p = &a->producoes[i];
        printf("%s -> ", p->nome);
        for (int alt = 0; alt < p->quantidade_alternativas; alt++) {
            if (alt > 0) printf(" | ");
            imprimir_alternativa(&p->alternativas[alt]);
        }
        printf("\n");
    }

    printf("\n== FIRST ==\n");
    for (int i = 0; i < a->quantidade; i++) {
        printf("FIRST(%s) = {", a->producoes[i].nome);
        imprimir_conjunto_ordenado(&a->first[i]);
        printf("}\n");
    }

    printf("\n== FOLLOW ==\n");
    for (int i = 0; i < a->quantidade; i++) {
        printf("FOLLOW(%s) = {", a->producoes[i].nome);
        imprimir_conjunto_ordenado(&a->follow[i]);
        printf("}\n");
    }

    printf("\n== Verificação LL(1) pelo teorema ==\n");
    printf("Condição 1: FIRST(ai) ∩ FIRST(aj) = ∅ para alternativas distintas de A.\n");
    printf("Condição 2: se ε ∈ FIRST(ai), então FIRST(aj) ∩ FOLLOW(A) = ∅ para j != i.\n");

    int com_alternativas = 0;
    for (int i = 0; i < a->quantidade; i++) {
        if (a->producoes[i].quantidade_alternativas > 1) com_alternativas++;
    }
    printf("Não-terminais com mais de uma alternativa verificados: %d\n", com_alternativas);

    if (a->quantidade_violacoes == 0) {
        printf("Nenhuma violação: a gramática é LL(1) e a tabela não possui colisões.\n");
    }
    for (int i = 0; i < a->quantidade_violacoes; i++) {
        Violacao *v = &a->violacoes[i];
        Producao *p = &a->producoes[indice_nao_terminal(a, v->nao_terminal)];
        printf("VIOLAÇÃO da condição %d em %s: '", v->condicao, v->nao_terminal);
        imprimir_alternativa(&p->alternativas[v->i]);
        printf("' x '");
        imprimir_alternativa(&p->alternativas[v->j]);
        printf("' compartilham {");
        imprimir_conjunto_ordenado(&v->comum);
        printf("}\n");
    }

    printf("\n== Tabela de reconhecimento sintático (%d entradas) ==\n", a->quantidade_tabela);
    ChaveTabelaOrdenada *ordenada = malloc((size_t)a->quantidade_tabela * sizeof(ChaveTabelaOrdenada));
    for (int i = 0; i < a->quantidade_tabela; i++) {
        ordenada[i].nao_terminal = a->tabela[i].nao_terminal;
        ordenada[i].terminal = a->tabela[i].terminal;
        ordenada[i].producao = a->tabela[i].producao;
    }
    qsort(ordenada, (size_t)a->quantidade_tabela, sizeof(ChaveTabelaOrdenada), cmp_tabela);
    for (int i = 0; i < a->quantidade_tabela; i++) {
        printf("M[%s, %s] = %s -> ", ordenada[i].nao_terminal, ordenada[i].terminal, ordenada[i].nao_terminal);
        imprimir_alternativa(ordenada[i].producao);
        printf("\n");
    }
    free(ordenada);
}

void analisador_destruir(Analisador *a) {
    for (int i = 0; i < a->quantidade; i++) {
        Producao *p = &a->producoes[i];
        for (int alt = 0; alt < p->quantidade_alternativas; alt++) {
            destruir_array_strings(p->alternativas[alt].simbolos, p->alternativas[alt].quantidade);
        }
        free(p->alternativas);
        free(p->nome);
    }
    free(a->producoes);

    for (int i = 0; i < a->quantidade; i++) conjunto_destruir(&a->first[i]);
    free(a->first);
    for (int i = 0; i < a->quantidade; i++) conjunto_destruir(&a->follow[i]);
    free(a->follow);

    for (int i = 0; i < a->quantidade_violacoes; i++) conjunto_destruir(&a->violacoes[i].comum);
    free(a->violacoes);

    free(a->hash_tabela);
    free(a->tabela);
}
