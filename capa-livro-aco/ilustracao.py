"""Desenho do painel escuro da frente da capa (163 x 128 mm).

À esquerda, as seis cidades do livro. A largura de cada aresta é proporcional
ao feromônio depois de 20 iterações do Ant System de python/cap04.py
(semente 42, seis formigas, alfa = 1, beta = 2, rho = 0,1). Em ouro, a melhor
rota, que é a ótima (1-3-4-6-5-2-1, comprimento 22,467).

À direita, o quadrado da lógica paraconsistente, com limites 0,5. O ponto é a
decisão da formiga em c1, com esse feromônio: crença 1 e descrença 0,32. O
estado é V, e ela segue direto para c3.
"""
import html
from math import atan2, degrees

MONO = "DejaVu Sans Mono"
CX, CY = [2, 0, 4, 5, 5, 7], [2, 5, 3, 0, 7, 3]
ROTA = [0, 2, 3, 5, 4, 1]
TAU = {(0, 1): 1.483, (0, 2): 1.685, (0, 3): .642, (0, 4): .296, (0, 5): .257,
       (1, 2): .264, (1, 3): .448, (1, 4): 1.696, (1, 5): .471, (2, 3): 1.146,
       (2, 4): .506, (2, 5): .761, (3, 4): .559, (3, 5): 1.567, (4, 5): 1.305}


def texto(x, y, t, cor, tam=3.6, extra=""):
    return (f'<text x="{x:.2f}" y="{y + tam * .36:.2f}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="{tam}" fill="{cor}" {extra}>{html.escape(t)}</text>')


def legenda(x, y, t, cor, extra=""):
    return (f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="middle" font-family="EB Garamond" '
            f'font-style="italic" font-size="4.3" fill="{cor}" {extra}>{html.escape(t)}</text>')


def cidade(i):
    return 18 + 10 * CX[i], 109 - 10 * CY[i]


def formiga(a, b, onde, cores):
    """Uma formiga de 6 mm sobre a aresta, andando de a para b."""
    (x0, y0), (x1, y1) = cidade(a), cidade(b)
    x, y = x0 + onde * (x1 - x0), y0 + onde * (y1 - y0)
    pernas = "".join(f"M{p},{s * .3} L{p + d * .6},{s * 1.3} L{p + d * 1.3},{s * 2} "
                     for p, d in ((.6, 1), (.1, 0), (-.4, -1)) for s in (1, -1))
    antenas = "M2.3,.3 L3,.9 L3.7,.9 M2.3,-.3 L3,-.9 L3.7,-.9"
    return (f'<g transform="translate({x:.2f},{y:.2f}) '
            f'rotate({degrees(atan2(y1 - y0, x1 - x0)):.1f})" fill="{cores["creme"]}" '
            f'stroke="{cores["fundo"]}" stroke-width=".18">'
            f'<path d="{pernas}{antenas}" fill="none" stroke="{cores["creme"]}" '
            f'stroke-width=".28" stroke-linejoin="round" stroke-linecap="round"/>'
            '<ellipse cx="-1.75" cy="0" rx="1.45" ry=".95"/><ellipse cx=".15" cy="0" rx=".85" ry=".5"/>'
            '<ellipse cx="1.75" cy="0" rx=".85" ry=".75"/></g>')


def desenha(cores):
    ouro, cinza, creme = cores["ouro"], cores["cinza"], cores["creme"]
    lados = list(zip(ROTA, ROTA[1:] + ROTA[:1]))
    p = []
    for na_rota in (False, True):
        for (i, j), t in TAU.items():
            if ((i, j) in lados or (j, i) in lados) == na_rota:
                (x0, y0), (x1, y1) = cidade(i), cidade(j)
                p.append(f'<path d="M{x0},{y0} L{x1},{y1}" stroke="{ouro if na_rota else cinza}" '
                         f'stroke-width="{.95 * t:.2f}" opacity="{1 if na_rota else .55}"/>')
    p += [formiga(a, b, .5, cores) for a, b in lados[2:]]
    p.append(formiga(0, 3, .5, cores))          # uma explora outro caminho
    for i in range(6):
        x, y = cidade(i)
        p.append(f'<circle cx="{x}" cy="{y}" r="4.6" fill="{cores["fundo2"]}" stroke="{ouro}" '
                 'stroke-width=".6"/>' + texto(x, y, str(i + 1), creme))

    # o quadrado: crença na horizontal, descrença na vertical
    q, x0, y0 = 38, 104, 93
    c = lambda mu, la: f"{x0 + q * mu:.2f},{y0 - q * la:.2f}"
    p.append(f'<path d="M{c(.5, 0)} L{c(1, 0)} L{c(1, .5)} Z" fill="{ouro}" opacity=".3"/>')
    p.append(f'<path d="M{c(.5, 0)} L{c(1, .5)} L{c(.5, 1)} L{c(0, .5)} Z" '
             f'fill="{cores["fundo2"]}" stroke="{cinza}" stroke-width=".4"/>')
    p.append(f'<path d="M{c(.5, 0)} L{c(.5, 1)} M{c(0, .5)} L{c(1, .5)} M{c(.25, .25)} L{c(.75, .75)} '
             f'M{c(.25, .75)} L{c(.75, .25)}" stroke="{cinza}" stroke-width=".25" opacity=".6"/>')
    p.append(f'<rect x="{x0}" y="{y0 - q}" width="{q}" height="{q}" fill="none" stroke="{cinza}" '
             'stroke-width=".4"/>')
    for t, mu, la, cor in (("V", .85, .15, ouro), ("F", .15, .85, creme),
                           ("⊤", .85, .85, creme), ("⊥", .15, .15, creme)):
        p.append(texto(x0 + q * mu, y0 - q * la, t, cor, 4.4))
    p.append(f'<circle cx="{x0 + q}" cy="{y0 - .32 * q:.2f}" r="1.3" fill="{ouro}" stroke="{creme}" '
             'stroke-width=".3"/>')
    p.append(texto(x0 + q + 6.8, y0 - .32 * q, "0,32", ouro, 3.4))
    p.append(legenda(x0 + q / 2, y0 + 6, "crença", ouro))
    p.append(legenda(0, 0, "descrença", ouro, f'transform="translate({x0 - 2.6},{y0 - q / 2}) rotate(-90)"'))
    return p
