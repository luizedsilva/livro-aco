#!/usr/bin/env python3
"""Figuras do capítulo 1. Uso: python3 cap1-figuras.py"""
import math, os
from itertools import permutations
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, OCRE, CINZA, TINTA, VERDE, VERM = "#2a5b9e", "#d39a35", "#8a93a0", "#1f2733", "#2c7a34", "#b3262e"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
def grava(fig, nome): fig.savefig(os.path.join(AQUI, nome), dpi=220, bbox_inches="tight", facecolor="white"); plt.close(fig)
C = [(2, 2), (0, 5), (4, 3), (5, 0), (5, 7), (7, 3)]
comp = lambda r: sum(math.dist(C[a], C[b]) for a, b in zip(r, r[1:] + r[:1]))
R = sorted((comp((0,) + p), (0,) + p) for p in permutations(range(1, 6)) if p[0] < p[-1])

fig, axs = plt.subplots(1, 3, figsize=(10, 3.7))
for ax, (c, r), cor, tit in zip(axs, ((0, None), R[0], R[-1]), (None, VERDE, VERM), ("as seis cidades", "o melhor roteiro: 22,467", "o pior roteiro: 32,844")):
    if r: ax.plot(*zip(*[C[i] for i in r + r[:1]]), color=cor, lw=2, zorder=1)
    for i, (x, y) in enumerate(C):
        ax.plot(x, y, "o", ms=19, mfc="#f3b64c" if i == 0 else "white", mec=AZUL, mew=1.4, zorder=3); ax.text(x, y, i + 1, ha="center", va="center", weight="bold", color=TINTA, zorder=4)
    ax.set(xlim=(-.8, 7.8), ylim=(-.9, 7.8), aspect="equal"); ax.axis("off"); ax.set_title(tit, fontsize=10)
grava(fig, "ot-seis.png")

fig, ax = plt.subplots(figsize=(7, 2.7))
ax.bar(range(1, 61), [c for c, _ in R], width=.75, color=[VERDE] + [AZUL] * 59); ax.set(ylim=(0, 34), xlim=(0, 61), xlabel="os 60 roteiros, do mais curto ao mais longo", ylabel="comprimento")
print([round(c, 3) for c, _ in R[:6]], sum(c <= 22.467 * 1.05 for c, _ in R)); grava(fig, "ot-sessenta.png")

fig, ax = plt.subplots(figsize=(7, 3.3))
n = range(4, 31)
for f, cor, ls, nome, dy in ((lambda n: math.factorial(n - 1) / 2, VERM, "-", "(n − 1)!/2", 0), (lambda n: n * n * 2 ** n, OCRE, "--", "n² 2ⁿ", 0), (lambda n: n * n, AZUL, ":", "n²", 0)):
    ax.plot(n, [f(k) for k in n], color=cor, ls=ls, lw=2); ax.text(30.4, f(30), nome, color=cor, va="center")
ax.set_yscale("log"); ax.set(xlabel="número de cidades, n", ylabel="operações (escala logarítmica)", xlim=(4, 30)); ax.set_xticks([5, 10, 15, 20, 25, 30]); grava(fig, "ot-explosao.png")

F = lambda p: .02 * p * p + 10 * p + .04 * (300 - p) ** 2 + 8 * (300 - p)
fig, ax = plt.subplots(figsize=(7, 2.9))
P = range(50, 251); ax.plot(P, [F(p) for p in P], color=AZUL, lw=2)
g = range(50, 251, 40); ax.plot(g, [F(p) for p in g], "o", color=OCRE, ms=7); m = 22 / .12
ax.plot(m, F(m), "o", color=VERDE, ms=8); ax.annotate("ótimo", (m, F(m)), (m, F(m) + 330), ha="center", color=VERDE, arrowprops={"arrowstyle": "-", "color": VERDE})
print("otimo", m, 300 - m, F(m), [(p, F(p)) for p in g]); ax.set(xlabel="potência do gerador 1 (MW)", ylabel="custo (R$/h)", xlim=(45, 255))
ax.yaxis.set_major_formatter(lambda v, _: f"{v:,.0f}".replace(",", ".")); grava(fig, "ot-continuo.png")
