#!/usr/bin/env python3
"""Experimento e figuras do capítulo 5. Uso: python3 cap5-experimento.py [capitulo.qmd]
Tira as funções em C do próprio capítulo, compila com 50 cidades (gcc) e executa cada
algoritmo com 25 sementes, em até 100.000 rotas; a busca local, com 200 cidades.
Leva cerca de dois minutos em seis núcleos."""
import os, re, statistics as st, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
AQUI = os.path.dirname(os.path.abspath(__file__))
FONTE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "..", "5-variantes-da-colonia-de-formigas.qmd")
RODADAS, MARCOS = 25, (1000, 10000, 100000)          # rotas construídas em que se anota a melhor
qmd = open(FONTE, encoding="utf-8").read()
bloco = lambda k: re.search(r"```\{\.c #va-" + k + r"\}\n(.*?)```", qmd, re.S).group(1)
C = "".join(bloco(k) for k in ("base", "comum", "elite", "acs", "mmas", "doisopt"))
C = C.replace("#define N 20", "#ifndef N\n#define N 50\n#endif").replace("#define M 20", "#define M 50")
# mesmas contas, com a visibilidade elevada a beta guardada numa tabela
C = C.replace("pow(1 / d[i][j], beta)", "vis[i][j]").replace("double alfa = 1,", "double vis[N][N];\ndouble alfa = 1,")
C += r'''
#include <stdlib.h>
int main(int argc, char **argv) {
    int alg = atoi(argv[1]), s = atoi(argv[2]), total_ = atoi(argv[3]), m, t, k, i, ib, feitas = 0;
    double soma, nn; int p[N];
    (void) argc;
    sorteiacidades(); semente = s * 7919u;
    for (i = 0; i < N; i++) for (k = 0; k < N; k++) vis[i][k] = i == k ? 0 : pow(1 / d[i][k], beta);
    nn = vizinhomaisproximo();
    rho = alg == 4 ? 0.02 : 0.1; m = alg == 3 ? 10 : M;
    tau0 = 1 / (N * nn); calculalimites(nn);
    iniciaferomonio(alg <= 2 ? M / nn : alg == 3 ? tau0 : taumax);
    for (t = 1; feitas < total_; t++) {
        if (alg == 3) constroiacs(m);
        else if (alg == 7) {                 /* rotas ao acaso, sem colônia */
            for (k = 0; k < m; k++) {
                for (i = 0; i < N; i++) p[i] = i;
                for (i = N - 1; i > 0; i--) { int j = sorteio() * (i + 1), a = p[i]; p[i] = p[j]; p[j] = a; }
                for (i = 0; i < N; i++) rota[k][i] = p[i];
            }
        } else constroisolucoes();
        for (soma = 0, k = 0; k < m; k++) {
            if (alg >= 6) doisopt(rota[k]);
            comp[k] = comprimento(rota[k]); soma += comp[k];
        }
        for (; k < M; k++) comp[k] = 1e30;
        ib = melhordaiteracao();
        if (alg == 0) atualizaelitista(0);
        else if (alg == 1) atualizaelitista(M);
        else if (alg == 2) atualizaranking(6);
        else if (alg == 3) atualizaglobal();
        else if (alg <= 6) atualizammas(ib);
        feitas += m;
        if (feitas % 50 == 0 && (feitas <= 1000 || feitas % 1000 == 0)) printf("%d %.4f %.4f\n", feitas, melhor, soma / m);
    }
    return 0;
}
'''
NOMES = ["Ant System", "Elitista (e = 50)", "Ranking (w = 6)", "ACS", "MAX-MIN (ρ = 0,02)", "MAX-MIN (ρ = 0,1)",
         "MAX-MIN com 2-opt", "2-opt de rotas ao acaso"]
with tempfile.TemporaryDirectory() as tmp:
    fonte = os.path.join(tmp, "e.c"); open(fonte, "w").write(C)
    for n in (50, 200):
        subprocess.run(["gcc", "-O2", "-Wall", f"-DN={n}", "-o", os.path.join(tmp, f"e{n}"), fonte, "-lm"], check=True)
    def roda(c):
        n, a, s, total = c; i = time.time()
        o = subprocess.run([os.path.join(tmp, f"e{n}"), str(a), str(s), str(total)], capture_output=True, text=True, check=True).stdout
        return [tuple(map(float, l.split())) for l in o.splitlines()], time.time() - i
    casos = [(50, a, s, 100000) for a in range(6) for s in range(1, RODADAS + 1)]
    casos += [(n, a, s, t) for n, t in ((50, 1000), (200, 5000)) for a in (6, 7) for s in range(1, RODADAS + 1)]
    with ThreadPoolExecutor(6) as ex: saida = list(ex.map(roda, casos))
R, T = {}, {}
for (n, a, s, t), (o, seg) in zip(casos, saida): R.setdefault((n, a), []).append(o); T.setdefault((n, a), []).append(seg)
em = lambda r, n: next(x[1] for x in r if x[0] == n)
for n, algs, marcos in ((50, range(6), MARCOS), (50, (6, 7), (50, 1000)), (200, (6, 7), (1000, 5000))):
    otimo = min(r[-1][1] for k in R if k[0] == n for r in R[k])
    print("%d cidades, melhor de todas %.4f, marcos %s" % (n, otimo, marcos))
    for a in algs:
        q = R[n, a]; v = [[em(r, m) for r in q] for m in marcos]
        print("  %-24s %s  dp %.2f  chegou %2d/%d  media final %.2f  %.2fs" % (NOMES[a], "  ".join("%.2f" % st.mean(x) for x in v),
            st.stdev(v[-1]), sum(x < otimo + 1e-3 for x in v[-1]), RODADAS, st.mean(r[-1][2] for r in q), st.mean(T[n, a])))
R = {a: R[50, a] for a in range(6)}; otimo = min(r[-1][1] for a in R for r in R[a])

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fig, ax = plt.subplots(figsize=(7.2, 3.9))
for a, cor, tr in ((0, "#8a93a0", ":"), (1, "#7a5195", "-."), (2, "#2f8f5b", (0, (5, 1))), (3, "#d39a35", "--"), (4, "#2a5b9e", "-")):
    xs = [x[0] for x in R[a][0]]
    ax.plot(xs, [st.mean(r[i][1] for r in R[a]) for i in range(len(xs))], color=cor, ls=tr, lw=2, label=NOMES[a])
ax.axhline(otimo, color="#1f2733", lw=.8); ax.text(100000, otimo - .8, "melhor conhecida", ha="right", va="top", fontsize=9)
ax.set(xscale="log", xlim=(50, 100000), ylim=(48, 115), xlabel="rotas construídas", ylabel="melhor rota (média de 25 execuções)")
ax.set_xticks([100, 1000, 10000, 100000], ["100", "1.000", "10.000", "100.000"]); ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False); fig.savefig(os.path.join(AQUI, "va-comparacao.png"), dpi=220, bbox_inches="tight", facecolor="white")
