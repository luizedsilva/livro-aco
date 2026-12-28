#!/usr/bin/env python3
"""Figuras do capítulo 12. Uso: python3 cap12-figuras.py  (lê cap12-rede201.txt e cap12-dados.json)"""
import collections
import json
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, OCRE, CINZA, TINTA, VERDE, VERM = "#2a5b9e", "#d39a35", "#8a93a0", "#1f2733", "#2c7a34", "#b3262e"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})


def salva(fig, nome):
    fig.savefig(os.path.join(AQUI, nome), dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def fluxo(linhas, carga, fonte=1):
    """linhas: {indice: (a, b)} ligadas. Devolve o pai e o fluxo na linha acima de cada barra."""
    viz = collections.defaultdict(list)
    for i, (a, b) in linhas.items():
        viz[a].append((b, i)); viz[b].append((a, i))
    pai, ordem = {fonte: (0, -1)}, [fonte]
    for v in ordem:
        for w, i in viz[v]:
            if w not in pai:
                pai[w] = (v, i); ordem.append(w)
    f, lin = dict(carga), {}
    for v in reversed(ordem[1:]):
        u, i = pai[v]; lin[i] = f[v]; f[u] += f[v]
    return pai, lin


# 1. A rede de 12 barras em quatro momentos
L = [(1, 2, 0), (2, 3, 1), (3, 4, 1), (4, 5, 1), (1, 6, 0), (6, 7, 1), (7, 8, 1), (8, 9, 1), (1, 10, 0), (10, 11, 1), (11, 12, 1),
     (5, 9, 2), (3, 7, 2), (9, 12, 2), (8, 11, 2)]
CARGA = dict(enumerate([0, 3, 1, 1, 1, 1, 2, 2, 2, 1, 4, 1], 1))
POS = {1: (0, 1), **{v: (v - 1, 2) for v in range(2, 6)}, **{v: (v - 5, 1) for v in range(6, 10)}, **{v: (v - 9, 0) for v in range(10, 13)}}
fig, axs = plt.subplots(2, 2, figsize=(10.4, 6.6), gridspec_kw={"wspace": .06, "hspace": .2})
passos = [("a) rede normal", [], False), ("b) falha na linha 1–2", [], True), ("c) fecha 3–7: sobrecarga na linha 1–6", [12], True),
          ("d) abre 7–8 e fecha 9–12", [12, 6, 13], True)]
for ax, (tit, ops, falha) in zip(axs.flat, passos):
    lig = {i for i, l in enumerate(L) if l[2] != 2}
    if falha:
        lig.discard(0)
    for o in ops:
        lig ^= {o}
    pai, lin = fluxo({i: L[i][:2] for i in lig}, CARGA)
    for i, (a, b, t) in enumerate(L):
        (xa, ya), (xb, yb) = POS[a], POS[b]
        mx, my = (xa + xb) / 2, (ya + yb) / 2
        viva = i in lin
        sob = viva and lin[i] > 10
        if i == 0 and falha:
            ax.plot([xa, xb], [ya, yb], color=VERM, lw=1.2, ls=":"); ax.plot(mx, my, "x", color=VERM, ms=12, mew=3)
            continue
        if i in lig:
            ax.plot([xa, xb], [ya, yb], color=VERM if sob else AZUL if viva else "#c3cad3", lw=5 if sob else 2.4, zorder=1)
        else:
            ax.plot([xa, xb], [ya, yb], color=CINZA, lw=1.2, ls="--", zorder=1)
        if t:
            ax.scatter(mx, my, marker="s", s=62, facecolor=(VERDE if i in ops else TINTA) if i in lig else "white", edgecolor=VERDE if i in ops else TINTA, lw=2 if i in ops else 1.2, zorder=3)
        if viva:
            dx, dy = {0: (-.14, .14), 8: (.16, .14), 13: (.22, -.1), 12: (.13, 0), 11: (.13, 0)}.get(i, (0, .17))
            ax.text(mx + dx, my + dy, str(lin[i]), color=VERM if sob else AZUL, ha="center", va="center", fontsize=9, weight="bold")
    for v, (x, y) in POS.items():
        ax.scatter(x, y, s=300, marker="s" if v == 1 else "o", facecolor="#f5b84a" if v == 1 else "#dbe6f5" if v in pai else "#eceff3", edgecolor="#a8650a" if v == 1 else AZUL if v in pai else CINZA, lw=1.4, zorder=4)
        ax.text(x, y, str(v), ha="center", va="center", fontsize=9, weight="bold", color=TINTA, zorder=5)
        if v > 1:
            ax.text(x + (-.02 if y != 1 else -.17), y + (.27 if y == 2 else -.27), str(CARGA[v]), ha="center", va="center", fontsize=8, color="#57606a")
    ax.set(xlim=(-.35, 4.4), ylim=(-.45, 2.5)); ax.axis("off"); ax.set_title(tit, loc="left", fontsize=10.5, weight="bold")
salva(fig, "re-passos.png")

# 2. A rede de 201 barras, com a falha 1–91 restabelecida
txt = open(os.path.join(AQUI, "cap12-rede201.txt")).read().split("POSICOES")
ls = [q.split() for q in txt[0].split("\n")]
n = int(ls[1][0])
E = [tuple(map(int, q)) for q in ls[2:2 + n]]
pos = {int(a): (float(x), float(y)) for a, x, y in (q.split()[:3] for q in txt[1].strip().split("\n"))}
fig, ax = plt.subplots(figsize=(10.4, 6.2))
ix = {frozenset(e[:2]): i for i, e in enumerate(E)}
q = lambda a, b: ix[frozenset((a, b))]
falha, fecha, abre = q(1, 91), [q(19, 57), q(20, 56)], q(20, 48)
lig = {i for i, e in enumerate(E) if e[2]} - {falha}
fora = set(range(1, 202)) - set(fluxo({i: E[i][:2] for i in lig}, {v: 0 for v in range(1, 202)})[0])
for i, (a, b, t, _) in enumerate(E):
    x, y = zip(pos[a], pos[b])
    if i == falha:
        ax.plot(x, y, color=VERM, lw=2.4, zorder=5)
    elif i in fecha:
        ax.plot(x, y, color=VERDE, lw=3.2, zorder=5)
    elif i == abre:
        ax.plot(x, y, color=OCRE, lw=3.2, zorder=5)
    elif t == 0:
        ax.plot(x, y, color=CINZA, lw=.7, ls="--", zorder=1)
    else:
        ax.plot(x, y, color=AZUL if t == 1 else TINTA, lw=1 if t == 1 else 1.7, zorder=2)
ax.scatter(*zip(*[pos[v] for v in range(2, 202) if v not in fora]), s=9, color=AZUL, zorder=6)
ax.scatter(*zip(*[pos[v] for v in fora]), s=20, facecolor="white", edgecolor=VERM, lw=1.1, zorder=6)
ax.scatter(*pos[1], s=90, marker="s", color="#f5b84a", edgecolor="#a8650a", zorder=7)
from matplotlib.lines import Line2D
h = [Line2D([], [], color=c, lw=w, ls=s) for c, w, s in ((AZUL, 1, "-"), (TINTA, 1.7, "-"), (CINZA, .8, "--"), (VERM, 2.4, "-"), (VERDE, 3.2, "-"), (OCRE, 3.2, "-"))]
h.append(Line2D([], [], marker="o", ls="", mfc="white", mec=VERM, ms=5))
ax.legend(h, ["linha sem chave", "com chave NF", "com chave NA", "falha 1–91", "fecha 19–57 e 20–56", "abre 20–48", "barra que perdeu energia"], ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(.5, 0), fontsize=9)
ax.axis("off"); ax.invert_yaxis()
salva(fig, "re-201.png")
print(len(fora), "barras sem energia")
