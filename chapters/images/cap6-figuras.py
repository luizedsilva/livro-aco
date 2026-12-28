#!/usr/bin/env python3
"""Figuras do capítulo 6 e números citados no texto. Uso: python3 cap6-figuras.py [capitulo.qmd]
Lê cap6-dados.json (cap6-experimento.py) e executa o programa de convergência do capítulo."""
import json, os, random, re, statistics as st, subprocess, sys, tempfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = os.path.dirname(os.path.abspath(__file__))
FONTE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "..", "6-convergencia-parametros-e-experimentos.qmd")
AZUL, OCRE, CINZA, TINTA = "#2a5b9e", "#d39a35", "#8a93a0", "#1f2733"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
v = lambda x, c=2: f"{x:.{c}f}".replace(".", ",")
def grava(fig, nome):
    fig.savefig(os.path.join(AQUI, nome), dpi=220, bbox_inches="tight", facecolor="white"); plt.close(fig)

# convergência, com o programa do capítulo mostrando todas as iterações
q = open(FONTE, encoding="utf-8").read()
bl = lambda k: re.search(r"```\{\.c #ex-" + k + r"\}\n(.*?)```", q, re.S).group(1)
main = re.search(r"//\.\.\. incluir aqui a base e as medidas\n(.*?)```", q, re.S).group(1).replace("t == 1 || t % 10 == 0", "1")
with tempfile.TemporaryDirectory() as tmp:
    open(tmp + "/a.c", "w").write(bl("base") + bl("medidas") + main)
    subprocess.run(["gcc", "-O2", "-o", tmp + "/a", tmp + "/a.c", "-lm"], check=True)
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.3))
    for ent, nome, cor, tr in (("1 1 0.1", "Ant System, α = 1", CINZA, ":"), ("1 4 0.1", "Ant System, α = 4", OCRE, "--"), ("2 1 0.1", "MAX-MIN, α = 1", AZUL, "-")):
        L = [list(map(float, l.split())) for l in subprocess.run([tmp + "/a"], input=ent, capture_output=True, text=True).stdout.splitlines()[1:]]
        for k in (0, 1): ax[k].plot([l[0] for l in L], [l[2 + k] for l in L], color=cor, ls=tr, lw=2, label=nome)
ax[0].set(title="arestas diferentes entre duas rotas", ylim=(0, 15)); ax[1].set(title="fator de ramificação (λ = 0,05)", ylim=(0, 20), yticks=range(0, 21, 5))
ax[1].axhline(2, color=TINTA, lw=.7)
for a in ax: a.set_xlabel("iteração"); a.set_xlim(1, 100); a.title.set_size(10)
ax[1].legend(frameon=False); grava(fig, "ex-convergencia.png")

D = {tuple(c): s for c, s in json.load(open(os.path.join(AQUI, "cap6-dados.json")))}
melhor = {}
for k, s in D.items(): melhor[k[1]] = min(melhor.get(k[1], 1e9), s[1])
B, R = (1, 2, 3, 5, 8), (0.02, 0.05, 0.1, 0.2, 0.5)
fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
for a, m, t in zip(ax, (0, 1), ("1.000 rotas", "10.000 rotas")):
    G = [[st.mean(100 * (D[2, i, s, b, r][m] / melhor[i] - 1) for i in range(101, 111) for s in (1, 2)) for r in R] for b in B]
    a.imshow(G, cmap="Blues", norm=matplotlib.colors.LogNorm(.4, 150), aspect="auto")
    for y, l in enumerate(G):
        for x, z in enumerate(l): a.text(x, y, v(z, 1), ha="center", va="center", color="white" if z > 12 else TINTA, weight="bold" if z == min(map(min, G)) else "normal")
    a.set_xticks(range(5), [str(r).replace(".", ",") for r in R]); a.set_yticks(range(5), B); a.set_xlabel("ρ"); a.set_ylabel("β"); a.set_title(t, fontsize=10)
    a.spines[:].set_visible(False); a.tick_params(length=0)
grava(fig, "ex-parametros.png")

A1, A2 = [[D[a, 42, s, 2, .1][1] for s in range(1, 201)] for a in (1, 2)]
dif = sorted(st.mean(D[1, i, s, 2, .1][1] - D[2, i, s, 2, .1][1] for s in (1, 2, 3)) for i in range(201, 231))
fig, ax = plt.subplots(1, 2, figsize=(9, 3.2)); rnd = random.Random(3)
for y, d, cor in ((1, A1, OCRE), (0, A2, AZUL)):
    ax[0].plot(d, [y + rnd.uniform(-.2, .2) for _ in d], "o", ms=3.5, color=cor, alpha=.5, mew=0)
    ax[0].plot([st.mean(d)] * 2, [y - .3, y + .3], color=TINTA, lw=2)
    ax[0].plot(d[:5], [y + .38] * 5, "v", ms=6, color=TINTA)
ax[0].set_yticks([1, 0], ["elitista", "MAX-MIN"]); ax[0].set(ylim=(-.5, 1.6), xlabel="melhor rota"); ax[0].set_title("uma instância, 200 execuções de cada", fontsize=10)
ax[1].barh(range(30), dif, color=[OCRE if d < 0 else AZUL for d in dif], height=.75); ax[1].axvline(0, color=TINTA, lw=.8)
ax[1].set_yticks([]); ax[1].spines["left"].set_visible(False); ax[1].set_xticks([-1, -.5, 0, .5], ["-1,0", "-0,5", "0", "0,5"]); ax[1].set_xlabel("elitista − MAX-MIN"); ax[1].set_title("diferença em 30 instâncias", fontsize=10)
ax[1].text(-1.3, 20, "elitista\nmelhor", color="#8a6014"); ax[1].text(.45, 6, "MAX-MIN\nmelhor", color=AZUL); grava(fig, "ex-comparacao.png")

def perm(a, b, n=20000):
    r = random.Random(1); t = a + b; o = abs(st.fmean(a) - st.fmean(b)); c = 0
    for _ in range(n): r.shuffle(t); c += abs(st.fmean(t[:len(a)]) - st.fmean(t[len(a):])) >= o - 1e-9
    return (c + 1) / (n + 1)
def par(d, n=20000):
    r = random.Random(1); o = abs(sum(d)); return (sum(abs(sum(x * r.choice((-1, 1)) for x in d)) >= o - 1e-9 for _ in range(n)) + 1) / (n + 1)
print("5 x 5", [v(x) for x in A1[:5]], [v(x) for x in A2[:5]], st.mean(A1[:5]), st.mean(A2[:5]), "p", perm(A1[:5], A2[:5]))
print("200 x 200", st.mean(A1), st.stdev(A1), st.mean(A2), st.stdev(A2), "p", perm(A1, A2, 4000))
r = random.Random(1); print("inverte", {n: sum(st.fmean(r.sample(A1, n)) > st.fmean(r.sample(A2, n)) for _ in range(20000)) / 20000 for n in (5, 25, 100)})
print("dif > 0,5 com 5+5:", sum(abs(st.fmean(r.sample(A1, 5)) - st.fmean(r.sample(A2, 5))) > .5 for _ in range(20000)) / 20000)
print("30 instancias", st.mean(dif), "elitista melhor em", sum(d < 0 for d in dif), "p", par(dif))
mb = lambda b, r, i: st.mean(D[2, i, s, b, r][1] for s in (1, 2, 3))
d = [mb(2, .1, i) - mb(5, .1, i) for i in range(201, 231)]
print("beta 2 -> 5", st.mean(mb(2, .1, i) for i in range(201, 231)), st.mean(mb(5, .1, i) for i in range(201, 231)), st.mean(d), "melhora em", sum(x > 0 for x in d), "piora", sum(x < 0 for x in d), "p", par(d))
print("otimo", [sum(x < 56.5325 for x in z) for z in (A1, A2)])
