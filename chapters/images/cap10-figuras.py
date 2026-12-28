#!/usr/bin/env python3
"""Figuras do capítulo 10. Uso: python3 cap10-figuras.py"""
import os
import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, OCRE, CINZA, TINTA, VERDE, VERM = "#2a5b9e", "#d39a35", "#8a93a0", "#1f2733", "#2c7a34", "#b3262e"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
COR = {"V": "#7cc48a", "F": "#e58a8a", "T": "#f0b04a", "B": "#82a8dc", "V-qV": "#bfe3c6", "V-qnF": "#d8efdc",
       "F-qF": "#f3c0c0", "F-qnV": "#f9dada", "T-qV": "#f8dba9", "T-qF": "#fbe9cb", "B-qnV": "#bdd2ee", "B-qnF": "#dae6f6"}


def salva(fig, nome):
    fig.savefig(os.path.join(AQUI, nome), dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def regioes(e):
    c, qV, qF, nV, nF = (.5, .5), (1, 1 - e), (1 - e, 1), (0, e), (e, 0)
    mV, mF = ((1 + e) / 2, (1 - e) / 2), ((1 - e) / 2, (1 + e) / 2)
    mT, mB = (1 - e / 2, 1 - e / 2), (e / 2, e / 2)
    return {"V": [(1, 0), qV, nF], "F": [(0, 1), qF, nV], "T": [(1, 1), qV, qF], "B": [(0, 0), nF, nV],
            "V-qV": [c, mV, qV], "T-qV": [c, mT, qV], "F-qF": [c, mF, qF], "T-qF": [c, mT, qF],
            "F-qnV": [c, mF, nV], "B-qnV": [c, mB, nV], "V-qnF": [c, mV, nF], "B-qnF": [c, mB, nF]}


def eixos(ax, nomes=True):
    ax.set(xlim=(0, 1), ylim=(0, 1), xticks=[0, .5, 1], yticks=[0, .5, 1])
    ax.set_xticklabels(["0", "0,5", "1"]); ax.set_yticklabels(["0", "0,5", "1"])
    ax.set_aspect("equal")
    ax.set_xlabel("crença μ")
    if nomes:
        ax.set_ylabel("descrença λ")
    for s in ax.spines.values():
        s.set_color(TINTA)


# 1. O quadrado e as duas linhas
fig, ax = plt.subplots(figsize=(5.4, 5))
eixos(ax)
ax.plot([0, 1], [1, 0], color=AZUL, lw=2); ax.plot([0, 1], [0, 1], color=OCRE, lw=2)
ax.text(.27, .765, "perfeitamente consistente", color=AZUL, rotation=-45, ha="center", va="center", fontsize=9)
ax.text(.265, .305, "perfeitamente inconsistente", color="#8a5f12", rotation=45, ha="center", va="center", fontsize=9)
for x, y, t, dx, dy, ha in ((1, 0, "V (1; 0)", .04, .02, "left"), (0, 1, "F (0; 1)", .03, .05, "left"),
                            (1, 1, "⊤ (1; 1)", .04, 0, "left"), (0, 0, "⊥ (0; 0)", .05, .035, "left")):
    ax.scatter(x, y, s=60, color=TINTA, zorder=5, clip_on=False)
    ax.text(x + dx, y + dy, t, ha=ha, va="center", weight="bold", color=TINTA)
for x, y, t, dx, dy, ha in ((.9, .8, "mesa\n(0,9; 0,8)", 0, -.08, "center"), (.7, .4, "peça\n(0,7; 0,4)", .035, 0, "left")):
    ax.scatter(x, y, s=55, color=VERM, edgecolor="white", zorder=6)
    ax.text(x + dx, y + dy, t, ha=ha, va="center", fontsize=9, color=TINTA)
salva(fig, "dc-quadrado.png")

# 2. As doze regiões
fig, ax = plt.subplots(figsize=(6.4, 6))
eixos(ax)
ROT = {"V": "V", "F": "F", "T": "⊤", "B": "⊥", "V-qV": "V → qV", "T-qV": "⊤ → qV", "F-qF": "F → qF", "T-qF": "⊤ → qF",
       "F-qnV": "F → q¬V", "B-qnV": "⊥ → q¬V", "V-qnF": "V → q¬F", "B-qnF": "⊥ → q¬F"}
for k, p in regioes(.5).items():
    ax.fill(*zip(*p), color=COR[k], ec=VERM, lw=.9)
    x, y = [sum(v) / 3 for v in zip(*p)]
    ax.text(x, y, ROT[k], ha="center", va="center", fontsize=17 if len(k) == 1 else 8, weight="bold" if len(k) == 1 else None, color=TINTA)
for x, y, t, dx, dy, ha in ((1, .5, "qV", .02, 0, "left"), (.5, 1, "qF", 0, .03, "center"), (0, .5, "q¬V", .015, .035, "left"), (.5, 0, "q¬F", .015, .03, "left")):
    ax.scatter(x, y, s=32, color=TINTA, zorder=5, clip_on=False)
    ax.text(x + dx, y + dy, t, ha=ha, va="center", weight="bold", fontsize=9, color=TINTA)
salva(fig, "dc-regioes.png")

# 3. O cubo e o quadrado para três valores de epsilon
fig, axs = plt.subplots(2, 3, figsize=(9.6, 6.6), gridspec_kw={"height_ratios": [1.15, 1], "hspace": .12})
A, P = math.radians(30), math.radians(27)


def proj(m, l, e):
    X, Y, Z = l - .5, e - .5, m - .5
    d = X * math.sin(A) + Z * math.cos(A)
    return X * math.cos(A) - Z * math.sin(A), Y * math.cos(P) - d * math.sin(P)


for c, (e, est) in enumerate(((.25, "V"), (.5, "V"), (.75, "⊤"))):
    ax = axs[0][c]
    def lin(*q, **k):
        ax.plot(*zip(*[proj(*x) for x in q]), **k)
    for z in (0, 1):
        lin((0, 0, z), (1, 0, z), (1, 1, z), (0, 1, z), (0, 0, z), color=CINZA, lw=.9)
    for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
        lin((i, j, 0), (i, j, 1), color=CINZA, lw=.9)
    for q, t in (((1.2, 0, 0), "μ"), ((0, 1.2, 0), "λ"), ((0, 0, 1.18), "ε")):
        lin((0, 0, 0), q, color=TINTA, lw=1.2)
        ax.text(*proj(*[v * 1.07 for v in q]), t, ha="center", va="center", style="italic", color=TINTA)
    for k, p in regioes(e).items():
        ax.fill(*zip(*[proj(x, y, e) for x, y in p]), color=COR[k], ec=VERM, lw=.7, alpha=.88, zorder=3)
    lin((.9, .4, e), (.9, .4, 0), color=AZUL, lw=1.2, zorder=4)
    lin((.9, 0, 0), (.9, .4, 0), (0, .4, 0), color=AZUL, lw=1.2, zorder=2)
    ax.scatter(*proj(.9, .4, e), s=38, color=TINTA, edgecolor="white", zorder=6)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"ε = {str(e).replace('.', ',')}", color=TINTA, pad=14)
    ax = axs[1][c]
    eixos(ax, c == 0)
    for k, p in regioes(e).items():
        ax.fill(*zip(*p), color=COR[k], ec=VERM, lw=.7)
        if len(k) == 1:
            x, y = [sum(v) / 3 for v in zip(*p)]
            ax.text(x, y, ROT[k], ha="center", va="center", weight="bold", color=TINTA)
    ax.scatter(.9, .4, s=42, color=TINTA, edgecolor="white", zorder=5)
    ax.set_title(f"(0,9; 0,4) está em {est}", fontsize=9.5, color=TINTA)
salva(fig, "dc-especialidade.png")
