"""Capítulo 1: problemas de otimização."""
from itertools import permutations
from math import hypot, sqrt

from comum import principal, sorteio

X = [2, 0, 4, 5, 5, 7]
Y = [2, 5, 3, 0, 7, 3]
N = 6


def distancia(i, j):
    return hypot(X[i] - X[j], Y[i] - Y[j])


def comprimento(r):
    return sum(distancia(r[i], r[(i + 1) % N]) for i in range(N))


def texto(r):
    return " ".join(str(c + 1) for c in [*r, r[0]])


def viavel(r):
    """Verdadeiro se r passa uma vez por cada cidade."""
    return sorted(r) == list(range(N))


def programa1(rotas=("1 2 3 4 5 6", "1 3 4 6 5 2", "1 2 3 4 5 5")):
    """Confere e mede rotas."""
    for linha in rotas:
        r = [int(c) - 1 for c in linha.split()]
        if viavel(r):
            print(f"{texto(r)}: {comprimento(r):.3f}")
        else:
            print(f"{texto(r)}: nao e solucao")


def programa2():
    """Examina todos os roteiros de seis cidades."""
    # a cidade 1 fica na posição 0; r[1] < r[-1] descarta o inverso
    todas = [(0, *p) for p in permutations(range(1, N))
             if p[0] < p[-1]]
    custos = [comprimento(r) for r in todas]
    melhor = todas[custos.index(min(custos))]
    pior = todas[custos.index(max(custos))]
    print(f"roteiros: {len(todas)}")
    print(f"melhor:   {texto(melhor)}  {min(custos):.3f}")
    print(f"pior:     {texto(pior)}  {max(custos):.3f}")
    print(f"media:    {sum(custos) / len(custos):.3f}")


def tempo(s):
    """Escreve um tempo na maior unidade que cabe."""
    if s < 60:
        return f"{s:.3g} segundos"
    if s < 3600:
        return f"{s / 60:.3g} minutos"
    if s < 86400:
        return f"{s / 3600:.3g} horas"
    if s < 365.25 * 86400:
        return f"{s / 86400:.3g} dias"
    return f"{s / (365.25 * 86400):.3g} anos"


def programa3():
    """Quanto demora examinar tudo."""
    rotas = 1                    # com 3 cidades, 1 roteiro
    for n in range(4, 27):
        rotas *= n - 1           # (n-1)!/2 a partir de (n-2)!/2
        if n % 2 == 0:
            print(f"{n:2d} cidades  {float(rotas):9.3g} roteiros  "
                  f"{tempo(rotas / 1e8)}")


def programa4(n=20):
    """O ótimo por programação dinâmica."""
    pontos = []
    for _ in range(n):
        x = int(sorteio() * 100 + 0.5) / 10
        y = int(sorteio() * 100 + 0.5) / 10
        pontos.append((x, y))
    d = [[sqrt((a - e) ** 2 + (b - f) ** 2) for e, f in pontos]
         for a, b in pontos]
    m = n - 1
    # custo[s][j]: menor caminho que sai da última cidade, passa
    # pelas cidades do conjunto s e termina em j
    custo = [None] * (1 << m)
    for s in range(1, 1 << m):
        dentro = [j for j in range(m) if s >> j & 1]
        linha = {}
        for j in dentro:
            if s == 1 << j:
                linha[j] = d[m][j]
            else:
                antes = custo[s ^ (1 << j)]
                dj = d[j]
                linha[j] = min([c + dj[i] for i, c in antes.items()])
        custo[s] = linha
    melhor = min(c + d[j][m] for j, c in custo[-1].items())
    print(f"otimo de {n} cidades: {melhor:.3f}")


if __name__ == "__main__":
    principal([programa1, programa2, programa3, programa4])
