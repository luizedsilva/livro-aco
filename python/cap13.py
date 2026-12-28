"""Capítulo 13: despacho econômico de carga."""
from math import floor, pi, sin
from typing import NamedTuple

from cap07 import Arquivo
from comum import principal, sorteio


class Gerador(NamedTuple):
    min: float                   # limites, em MW
    max: float
    a: float                     # a parte quadrática do custo
    b: float
    c: float
    e: float                     # o ponto de válvula
    f: float

    def custo(self, p):
        return (self.a * p * p + self.b * p + self.c
                + abs(self.e * sin(self.f * (self.min - p))))


TRES = [Gerador(100, 600, 0.001562, 7.92, 561, 300, 0.0315),
        Gerador(100, 400, 0.001940, 7.85, 310, 200, 0.042),
        Gerador(50, 200, 0.004820, 7.97, 78, 150, 0.063)]

# os treze geradores; os iguais ficam lado a lado
TREZE = [Gerador(0, 680, 0.00028, 8.10, 550, 300, 0.035),
         Gerador(0, 360, 0.00056, 8.10, 309, 200, 0.042),
         Gerador(0, 360, 0.00056, 8.10, 307, 150, 0.042),
         *[Gerador(60, 180, 0.00324, 7.74, 240, 150, 0.063)] * 6,
         *[Gerador(40, 120, 0.00284, 8.60, 126, 100, 0.084)] * 2,
         *[Gerador(55, 120, 0.00284, 8.60, 126, 100, 0.084)] * 2]


def custo(g, x):
    soma = 0.0
    for gi, p in zip(g, x):
        soma += gi.custo(p)
    return soma


def potencias(g, l):
    """Potência de cada gerador quando o próximo MW custa l."""
    return [min(max((l - gi.b) / (2 * gi.a), gi.min), gi.max)
            for gi in g]


def programa1(g=TRES, demanda=850):
    """O ótimo sem ponto de válvula, por bisseção."""
    lo, hi = 0.0, 100.0
    for _ in range(60):
        meio = (lo + hi) / 2
        x = potencias(g, meio)
        if sum(x) < demanda:
            lo = meio
        else:
            hi = meio
    liso = [gi._replace(e=0) for gi in g]    # desliga as válvulas
    print(f"custo incremental: {hi:.4f} $/MWh")
    print("P = " + "  ".join(f"{p:.2f}" for p in x))
    print(f"custo sem valvula: {custo(liso, x):.2f} $/h")
    print(f"custo com valvula: {custo(g, x):.2f} $/h")


def programa2(solucoes=((299.76485, 400.47236, 149.76293),
                        (300.2669, 400, 149.7331),
                        (393.17, 334.60, 122.23))):
    """Confere a viabilidade de uma solução."""
    for x in solucoes:
        ok = True
        for i, (gi, p) in enumerate(zip(TRES, x), start=1):
            if not gi.min <= p <= gi.max:
                print(f"P{i} = {p:.5f} fora de "
                      f"[{gi.min:.0f}, {gi.max:.0f}]")
                ok = False
        if abs(sum(x) - 850) > 0.01:
            print(f"balanco: {sum(x):.2f} de 850.00 MW")
            ok = False
        print(f"{'viavel' if ok else 'INVIAVEL'}: "
              f"custo {custo(TRES, x):.2f} $/h")


def fecha(g, demanda, x):
    """Fecha o balanço: a partir de um gerador sorteado, cada um
    absorve o que puder da diferença."""
    n = len(g)
    falta = float(demanda)
    j = int(sorteio() * n)
    for p in x:
        falta -= p
    for _ in range(n):
        if falta == 0:
            break
        antes = x[j]
        x[j] = min(max(antes + falta, g[j].min), g[j].max)
        falta -= x[j] - antes
        j = (j + 1) % n


def busca(arquivo, partidas, iteracoes):
    """Várias partidas do zero; devolve a melhor solução."""
    melhor = (1e30, None)
    for _ in range(partidas):
        arquivo.inicia()
        for _ in range(iteracoes):
            arquivo.itera()
        melhor = min(melhor, arquivo.arq[0], key=lambda s: s[0])
    return melhor


def limites(g):
    return [(gi.min, gi.max) for gi in g]


def programa3(execucoes=20):
    """Penalidade ou reparo, com três geradores."""
    def penalidade(x):
        falta = 850 - (x[0] + x[1] + x[2])
        multa = 1500 * falta if falta > 0 else -100 * falta
        return custo(TRES, x) + multa

    def reparo(x):
        fecha(TRES, 850, x)
        return custo(TRES, x)

    for nome, objetivo in (("penalidade:", penalidade),
                           ("reparo:    ", reparo)):
        a = Arquivo(objetivo, limites(TRES), k=50, m=4, q=0.1)
        f = [busca(a, 32, 150)[0] for _ in range(execucoes)]
        certas = sum(v < 8234.07 + 1 for v in f)
        print(f"{nome} melhor {min(f):.2f}  "
              f"media {sum(f) / execucoes:.2f}  "
              f"acertos {certas}/{execucoes}")


def valvulas(gi):
    """Os pontos de válvula do gerador e o seu limite superior."""
    v = []
    p = gi.min
    while p < gi.max:
        v.append(p)
        p += pi / gi.f
    return [*v, gi.max]


def resolve(g, demanda):
    """Enumera as válvulas; um gerador livre fecha o balanço."""
    n = len(g)
    # pares (potência, custo) de cada gerador
    v = [[(p, gi.custo(p)) for p in valvulas(gi)] for gi in g]
    igual = [i > 0 and g[i] == g[i - 1] for i in range(n)]
    x = [0.0] * n
    melhor = [1e30, None]
    avaliacoes = 0

    def tenta(i, soma, c, livre, maxk):
        """Decide o gerador i. livre: o que fecha o balanço, ou
        -1. maxk: em geradores iguais, a ordem não importa."""
        nonlocal avaliacoes
        if i == n:
            if livre < 0:
                return
            avaliacoes += 1
            p = demanda - soma
            if g[livre].min <= p <= g[livre].max:
                c += g[livre].custo(p)
                if c < melhor[0]:
                    x[livre] = p
                    melhor[:] = c, x[:]
            return
        if not igual[i]:
            maxk = 99
        for t, (p, cp) in enumerate(v[i][:maxk + 1]):
            x[i] = p
            tenta(i + 1, soma + p, c + cp, livre, t)
        if livre < 0 and maxk == 99:
            tenta(i + 1, soma, c, i, 99)

    tenta(0, 0.0, 0.0, -1, 99)
    print(f"{n} geradores, {demanda} MW: {melhor[0]:.2f} $/h, "
          f"{avaliacoes} avaliacoes")
    for i in range(0, n, 7):
        print("".join(f" {p:.2f}" for p in melhor[1][i:i + 7]))


def programa4():
    """O ótimo, com três e com treze geradores."""
    resolve(TRES, 850)
    resolve(TREZE, 1800)


def encosta(g, x):
    """Leva cada potência à válvula, ou ao limite, mais próxima."""
    for i, gi in enumerate(g):
        passo = pi / gi.f
        v = gi.min + passo * floor((x[i] - gi.min) / passo + 0.5)
        if v > gi.max or gi.max - x[i] < abs(v - x[i]):
            v = gi.max
        x[i] = v


def programa5(execucoes=5):
    """Treze geradores: fechar ou encostar e fechar."""
    def so_fecha(x):
        fecha(TREZE, 1800, x)
        return custo(TREZE, x)

    def encosta_e_fecha(x):
        encosta(TREZE, x)
        return so_fecha(x)

    for nome, objetivo in (("so fecha:       ", so_fecha),
                           ("encosta e fecha:", encosta_e_fecha)):
        a = Arquivo(objetivo, limites(TREZE), k=50, m=10, q=0.5,
                    csi=0.6)
        f = [busca(a, 10, 200)[0] for _ in range(execucoes)]
        print(f"{nome} melhor {min(f):.2f}  "
              f"media {sum(f) / execucoes:.2f}")


if __name__ == "__main__":
    principal([programa1, programa2, programa3, programa4, programa5])
