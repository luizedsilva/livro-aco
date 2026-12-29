#!/usr/bin/env python3
"""Experimentos do capítulo 11: 40 instâncias de 100 cidades sorteadas (1 a 10: treino; 11 a 40: teste).
Uso: python3 cap11-experimento.py [eil76.tsp]
Grava cap11-dados.json, conservando os dados do artigo ("artigo") e a replicação ("replica"): esta usa o
programa em C com 4 tentativas de 500 iterações, rho 0,02, sementes 1 a 30 e delta 0,6 (ch150), 5 (a280) ou 9 (pcb442).
"replica_java" traz a pcb442 no ParaAnts original, e "replica_5x400", a pcb442 em C com 5 tentativas de 400 iterações.
Também conserva "defeito": a a280 com e sem a divisão por zero (em C, compile com -DDIVZERO; em Java, o ParaAnts original).
Leva cerca de seis minutos em seis núcleos. As curvas de convergência pedem a eil76, da TSPLIB."""
import json, os, random, statistics as st, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__)); ARQ = os.path.join(AQUI, "cap11-dados.json")
D = json.load(open(ARQ)) if os.path.exists(ARQ) else {}
with tempfile.TemporaryDirectory() as tmp:
    exe = os.path.join(tmp, "e")
    subprocess.run(["gcc", "-O3", "-march=native", "-Wall", "-o", exe, os.path.join(AQUI, "cap11-experimento.c"), "-lm"], check=True)
    for k in range(1, 41):
        g = random.Random(1000 + k)
        with open(os.path.join(tmp, f"r{k}.tsp"), "w") as f:
            f.write("NODE_COORD_SECTION\n")
            f.writelines(f"{i + 1} {g.randint(0, 1000)} {g.randint(0, 1000)}\n" for i in range(100))
            f.write("EOF\n")
    ex = lambda *a: subprocess.run([exe, *map(str, a)], capture_output=True, text=True, check=True).stdout.split()
    if len(sys.argv) > 1:
        D["conv"] = {}
        for d in ("0", "0.5", "1", "5"):
            L = [ex(sys.argv[1], s, d, 1, 300, .02, 1) for s in range(1, 11)]
            D["conv"][d] = {n: [round(st.mean(float(l[4 * t + c]) for l in L), 4) for t in range(300)] for n, c in (("dist", 1), ("dir", 2), ("melhor", 3))}
    # orçamento: (iterações, delta, rho, instância, semente); depois, rho com 100 iterações
    casos = [(N, d, .02, k, s) for N in (100, 500) for k in range(1, 41) for s in (1, 2, 3) for d in (0, .5, 1, 2, 5, 9)]
    casos += [(100, d, r, k, s) for k in range(1, 41) for s in (1, 2) for d in (0, .5, 1, 5) for r in (.05, .1, .2, .5)]
    with ThreadPoolExecutor(6) as p:
        R = list(p.map(lambda c: int(ex(os.path.join(tmp, f"r{c[3]}.tsp"), c[4], c[1], 1, c[0], c[2])[0]), casos))
D["sorteadas"] = [[*c, r] for c, r in zip(casos, R)]
json.dump(D, open(ARQ, "w"))
print(len(casos), "execuções gravadas em cap11-dados.json")
