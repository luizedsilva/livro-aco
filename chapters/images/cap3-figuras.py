#!/usr/bin/env python3
"""Figuras do capítulo 3. Uso: python3 cap3-figuras.py [capitulo.qmd]
Compila as funções em C do próprio capítulo. Leva poucos segundos."""
import os, re, subprocess, sys, tempfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = os.path.dirname(os.path.abspath(__file__))
q = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "..", "3-das-formigas-ao-algoritmo.qmd"), encoding="utf-8").read()
bl = lambda k: re.search(r"```\{\.c #fo-" + k + r"\}\n(.*?)```", q, re.S).group(1)
AZUL, OCRE, CINZA, TINTA = "#2a5b9e", "#d39a35", "#8a93a0", "#1f2733"
C = bl("sorteio") + bl("ponte") + r'''
int main(void) {
    int s, k, a, b;
    resume(20, 0, 0, 1000); resume(28, 0, 0, 1000); resume(40, 0, 0, 1000); resume(40, 0, 1000, 2000);
    semente = 42;
    for (s = 0; s < 8; s++) {
        a = b = 0;
        for (k = 1; k <= 1000; k++) { if (sorteio() < chance(a, b)) a++; else b++; printf("%.4f ", 100 * chance(a, b)); }
        printf("\n");
    }
    return 0;
}
'''
with tempfile.TemporaryDirectory() as t:
    open(t + "/a.c", "w").write(C); subprocess.run(["gcc", "-O2", "-o", t + "/a", t + "/a.c"], check=True)
    L = [list(map(float, l.split())) for l in subprocess.run([t + "/a"], capture_output=True, text=True).stdout.splitlines()]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
def grava(fig, nome): fig.savefig(os.path.join(AQUI, nome), dpi=220, bbox_inches="tight", facecolor="white"); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 3))
for c in L[4:]: ax.plot(range(1, 1001), c, color=AZUL if c[-1] > 50 else OCRE, lw=1.4)
ax.axhline(50, color=CINZA, lw=.8, ls=":"); ax.set(xlabel="formigas que já passaram", ylabel="chance do ramo de cima (%)", ylim=(0, 100), xlim=(0, 1000))
ax.set_xticks([0, 250, 500, 750, 1000], ["0", "250", "500", "750", "1.000"]); grava(fig, "fo-iguais.png")

fig, axs = plt.subplots(1, 4, figsize=(10, 2.8), sharey=True)
for ax, v, tit in zip(axs, L, ("ramos iguais", "longo = 1,4 × curto", "longo = 2 × curto", "curto aberto depois")):
    ax.bar([10, 30, 50, 70, 90], [x / 10 for x in v], width=18, color=AZUL); ax.set_title(tit, fontsize=10); ax.set(xlabel="% no ramo curto", xticks=[0, 50, 100], ylim=(0, 100))
axs[0].set_ylabel("% das simulações"); axs[0].set_xlabel("% no ramo de cima"); print(L[:4]); grava(fig, "fo-razao.png")

# a ponte: ninho, alimento e os dois ramos em dois instantes
fig, axs = plt.subplots(1, 2, figsize=(9, 2.9))
import numpy as np
u = np.linspace(0, 1, 201); X = 10 * u
cima, baixo = 1.1 * np.sin(np.pi * u), -3.6 * np.sin(np.pi * u)
comp = lambda y: np.concatenate([[0], np.cumsum(np.hypot(np.diff(X), np.diff(y)))])
for ax, seg, tit in ((axs[0], 20, "20 s: as do ramo curto chegam"), (axs[1], 40, "40 s: as do ramo longo chegam")):
    for y, dur, cor in ((cima, 20, AZUL), (baixo, 40, OCRE)):
        ax.plot(X, y, color="#e3e7ec", lw=19, solid_capstyle="round", zorder=1)
        s = comp(y) / comp(y)[-1]
        gx, gy = np.gradient(X), np.gradient(y); m = np.hypot(gx, gy)
        def em(f, lado):         # cada sentido anda de um lado da ponte
            return np.interp(f, s, X - lado * .2 * gy / m), np.interp(f, s, y + lado * .2 * gx / m)
        for saida in range(0, seg + 1, 4):
            f = (seg - saida) / dur
            if f <= 1:
                a, b = em(f, 1); ax.plot(a, b, "o", color=cor, ms=5, zorder=3); a, b = em(1 - f, -1); ax.plot(a, b, "o", mfc="white", mec=cor, mew=1.4, ms=5, zorder=3)
    for x, n in ((-.9, "ninho"), (10.9, "alimento")): ax.text(x, 0, n, ha="right" if x < 0 else "left", va="center", color=TINTA)
    ax.set(xlim=(-3, 14), ylim=(-4.3, 1.9)); ax.axis("off"); ax.set_title(tit, fontsize=10)
grava(fig, "fo-ponte.png")
