"""Capítulo 3: das formigas ao algoritmo."""
from comum import principal, sorteio

CURTO, LONGO = 0, 1
MAXT = 128                       # maior travessia, em segundos


def chance(a, b):
    """Probabilidade de escolher o ramo que tem feromônio a,
    quando o outro tem b."""
    pa = (20 + a) * (20 + a)
    pb = (20 + b) * (20 + b)
    return pa / (pa + pb)


def programa1():
    """Oito colônias diante de dois ramos iguais."""
    for colonia in range(1, 9):
        a = b = cima = 0
        for k in range(1, 1001):
            if sorteio() < chance(a, b):
                a += 1
                if k > 500:
                    cima += 1
            else:
                b += 1
            if k == 10:
                primeiras = a
        print(f"colonia {colonia}: {primeiras:2d} das 10 primeiras, "
              f"{cima / 5:5.1f}% das 500 ultimas")


def simula(longo, rho, sozinho, total):
    """Simula a ponte até que 'total' formigas tenham escolhido.
    As 'sozinho' primeiras só encontram o ramo longo.
    Devolve a % das 500 últimas que foi pelo ramo curto."""
    f = [[0.0, 0.0], [0.0, 0.0]]            # f[ponta][ramo]
    chega = [[[0] * MAXT for _ in range(2)] for _ in range(2)]
    dura = [20, longo]
    n = conta = t = 0
    while n < total:
        agora = t % MAXT
        for p in range(2):                  # 0 ninho, 1 alimento
            fp = f[p]
            for r in range(2):
                fp[r] = fp[r] * (1 - rho) + chega[p][r][agora]
                chega[p][r][agora] = 0
            if t % 2 == 0:       # uma formiga a cada 2 segundos
                r = LONGO
                if (n >= sozinho
                        and sorteio() < chance(fp[CURTO], fp[LONGO])):
                    r = CURTO
                fp[r] += 1
                chega[1 - p][r][(t + dura[r]) % MAXT] += 1
                n += 1
                if n > total - 500 and r == CURTO:
                    conta += 1
        t += 1
    return conta / 5


def resume(longo, rho, sozinho, total):
    """Repete mil vezes e conta em cinco faixas de 20%."""
    faixa = [0] * 5
    for _ in range(1000):
        i = int(simula(longo, rho, sozinho, total) / 20)
        faixa[min(i, 4)] += 1
    return "".join(f"{q:6d}" for q in faixa)


def programa2():
    """A ponte dupla com três comprimentos."""
    print("% no curto  0-20 20-40 40-60 60-80 80-100")
    for nome, longo in (("1,0", 20), ("1,4", 28), ("2,0", 40)):
        print(f"r = {nome}   {resume(longo, 0, 0, 1000)}")


def programa3():
    """O ramo curto aparece depois: a evaporação resolve?"""
    print("% no curto  0-20 20-40 40-60 60-80 80-100")
    for rho in (0, 0.0005, 0.005, 0.01, 0.03):
        print(f"rho {rho:.4f}{resume(40, rho, 1000, 4000)}")


def artificial(rho, qualidade, tl, mostra=False, m=10):
    """200 iterações de m formigas; o ramo longo começa com tl.
    Sem 'qualidade', todas as formigas depositam 1.
    Devolve a fração final do feromônio no ramo curto."""
    tc = 1.0
    for t in range(1, 201):
        nc = 0
        for _ in range(m):
            if sorteio() < tc / (tc + tl):
                nc += 1
        tc = (1 - rho) * tc + nc            # 1 / comprimento 1
        tl = (1 - rho) * tl + (m - nc) * (0.5 if qualidade else 1)
        if mostra and t <= 8:
            print(f"{t}  {nc:2d} no curto  {tc:6.2f} {tl:6.2f}  "
                  f"{tc / (tc + tl):.2f}")
    return tc / (tc + tl)


def programa4():
    """Formigas artificiais: depositar 1/L ou o mesmo para todas."""
    artificial(0.1, True, 1, mostra=True)
    for q in (True, False):
        certas = 0
        for _ in range(1000):
            certas += artificial(0.1, q, 1) > 0.5
        print(f"{'deposito 1/L' if q else 'deposito igual'}: "
              f"ramo curto vence em {certas} de 1000")


def programa5():
    """A evaporação e a mudança de ramo."""
    for rho in (0, 0.01, 0.05, 0.1, 0.5, 0.9):
        certas = 0
        for _ in range(1000):
            certas += artificial(rho, True, 50) > 0.9
        print(f"rho {rho:.2f}: a colonia mudou para o curto "
              f"em {certas:4d}")


if __name__ == "__main__":
    principal([programa1, programa2, programa3, programa4, programa5])
