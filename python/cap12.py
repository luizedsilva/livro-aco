"""Capítulo 12: restabelecimento de redes elétricas."""
from comum import principal, semeia, sorteio

NB = 12                          # barras; a barra 1 é a fonte
# as linhas: de, para e tipo (0 sem chave, 1 chave NF, 2 chave NA)
LINHAS = [(1, 2, 0), (2, 3, 1), (3, 4, 1), (4, 5, 1), (1, 6, 0),
          (6, 7, 1), (7, 8, 1), (8, 9, 1), (1, 10, 0), (10, 11, 1),
          (11, 12, 1), (5, 9, 2), (3, 7, 2), (9, 12, 2), (8, 11, 2)]
NL = len(LINHAS)
CARGA = [0, 0, 3, 1, 1, 1, 1, 2, 2, 2, 1, 4, 1]
CAPACIDADE = 10                  # a mesma em todas as linhas


def acha(a, b):
    """Número da linha entre a e b."""
    for l, (u, v, _) in enumerate(LINHAS):
        if (a, b) in ((u, v), (v, u)):
            return l


def nome(l):
    return f"{LINHAS[l][0]}-{LINHAS[l][1]}"


class Rede:
    def __init__(self, falha=None):
        # na rede normal, só as linhas com chave NA ficam desligadas
        self.ligada = [tipo != 2 for _, _, tipo in LINHAS]
        self.usada = [False] * NL        # chaves já operadas
        if falha is not None:
            self.ligada[falha] = False
        self.percorre()

    def percorre(self):
        """Percorre a árvore em largura, a partir da fonte.
        pai[v] = 0: barra sem energia."""
        self.pai = [0] * (NB + 1)
        self.pai[1] = 1
        self.ordem = [1]
        for v in self.ordem:             # a lista cresce no laço
            for l, (a, b, _) in enumerate(LINHAS):
                if self.ligada[l] and v in (a, b):
                    w = a + b - v        # a outra ponta
                    if self.pai[w] == 0:
                        self.pai[w] = v
                        self.ordem.append(w)

    def sobrecarga(self):
        """Soma as cargas das folhas para a fonte. Devolve o excesso
        total e guarda em pior a barra abaixo da linha pior."""
        self.percorre()
        self.fluxo = CARGA[:]
        self.pior = 0
        excesso = 0
        for v in self.ordem[:0:-1]:      # de trás para a frente
            self.fluxo[self.pai[v]] += self.fluxo[v]
            if self.fluxo[v] > CAPACIDADE:
                excesso += self.fluxo[v] - CAPACIDADE
                if (self.pior == 0
                        or self.fluxo[v] >= self.fluxo[self.pior]):
                    self.pior = v
        return excesso

    def opera(self, l):
        self.ligada[l] = not self.ligada[l]

    def fronteira(self, l):
        """A linha l liga uma barra com energia a uma sem?"""
        a, b, _ = LINHAS[l]
        return (self.pai[a] == 0) != (self.pai[b] == 0)

    def notrecho(self, l):
        """A linha l está na sobrecarga ou abaixo dela?"""
        a, b, _ = LINHAS[l]
        v = b if self.pai[b] == a else a
        while v not in (self.pior, 1):
            v = self.pai[v]
        return v == self.pior

    def candidatas(self, fechar):
        """As NA que religam a área apagada (fechar) ou as NF que
        aliviam a sobrecarga."""
        c = []
        for l, (_, _, tipo) in enumerate(LINHAS):
            if self.usada[l]:
                continue
            if fechar and tipo == 2 and self.fronteira(l):
                c.append(l)
            if (not fechar and tipo == 1 and self.ligada[l]
                    and self.notrecho(l)):
                c.append(l)
        return c


def mostra(texto, rede):
    excesso = rede.sobrecarga()
    soma = sum(CARGA[v] for v in range(2, NB + 1) if rede.pai[v])
    print(f"{texto:<21s}  atendida {100 * soma / sum(CARGA):3.0f}%"
          + "".join(f"   1-{v}: {rede.fluxo[v]}"
                    for v in range(2, NB + 1) if rede.pai[v] == 1)
          + ("   SOBRECARGA" if excesso else ""))


def programa1(falha=(1, 2), operacoes=((3, 7), (7, 8), (9, 12))):
    """Simula o operador."""
    mostra("rede normal", Rede())
    rede = Rede(acha(*falha))
    mostra(f"falha em {falha[0]:2d}-{falha[1]:<2d}", rede)
    for a, b in operacoes:
        l = acha(a, b)
        rede.opera(l)
        verbo = "fecha " if rede.ligada[l] else "abre  "
        mostra(f"{verbo} {a:2d}-{b:<2d}", rede)


def sequencia(seq):
    return "".join(f" {'abre' if i % 2 else 'fecha'} {nome(l)}"
                   for i, l in enumerate(seq))


def busca(rede, seq, maximo, conta):
    """Tenta todas as sequências de até 'maximo' operações."""
    fechar = len(seq) % 2 == 0
    rede.percorre()
    if not fechar:
        rede.sobrecarga()                # acha a linha pior
    for l in rede.candidatas(fechar):
        rede.opera(l)
        rede.usada[l] = True
        nova = seq + [l]
        if not fechar:
            busca(rede, nova, maximo, conta)
        else:
            conta["avaliacoes"] += 1
            if rede.sobrecarga() == 0:
                conta["solucoes"].append(nova)
            elif len(nova) + 1 < maximo:
                busca(rede, nova, maximo, conta)
        rede.opera(l)
        rede.usada[l] = False


def programa2():
    """A busca exaustiva, em todas as falhas."""
    for falha, (a, b, tipo) in enumerate(LINHAS):
        if tipo == 2:
            continue
        conta = {"avaliacoes": 0, "solucoes": []}
        for maximo in (1, 3, 5, 7):
            busca(Rede(falha), [], maximo, conta)
            if conta["solucoes"]:
                break
        s = conta["solucoes"]
        print(f"{a:2d}-{b:<2d}:{sequencia(s[0])}  "
              f"({len(s[-1])}, {len(s)}, {conta['avaliacoes']})")


MAXOP = 7                        # máximo de operações


class ColoniaDeChaves:
    def __init__(self, falha, m=10, rho=0.1):
        self.falha, self.m, self.rho = falha, m, rho
        self.tau = [1.0] * NL            # feromônio de cada chave
        self.melhor, self.melhorseq = 1e30, []

    def escolhe(self, c, limite):
        """limite: maior descrença que ainda permite seguir
        direto; negativo desliga a lógica."""
        t = [self.tau[l] * self.tau[l] for l in c]       # alfa = 2
        if len(c) > 1:
            z, x = sorted(t)[-2:]
            y = min(t)
            if x > y and (z - y) / (x - y) <= limite:
                return c[t.index(x)]
        soma = 0.0
        for w in t:
            soma += w
        r = sorteio() * soma
        for l, w in zip(c[:-1], t):
            r -= w
            if r < 0:
                return l
        return c[-1]

    def constroi(self, limite):
        """Uma formiga: fecha uma NA; se houver sobrecarga, abre
        uma NF e repete. Devolve o custo e as operações."""
        rede = Rede(self.falha)
        seq = []

        def opera(l):
            rede.opera(l)
            rede.usada[l] = True
            seq.append(l)

        while True:
            c = rede.candidatas(fechar=True)
            if not c:
                return 1000, seq         # não religou tudo
            opera(self.escolhe(c, -1))
            excesso = rede.sobrecarga()
            if excesso == 0:
                return len(seq), seq
            c = rede.candidatas(fechar=False)
            if len(seq) + 2 > MAXOP or not c:
                return 100 + excesso, seq
            opera(self.escolhe(c, limite))
            rede.percorre()

    def atualiza(self):
        """Só as chaves da melhor sequência recebem depósito."""
        self.tau = [t * (1 - self.rho) for t in self.tau]
        for l in self.melhorseq:
            self.tau[l] += self.rho
        self.tau = [max(t, 0.01) for t in self.tau]

    def executa(self, iteracoes, delta):
        for t in range(1, iteracoes + 1):
            for _ in range(self.m):
                custo, seq = self.constroi((t / iteracoes) ** delta)
                if custo < self.melhor:
                    self.melhor, self.melhorseq = custo, seq
            self.atualiza()


def programa3(falha=(1, 10), iteracoes=10):
    """Cem execuções da colônia."""
    certas = 0
    for r in range(1, 101):
        semeia(r * 7919)
        c = ColoniaDeChaves(acha(*falha))
        c.executa(iteracoes, delta=4)
        if r == 1 or (c.melhor < 100 and certas == 0):
            print(f"custo {c.melhor}:{sequencia(c.melhorseq)}")
        certas += c.melhor < 100
    print(f"{certas} de 100 execucoes restabelecem a rede")


if __name__ == "__main__":
    principal([programa1, programa2, programa3])
