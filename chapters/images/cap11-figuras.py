#!/usr/bin/env python3
"""Figuras do capítulo 11. Uso: python3 cap11-figuras.py  (lê cap11-dados.json)"""
import json
import os
import statistics as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, OCRE, CINZA, TINTA, VERDE, VERM = "#2a5b9e", "#d39a35", "#8a93a0", "#1f2733", "#2c7a34", "#b3262e"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
D = json.load(open(os.path.join(AQUI, "cap11-dados.json")))
v = lambda x, c=1: f"{x:.{c}f}".replace(".", ",")


def salva(fig, nome):
    fig.savefig(os.path.join(AQUI, nome), dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def limpa(ax):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color="#e6e8ec", lw=.8); ax.set_axisbelow(True)


# 1. A posição da segunda vizinha entre a pior e a melhor
fig, axs = plt.subplots(2, 1, figsize=(8, 3.3), gridspec_kw={"hspace": .75})
for ax, c, a in ((axs[0], "na cidade c4", {"c3": .0490, "c1": .0409, "c6": .0409, "c2": .0098, "c5": .0100}),
                 (axs[1], "na cidade c3", {"c1": .0980, "c6": .0544, "c4": .0490, "c5": .0313, "c2": .0266})):
    y, x = min(a.values()), max(a.values()); z = sorted(a.values())[-2]
    la = (z - y) / (x - y)
    ax.axvspan(0, .4, color=VERDE, alpha=.16, lw=0); ax.axvspan(.4, 1.0, color=OCRE, alpha=.16, lw=0)
    ax.plot([0, 1], [0, 0], color=TINTA, lw=1)
    for n, t in a.items():
        p = (t - y) / (x - y); q = t in (y, z, x)
        ax.scatter(p, 0, s=70 if q else 32, color=VERM if t == z else (AZUL if q else CINZA), zorder=5, clip_on=False)
        if q and n == min(m for m in a if a[m] == t):   # empate: um rótulo só
            ax.text(p, .42, " e ".join(sorted(m for m in a if a[m] == t)), ha="center", weight="bold", color=TINTA)
    ax.text(-.03, .42, "pior", ha="right", color=TINTA, fontsize=9); ax.text(1.03, .42, "melhor", ha="left", color=TINTA, fontsize=9)
    ax.text(la, -.75, f"λ = {v(la, 2)}", ha="center", color=VERM, weight="bold", fontsize=9.5)
    ax.text(.2, 1.12, "segue direto", ha="center", color=VERDE, fontsize=9); ax.text(.7, 1.12, "sorteia", ha="center", color="#8a5f12", fontsize=9)
    ax.set_title(c, loc="left", fontsize=10, weight="bold", x=-.13, y=1.12)
    ax.set(xlim=(0, 1), ylim=(-1, 1)); ax.axis("off")
salva(fig, "fp-lambda.png")

# 2. A especialidade
fig, axs = plt.subplots(1, 2, figsize=(9, 3.7), gridspec_kw={"wspace": .28})
T = [i / 200 for i in range(201)]
for d, cor, px in ((.2, VERM, .2), (.5, OCRE, .32), (1, TINTA, .5), (2, VERDE, .62), (5, AZUL, .75)):
    for ax, f in ((axs[0], lambda t: 1 - t ** d), (axs[1], lambda t: t ** d)):
        ax.plot(T, [f(t) for t in T], color=cor, lw=2)
        ax.text(px, f(px), "δ=" + str(d).replace(".", ","), color=cor, fontsize=9, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=1))
for ax, y, t in ((axs[0], "especialidade ε", "ε cai ao longo das iterações"), (axs[1], "maior λ que ainda dá V", "o λ aceito para seguir direto sobe")):
    limpa(ax); ax.set(xlim=(0, 1), ylim=(0, 1), xlabel="iteração t / N", ylabel=y, xticks=[0, .5, 1], yticks=[0, .5, 1]); ax.set_title(t, fontsize=10)
    ax.set_xticklabels(["0", "0,5", "1"]); ax.set_yticklabels(["0", "0,5", "1"])
salva(fig, "fp-especialidade.png")

# 3. Convergência em 76 cidades
fig, axs = plt.subplots(1, 3, figsize=(10.6, 3.5), gridspec_kw={"wspace": .3})
ROT = {"0": ("MAX-MIN", CINZA), "0.5": ("δ = 0,5", OCRE), "1": ("δ = 1", TINTA), "5": ("δ = 5", AZUL)}
for ax, n, t in zip(axs, ("dir", "dist", "melhor"), ("decisões sem sorteio (%)", "distância entre rotas", "melhor rota até a iteração")):
    for k, (r, cor) in ROT.items():
        y = [100 * q if n == "dir" else q for q in D["conv"][k][n]]
        ax.plot(range(1, 301), y, color=cor, lw=2, ls="--" if k == "0" else "-", label=r)
    limpa(ax); ax.set(xlim=(1, 300), xlabel="iteração", xticks=[1, 100, 200, 300]); ax.set_title(t, fontsize=10)
axs[0].set_ylim(0, 102); axs[1].set_ylim(0, 66); axs[2].set_ylim(530, 800)
axs[2].axhline(538, color=VERDE, lw=1); axs[2].text(6, 541, "ótimo: 538", color=VERDE, fontsize=8.5, va="bottom")
axs[2].legend(frameon=False, fontsize=9)
salva(fig, "fp-convergencia.png")

# 4. As quatro instâncias do artigo
OT = {"ch150": 6528, "tsp225": 3916, "a280": 2579, "pcb442": 50778}
fig, axs = plt.subplots(1, 4, figsize=(10.6, 3.4), sharey=True, gridspec_kw={"wspace": .1})
for ax, (i, d) in zip(axs, D["artigo"].items()):
    g = lambda L: (100 * (st.mean(L) / OT[i] - 1), 100 * 1.96 * st.stdev(L) / len(L) ** .5 / OT[i])
    m, e = g(d["mmas"]); ax.axhspan(m - e, m + e, color=CINZA, alpha=.3, lw=0); ax.axhline(m, color=TINTA, ls="--", lw=1.4)
    ks = sorted(d["para"], key=float)
    for n, k in enumerate(ks):
        a, b = g(d["para"][k]); ax.errorbar(n, a, b, fmt="o", color=AZUL, ms=5, lw=1.4)
    limpa(ax); ax.set_title(i, fontsize=10.5, weight="bold"); ax.set_xticks(range(9)); ax.set_xticklabels([k.replace(".0", "").replace(".", ",") for k in ks], fontsize=7.5)
    ax.set_xlabel("δ"); ax.set_ylim(0, 6.6)
    baixo = i == "tsp225"
    ax.text(8.3, m - e - .12 if baixo else m + e + .1, "MAX-MIN", ha="right", va="top" if baixo else "baseline", fontsize=8.5, color=TINTA)
axs[0].set_ylabel("acima do ótimo (%)")
salva(fig, "fp-artigo.png")

# 5. O efeito de rho com 100 iterações, nas 30 instâncias de teste
m = {}
for N, d, r, k, s, L in D["sorteadas"]:
    if s < 3:
        m.setdefault((N, d, r, k), []).append(L)
m = {k: st.mean(x) for k, x in m.items()}
ref = {k: min(m[500, d, .02, k] for d in (0, .5, 1, 2, 5, 9)) for k in range(11, 41)}
RHO = (.02, .05, .1, .2, .5)
fig, ax = plt.subplots(figsize=(6.6, 3.7))
for d, rot, cor, ls in ((0, "MAX-MIN", CINZA, "--"), (.5, "δ = 0,5", OCRE, "-"), (1, "δ = 1", TINTA, "-")):
    y = [st.mean(100 * (m[100, d, r, k] / ref[k] - 1) for k in ref) for r in RHO]
    ax.plot(range(5), y, color=cor, lw=2.2, ls=ls, marker="o", ms=6, label=rot)
    print(rot, [round(q, 1) for q in y])
limpa(ax); ax.set(xticks=range(5), xlabel="taxa de evaporação ρ", ylabel="acima da referência (%)", ylim=(0, 33))
ax.set_xticklabels([str(r).replace(".", ",") for r in RHO]); ax.legend(frameon=False)
salva(fig, "fp-rho.png")
