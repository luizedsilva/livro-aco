#!/usr/bin/env python3
"""Experimentos do capítulo 12, na rede de 201 barras. Uso: python3 cap12-experimento.py
Grava cap12-dados.json. Leva cerca de um minuto e meio."""
import collections, json, os, re, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__))
q = [l.split() for l in open(os.path.join(AQUI, "cap12-rede201.txt")).read().split("POSICOES")[0].split("\n")]
n = int(q[1][0]); E = q[2:2 + n]; P = [l for l in q[2 + n:] if l]
D = {}
with tempfile.TemporaryDirectory() as tmp:
    v = lambda nome, x: f"static int {nome}[]={{{','.join(x)}}};\n"
    open(os.path.join(tmp, "rede.h"), "w").write(f"#define NB 201\n#define NL {n}\n" + v("A", [e[0] for e in E]) + v("B", [e[1] for e in E]) + v("T", [e[2] for e in E]) + v("P", ["0"] + [p[0] for p in P]))
    for nome, op in (("col", []), ("dfs", ["-DBUSCA"])):
        subprocess.run(["gcc", "-O3", "-march=native", "-w", "-I", tmp, *op, "-o", os.path.join(tmp, nome), os.path.join(AQUI, "cap12-experimento.c"), "-lm"], check=True)
    ex = lambda c: subprocess.run([os.path.join(tmp, c[0]), *map(str, c[1:])], capture_output=True, text=True, check=True).stdout
    roda = lambda C: list(ThreadPoolExecutor(6).map(ex, C))
    # 1. todas as falhas possíveis, até 5 operações
    C = [("dfs", e[0], e[1], 7983, 5) for e in E if e[2] != "0"]
    k = collections.Counter(); aval = 0
    for s in roda(C):
        r = re.findall(r"ate (\d) op: (\d+) avaliacoes, (\d+) seqs", s); aval += sum(int(x[1]) for x in r)
        k[r[-1][0] if r[-1][2] != "0" else "sem solução"] += 1
    D["falhas"], D["falhas_fluxos"] = dict(k), aval
    # 2. variantes da colônia: 30 formigas, 10 iterações, delta 4, alfa 2
    C = [("col", a, b, 7983, m, h, t, 30, 10, 4, .1, 2, 500, 9) for a, b in ((1, 91), (1, 122)) for t in (0, 1) for h in (0, 1, 2) for m in (0, 1, 2, 3)]
    # 3. capacidade 7800: exige cinco operações
    C += [("col", 1, 91, 7800, m, 0, 1, 30, N, 4, .1, 2, 200, 9) for N in (10, 40) for m in (0, 1, 2, 3)]
    D["colonia"] = [[*c[1:9], {int(a): int(b) for a, b in re.findall(r" (\d+):(\d+)", s)}, int(s.split()[-1])] for c, s in zip(C, roda(C))]
    D["busca7800"] = ex(("dfs", 1, 91, 7800, 7)).split("\n")[:-1]
json.dump(D, open(os.path.join(AQUI, "cap12-dados.json"), "w"))
print(D["falhas"], D["falhas_fluxos"], *D["busca7800"], sep="\n")
for c in D["colonia"]:
    print(*c)
