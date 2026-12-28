"""Capítulo 6: convergência, parâmetros e experimentos."""
from statistics import mean, median, stdev

from cap02 import comprimento, sorteiacidades, vizinhomaisproximo
from cap04 import Colonia
from cap05 import MaxMin, vintecidades
from comum import principal, semeia, sorteio


def arestas(r):
    return {frozenset((r[i - 1], r[i])) for i in range(len(r))}


def distanciamedia(c):
    """Média, sobre os pares de formigas, do número de arestas
    de uma rota que não estão na outra."""
    a = [arestas(r) for r in c.rota]
    soma = 0
    for k in range(c.m):
        for l in range(k + 1, c.m):
            soma += c.n - len(a[k] & a[l])
    return soma / (c.m * (c.m - 1) / 2)


def ramificacao(c, lamb):
    """Número médio de arestas com feromônio relevante por cidade."""
    conta = 0
    for i in range(c.n):
        t = [c.tau[i][j] for j in range(c.n) if j != i]
        limite = min(t) + lamb * (max(t) - min(t))
        conta += sum(v >= limite for v in t)
    return conta / c.n


def programa1(versao=1, alfa=4, rho=0.1):
    """Medidas de convergência. 1: Ant System; 2: MAX-MIN."""
    d, vizinho = vintecidades()
    if versao == 1:
        c = Colonia(d, 20, alfa, rho=rho)
        c.iniciaferomonio(c.m / vizinho)
    else:
        c = MaxMin(d, 20, vizinho, alfa, rho=rho)
    print("  t  melhor  distancia  ramificacao")
    for t in range(1, 101):
        c.constroisolucoes()
        ib = c.melhordaiteracao()
        if versao == 1:
            c.atualizaferomonio()
        else:
            c.atualizammas(ib)
        if t == 1 or t % 10 == 0:
            print(f"{t:3d} {c.melhor:7.2f} {distanciamedia(c):10.1f} "
                  f"{ramificacao(c, 0.05):12.1f}")


def programa2(execucoes=20, iteracoes=60, rho=0.1):
    """Várias execuções do MAX-MIN e o resumo delas."""
    d = sorteiacidades(20)
    vizinho = comprimento(d, vizinhomaisproximo(d))
    v = []
    for r in range(execucoes):
        semeia((r + 1) * 7919)           # uma semente por execução
        c = MaxMin(d, 20, vizinho, rho=rho)
        for _ in range(iteracoes):
            c.constroisolucoes()
            c.atualizammas(c.melhordaiteracao())
        v.append(c.melhor)
    print(f"menor {min(v):.2f}  mediana {median(v):.2f}  "
          f"maior {max(v):.2f}")
    print(f"media {mean(v):.2f}  desvio-padrao {stdev(v):.2f}")


def diferenca(v, n):
    """Média dos n primeiros menos a média dos outros."""
    return sum(v[:n]) / n - sum(v[n:]) / (len(v) - n)


def programa3(a=(56.98, 57.15, 56.53, 57.22, 56.98),
              b=(58.29, 57.06, 58.29, 56.76, 57.43), sorteios=20000):
    """O teste de permutação."""
    v = [*a, *b]
    n = len(a)
    observada = diferenca(v, n)
    extremos = 0
    for _ in range(sorteios):
        for i in range(len(v) - 1, 0, -1):       # embaralha
            j = int(sorteio() * (i + 1))
            v[i], v[j] = v[j], v[i]
        if abs(diferenca(v, n)) >= abs(observada) - 1e-9:
            extremos += 1
    print(f"diferenca das medias: {observada:.3f}")
    print(f"valor-p: {(extremos + 1) / (sorteios + 1):.4f}")


if __name__ == "__main__":
    principal([programa1, programa2, programa3])
