#!/usr/bin/env python3
"""Figuras do capítulo 13. Uso: python3 cap13-figuras.py  (lê cap13-dados.json)"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, OCRE, CINZA, TINTA, VERDE, VERM = "#2a5b9e", "#d39a35", "#8a93a0", "#1f2733", "#2c7a34", "#b3262e"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
mil = FuncFormatter(lambda v, _: f"{v:,.0f}".replace(",", "."))
G = [(100, 600, .001562, 7.92, 561, 300, .0315), (100, 400, .00194, 7.85, 310, 200, .042), (50, 200, .00482, 7.97, 78, 150, .063)]
F = lambda i, p, v=1: G[i][2] * p * p + G[i][3] * p + G[i][4] + v * abs(G[i][5] * np.sin(G[i][6] * (G[i][0] - p)))


def salva(fig, nome):
    fig.savefig(os.path.join(AQUI, nome), dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# 1. Custo do gerador 1 e o custo total no plano (P1, P2)
fig, (a, b) = plt.subplots(1, 2, figsize=(10.6, 4.3), gridspec_kw={"wspace": .26, "width_ratios": [1, 1.25]})
x = np.linspace(100, 600, 1500)
a.plot(x, F(0, x), color=AZUL, lw=2, label="com ponto de válvula")
a.plot(x, F(0, x, 0), color=CINZA, lw=1.4, ls="--", label="sem")
v = 100 + np.arange(6) * np.pi / .0315
a.plot(v, F(0, v), "o", color=OCRE, ms=7, label="válvulas")
a.set(xlabel="$P_1$ (MW)", ylabel="custo ($/h)"); a.yaxis.set_major_formatter(mil); a.legend(frameon=False)
a.set_title("a) gerador 1", loc="left", weight="bold", fontsize=10.5)
X, Y = np.meshgrid(np.linspace(100, 600, 900), np.linspace(100, 400, 600)); Z = 850 - X - Y
T = F(0, X) + F(1, Y) + F(2, Z); T[(Z < 50) | (Z > 200)] = np.nan
m = b.contourf(X, Y, T, levels=np.linspace(8230, 8830, 13), cmap="YlGnBu_r", extend="max")
c = fig.colorbar(m, ax=b, pad=.02); c.ax.yaxis.set_major_formatter(mil); c.set_label("custo total ($/h)")
b.plot(300.27, 400, "*", ms=17, color=VERM, mec="white", clip_on=False, zorder=5); b.annotate("ótimo\n8234,07", (300.27, 400), (190, 345), ha="center", color=VERM, weight="bold", arrowprops=dict(arrowstyle="-", color=VERM))
b.plot(393.17, 334.6, "o", ms=8, color=OCRE, mec=TINTA); b.annotate("ótimo sem\nválvula: 8482", (393.17, 334.6), (560, 368), ha="center", color=TINTA, arrowprops=dict(arrowstyle="-", color=TINTA))
b.text(180, 180, "$P_3$ > 200", color=CINZA, ha="center"); b.text(585, 290, "$P_3$ < 50", color=CINZA, ha="center")
b.set(xlabel="$P_1$ (MW)", ylabel="$P_2$ (MW)", xlim=(100, 660), ylim=(100, 402)); b.set_title("b) três geradores, $P_3 = 850 - P_1 - P_2$", loc="left", weight="bold", fontsize=10.5)
salva(fig, "de-valvula.png")

# 2. Treze geradores: cem execuções por versão
D = json.load(open(os.path.join(AQUI, "cap13-dados.json")))
fig, ax = plt.subplots(figsize=(9.6, 3.1))
rnd = np.random.default_rng(3)
for i, (n, c) in enumerate((("válvula e reparo", VERDE), ("reparo", AZUL), ("penalidade", CINZA))):
    q = np.array(D["13|" + n]); ax.scatter(q, i + rnd.uniform(-.2, .2, len(q)), s=13, color=c, alpha=.6, lw=0)
    ax.plot([np.median(q)] * 2, [i - .33, i + .33], color=TINTA, lw=2)
ax.axvline(17960.37, color=VERM, lw=1.2, ls="--"); ax.text(17960.37, 2.62, "ótimo: 17.960", color=VERM, ha="center", fontsize=9)
ax.set_yticks([0, 1, 2], ["encosta na válvula\ne fecha", "só fecha o balanço", "penalidade"]); ax.set_ylim(-.5, 2.55)
ax.set_xlabel("melhor custo da execução ($/h)"); ax.xaxis.set_major_formatter(mil)
salva(fig, "de-treze.png")
