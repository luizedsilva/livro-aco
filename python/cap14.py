"""Capítulo 14: modelar um problema novo."""
from math import sqrt

from comum import principal, sorteio


class ColoniaGenerica:
    """A colônia: nada aqui depende do problema. O modelo tem
    'componentes' (quantos são) e quatro métodos: comeca, opcoes,
    aplica e custo."""

    def __init__(self, modelo, formigas=10, rho=0.05):
        self.modelo, self.formigas, self.rho = modelo, formigas, rho

    def constroi(self):
        modelo, tau = self.modelo, self.tau
        modelo.comeca()
        sol = []
        while opcoes := modelo.opcoes():     # pares (c, eta)
            peso = [tau[c] * eta for c, eta in opcoes]
            soma = 0.0
            for w in peso:
                soma += w
            r = sorteio() * soma
            escolhida = opcoes[-1][0]
            for (c, _), w in zip(opcoes[:-1], peso):
                r -= w
                if r < 0:
                    escolhida = c
                    break
            modelo.aplica(escolhida)
            sol.append(escolhida)
        return modelo.custo(), sol

    def executa(self, iteracoes):
        """Devolve o custo e os componentes da melhor solução."""
        self.tau = [1.0] * self.modelo.componentes
        melhor, melhorsol = 1e30, []
        for _ in range(iteracoes):
            for _ in range(self.formigas):
                f, sol = self.constroi()
                if f < melhor:
                    melhor, melhorsol = f, sol
            self.tau = [t * (1 - self.rho) for t in self.tau]
            for c in melhorsol:
                self.tau[c] += self.rho
            self.tau = [max(t, 0.01) for t in self.tau]
        return melhor, melhorsol


class Mochila:
    def __init__(self, itens):           # pares (peso, valor)
        self.itens = itens
        self.componentes = len(itens)
        self.capacidade = sum(p for p, _ in itens) // 2
        self.total = sum(v for _, v in itens)
        self.eta = [(v / p) * (v / p) for p, v in itens]

    def comeca(self):
        self.restam = list(range(self.componentes))
        self.livre = self.capacidade
        self.fora = self.total

    def opcoes(self):
        return [(i, self.eta[i]) for i in self.restam
                if self.itens[i][0] <= self.livre]

    def aplica(self, i):
        self.restam.remove(i)
        self.livre -= self.itens[i][0]
        self.fora -= self.itens[i][1]

    def custo(self):                     # o valor que ficou de fora
        return self.fora

    def exata(self):
        """Programação dinâmica."""
        m = [0] * (self.capacidade + 1)
        for p, v in self.itens:
            for w in range(self.capacidade, p - 1, -1):
                m[w] = max(m[w], m[w - p] + v)
        return m[-1]

    def gulosa(self):
        """Maior valor por peso primeiro."""
        self.comeca()
        while opcoes := self.opcoes():
            self.aplica(max(opcoes, key=lambda o: o[1])[0])
        return self.total - self.fora


def programa1(mochilas=100):
    """Cem mochilas: a gulosa, a colônia e o ótimo."""
    otimos = [0, 0]
    perda = [0.0, 0.0]
    for _ in range(mochilas):
        itens = []
        for _ in range(20):
            p = 10 + int(sorteio() * 40)
            itens.append((p, p + int(sorteio() * 20)))
        m = Mochila(itens)
        e = m.exata()
        gulosa = m.gulosa()
        fora, _ = ColoniaGenerica(m).executa(50)
        for k, valor in enumerate((gulosa, m.total - fora)):
            otimos[k] += valor == e
            perda[k] += 100 * (e - valor) / e
    for k, nome in enumerate(("gulosa: ", "colonia:")):
        print(f"{nome} {otimos[k]:3d} otimos em {mochilas}, "
              f"perda media {perda[k] / mochilas:.2f}%")


class Entregas:
    """Roteamento: o depósito é o ponto 0. O componente que liga i
    a j tem o número i * n + j."""
    CARGA = 15                           # o que cabe no veículo
    X = [50, 12, 25, 40, 71, 88, 93, 80, 62, 45, 30, 8, 18, 55, 70,
         36]
    Y = [50, 82, 60, 90, 85, 70, 45, 20, 10, 28, 12, 25, 40, 72, 55,
         45]
    PEDE = [0, 4, 3, 5, 6, 2, 5, 4, 3, 6, 5, 4, 2, 3, 5, 2]

    def __init__(self):
        self.n = n = len(self.X)
        self.componentes = n * n
        self.d = [[sqrt((self.X[i] - self.X[j]) ** 2
                        + (self.Y[i] - self.Y[j]) ** 2)
                   for j in range(n)] for i in range(n)]

    def comeca(self):
        self.onde = 0
        self.cabe = self.CARGA
        self.faltam = list(range(1, self.n))
        self.percurso = 0.0

    def opcoes(self):
        d = self.d[self.onde]
        destinos = [j for j in self.faltam
                    if self.PEDE[j] <= self.cabe]
        if self.onde != 0:               # ou voltar ao depósito
            destinos.append(0)
        return [(self.onde * self.n + j, 1 / (d[j] * d[j]))
                for j in destinos]

    def aplica(self, c):
        j = c % self.n
        self.percurso += self.d[self.onde][j]
        self.cabe -= self.PEDE[j]
        if j == 0:
            self.cabe = self.CARGA
        else:
            self.faltam.remove(j)
        self.onde = j

    def custo(self):
        return self.percurso


def programa2():
    """As quinze entregas."""
    m = Entregas()
    melhor, sol = ColoniaGenerica(m, formigas=15).executa(300)
    print(f"percurso total: {melhor:.2f}")
    viagem = [0]
    for c in sol:
        j = c % m.n
        viagem.append(j)
        if j == 0:
            carga = sum(m.PEDE[v] for v in viagem)
            print(*viagem, f"  carga {carga} de {m.CARGA}")
            viagem = [0]


if __name__ == "__main__":
    principal([programa1, programa2])
