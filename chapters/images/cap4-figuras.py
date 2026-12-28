#!/usr/bin/env python3
"""Figuras do capítulo 4. Uso: python3 cap4-figuras.py (grava os PNG nesta pasta).
Refaz o Ant System do capítulo, com o mesmo gerador de números aleatórios."""
import math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, OCRE, CINZA, TINTA = "#2a5b9e", "#d39a35", "#8a93a0", "#1f2733"
SEIS = [(2, 2), (0, 5), (4, 3), (5, 0), (5, 7), (7, 3)]

def sorteio(s):
    while True:
        s = (s * 1103515245 + 12345) & 0x7fffffff
        yield s / 2147483648

def cidades(n, semente):
    u = sorteio(semente)
    r = lambda: math.floor(next(u) * 100 + 0.5) / 10
    return [(r(), r()) for _ in range(n)]

class AS:
    def __init__(s, cid, alfa=1, beta=2, rho=0.1, semente=42):
        s.c, s.n, s.a, s.b, s.rho, s.u = cid, len(cid), alfa, beta, rho, sorteio(semente)
        s.d = [[math.dist(p, q) for q in cid] for p in cid]
        r, livres = [0], set(range(1, s.n))
        while livres:
            j = min(sorted(livres), key=lambda j: s.d[r[-1]][j]); r.append(j); livres.remove(j)
        s.tau = [[s.n / s.L(r)] * s.n for _ in cid]
    def L(s, r): return sum(s.d[r[i]][r[(i + 1) % s.n]] for i in range(s.n))
    def total(s, i, j): return s.tau[i][j] ** s.a * (1 / s.d[i][j]) ** s.b
    def proximo(s, i, visto):
        livres = [j for j in range(s.n) if j not in visto]
        if len(livres) == 1: return livres[0]
        r, ac = next(s.u) * sum(s.total(i, j) for j in livres), 0
        for j in livres:
            ac += s.total(i, j)
            if ac > r: return j
        return livres[-1]
    def itera(s):
        rotas = [[int(next(s.u) * s.n)] for _ in range(s.n)]
        for _ in range(s.n - 1):
            for r in rotas: r.append(s.proximo(r[-1], r))
        Ls = [s.L(r) for r in rotas]
        for i in range(s.n):
            for j in range(s.n): s.tau[i][j] *= 1 - s.rho
        for r, L in zip(rotas, Ls):
            for i in range(s.n):
                a, b = r[i], r[(i + 1) % s.n]
                s.tau[a][b] += 1 / L; s.tau[b][a] = s.tau[a][b]
        return rotas, Ls

def mapa(ax, cor=lambda i: "white"):
    for i, (x, y) in enumerate(SEIS):
        ax.plot(x, y, "o", ms=20, mfc=cor(i), mec=AZUL, mew=1.4, zorder=3)
        ax.text(x, y, i + 1, ha="center", va="center", weight="bold", color=TINTA, zorder=4)
    ax.set(xlim=(-.8, 7.8), ylim=(-.9, 7.8), aspect="equal"); ax.axis("off")

def grava(fig, nome):
    fig.savefig(os.path.join(AQUI, nome), dpi=220, bbox_inches="tight", facecolor="white"); plt.close(fig)

def escolha():
    fig, ax = plt.subplots(figsize=(4.4, 4.4))
    s = AS(SEIS); i = 3; T = sum(s.total(i, j) for j in range(6) if j != i)
    onde = {0: (-.95, -.1), 1: (.1, .72), 2: (-.95, .15), 4: (.95, 0), 5: (.1, .72)}
    for j in onde:
        p = s.total(i, j) / T
        ax.plot(*zip(SEIS[i], SEIS[j]), color=OCRE, lw=1 + 22 * p, alpha=.75, solid_capstyle="round", zorder=1)
        ax.text(SEIS[j][0] + onde[j][0], SEIS[j][1] + onde[j][1], f"{100*p:.1f}%".replace(".", ","),
                ha="center", va="center", color=TINTA, zorder=5)
    mapa(ax, lambda k: "#f3b64c" if k == i else "white"); grava(fig, "as-escolha.png")

def feromonio():
    s = AS(SEIS); fig, axs = plt.subplots(1, 3, figsize=(9.6, 3.5)); feitas = 0
    for ax, t in zip(axs, (0, 1, 30)):
        while feitas < t: s.itera(); feitas += 1
        maior = max(map(max, s.tau))        # espessura relativa à maior de cada quadro
        esc = 7
        for i in range(6):
            for j in range(i):
                ax.plot(*zip(SEIS[i], SEIS[j]), color=OCRE, lw=esc * s.tau[i][j] / maior, alpha=.8, solid_capstyle="round", zorder=1)
        mapa(ax); ax.set_title(("início", "depois de 1 iteração", "depois de 30 iterações")[(0, 1, 30).index(t)], fontsize=10)
        if t: print(t, [[round(v, 4) for v in l] for l in s.tau])
    grava(fig, "as-feromonio.png")

def convergencia():
    cid = cidades(20, 42); fig, axs = plt.subplots(1, 2, figsize=(9, 3.4), sharey=True)
    for ax, alfa in zip(axs, (1, 4)):
        s, media, melhor = AS(cid, alfa=alfa), [], []
        for _ in range(60):
            _, L = s.itera(); media.append(sum(L) / 20); melhor.append(min(L + melhor[-1:]))
        print("alfa", alfa, "media60 %.2f melhor %.3f na iteracao %d" % (media[-1], melhor[-1], melhor.index(melhor[-1]) + 1),
              [round(media[t-1], 2) for t in (1, 5, 10, 20, 30)])
        t = range(1, 61)
        ax.plot(t, media, color=AZUL, lw=2, label="média da colônia")
        ax.plot(t, melhor, color=OCRE, lw=2, ls="--", label="melhor rota até aqui")
        ax.axhline(34.377, color=CINZA, lw=1, ls=":", label="ótimo")
        ax.set_title(f"α = {alfa}", fontsize=10); ax.set_xlabel("iteração"); ax.set_xlim(1, 60); ax.set_ylim(30, 60)
        ax.spines[["top", "right"]].set_visible(False)
    axs[0].set_ylabel("comprimento"); axs[1].legend(frameon=False, loc="upper right")
    grava(fig, "as-convergencia.png")

escolha(); feromonio(); convergencia()
