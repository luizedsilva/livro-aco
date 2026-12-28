"""Capítulo 4: Ant System."""
from cap02 import comprimento, distancias, vizinhomaisproximo
from comum import principal, sorteio


class Colonia:
    """O Ant System. As variantes herdam desta classe."""

    def __init__(self, d, m, alfa=1.0, beta=2.0, rho=0.1):
        self.d = d               # distâncias
        self.n = len(d)          # número de cidades
        self.m = m               # número de formigas
        self.alfa, self.beta, self.rho = alfa, beta, rho
        self.rota = []           # a rota de cada formiga
        self.comp = []           # o comprimento de cada rota
        self.melhor = 1e30
        self.melhorrota = None

    def iniciaferomonio(self, valor):
        self.tau = [[0.0 if i == j else valor for j in range(self.n)]
                    for i in range(self.n)]
        self.calculatotal()

    def calculatotal(self):
        """total[i][j] = tau^alfa * eta^beta"""
        self.total = [
            [0.0 if i == j else
             self.tau[i][j] ** self.alfa
             * (1 / self.d[i][j]) ** self.beta
             for j in range(self.n)] for i in range(self.n)]

    def escolheproximo(self, i, livres):
        """A próxima cidade de quem está em i, pela roleta."""
        if len(livres) == 1:
            return livres[0]     # não há o que sortear
        peso = self.total[i]
        soma = 0.0
        for j in livres:
            soma += peso[j]
        r = sorteio() * soma
        acumulado = 0.0
        for j in livres:
            acumulado += peso[j]
            if acumulado > r:
                return j
        return livres[-1]        # só por arredondamento

    def constroisolucoes(self):
        n = self.n
        self.rota = [[int(sorteio() * n)] for _ in range(self.m)]
        livres = [[j for j in range(n) if j != r[0]]
                  for r in self.rota]
        for _ in range(n - 1):   # as formigas andam juntas
            for r, l in zip(self.rota, livres):
                j = self.escolheproximo(r[-1], l)
                r.append(j)
                l.remove(j)
        self.comp = [comprimento(self.d, r) for r in self.rota]

    def evapora(self):
        for linha in self.tau:
            for j in range(self.n):
                linha[j] *= 1 - self.rho

    def deposita(self, r, q):
        """Soma q ao feromônio das arestas da rota r."""
        for i in range(self.n):
            a, b = r[i], r[(i + 1) % self.n]
            self.tau[a][b] += q
            self.tau[b][a] = self.tau[a][b]

    def atualizaferomonio(self):
        self.evapora()
        for r, c in zip(self.rota, self.comp):
            self.deposita(r, 1 / c)
        self.calculatotal()

    def melhordaiteracao(self):
        """Guarda a melhor rota; devolve a melhor formiga."""
        ib = self.comp.index(min(self.comp))
        if self.comp[ib] < self.melhor:
            self.melhor = self.comp[ib]
            self.melhorrota = self.rota[ib][:]
        return ib

    def media(self):
        return sum(self.comp) / self.m


def seiscidades():
    return distancias([2, 0, 4, 5, 5, 7], [2, 5, 3, 0, 7, 3])


def programa1(cidade=4):
    """As probabilidades de uma formiga."""
    c = Colonia(seiscidades(), 6)
    c.iniciaferomonio(0.5)
    i = cidade - 1
    soma = sum(c.total[i])
    print("cidade  distancia  tau*eta^2  probabilidade")
    for j in range(c.n):
        if j != i:
            print(f"{j + 1:4d} {c.d[i][j]:10.3f} "
                  f"{c.total[i][j]:10.4f} "
                  f"{100 * c.total[i][j] / soma:11.1f}%")


def programa2():
    """Uma iteração completa."""
    d = seiscidades()
    c = Colonia(d, 6)
    c.iniciaferomonio(c.m / comprimento(d, vizinhomaisproximo(d)))
    print(f"feromonio inicial: {c.tau[0][1]:.4f}")
    c.constroisolucoes()
    for k in range(c.m):
        print(f"formiga {k + 1}:"
              + "".join(f" {v + 1}" for v in c.rota[k])
              + f"  comprimento {c.comp[k]:.3f}")
    c.atualizaferomonio()
    print("feromonio depois da iteracao:")
    for linha in c.tau:
        print("".join(f"{t:8.4f}" for t in linha))


def programa3(alfa=1, beta=2, rho=0.1, iteracoes=30):
    """O Ant System em seis cidades."""
    d = seiscidades()
    c = Colonia(d, 6, alfa, beta, rho)
    c.iniciaferomonio(c.m / comprimento(d, vizinhomaisproximo(d)))
    for t in range(1, iteracoes + 1):
        c.constroisolucoes()
        c.melhordaiteracao()
        c.atualizaferomonio()
        if t <= 5 or t % 5 == 0:
            print(f"{t:3d}  media {c.media():.3f}  "
                  f"melhor {c.melhor:.3f}")
    print("rota:" + "".join(f" {v + 1}" for v in c.melhorrota))


if __name__ == "__main__":
    principal([programa1, programa2, programa3])
