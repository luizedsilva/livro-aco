"""Capítulo 11: a formiga paraconsistente."""
from cap02 import comprimento, sorteiacidades, vizinhomaisproximo
from cap05 import MaxMin, vintecidades
from cap06 import distanciamedia
from comum import principal, semeia


def descrenca(x, z, y):
    """Descrença de que a melhor cidade deva ser a escolhida.
    x, z e y: atração da melhor, da segunda e da pior."""
    return (z - y) / (x - y)


def decideV(la, eps):
    """Com crença 1, o diagnóstico é V se 1 - la >= eps."""
    return 1 - la >= eps - 1e-9


def programa1(eps=0.6):
    """O diagnóstico em seis cidades, na segunda iteração."""
    cx, cy = [2, 0, 4, 5, 5, 7], [2, 5, 3, 0, 7, 3]
    rota = [4, 5, 3, 0, 1, 2]            # melhor da iteração 1
    tau = [[0.98 * 0.5] * 6 for _ in range(6)]
    for i in range(6):                   # a melhor deposita
        a, b = rota[i], rota[(i + 1) % 6]
        tau[a][b] += 1 / 23.884
        tau[b][a] = tau[a][b]
    print("de  melhor        segunda       pior"
          "          la    estado")
    for i in range(6):
        a = {j: tau[i][j] / ((cx[i] - cx[j]) ** 2
                             + (cy[i] - cy[j]) ** 2)
             for j in range(6) if j != i}
        x, z, *_, y = sorted(a, key=lambda j: -a[j])
        la = descrenca(a[x], a[z], a[y])
        print(f"c{i + 1}  "
              + "   ".join(f"c{j + 1} ({a[j]:.4f})"
                           for j in (x, z, y))
              + f"   {la:.2f}  "
              + ("V" if decideV(la, eps) else "inconsistente"))


class Paraconsistente(MaxMin):
    """O MAX-MIN com a decisão paraconsistente."""
    eps = 1.0
    diretas = escolhas = 0               # para acompanhar a colônia

    def escolheproximo(self, i, livres):
        if len(livres) == 1:
            return livres[0]
        atracao = [self.total[i][j] for j in livres]
        z, x = sorted(atracao)[-2:]
        y = min(atracao)
        self.escolhas += 1
        if x > y and decideV(descrenca(x, z, y), self.eps):
            self.diretas += 1            # segue direto
            return livres[atracao.index(x)]
        return super().escolheproximo(i, livres)     # a roleta


def programa2(delta=0.5, iteracoes=100):
    """A colônia paraconsistente."""
    d, vizinho = vintecidades()
    c = Paraconsistente(d, 20, vizinho)
    print("  t   eps   diretas   melhor   distancia")
    for t in range(1, iteracoes + 1):
        c.eps = 1 - (t / iteracoes) ** delta
        c.diretas = c.escolhas = 0
        c.constroisolucoes()
        c.atualizammas(c.melhordaiteracao())
        if t == 1 or t % 10 == 0:
            print(f"{t:3d}  {c.eps:.2f}    "
                  f"{100 * c.diretas / c.escolhas:3.0f}%    "
                  f"{c.melhor:.2f}   {distanciamedia(c):7.1f}")


def executa(d, vizinho, delta, iteracoes):
    """delta 0: MAX-MIN."""
    classe = Paraconsistente if delta > 0 else MaxMin
    c = classe(d, 20, vizinho)
    for t in range(1, iteracoes + 1):
        c.eps = 1 - (t / iteracoes) ** delta
        c.constroisolucoes()
        c.atualizammas(c.melhordaiteracao())
    return c.melhor


def programa3(execucoes=10, iteracoes=30):
    """O híbrido e o MAX-MIN com poucas iterações."""
    d = sorteiacidades(20)
    vizinho = comprimento(d, vizinhomaisproximo(d))
    for delta in (0, 0.5, 1, 2, 5):
        soma = 0
        for r in range(1, execucoes + 1):
            semeia(r * 7919)
            soma += executa(d, vizinho, delta, iteracoes)
        nome = " (MAX-MIN)" if delta == 0 else " " * 10
        print(f"delta {delta:.1f}{nome}  "
              f"media {soma / execucoes:.2f}")


if __name__ == "__main__":
    principal([programa1, programa2, programa3])
