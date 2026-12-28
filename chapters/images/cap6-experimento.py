#!/usr/bin/env python3
"""Experimentos e figuras do capítulo 6. Uso: python3 cap6-experimento.py
Usa as funções em C do capítulo 5, com 50 cidades. Leva cerca de um minuto em seis núcleos."""
import json, os, random, re, statistics as st, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__))
qmd = open(os.path.join(AQUI, "..", "5-variantes-da-colonia-de-formigas.qmd"), encoding="utf-8").read()
bloco = lambda k: re.search(r"```\{\.c #va-" + k + r"\}\n(.*?)```", qmd, re.S).group(1)
C = "".join(bloco(k) for k in ("base", "comum", "elite", "mmas"))
C = C.replace("#define N 20", "#define N 50").replace("#define M 20", "#define M 50")
C = C.replace("pow(1 / d[i][j], beta)", "vis[i][j]").replace("double alfa = 1,", "double vis[N][N];\ndouble alfa = 1,")
C += r'''
#include <stdlib.h>
/* algoritmo instancia semente beta rho */
int main(int argc, char **argv) {
    int alg = atoi(argv[1]), i, k, t, ib; double nn; (void) argc;
    semente = atoi(argv[2]); sorteiacidades(); semente = atoi(argv[3]) * 7919u;
    beta = atof(argv[4]); rho = atof(argv[5]); nn = vizinhomaisproximo();
    for (i = 0; i < N; i++) for (k = 0; k < N; k++) vis[i][k] = i == k || d[i][k] == 0 ? 1e6 : pow(1 / d[i][k], beta);
    calculalimites(nn); iniciaferomonio(alg == 1 ? M / nn : taumax);
    for (t = 1; t <= 200; t++) {
        constroisolucoes(); ib = melhordaiteracao();
        if (alg == 1) atualizaelitista(M); else atualizammas(ib);
        if (t == 20 || t == 200) printf("%.4f ", melhor);
    }
    return 0;
}
'''
BETAS, RHOS = (1, 2, 3, 5, 8), (0.02, 0.05, 0.1, 0.2, 0.5)
TREINO, TESTE = range(101, 111), range(201, 231)
grade = [(2, i, s, b, r) for b in BETAS for r in RHOS for i in TREINO for s in (1, 2)]
uma = [(a, 42, s, 2, 0.1) for a in (1, 2) for s in range(1, 201)]
varias = [(a, i, s, 2, 0.1) for a in (1, 2) for i in TESTE for s in (1, 2, 3)]
ajuste = [(2, i, s, b, r) for i in TESTE for s in (1, 2, 3) for b, r in ((5, 0.1), (5, 0.2), (3, 0.1))]
with tempfile.TemporaryDirectory() as tmp:
    exe = os.path.join(tmp, "e"); open(exe + ".c", "w").write(C)
    subprocess.run(["gcc", "-O2", "-Wall", "-o", exe, exe + ".c", "-lm"], check=True)
    casos = list(dict.fromkeys(grade + uma + varias + ajuste))
    f = lambda c: list(map(float, subprocess.run([exe, *map(str, c)], capture_output=True, text=True, check=True).stdout.split()))
    with ThreadPoolExecutor(6) as ex: saida = list(ex.map(f, casos))
json.dump([[c, s] for c, s in zip(casos, saida)], open(os.path.join(AQUI, "cap6-dados.json"), "w"))
print(len(casos), "execuções gravadas em cap6-dados.json")
