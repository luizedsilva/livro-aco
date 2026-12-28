"""Capítulo 5: variantes da colônia de formigas."""
from cap02 import (comprimento, doisopt, sorteiacidades,
                   vizinhomaisproximo)
from cap04 import Colonia
from comum import principal, semeia, sorteio


def vintecidades():
    """As distâncias e o comprimento do vizinho mais próximo."""
    d = sorteiacidades(20)
    semeia(42)
    return d, comprimento(d, vizinhomaisproximo(d))


def mostra(t, c):
    print(f"{t:3d}  media {c.media():.2f}  melhor {c.melhor:.2f}")


def atualizaelitista(c, e):
    """Todas depositam; a melhor rota recebe um reforço de peso e."""
    c.evapora()
    for r, comp in zip(c.rota, c.comp):
        c.deposita(r, 1 / comp)
    c.deposita(c.melhorrota, e / c.melhor)
    c.calculatotal()


def atualizaranking(c, w):
    """Depositam as w - 1 melhores formigas e a melhor rota."""
    c.evapora()
    ordem = sorted(range(c.m), key=lambda k: c.comp[k])
    for r, k in enumerate(ordem[:w - 1], start=1):
        c.deposita(c.rota[k], (w - r) / c.comp[k])
    c.deposita(c.melhorrota, w / c.melhor)
    c.calculatotal()


def programa1(versao=2, peso=6):
    """Elitista (versão 1) ou por ranking (versão 2)."""
    d, vizinho = vintecidades()
    c = Colonia(d, 20)
    c.iniciaferomonio(c.m / vizinho)
    for t in range(1, 61):
        c.constroisolucoes()
        c.melhordaiteracao()
        if versao == 1:
            atualizaelitista(c, peso)
        else:
            atualizaranking(c, peso)
        if t == 1 or t % 10 == 0:
            mostra(t, c)


class ACS(Colonia):
    """Ant Colony System; alfa vale 1."""

    def __init__(self, d, m, tau0, q0=0.9, csi=0.1, rho=0.1):
        super().__init__(d, m, rho=rho)
        self.tau0, self.q0, self.csi = tau0, q0, csi
        self.eta = [[0.0 if i == j else (1 / d[i][j]) ** self.beta
                     for j in range(self.n)] for i in range(self.n)]
        self.iniciaferomonio(tau0)

    def escolheproximo(self, i, livres):
        peso = [self.tau[i][j] * self.eta[i][j] for j in livres]
        if sorteio() <= self.q0:         # aproveita o que se sabe
            return livres[peso.index(max(peso))]
        soma = 0.0
        for p in peso:
            soma += p
        r = sorteio() * soma             # explora, com a roleta
        acumulado = 0.0
        for j, p in zip(livres, peso):
            acumulado += p
            if acumulado > r:
                return j
        return livres[-1]

    def atualizalocal(self, a, b):
        t = (1 - self.csi) * self.tau[a][b] + self.csi * self.tau0
        self.tau[a][b] = self.tau[b][a] = t

    def constroisolucoes(self):
        n = self.n
        self.rota = [[int(sorteio() * n)] for _ in range(self.m)]
        livres = [[j for j in range(n) if j != r[0]]
                  for r in self.rota]
        for passo in range(1, n + 1):
            for r, l in zip(self.rota, livres):
                a = r[-1]
                if passo < n:
                    b = self.escolheproximo(a, l)
                    r.append(b)
                    l.remove(b)
                else:
                    b = r[0]             # a volta
                self.atualizalocal(a, b)
        self.comp = [comprimento(self.d, r) for r in self.rota]

    def atualizaglobal(self):
        """Só nas arestas da melhor rota."""
        r = self.melhorrota
        for i in range(self.n):
            a, b = r[i], r[(i + 1) % self.n]
            t = ((1 - self.rho) * self.tau[a][b]
                 + self.rho / self.melhor)
            self.tau[a][b] = self.tau[b][a] = t


def programa2(q0=0.9):
    """O Ant Colony System."""
    d, vizinho = vintecidades()
    c = ACS(d, 10, 1 / (20 * vizinho), q0)
    for t in range(1, 121):
        antes = c.melhor
        c.constroisolucoes()
        c.melhordaiteracao()
        if c.melhor < antes:
            print(f"{t:3d}  melhor {c.melhor:.2f}")
        c.atualizaglobal()


class MaxMin(Colonia):
    """MAX-MIN Ant System."""

    def __init__(self, d, m, vizinho, alfa=1.0, beta=2.0, rho=0.1):
        super().__init__(d, m, alfa, beta, rho)
        self.calculalimites(vizinho)
        self.iniciaferomonio(self.taumax)    # começa no máximo

    def calculalimites(self, comprimentomelhor):
        self.taumax = 1 / (self.rho * comprimentomelhor)
        self.taumin = self.taumax / (2 * self.n)

    def atualizammas(self, ib):
        self.evapora()
        self.deposita(self.rota[ib], 1 / self.comp[ib])
        self.calculalimites(self.melhor)
        for i in range(self.n):
            for j in range(self.n):
                if i != j:
                    t = min(self.tau[i][j], self.taumax)
                    self.tau[i][j] = max(t, self.taumin)
        self.calculatotal()


def programa3(rho=0.1):
    """O MAX-MIN."""
    d, vizinho = vintecidades()
    c = MaxMin(d, 20, vizinho, rho=rho)
    for t in range(1, 61):
        c.constroisolucoes()
        c.atualizammas(c.melhordaiteracao())
        if t == 1 or t % 10 == 0:
            mostra(t, c)
    print(f"limites: {c.taumin:.4f} e {c.taumax:.4f}")


def programa4(rho=0.1):
    """O MAX-MIN com 2-opt em todas as rotas."""
    d, vizinho = vintecidades()
    c = MaxMin(d, 20, vizinho, rho=rho)
    for t in range(1, 11):
        c.constroisolucoes()
        for r in c.rota:                 # a busca local
            doisopt(d, r)
        c.comp = [comprimento(d, r) for r in c.rota]
        c.atualizammas(c.melhordaiteracao())
        mostra(t, c)


if __name__ == "__main__":
    principal([programa1, programa2, programa3, programa4])
