"""Capítulo 2: heurísticas e busca local."""
from math import sqrt

from comum import principal, sorteio


def distancias(x, y):
    n = len(x)
    return [[sqrt((x[i] - x[j]) ** 2 + (y[i] - y[j]) ** 2)
             for j in range(n)] for i in range(n)]


def sorteiacidades(n):
    """Matriz de distâncias de n cidades num quadrado de lado 10."""
    x, y = [], []
    for _ in range(n):
        x.append(int(sorteio() * 100 + 0.5) / 10)
        y.append(int(sorteio() * 100 + 0.5) / 10)
    return distancias(x, y)


def comprimento(d, r):
    c = 0.0
    for i in range(len(r) - 1):
        c += d[r[i]][r[i + 1]]
    return c + d[r[-1]][r[0]]    # a volta


def mostra(d, r):
    print("".join(f" {c + 1}" for c in r)
          + f":  {comprimento(d, r):.3f}")


def vizinhomaisproximo(d, inicio=0):
    r = [inicio]
    livres = [j for j in range(len(d)) if j != inicio]
    while livres:
        prox = min(livres, key=lambda j: d[r[-1]][j])
        r.append(prox)
        livres.remove(prox)
    return r


def doisopt(d, r):
    """Troca pares de arestas enquanto isso encurtar a rota.
    Altera r e devolve o número de trocas."""
    n = len(r)
    trocas = 0
    mudou = True
    while mudou:
        mudou = False
        for i in range(n - 1):
            for j in range(i + 2, n):
                a, b = r[i], r[i + 1]
                c, e = r[j], r[(j + 1) % n]
                if e != a and (d[a][c] + d[b][e]
                               < d[a][b] + d[c][e] - 1e-9):
                    r[i + 1:j + 1] = r[i + 1:j + 1][::-1]
                    trocas += 1
                    mudou = True
    return trocas


def rotaaoacaso(n):
    r = list(range(n))
    for i in range(n - 1, 0, -1):
        j = int(sorteio() * (i + 1))
        r[i], r[j] = r[j], r[i]
    return r


def perturba(s):
    """Corta s em quatro trechos A B C D e devolve A C B D."""
    while True:                  # três cortes diferentes
        p = [1 + int(sorteio() * (len(s) - 1)) for _ in range(3)]
        if len(set(p)) == 3:
            break
    p, q, u = sorted(p)
    return s[:p] + s[q:u] + s[p:q] + s[u:]


def programa1():
    """Vizinho mais próximo, a partir de cada cidade."""
    d = distancias([2, 0, 4, 5, 5, 7], [2, 5, 3, 0, 7, 3])
    for i in range(6):
        mostra(d, vizinhomaisproximo(d, i))


def programa2():
    """Vizinho mais próximo e 2-opt em 20 cidades."""
    d = sorteiacidades(20)
    r = vizinhomaisproximo(d)
    print("antes:")
    mostra(d, r)
    print(f"trocas: {doisopt(d, r)}")
    mostra(d, r)


def programa3(n=1000):
    """2-opt a partir de n rotas ao acaso."""
    d = sorteiacidades(20)
    custos = []
    for _ in range(n):
        r = rotaaoacaso(20)
        doisopt(d, r)
        custos.append(comprimento(d, r))
    faixa = [0] * 12
    for c in custos:             # faixas de largura 1
        faixa[min(int(c - 34), 11)] += 1
    print(f"melhor {min(custos):.3f}  media {sum(custos) / n:.3f}")
    for f in range(12):
        print(f"{34 + f} a {35 + f}: {faixa[f]}")


def programa4(n=200):
    """Busca local iterada."""
    d = sorteiacidades(20)
    atual = vizinhomaisproximo(d)
    doisopt(d, atual)
    melhor = comprimento(d, atual)
    print(f"  0  {melhor:.3f}")
    for k in range(1, n + 1):
        nova = perturba(atual)
        doisopt(d, nova)
        c = comprimento(d, nova)
        if c < melhor - 1e-9:    # aceita só se melhorou
            melhor, atual = c, nova
            print(f"{k:3d}  {melhor:.3f}")


if __name__ == "__main__":
    principal([programa1, programa2, programa3, programa4])
