#!/usr/bin/env python3
"""Figura do capítulo 14. Uso: python3 cap14-figuras.py"""
import math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = os.path.dirname(os.path.abspath(__file__))
COR = ["#2a5b9e", "#d39a35", "#2c7a34", "#8a4fa3", "#b3262e", "#3a8f95"]
X = [50, 12, 25, 40, 71, 88, 93, 80, 62, 45, 30, 8, 18, 55, 70, 36]
Y = [50, 82, 60, 90, 85, 70, 45, 20, 10, 28, 12, 25, 40, 72, 55, 45]
Q = [0, 4, 3, 5, 6, 2, 5, 4, 3, 6, 5, 4, 2, 3, 5, 2]
d = lambda i, j: math.hypot(X[i] - X[j], Y[i] - Y[j])
viz, v, cabe, falta = [[]], 0, 15, set(range(1, 16))      # vizinho mais próximo que ainda cabe
while falta:
    c = [j for j in falta if Q[j] <= cabe]
    if c:
        v = min(c, key=lambda j: d(v, j)); viz[-1].append(v); cabe -= Q[v]; falta.discard(v)
    else:
        viz.append([]); v, cabe = 0, 15
sol = [("a) cliente mais próximo", viz), ("b) colônia, 300 iterações", [[15, 10, 11, 12], [8, 7, 6], [13, 3, 1, 2], [9], [4, 5, 14]]),
       ("c) ótimo", [[2, 1, 3, 13], [4, 5, 6], [7, 8, 9], [10, 11, 12, 15], [14]])]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
fig, axs = plt.subplots(1, 3, figsize=(10.6, 3.75), gridspec_kw={"wspace": .05})
for ax, (t, rs) in zip(axs, sol):
    assert sorted(sum(rs, [])) == list(range(1, 16)) and all(sum(Q[i] for i in r) <= 15 for r in rs)
    tot = 0
    for k, r in enumerate(rs):
        p = [0] + r + [0]; tot += sum(d(a, b) for a, b in zip(p, p[1:]))
        ax.plot([X[i] for i in p], [Y[i] for i in p], color=COR[k], lw=2, zorder=1)
    ax.scatter(X[1:], Y[1:], s=150, color="#dbe6f5", edgecolor="#2a5b9e", zorder=2)
    ax.scatter(50, 50, s=170, marker="s", color="#f5b84a", edgecolor="#a8650a", zorder=3)
    for i in range(1, 16):
        ax.text(X[i], Y[i], str(i), ha="center", va="center", fontsize=7.5, weight="bold", zorder=4)
    ax.set_title(f"{t}: {tot:.1f}".replace(".", ","), loc="left", fontsize=10, weight="bold"); ax.axis("off"); ax.set_aspect("equal")
    print(t, len(rs), round(tot, 2))
fig.savefig(os.path.join(AQUI, "mo-veiculos.png"), dpi=220, bbox_inches="tight", facecolor="white")
