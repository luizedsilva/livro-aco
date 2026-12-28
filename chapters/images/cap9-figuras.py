#!/usr/bin/env python3
"""Figuras do capítulo 9. Uso: python3 cap9-figuras.py"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, OCRE, CINZA, TINTA, VERDE, VERM = "#2a5b9e", "#d39a35", "#8a93a0", "#1f2733", "#2c7a34", "#b3262e"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
def salva(fig, nome):
    fig.savefig(os.path.join(AQUI, nome), dpi=220, bbox_inches="tight", facecolor="white"); plt.close(fig)
# Losango com os quatro estados
fig, ax = plt.subplots(figsize=(7.2, 3.9))
pts = {"T": (0, 1), "V": (1, 0), "F": (-1, 0), "B": (0, -1)}
for a, b in ("TV", "TF", "BV", "BF"):
    ax.plot(*zip(pts[a], pts[b]), color=CINZA, lw=1.6, zorder=1)
for k, s, c in (("T", "⊤", OCRE), ("V", "V", VERDE), ("F", "F", VERM), ("B", "⊥", AZUL)):
    ax.scatter(*pts[k], s=620, color="white", edgecolor=c, lw=2, zorder=2)
    ax.text(*pts[k], s, ha="center", va="center", fontsize=13, weight="bold", color=TINTA, zorder=3)
kw = dict(color=TINTA, va="center", linespacing=1.4)
ax.text(.24, 1.05, "inconsistente\num sensor diz sim, o outro diz não", **kw)
ax.text(.24, -1.05, "paracompleto\nnenhum sensor diz nada", **kw)
ax.text(1.24, 0, "verdadeiro\nsó há sinal a favor", **kw)
ax.text(-1.24, 0, "falso\nsó há sinal contra", ha="right", **kw)
ax.set(xlim=(-2.6, 2.7), ylim=(-1.35, 1.35)); ax.set_aspect("equal"); ax.axis("off")
salva(fig, "an-hasse.png")
# Losango de dois valores, com os pares e as duas ordens
def xy(m, l): return m - l, m + l - 1
fig, ax = plt.subplots(figsize=(7.4, 5.2))
ax.fill([0, 1, 0, -1], [1, 0, -1, 0], color="#f4f6f9", zorder=0)
for i in range(11):
    t = i / 10; c = CINZA if i in (0, 10) else "#dfe3e8"; w = 1.6 if i in (0, 10) else .6
    ax.plot(*zip(xy(t, 0), xy(t, 1)), color=c, lw=w, zorder=1); ax.plot(*zip(xy(0, t), xy(1, t)), color=c, lw=w, zorder=1)
for (m, l), s, dx, dy, ha in (((1, 1), "⊤ (1; 1)", 0, .09, "center"), ((0, 0), "⊥ (0; 0)", 0, -.09, "center"),
        ((1, 0), "V (1; 0)", .05, 0, "left"), ((0, 1), "F (0; 1)", -.05, 0, "right")):
    x, y = xy(m, l); ax.scatter(x, y, s=30, color=TINTA, zorder=3); ax.text(x + dx, y + dy, s, ha=ha, va="center", weight="bold", color=TINTA)
C, D, R, N = (.9, .1), (.2, .8), (.9, .8), (.2, .1)
for A in (C, D):
    ax.plot(*zip(xy(*A), xy(*R)), color=OCRE, lw=1.6, zorder=2); ax.plot(*zip(xy(*A), xy(*N)), color=AZUL, lw=1.2, ls="--", zorder=2)
for A, s, c, dx, dy, ha in ((C, "câmera\n(0,9; 0,1)", VERDE, -.08, 0, "right"), (D, "distância\n(0,2; 0,8)", VERM, .08, 0, "left"),
        (R, "supremo\n(0,9; 0,8)", OCRE, 0, -.24, "center"), (N, "ínfimo\n(0,2; 0,1)", AZUL, 0, .24, "center")):
    x, y = xy(*A); ax.scatter(x, y, s=70, color=c, edgecolor="white", zorder=4)
    ax.text(x + dx, y + dy, s, ha=ha, va="center", fontsize=9, color=TINTA, zorder=5, bbox=dict(fc="white", ec="none", alpha=.8, pad=1))
seta = dict(arrowstyle="-|>", color=TINTA, lw=1.3)
ax.annotate("", (-1.45, .95), (-1.45, -.95), arrowprops=seta); ax.text(-1.53, 0, "mais informação", rotation=90, ha="center", va="center", color=TINTA)
ax.annotate("", (.95, -1.28), (-.95, -1.28), arrowprops=seta); ax.text(0, -1.37, "mais verdade", ha="center", va="center", color=TINTA)
ax.set(xlim=(-1.62, 1.4), ylim=(-1.45, 1.2)); ax.set_aspect("equal"); ax.axis("off")
salva(fig, "an-dois-valores.png")
