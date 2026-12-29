"""Capítulo 9: lógica paraconsistente anotada."""
from typing import NamedTuple

from comum import principal

# paracompleto, falso, verdadeiro, inconsistente
P, F, V, I = range(4)
NOME = "PFVI"

# MENORIG[x][y] = 1 se x <= y no reticulado
MENORIG = [[1, 1, 1, 1],
           [0, 1, 0, 1],
           [0, 0, 1, 1],
           [0, 0, 0, 1]]


def supremo(x, y):
    """O menor dos elementos que estão acima de x e de y."""
    acima = [z for z in range(4) if MENORIG[x][z] and MENORIG[y][z]]
    for z in acima:
        if all(MENORIG[z][w] for w in acima):
            return z
    return None                  # não existe: não é reticulado


def nega(mu):
    """Troca V e F, I e P."""
    return {V: F, F: V, I: P, P: I}[mu]


def vale(ip, mu):
    """p com anotação mu, se a interpretação de p for ip."""
    return bool(MENORIG[mu][ip])


def valenao(ip, mu):
    """A negação de p com anotação mu."""
    return vale(ip, nega(mu))


def programa1():
    """O supremo reúne o que dois sensores informam."""
    print("           sensor 2")
    print("           P F V")
    for a in (P, F, V):
        print(f"{'sensor 1' if a == F else '':8s} {NOME[a]} "
              + "".join(NOME[supremo(a, b)] + " " for b in (P, F, V)))


def programa2():
    """As regras na lógica anotada, todas com anotação V."""
    # cada regra recebe p, não p e q; falsa: o raciocínio falhou
    regras = [
        ("logo p ou nao p", lambda p, np, q: p or np),
        ("p, nao p, logo q", lambda p, np, q: not (p and np) or q),
        ("p ou q, nao p, logo q",
         lambda p, np, q: not ((p or q) and np) or q),
        ("p, p implica q, logo q",       # implica: not p or q
         lambda p, np, q: not (p and (not p or q)) or q)]
    print("I(p)    p  nao p")
    for ip in range(4):
        print(f"  {NOME[ip]}     {vale(ip, V):d}    "
              f"{valenao(ip, V):d}")
    print()
    for texto, regra in regras:
        falhas = [(ip, iq) for ip in range(4) for iq in range(4)
                  if not regra(vale(ip, V), valenao(ip, V),
                               vale(iq, V))]
        if falhas:
            ip, iq = falhas[0]
            r = f"falha: I(p) = {NOME[ip]}, I(q) = {NOME[iq]}"
        else:
            r = "vale"
        print(f"{texto:<23s}{r}")


class Par(NamedTuple):
    mu: float                    # evidência a favor
    la: float                    # evidência contra


def nao(p):
    return Par(1 - p.mu, 1 - p.la)


def e(p, q):
    return Par(min(p.mu, q.mu), max(p.la, q.la))


def ou(p, q):
    return Par(max(p.mu, q.mu), min(p.la, q.la))


def junta(p, q):
    """Supremo do reticulado: reúne o que duas fontes informam."""
    return Par(max(p.mu, q.mu), max(p.la, q.la))


def mostra(texto, p):
    print(f"{texto:<22s} ({p.mu:.1f}; {p.la:.1f})")


def programa3():
    """A mesa, a peça e os conectivos."""
    camera, distancia = Par(0.9, 0.1), Par(0.2, 0.8)
    peca = Par(0.7, 0.1)
    mesa = junta(camera, distancia)
    mostra("mesa, pela camera", camera)
    mostra("mesa, pela distancia", distancia)
    mostra("mesa, reunidas", mesa)
    mostra("peca na garra", peca)
    print()
    mostra("nao mesa", nao(mesa))
    mostra("mesa e peca", e(mesa, peca))
    mostra("mesa ou peca", ou(mesa, peca))


def programa4():
    """As tabelas dos conectivos nos quatro extremos."""
    letra = {Par(1, 0): "V", Par(0, 1): "F",
             Par(1, 1): "I", Par(0, 0): "P"}
    print(" e  V F I P      ou  V F I P      nao")
    for x in letra:
        conj = "".join(" " + letra[e(x, y)] for y in letra)
        disj = "".join(" " + letra[ou(x, y)] for y in letra)
        n = letra[x]
        print(f" {n} {conj}       {n} {disj}       "
              f"{n} {letra[nao(x)]}")


if __name__ == "__main__":
    principal([programa1, programa2, programa3, programa4])
