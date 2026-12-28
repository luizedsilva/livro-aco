"""O que todos usam: o sorteio e a escolha do programa."""
import sys

semente = 42


def semeia(s):
    global semente
    semente = s


def sorteio():
    """Número em [0, 1). É o mesmo gerador dos programas em C."""
    global semente
    semente = (semente * 1103515245 + 12345) & 0x7FFFFFFF
    return semente / 2147483648.0


def principal(programas):
    """python3 capNN.py 2 executa o segundo programa;
    sem número, executa todos."""
    pedidos = [int(a) for a in sys.argv[1:]]
    for k in pedidos or range(1, len(programas) + 1):
        semeia(42)
        programas[k - 1]()
