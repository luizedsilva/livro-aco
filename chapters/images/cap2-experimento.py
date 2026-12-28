#!/usr/bin/env python3
"""Experimento e figuras do capítulo 2. Uso: python3 cap2-experimento.py [capitulo.qmd]
Compila as funções em C do próprio capítulo com 50 e 200 cidades. Leva menos de um minuto."""
import math, os, re, statistics as st, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = os.path.dirname(os.path.abspath(__file__))
FONTE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "..", "2-heuristicas-e-busca-local.qmd")
q = open(FONTE, encoding="utf-8").read()
bl = lambda k: re.search(r"```\{\.c #hb-" + k + r"\}\n(.*?)```", q, re.S).group(1)
AZUL, OCRE, CINZA, TINTA, VERM, VERDE = "#2a5b9e", "#d39a35", "#8a93a0", "#1f2733", "#b3262e", "#2c7a34"
C = "".join(bloco_ for bloco_ in map(bl, ("base", "vizinho", "doisopt", "acaso", "perturba"))) + r'''
#include <stdlib.h>
/* metodo instancia semente buscas */
int main(int argc, char **argv) {
    int m = atoi(argv[1]), n = atoi(argv[4]), a[N], r[N], k, i; double c, melhor; (void) argc;
    semente = atoi(argv[2]); sorteiacidades(); semente = atoi(argv[3]) * 7919u;
    if (m == 0 || m == 2 || m == 4) vizinhomaisproximo(sorteio() * N, a); else rotaaoacaso(a);
    if (m == 0 || m == 5) { printf("1 %.4f\n", comprimento(a)); return 0; }
    doisopt(a); melhor = comprimento(a); printf("1 %.4f\n", melhor);
    for (k = 2; k <= n; k++) {
        if (m == 3) rotaaoacaso(r); else perturba(a, r);
        doisopt(r); c = comprimento(r);
        if (m == 3) printf("%d %.4f\n", -k, c);
        if (c < melhor - 1e-9) { melhor = c; for (i = 0; i < N; i++) a[i] = r[i]; }
        if (k % 10 == 0) printf("%d %.4f\n", k, melhor);
    }
    return 0;
}
'''
NOMES = {5: "rota ao acaso", 0: "vizinho mais próximo", 1: "2-opt a partir do acaso", 2: "2-opt a partir do vizinho",
         3: "2-opt, 1.000 reinícios", 4: "busca local iterada, 1.000"}
with tempfile.TemporaryDirectory() as tmp:
    open(tmp + "/e.c", "w").write(C)
    for n in (20, 50, 200): subprocess.run(["gcc", "-O2", f"-DN={n}", "-o", f"{tmp}/e{n}", tmp + "/e.c", "-lm"], check=True)
    def roda(c):
        n, m, i, s = c; t = time.time()
        o = subprocess.run([f"{tmp}/e{n}", str(m), str(i), str(s), "1000" if m in (3, 4) else "1"], capture_output=True, text=True, check=True).stdout
        return [(int(a), float(b)) for a, b in map(str.split, o.splitlines())], time.time() - t
    casos = [(n, m, i, s) for n in (50, 200) for m in NOMES for i in range(301, 311) for s in ((1, 2, 3) if m in (3, 4) else range(1, 21))]
    casos.append((20, 3, 42, 1))
    with ThreadPoolExecutor(6) as ex: R = dict(zip(casos, ex.map(roda, casos)))
ref = {}
for (n, m, i, s), (o, _) in R.items(): ref[n, i] = min(ref.get((n, i), 1e9), min(b for _, b in o))
final = lambda o: [b for a, b in o if a > 0][-1]
for n in (50, 200):
    for m, nome in NOMES.items():
        v = [(100 * (final(o) / ref[n, i] - 1), t) for (nn, mm, i, s), (o, t) in R.items() if (nn, mm) == (n, m)]
        print(n, "%-28s desvio %.2f%%  dp %.2f  %.3fs" % (nome, st.mean(x[0] for x in v), st.stdev(x[0] for x in v), st.mean(x[1] for x in v)))
loc = [b for _, b in R[20, 3, 42, 1][0] if _ < 0]
print("20 cidades: reinicios", len(loc), "no otimo", sum(x < 34.378 for x in loc), "comprimentos distintos", len({round(x, 3) for x in loc}), "menor", min(loc), "maior", max(loc))

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
def grava(fig, nome): fig.savefig(os.path.join(AQUI, nome), dpi=220, bbox_inches="tight", facecolor="white"); plt.close(fig)
SEIS = [(2, 2), (0, 5), (4, 3), (5, 0), (5, 7), (7, 3)]
fig, axs = plt.subplots(1, 2, figsize=(8, 3.9))
for ax, rota, dest, cor, tit in ((axs[0], [1, 3, 6, 4, 5, 2], [(3, 6), (4, 5)], VERM, "vizinho mais próximo: 24,832"), (axs[1], [1, 3, 4, 6, 5, 2], [(3, 4), (6, 5)], VERDE, "depois da troca: 22,467")):
    for a, b in zip(rota, rota[1:] + rota[:1]):
        e = (a, b) in dest; ax.plot(*zip(SEIS[a - 1], SEIS[b - 1]), color=cor if e else AZUL, lw=3 if e else 2, ls="--" if e else "-", zorder=1)
    for i, (x, y) in enumerate(SEIS):
        ax.plot(x, y, "o", ms=20, mfc="#f3b64c" if i == 0 else "white", mec=AZUL, mew=1.4, zorder=3); ax.text(x, y, i + 1, ha="center", va="center", weight="bold", color=TINTA, zorder=4)
    ax.set(xlim=(-.8, 7.8), ylim=(-.9, 7.8), aspect="equal"); ax.axis("off"); ax.set_title(tit, fontsize=10)
grava(fig, "hb-doisopt.png")
fig, ax = plt.subplots(1, 2, figsize=(9, 3.3))
ax[0].hist(loc, bins=[34.25 + .25 * k for k in range(32)], color=AZUL, edgecolor="white", lw=.6); ax[0].set(xlabel="comprimento do ótimo local", ylabel="número de reinícios"); ax[0].set_title("20 cidades: onde o 2-opt para", fontsize=10)
for m, cor, tr, nome in ((3, OCRE, "--", "reinícios ao acaso"), (4, AZUL, "-", "busca local iterada")):
    cs = [[(a, 100 * (b / ref[200, i] - 1)) for a, b in o if a > 0] for (n, mm, i, s), (o, _) in R.items() if (n, mm) == (200, m)]
    ax[1].plot([a for a, _ in cs[0]], [st.mean(c[k][1] for c in cs) for k in range(len(cs[0]))], color=cor, ls=tr, lw=2, label=nome)
ax[1].set(xlabel="buscas locais", ylabel="desvio médio (%)", ylim=(0, 12), xlim=(0, 1000)); ax[1].set_title("200 cidades: dois modos de continuar", fontsize=10); ax[1].legend(frameon=False)
ax[1].set_xticks([0, 250, 500, 750, 1000], ["0", "250", "500", "750", "1.000"]); grava(fig, "hb-otimos.png")
