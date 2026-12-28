#!/usr/bin/env python3
"""Figura do capítulo 8. Uso: python3 cap8-figuras.py"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, OCRE, VERM, TINTA = "#2a5b9e", "#d39a35", "#b3262e", "#1f2733"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, ax = plt.subplots(figsize=(9, 3.1))
def caixa(x, w, cor, tit, txt, ex):
    ax.add_patch(FancyBboxPatch((x, .5), w, 2.1, boxstyle="round,pad=0,rounding_size=.12", fc=cor, alpha=.16, ec="none"))
    ax.add_patch(FancyBboxPatch((x, .5), w, 2.1, boxstyle="round,pad=0,rounding_size=.12", fc="none", ec=cor, lw=1.6))
    ax.text(x + w / 2, 2.2, tit, ha="center", va="center", weight="bold", color=TINTA)
    ax.text(x + w / 2, 1.55, txt, ha="center", va="center", color=TINTA, fontsize=9); ax.text(x + w / 2, .87, ex, ha="center", va="center", color=TINTA, fontsize=9, style="italic")
caixa(0, 2.8, AZUL, "consistente", "nenhuma contradição\nentre os teoremas", "teoremas: p, q")
caixa(3.1, 2.8, OCRE, "inconsistente, não trivial", "há contradição, mas nem\ntudo é teorema", "teoremas: p, ¬p, q")
caixa(6.2, 2.8, VERM, "trivial", "todas as fórmulas\nsão teoremas", "teoremas: p, ¬p, q, ¬q, r, ¬r, …")
def chave(a, b, y, t):
    d = .1 if y > 1.5 else -.1
    ax.plot([a, a, b, b], [y - d, y, y, y - d], color=TINTA, lw=1.1); ax.text((a + b) / 2, y + 1.6 * d, t, ha="center", va="center", color=TINTA, fontsize=9.5)
chave(0, 2.8, 2.85, "permitidas pela lógica clássica"); chave(6.2, 9, 2.85, "permitidas pela lógica clássica")
chave(0, 9, .25, "permitidas por uma lógica paraconsistente")
ax.set(xlim=(-.1, 9.1), ylim=(-.1, 3.2)); ax.axis("off")
fig.savefig(os.path.join(AQUI, "nc-teorias.png"), dpi=220, bbox_inches="tight", facecolor="white")
