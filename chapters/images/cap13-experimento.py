#!/usr/bin/env python3
"""Experimentos do capítulo 13. Uso: python3 cap13-experimento.py  (cerca de meio minuto; grava cap13-dados.json)"""
import json, os, random, statistics as st, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__))
B = {"penalidade": 0, "reparo": 1, "válvula e reparo": 3}
C = {}
for nome, b in B.items():
    C[f"3|{nome}"] = f"3 850 {b} 0 30 4 0.85 0.1 4 150 32 100"
    C[f"13|{nome}"] = f"13 1800 {b} 0 50 10 0.6 0.5 8 200 10 100"
C["3|parâmetros da tese"] = "3 850 0 2 50 2 0.01 0.01 32 100 80 100"
C["13|parâmetros da tese"] = "13 1800 0 2 50 2 0.25 0.1 8 100 80 100"
for p, nome in enumerate(("roleta", "livro", "tese")):   # a decisão paraconsistente, com reparo
    C[f"curta|{nome}"] = f"13 1800 1 {p} 50 2 0.25 0.1 8 100 80 300"
    C[f"longa|{nome}"] = f"13 1800 1 {p} 50 10 0.6 0.5 8 200 10 300"
C["curta|q = 0,01"] = "13 1800 1 0 50 2 0.25 0.01 8 100 80 300"
with tempfile.TemporaryDirectory() as t:
    x = os.path.join(t, "x")
    subprocess.run(["gcc", "-O3", "-march=native", "-w", "-o", x, os.path.join(AQUI, "cap13-experimento.c"), "-lm"], check=True)
    r = list(ThreadPoolExecutor(6).map(lambda c: [float(v) for v in subprocess.run([x, *c.split(), "lista"], capture_output=True, text=True, check=True).stdout.split()], C.values()))
D = dict(zip(C, r))
json.dump(D, open(os.path.join(AQUI, "cap13-dados.json"), "w"))
for c, v in D.items():
    o = 8234.0717 if c[:2] == "3|" else 17960.3661
    print(f"{c:28s} melhor {v[0]:.2f} mediana {st.median(v):.2f} média {st.mean(v):.2f} pior {v[-1]:.2f} a 1 $/h: {sum(q < o + 1 for q in v)}/{len(v)}")
rnd = random.Random(1)
for f in ("curta", "longa"):
    for m in ("livro", "tese"):
        a, b = D[f"{f}|roleta"], D[f"{f}|{m}"]
        d, j, k = st.mean(b) - st.mean(a), a + b, 0
        for _ in range(4000):
            rnd.shuffle(j)
            k += abs(st.mean(j[:300]) - st.mean(j[300:])) >= abs(d)
        print(f, m, f"diferença {d:.2f} $/h, p = {k/4000:.4f}")
