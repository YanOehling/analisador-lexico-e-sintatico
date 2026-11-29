# Grupo V — Gabriel Pessi, Vitor Schweitzer, Yan Oehling
# Analisador sintático preditivo (LL(1)) para a linguagem LCC-2026-2.
#
# Observações sobre a gramática (ver gramatica.py):
# - Os terminais não-triviais são escritos como int_constant, float_constant e
#   string_constant (equivalentes a int constant, float constant e string constant
#   do enunciado).
# - Dangling else: a regra IFSTAT -> if ( EXPRESSION ) STATEMENT (else STATEMENT)?
#   da gramática original é ambígua. O conflito resultante em M[ELSEPART, else]
#   é resolvido associando o else ao if mais próximo (mesma convenção de C/Java),
#   isto é, M[ELSEPART, else] = ELSEPART -> else STATEMENT. Esta é a única
#   colisão da tabela (CONFLITOS_PERMITIDOS); a linguagem aceita não foi alterada.
import sys

from gramatica import GRAMATICA_TEXTO, SIMBOLO_INICIAL

EPSILON = "ε"
FIM = "$"
CONFLITOS_PERMITIDOS = {("ELSEPART", "else")}

class ErroGramatica(Exception):
    """A gramática não pôde ser tabelada (colisão além das permitidas)."""

def carregar_gramatica(texto):
    """Devolve (producoes, nao_terminais): producoes[A] = lista de alternativas (tuplas)."""
    producoes = {}
    for linha in texto.splitlines():
        linha = linha.strip()
        if not linha:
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
    """FIRST de uma forma sentencial; contém EPSILON se toda a sequência anula."""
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

# Tabela de reconhecimento sintático
def construir_tabela(producoes, nao_terminais, first, follow):
    """Devolve (tabela, conflitos): tabela[(A, a)] = produção (tupla de símbolos).

    Verifica o teorema LL(1): uma colisão em M[A, a] viola a condição de FIRST/FOLLOW.
    Colisões fora de CONFLITOS_PERMITIDOS geram ErroGramatica.
    """
    tabela = {}
    conflitos = []
    for nt, alternativas in producoes.items():
        for alt in alternativas:
            primeiros = first_de_sequencia(alt, first, nao_terminais)
            terminais = primeiros - {EPSILON}
            if EPSILON in primeiros:
                terminais |= follow[nt]
            for t in terminais:
                chave = (nt, t)
                if chave not in tabela:
                    tabela[chave] = alt
                    continue
                if chave not in CONFLITOS_PERMITIDOS:
                    raise ErroGramatica(
                        f"Gramática não é LL(1): colisão em M[{nt}, {t}]"
                    )
                conflitos.append((chave, tabela[chave], alt))
                if len(alt) > 0:  # prefere a produção não vazia (else casa com o if mais próximo)
                    tabela[chave] = alt
    return tabela, conflitos


# Teorema LL(1)
def verificar_teorema_ll1(producoes, nao_terminais, first, follow):
    """Para cada A -> a1 | a2 | ... exige:
       (1) FIRST(ai) ∩ FIRST(aj) = ∅ para i != j;
       (2) se ε ∈ FIRST(ai), então FIRST(aj) ∩ FOLLOW(A) = ∅ para j != i.
    Devolve a lista de violações (nt, condição, i, j, interseção)."""
    violacoes = []
    for nt, alternativas in producoes.items():
        primeiros = [first_de_sequencia(a, first, nao_terminais) for a in alternativas]
        for i in range(len(alternativas)):
            for j in range(len(alternativas)):
                if i < j:
                    comum = (primeiros[i] & primeiros[j]) - {EPSILON}
                    if comum:
                        violacoes.append((nt, 1, i, j, comum))
                if i != j and EPSILON in primeiros[i]:
                    comum = primeiros[j] & follow[nt]
                    if comum:
                        violacoes.append((nt, 2, i, j, comum))
    return violacoes


# 4. Analisador sintático
class Analisador:
    """Constrói FIRST, FOLLOW e a tabela uma única vez; analisa quantas entradas forem."""

    def __init__(self):
        self.producoes, self.nao_terminais = carregar_gramatica(GRAMATICA_TEXTO)
        self.first = calcular_first(self.producoes, self.nao_terminais)
        self.follow = calcular_follow(
            self.producoes, self.nao_terminais, self.first, SIMBOLO_INICIAL
        )
        self.violacoes_ll1 = verificar_teorema_ll1(
            self.producoes, self.nao_terminais, self.first, self.follow
        )
        self.tabela, self.conflitos = construir_tabela(
            self.producoes, self.nao_terminais, self.first, self.follow
        )

    def analisar(self, tokens):
        """Devolve (True, mensagem_de_sucesso) ou (False, mensagem_de_erro)."""
        tabela = self.tabela
        nao_terminais = self.nao_terminais
        n = len(tokens)
        ultima_linha, ultima_coluna = (tokens[-1][2], tokens[-1][3]) if n else (1, 1)

        pilha = [FIM, SIMBOLO_INICIAL]
        pos = 0
        while pilha:
            topo = pilha[-1]
            if pos < n:
                tipo, lexema, linha, coluna = tokens[pos]
            else:
                tipo, lexema, linha, coluna = FIM, FIM, ultima_linha, ultima_coluna

            if topo not in nao_terminais:
                if topo == tipo:  # terminal casa com o token da entrada
                    pilha.pop()
                    pos += 1
                    continue
                return False, self._erro(
                    tokens, pos, pilha, tipo, lexema, linha, coluna,
                    f"esperado '{topo}', mas veio '{tipo}'", None,
                )

            producao = tabela.get((topo, tipo))
            if producao is None:
                return False, self._erro(
                    tokens, pos, pilha, tipo, lexema, linha, coluna,
                    f"a entrada M[{topo}, {tipo}] da tabela de reconhecimento sintático está vazia",
                    topo,
                )
            pilha.pop()
            pilha.extend(reversed(producao))

        return True, "Análise sintática concluída com sucesso: a entrada pertence a LCC-2026-2."

    def _erro(self, tokens, pos, pilha, tipo, lexema, linha, coluna, motivo, nt_esquerda):
        """Monta a mensagem: forma sentencial α, não-terminal mais à esquerda e token."""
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
    if not analisador.violacoes_ll1:
        print("Nenhuma violação: a gramática é LL(1).")
    for nt, cond, i, j, comum in analisador.violacoes_ll1:
        alts = analisador.producoes[nt]
        fi = " ".join(alts[i]) or EPSILON
        fj = " ".join(alts[j]) or EPSILON
        print(f"VIOLAÇÃO da condição {cond} em {nt}: '{fi}' x '{fj}' compartilham {{{', '.join(sorted(comum))}}}")
    if not analisador.conflitos:
        print("Nenhuma colisão na tabela.")
    for (nt, t), a, b in analisador.conflitos:
        fa = " ".join(a) or EPSILON
        fb = " ".join(b) or EPSILON
        print(f"Colisão em M[{nt}, {t}]: '{fa}' x '{fb}' -> resolvida a favor da produção não vazia (else casa com o if mais próximo)")
    print(f"\n== Tabela de reconhecimento sintático ({len(analisador.tabela)} entradas) ==")
    for (nt, t) in sorted(analisador.tabela):
        alt = " ".join(analisador.tabela[(nt, t)]) or EPSILON
        print(f"M[{nt}, {t}] = {nt} -> {alt}")


if __name__ == "__main__":
    if "--relatorio" in sys.argv:
        imprimir_relatorio(Analisador())
    else:
        print("Uso: python3 analisador_sintatico.py --relatorio")