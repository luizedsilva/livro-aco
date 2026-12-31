#!/usr/bin/env python3
"""Exercícios 10 e 11 do capítulo 11 comparados ao MAX-MIN na ch150, na a280 e na pcb442.
Uso: python3 cap11-exercicios.py DIR      executa o que falta e mostra o resumo (DIR tem os .tsp da TSPLIB)
     python3 cap11-exercicios.py          só mostra o resumo do que está gravado
     python3 cap11-exercicios.py --treino escolhe o piso do exercício 10 em 10 instâncias sorteadas
Protocolo de "replica", em cap11-dados.json: 4 tentativas de 500 iterações, rho 0,02, sementes 1 a 30, sem
busca local. O MAX-MIN e o híbrido com delta vêm de lá: cap11-exercicios.c com modo mmas dá os mesmos números.
Grava em "exercicios" a cada bloco de execuções; interrompido, continua de onde parou. São 360 execuções,
cerca de meia hora em seis núcleos. O piso 0,5 foi escolhido no treino, e não nas três instâncias."""
import json, os, random, statistics as st, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__)); ARQ = os.path.join(AQUI, "cap11-dados.json")
OTIMO = {"ch150": 6528, "a280": 2579, "pcb442": 50778}
VARIANTES = {"distancia": ("distancia", 0), "distancia_piso": ("distancia", .5), "crenca": ("crenca", .5), "crenca2": ("crenca2", .5)}
SEMENTES = range(1, 31)


def compila(tmp):
    exe = os.path.join(tmp, "e")
    subprocess.run(["gcc", "-O3", "-Wall", "-o", exe, os.path.join(AQUI, "cap11-exercicios.c"), "-lm"], check=True)
    return lambda *a: [int(v) for v in subprocess.run([exe, *map(str, a)], capture_output=True, text=True, check=True).stdout.split()]


def permutacao(a, b, n=20000):
    """Valor-p bilateral da diferença de médias."""
    g, tudo, k = random.Random(1), list(a) + list(b), 0
    alvo = abs(st.mean(a) - st.mean(b)) - 1e-9
    for _ in range(n):
        g.shuffle(tudo)
        k += abs(st.fmean(tudo[:len(a)]) - st.fmean(tudo[len(a):])) >= alvo
    return (k + 1) / (n + 1)


def executa(dir):
    D = json.load(open(ARQ))
    R = D.setdefault("exercicios", {i: {v: {} for v in VARIANTES} for i in OTIMO})
    falta = [(i, v, s) for s in SEMENTES for i in OTIMO for v in VARIANTES if str(s) not in R[i][v]]
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(6) as p:
        ex = compila(tmp)
        for b in range(0, len(falta), 24):
            bloco = falta[b:b + 24]
            for (i, v, s), r in zip(bloco, p.map(lambda c: ex(os.path.join(dir, c[0] + ".tsp"), c[2], *VARIANTES[c[1]], 4, 500, .02), bloco)):
                R[i][v][str(s)] = r[-1]
            json.dump(D, open(ARQ + ".tmp", "w")); os.replace(ARQ + ".tmp", ARQ)
            print(f"{b + len(bloco)}/{len(falta)}", flush=True)


def resumo():
    D = json.load(open(ARQ))
    for i, o in OTIMO.items():
        mm = D["replica"][i]["mmas"]
        linhas = {"MAX-MIN": mm, "relogio (cap.)": D["replica"][i]["para"], **{v: list(r.values()) for v, r in D["exercicios"][i].items()}}
        print(f"\n{i} (otimo {o})\n{'':16}  n    media    dp   melhor  do otimo  vs MAX-MIN  valor-p")
        for nome, r in linhas.items():
            if len(r) < 2: continue
            m = st.mean(r)
            print(f"{nome:16} {len(r):2d} {m:9.1f} {st.stdev(r):6.1f} {min(r):7.0f} {100 * (m / o - 1):7.2f}%", end="")
            print("" if r is mm else f"  {100 * (m / st.mean(mm) - 1):+8.2f}%  {permutacao(r, mm):8.4f}")


def treino():
    casos = [("mmas", 0)] + [("distancia", p) for p in (0, .1, .2, .3, .5, .7)] + [("crenca", .5), ("crenca2", .5)]
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(6) as p:
        ex = compila(tmp)
        for k in range(1, 11):       # as instâncias de treino de cap11-experimento.py
            g = random.Random(1000 + k)
            with open(os.path.join(tmp, f"r{k}.tsp"), "w") as f:
                f.write("NODE_COORD_SECTION\n")
                f.writelines(f"{c + 1} {g.randint(0, 1000)} {g.randint(0, 1000)}\n" for c in range(100))
        J = [(c, k, s) for c in casos for k in range(1, 11) for s in (1, 2, 3)]
        r = dict(zip(J, p.map(lambda j: ex(os.path.join(tmp, f"r{j[1]}.tsp"), j[2], *j[0], 1, 500, .02)[0], J)))
    for c in casos:
        print(*c, f"{st.mean(100 * (r[c, k, s] / r[casos[0], k, s] - 1) for k in range(1, 11) for s in (1, 2, 3)):+.2f}%")


if __name__ == "__main__":
    if sys.argv[1:] == ["--treino"]: treino()
    else:
        if len(sys.argv) > 1: executa(sys.argv[1])
        resumo()
