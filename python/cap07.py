"""Capítulo 7: formigas no domínio contínuo."""
from bisect import insort
from math import cos, exp, log, pi, sqrt

from comum import principal, sorteio


def normal(mi, sigma):
    """Sorteio com distribuição normal, média mi e desvio sigma."""
    a = 1 - sorteio()
    b = sorteio()
    return mi + sigma * sqrt(-2 * log(a)) * cos(2 * pi * b)


class Arquivo:
    """O ACO contínuo. A solução é um par (f, x), e o arquivo fica
    em ordem crescente de f. O objetivo pode alterar x (reparo)."""

    def __init__(self, objetivo, limites, k=10, m=2, q=0.2, csi=0.85):
        self.objetivo, self.limites = objetivo, limites
        self.k, self.m, self.q, self.csi = k, m, q, csi

    def insere(self, x):
        insort(self.arq, (self.objetivo(x), x), key=lambda s: s[0])

    def inicia(self):
        k = self.k
        peso = [exp(-(i * i) / (2 * self.q * self.q * k * k))
                for i in range(k)]
        soma = 0.0
        for w in peso:
            soma += w
        self.p = [w / soma for w in peso]
        self.arq = []
        for _ in range(k):               # soluções ao acaso
            self.insere([inf + sorteio() * (sup - inf)
                         for inf, sup in self.limites])

    def desvio(self, i, j):
        """Distância média da solução i às outras, na variável j."""
        c = self.arq[i][1][j]
        soma = 0.0
        for _, x in self.arq:
            soma += abs(x[j] - c)
        return self.csi * soma / (self.k - 1)

    def escolheguia(self):
        u = sorteio()
        ac = self.p[0]
        i = 0
        while i < self.k - 1 and ac <= u:
            i += 1
            ac += self.p[i]
        return i

    def itera(self):
        novas = []
        for _ in range(self.m):
            i = self.escolheguia()
            guia = self.arq[i][1]
            x = []
            for j, (inf, sup) in enumerate(self.limites):
                v = normal(guia[j], self.desvio(i, j))
                x.append(min(max(v, inf), sup))
            novas.append((self.objetivo(x), x))
        for s in novas:                  # as m piores saem
            insort(self.arq, s, key=lambda s: s[0])
        del self.arq[self.k:]


def vales(x):
    """Uma variável, vários vales; mínimo 0 em x = 6,5."""
    d = x[0] - 6.5
    return 0.15 * d * d + 1.5 * (1 - cos(2.4 * d))


def programa1():
    """Uma execução na função de vários vales."""
    a = Arquivo(vales, [(0, 10)])
    a.inicia()
    print("  t  melhor x      f     pior f   desvio")
    for t in range(61):
        if t % 10 == 0:
            print(f"{t:3d}  {a.arq[0][1][0]:8.5f}  {a.arq[0][0]:.5f}"
                  f"  {a.arq[-1][0]:.5f}  {a.desvio(0, 0):.5f}")
        a.itera()


def programa2():
    """O efeito de q e de csi, em mil execuções de cada."""
    print("            q=0,01  q=0,1  q=0,2  q=1")
    for csi in (0.4, 0.85, 1.2):
        linha = f"csi = {csi:.2f}"
        for q in (0.01, 0.1, 0.2, 1):
            a = Arquivo(vales, [(0, 10)], q=q, csi=csi)
            certas = 0
            for _ in range(1000):
                a.inicia()
                for _ in range(60):
                    a.itera()
                certas += a.arq[0][0] < 0.01
            linha += f" {certas:6d}"
        print(linha)


DEMANDA = 450


def custo(x):                    # em R$ por hora
    return (0.02 * x[0] * x[0] + 10 * x[0]
            + 0.04 * x[1] * x[1] + 8 * x[1]
            + 0.03 * x[2] * x[2] + 9 * x[2])


def programa3():
    """Três geradores, com penalidade."""
    print("      c     P1     P2     P3   soma    custo")
    for c in (5, 15, 20, 100, 10000):  # preço de cada MW errado
        def objetivo(x):
            return custo(x) + c * abs(x[0] + x[1] + x[2] - DEMANDA)

        a = Arquivo(objetivo, [(50, 250)] * 3, k=50)
        a.inicia()
        for _ in range(2000):
            a.itera()
        x = a.arq[0][1]
        print(f"{c:7.0f}" + "".join(f" {v:6.2f}" for v in x)
              + f" {sum(x):6.2f}  {custo(x):7.2f}")


def reparo(x):
    """O gerador 3 produz o que falta; fora dos limites, penaliza."""
    x[2:] = [DEMANDA - x[0] - x[1]]
    falta = max(50 - x[2], x[2] - 250, 0)
    return custo(x) + 1000 * falta


def programa4():
    """Três geradores, com reparo."""
    a = Arquivo(reparo, [(50, 250)] * 2, k=50)   # só P1 e P2
    a.inicia()
    for t in range(401):
        if t % 100 == 0:
            f, x = a.arq[0]
            print(f"{t:3d}  P = {x[0]:.2f} {x[1]:.2f} {x[2]:.2f}  "
                  f"custo {f:.3f}")
        a.itera()


if __name__ == "__main__":
    principal([programa1, programa2, programa3, programa4])
