"""Capítulo 8: contradição e lógicas não clássicas."""
from itertools import product

from comum import principal

F, A, V = 0, 1, 2                # falso, ambos, verdadeiro


def avalia(f, val):
    """Valor da fórmula em notação pós-fixa. Letras: p, q, r.
    Conectivos: ~ não, & e, | ou, > implica.
    val traz os valores de p, q e r."""
    pilha = []
    for c in f:
        if c in "pqr":
            pilha.append(val["pqr".index(c)])
        elif c == "~":
            pilha.append(2 - pilha.pop())
        else:
            b, a = pilha.pop(), pilha.pop()
            if c == "&":
                pilha.append(min(a, b))
            elif c == "|":
                pilha.append(max(a, b))
            else:                # a > b é o mesmo que ~a | b
                pilha.append(max(2 - a, b))
    return pilha[0]


def contraexemplo(premissas, conclusao, valores):
    """Uma interpretação em que as premissas são aceitas e a
    conclusão não é; None, se a conclusão segue das premissas."""
    for val in product(valores, repeat=3):
        if (all(avalia(f, val) != F for f in premissas)
                and avalia(conclusao, val) == F):
            return val
    return None


CLASSICA, TRES = (F, V), (F, A, V)


def programa1(formulas=("pp>", "pp~|", "pp~&~", "pp~&", "pq>")):
    """Tabelas-verdade."""
    for f in formulas:
        r = [avalia(f, (p, q, F)) for p in (V, F) for q in (V, F)]
        letras = "".join(" V" if v == V else " F" for v in r)
        if F not in r:
            tipo = "sempre verdadeira"
        elif V not in r:
            tipo = "sempre falsa"
        else:
            tipo = "depende de p e q"
        print(f"{f:<7s}{letras}  {tipo}")


def programa2():
    """A base do robô nas duas lógicas."""
    base = ["p", "p~", "q"]
    print("base: p, p~, q")
    print("pergunta  classica  tres valores")
    for f in ("p", "p~", "q", "q~", "r", "r~"):
        resposta = ["sim" if contraexemplo(base, f, v) is None
                    else "nao" for v in (CLASSICA, TRES)]
        print(f"{f:<8s}  {resposta[0]:<8s}  {resposta[1]}")


def programa3():
    """Que regras valem em cada lógica."""
    regras = [
        ("p e q, logo p", ["pq&"], "p"),
        ("p, logo p ou q", ["p"], "pq|"),
        ("nao nao p, logo p", ["p~~"], "p"),
        ("terceiro excluido", [], "pp~|"),
        ("nao contradicao", [], "pp~&~"),
        ("p e nao p, logo q", ["p", "p~"], "q"),
        ("p ou q, nao p, logo q", ["pq|", "p~"], "q"),
        ("p, p implica q, logo q", ["p", "pq>"], "q")]
    print(f"{'':24s} classica tres valores")
    for nome, premissas, conclusao in regras:
        c = contraexemplo(premissas, conclusao, CLASSICA)
        t = contraexemplo(premissas, conclusao, TRES)
        classica = "vale" if c is None else "falha"
        tres = ("vale" if t is None else
                f"falha com p = {'FAV'[t[0]]}, q = {'FAV'[t[1]]}")
        print(f"{nome:<24s} {classica:<9s}{tres}")


if __name__ == "__main__":
    principal([programa1, programa2, programa3])
