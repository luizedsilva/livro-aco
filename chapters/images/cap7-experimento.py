#!/usr/bin/env python3
"""Experimento e figuras do capítulo 7. Uso: python3 cap7-experimento.py [capitulo.qmd]
Compila as funções em C do próprio capítulo. Leva menos de um minuto."""
import math, os, re, statistics as st, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = os.path.dirname(os.path.abspath(__file__))
q = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "..", "7-formigas-no-dominio-continuo.qmd"), encoding="utf-8").read()
bl = lambda k: re.search(r"```\{\.c #co-" + k + r"\}\n(.*?)```", q, re.S).group(1)
AZUL, OCRE, CINZA, TINTA, VERDE = "#2a5b9e", "#d39a35", "#8a93a0", "#1f2733", "#2c7a34"
FUN = r'''
#include <stdlib.h>
int F, nv;
double objetivo(double x[]) {
    int i; double s = 0;
    for (i = 0; i < nv; i++) {
        if (F == 0) s += x[i] * x[i];
        if (F == 1) s += x[i] * x[i] - 10 * cos(2 * PI * x[i]) + 10;
        if (F == 2 && i < nv - 1) s += 100 * (x[i+1] - x[i]*x[i]) * (x[i+1] - x[i]*x[i]) + (1 - x[i]) * (1 - x[i]);
    }
    return s;
}
'''
MAIN = r'''
int main(int c, char **v) {              /* F n metodo q semente avaliacoes */
    int j, t, av = atoi(v[6]); double x[MAXN], f, b = 1e30; (void) c;
    F = atoi(v[1]); n = nv = atoi(v[2]); q = atof(v[4]); semente = atoi(v[5]) * 7919u + 1; k = 50;
    for (j = 0; j < n; j++) { inf[j] = -5; sup[j] = 5; }
    for (j = 0; j < 50; j++) sorteio();
    if (atoi(v[3]) == 0) { for (t = 0; t < av; t++) { for (j = 0; j < n; j++) x[j] = -5 + 10 * sorteio(); f = objetivo(x); if (f < b) b = f; } }
    else { inicia(); for (t = k; t < av; t += m) itera(); b = arq[0].f; }
    printf("%g\n", b); return 0;
}
'''
FOTO = r'''
int main(void) {
    int t, i, a; double x;
    inf[0] = 0; sup[0] = 10; inicia();
    for (t = 0; t <= 20; t++) {
        if (t == 0 || t == 10 || t == 20) {
            for (i = 0; i < k; i++) printf("%.6f %.6f ", arq[i].x[0], arq[i].f); printf("\n");
            for (a = 0; a <= 1000; a++) { double s = 0; x = a / 100.0;
                for (i = 0; i < k; i++) { double g = desvio(i, 0); s += p[i] * exp(-(x - arq[i].x[0]) * (x - arq[i].x[0]) / (2 * g * g)) / (g * sqrt(2 * PI)); }
                printf("%.6f ", s); }
            printf("\n");
        }
        itera();
    }
    return 0;
}
'''
with tempfile.TemporaryDirectory() as d:
    for nome, src in (("e", bl("sorteio") + FUN + bl("arquivo") + bl("constroi") + MAIN), ("f", bl("sorteio") + bl("vales") + bl("arquivo") + bl("constroi") + FOTO)):
        open(f"{d}/{nome}.c", "w").write(src); subprocess.run(["gcc", "-O2", "-w", "-o", f"{d}/{nome}", f"{d}/{nome}.c", "-lm"], check=True)
    foto = [list(map(float, l.split())) for l in subprocess.run([d + "/f"], capture_output=True, text=True).stdout.splitlines()]
    casos = [(F, n, m, qq, s) for F in (0, 1, 2) for n in (2, 5, 10) for m, qq in ((0, 0), (1, .0001), (1, .1), (1, .5)) for s in range(1, 31)]
    roda = lambda c: float(subprocess.run([d + "/e", *map(str, c), "10000"], capture_output=True, text=True).stdout)
    with ThreadPoolExecutor(6) as ex: R = dict(zip(casos, ex.map(roda, casos)))
for F, nome in enumerate(("esfera", "Rastrigin", "Rosenbrock")):
    for n in (2, 5, 10):
        print("%-11s n=%-3d" % (nome, n), "  ".join("%s mediana %.2g certos %d" % ("acaso" if m == 0 else f"q={qq}", st.median(v), sum(x < 1e-4 for x in v)) for m, qq in ((0, 0), (1, .0001), (1, .1), (1, .5)) for v in [[R[F, n, m, qq, s] for s in range(1, 31)]]))

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
def grava(fig, nome):
    for ax in fig.axes: ax.yaxis.set_major_formatter(lambda x, _: f"{x:g}".replace(".", ","))   # vírgula decimal
    fig.savefig(os.path.join(AQUI, nome), dpi=220, bbox_inches="tight", facecolor="white"); plt.close(fig)
f = lambda x: .15 * (x - 6.5) ** 2 + 1.5 * (1 - math.cos(2.4 * (x - 6.5))); X = [i / 100 for i in range(1001)]
fig, axs = plt.subplots(2, 3, figsize=(10, 4.3), sharex=True, height_ratios=[1.5, 1])
for c, t in enumerate((0, 10, 20)):
    a, d = foto[2 * c], foto[2 * c + 1]; ax = axs[0][c]
    ax.plot(X, [f(x) for x in X], color=CINZA, lw=1.5); ax.plot(a[0::2], a[1::2], "o", color=AZUL, ms=6, mec="white", mew=.6); ax.plot(a[0], a[1], "o", color=OCRE, ms=7, mec="white", mew=.6)
    ax.set_title(f"iteração {t}", fontsize=10); axs[1][c].fill_between(X, d, color=AZUL, alpha=.3, lw=0); axs[1][c].plot(X, d, color=AZUL, lw=1.5); axs[1][c].set(xlabel="x", ylim=(0, None), xlim=(0, 10))
axs[0][0].set_ylabel("f(x)"); axs[1][0].set_ylabel("densidade"); fig.align_ylabels(); grava(fig, "co-arquivo.png")

fig, axs = plt.subplots(1, 2, figsize=(9, 2.7))
axs[0].bar(range(1, 7), [0, .05, .45, .12, .08, .30], color=AZUL, width=.65); axs[0].set(xlabel="próxima cidade", ylabel="probabilidade", xticks=range(1, 7)); axs[0].set_title("escolha discreta: uma tabela", fontsize=10)
N = lambda x, m, s: math.exp(-(x - m) ** 2 / (2 * s * s)) / (s * math.sqrt(2 * math.pi))
g = [(.6, 3, .8), (.4, 6.8, .6)]; y = [sum(w * N(x, m, s) for w, m, s in g) for x in X]
for w, m, s in g: axs[1].plot(X, [w * N(x, m, s) for x in X], color=OCRE, lw=1.6, ls="--", zorder=5)
axs[1].plot(X, y, color=AZUL, lw=2); axs[1].fill_between(X, y, where=[4 <= x <= 5 for x in X], color=AZUL, alpha=.3, lw=0)
print("area 4 a 5", sum(v for x, v in zip(X, y) if 4 <= x < 5) / 100)
axs[1].set(xlabel="valor da variável", ylabel="densidade", xlim=(0, 10), ylim=(0, None)); axs[1].set_title("escolha contínua: uma densidade", fontsize=10); fig.tight_layout(); grava(fig, "co-densidade.png")
