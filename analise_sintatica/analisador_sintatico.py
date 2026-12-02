# Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
# Analisador sintático preditivo LL(1) para a linguagem LCC-2026-2.
#
# Modificações em relação à CC-2026-2 original (ver gramatica.py):
# 1. IFSTAT exige bloco { STATELIST } no ramo if, e ELSEPART aceita { STATELIST } ou
#    outro IFSTAT (else if), eliminando a ambiguidade do dangling else para manter a
#    gramática estritamente LL(1) sem novos terminais.
# 2. PARAMLIST e PARAMLISTCALL não aceitam vírgula final pendente.

import sys

from gramatica import GRAMATICA_TEXTO, SIMBOLO_INICIAL

EPSILON = "ε"
FIM = "$"


# Colisão na tabela de reconhecimento sintático (gramática não é LL(1)).
class ErroGramatica(Exception):
    pass


def carregar_gramatica(texto):
    # producoes[A] = lista de alternativas (tuplas de símbolos).
    producoes = {}
    for linha in texto.splitlines():
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        esquerda, direita = linha.split("->")
        nt = esquerda.strip()
        alternativas = []
        for alt in direita.split(" | "):
            simbolos = tuple(alt.split())
            alternativas.append(() if simbolos == (EPSILON,) else simbolos)
        producoes[nt] = alternativas
    return producoes, set(producoes)

# FIRST e FOLLOW
def first_de_sequencia(sequencia, first, nao_terminais):
    # Contém EPSILON se a sequência inteira anula.
    resultado = set()
    for simbolo in sequencia:
        if simbolo not in nao_terminais:
            resultado.add(simbolo)
            return resultado
        resultado |= first[simbolo] - {EPSILON}
        if EPSILON not in first[simbolo]:
            return resultado
    resultado.add(EPSILON)
    return resultado

def calcular_first(producoes, nao_terminais):
    first = {nt: set() for nt in nao_terminais}
    mudou = True
    while mudou:
        mudou = False
        for nt, alternativas in producoes.items():
            for alt in alternativas:
                novos = first_de_sequencia(alt, first, nao_terminais)
                if not novos <= first[nt]:
                    first[nt] |= novos
                    mudou = True
    return first


def calcular_follow(producoes, nao_terminais, first, inicial):
    follow = {nt: set() for nt in nao_terminais}
    follow[inicial].add(FIM)
    mudou = True
    while mudou:
        mudou = False
        for nt, alternativas in producoes.items():
            for alt in alternativas:
                for i, simbolo in enumerate(alt):
                    if simbolo not in nao_terminais:
                        continue
                    beta = first_de_sequencia(alt[i + 1:], first, nao_terminais)
                    novos = beta - {EPSILON}
                    if EPSILON in beta:
                        novos |= follow[nt]
                    if not novos <= follow[simbolo]:
                        follow[simbolo] |= novos
                        mudou = True
    return follow

# Tabela de reconhecimento sintático: tabela[(A, a)] = produção.
def construir_tabela(producoes, nao_terminais, first, follow):
    tabela = {}
    for nt, alternativas in producoes.items():
        for alt in alternativas:
            primeiros = first_de_sequencia(alt, first, nao_terminais)
            terminais = primeiros - {EPSILON}
            if EPSILON in primeiros:
                terminais |= follow[nt]
            for t in terminais:
                chave = (nt, t)
                if chave in tabela:
                    raise ErroGramatica(
                        f"Gramática não é LL(1): colisão em M[{nt}, {t}]"
                    )
                tabela[chave] = alt
    return tabela


# Teorema LL(1): (1) FIRST(ai) ∩ FIRST(aj) = ∅ para i != j;
# (2) se ε ∈ FIRST(ai), então FIRST(aj) ∩ FOLLOW(A) = ∅ para j != i.
def verificar_teorema_ll1(producoes, nao_terminais, first, follow):
    violacoes = []
    for nt, alternativas in producoes.items():
        primeiros = [first_de_sequencia(a, first, nao_terminais) for a in alternativas]
        for i in range(len(alternativas)):
            for j in range(len(alternativas)):
                if i < j:
                    comum = primeiros[i] & primeiros[j]
                    if comum:
                        violacoes.append((nt, 1, i, j, comum))
                if i != j and EPSILON in primeiros[i]:
                    comum = primeiros[j] & follow[nt]
                    if comum:
                        violacoes.append((nt, 2, i, j, comum))
    return violacoes


# Analisador sintático: constrói FIRST, FOLLOW e a tabela uma única vez.
class Analisador:
    def __init__(self):
        self.producoes, self.nao_terminais = carregar_gramatica(GRAMATICA_TEXTO)
        self.first = calcular_first(self.producoes, self.nao_terminais)
        self.follow = calcular_follow(
            self.producoes, self.nao_terminais, self.first, SIMBOLO_INICIAL
        )
        self.violacoes_ll1 = verificar_teorema_ll1(
            self.producoes, self.nao_terminais, self.first, self.follow
        )
        self.tabela = construir_tabela(
            self.producoes, self.nao_terminais, self.first, self.follow
        )
        # Cópia da tabela com cada produção já revertida, para empilhar direto
        # em analisar() sem repetir reversed(produção) a cada derivação.
        # self.tabela continua na ordem natural (usada por imprimir_relatorio).
        self._tabela_revertida = {
            chave: tuple(reversed(producao)) for chave, producao in self.tabela.items()
        }

    def analisar(self, tokens):
        tabela = self._tabela_revertida
        nao_terminais = self.nao_terminais
        n = len(tokens)
        if n:
            ultima_linha = tokens[-1][2]
            ultima_coluna = tokens[-1][3] + len(tokens[-1][1])
        else:
            ultima_linha, ultima_coluna = 1, 1

        pilha = [FIM, SIMBOLO_INICIAL]
        pos = 0
        while pilha:
            topo = pilha[-1]
            if pos < n:
                tipo, lexema, linha, coluna = tokens[pos]
            else:
                tipo, lexema, linha, coluna = FIM, FIM, ultima_linha, ultima_coluna

            if topo not in nao_terminais:
                if topo == tipo:
                    pilha.pop()
                    pos += 1
                    continue
                return False, self._erro(
                    tokens, pos, pilha, tipo, lexema, linha, coluna,
                    f"a entrada M[{topo}, {tipo}] da tabela de reconhecimento sintático "
                    f"está vazia (esperado '{topo}')",
                    None,
                )

            producao = tabela.get((topo, tipo))
            if producao is None:
                return False, self._erro(
                    tokens, pos, pilha, tipo, lexema, linha, coluna,
                    f"a entrada M[{topo}, {tipo}] da tabela de reconhecimento sintático está vazia",
                    topo,
                )
            pilha.pop()
            pilha.extend(producao)

        return True, "Análise sintática concluída com sucesso: a entrada pertence a LCC-2026-2."

    # Monta a mensagem: forma sentencial α, não-terminal mais à esquerda e token.
    def _erro(self, tokens, pos, pilha, tipo, lexema, linha, coluna, motivo, nt_esquerda):
        prefixo = " ".join(t[0] for t in tokens[:pos])
        resto = [s for s in reversed(pilha) if s != FIM]
        alfa = (prefixo + " " + " ".join(resto)).strip()
        if nt_esquerda is None:
            nt_esquerda = next((s for s in resto if s in self.nao_terminais), "(nenhum)")
        return (
            f"Erro sintático na linha {linha}, coluna {coluna}: {motivo}.\n"
            f"  forma sentencial α            : {alfa}\n"
            f"  não-terminal mais à esquerda  : {nt_esquerda}\n"
            f"  token da entrada              : {tipo} ('{lexema}')"
        )


# Relatório da gramática (FIRST, FOLLOW, verificação LL(1), tabela)
def imprimir_relatorio(analisador):
    ordem = list(analisador.producoes)
    print("== Gramática LCC-2026-2 ==")
    for nt in ordem:
        alts = " | ".join(" ".join(a) if a else EPSILON for a in analisador.producoes[nt])
        print(f"{nt} -> {alts}")
    print("\n== FIRST ==")
    for nt in ordem:
        print(f"FIRST({nt}) = {{{', '.join(sorted(analisador.first[nt]))}}}")
    print("\n== FOLLOW ==")
    for nt in ordem:
        print(f"FOLLOW({nt}) = {{{', '.join(sorted(analisador.follow[nt]))}}}")
    print("\n== Verificação LL(1) pelo teorema ==")
    print("Condição 1: FIRST(ai) ∩ FIRST(aj) = ∅ para alternativas distintas de A.")
    print("Condição 2: se ε ∈ FIRST(ai), então FIRST(aj) ∩ FOLLOW(A) = ∅ para j != i.")
    com_alternativas = sum(1 for a in analisador.producoes.values() if len(a) > 1)
    print(f"Não-terminais com mais de uma alternativa verificados: {com_alternativas}")
    violacoes_ll1 = analisador.violacoes_ll1
    if not violacoes_ll1:
        print("Nenhuma violação: a gramática é LL(1) e a tabela não possui colisões.")
    for nt, cond, i, j, comum in violacoes_ll1:
        alts = analisador.producoes[nt]
        fi = " ".join(alts[i]) or EPSILON
        fj = " ".join(alts[j]) or EPSILON
        print(f"VIOLAÇÃO da condição {cond} em {nt}: '{fi}' x '{fj}' compartilham {{{', '.join(sorted(comum))}}}")
    print(f"\n== Tabela de reconhecimento sintático ({len(analisador.tabela)} entradas) ==")
    for (nt, t) in sorted(analisador.tabela):
        alt = " ".join(analisador.tabela[(nt, t)]) or EPSILON
        print(f"M[{nt}, {t}] = {nt} -> {alt}")


if __name__ == "__main__":
    if "--relatorio" in sys.argv:
        imprimir_relatorio(Analisador())
    else:
        print("Uso: python3 analisador_sintatico.py --relatorio")
