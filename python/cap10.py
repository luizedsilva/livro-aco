"""Capítulo 10: decidir com a lógica paraconsistente."""
from comum import principal

TOL = 1e-9                       # folga de arredondamento


def certeza(mu, la):
    return mu - la


def incerteza(mu, la):
    return mu + la - 1


def diagnostico(mu, la, eps):
    """Estado de uma proposição com crença mu e descrença la.
    eps: grau de especialidade, de 0 a 1.
    I = inconsistente, P = paracompleto, ~ = não"""
    gc, gi = certeza(mu, la), incerteza(mu, la)
    if gc >= eps - TOL:
        return "V"
    if gc <= -eps + TOL:
        return "F"
    if gi >= 1 - eps - TOL:
        return "I"
    if gi <= -(1 - eps) + TOL:
        return "P"
    if abs(gc) < TOL and abs(gi) < TOL:
        return "?"
    # regiões centrais: quem está mais perto do seu limite?
    domina = abs(gc) * (1 - eps) > abs(gi) * eps + TOL
    if gc > -TOL and gi > -TOL:
        return "V->qV" if domina else "I->qV"
    if gi > -TOL:
        return "F->qF" if domina else "I->qF"
    if gc < -TOL:
        return "F->q~V" if domina else "P->q~V"
    return "V->q~F" if domina else "P->q~F"


def programa1(pontos=((0.9, 0.1), (0.9, 0.8), (0.7, 0.4), (0.2, 0.1),
                      (0.4, 0.8), (0.5, 0.5), (0.7, 0.2))):
    """O diagnóstico de alguns pontos."""
    print("  mu    la     GC     GI   estado")
    for mu, la in pontos:
        print(f"{mu:.2f}  {la:.2f}  {certeza(mu, la):5.2f}  "
              f"{incerteza(mu, la):5.2f}   "
              f"{diagnostico(mu, la, 0.5)}")


def programa2(eps=0.5):
    """O quadrado em letras; minúsculas são tendências."""
    for i in range(20, -1, -1):
        linha = f"{i / 20:4.1f} " if i % 10 == 0 else "     "
        for j in range(21):
            d = diagnostico(j / 20, i / 20, eps)
            linha += " " + (d if len(d) == 1 else d[0].lower())
        print(linha)
    print(f"{0.0:9.1f}{0.5:20.1f}{1.0:20.1f}")


def programa3(mu=0.9, la=0.4):
    """Um mesmo ponto, vários diagnósticos."""
    print(f"GC = {certeza(mu, la):.2f}, GI = {incerteza(mu, la):.2f}")
    for k in range(11):
        print(f"eps = {k / 10:.1f}   {diagnostico(mu, la, k / 10)}")


def programa4(n=500):
    """Que fração do quadrado cada tipo de estado ocupa."""
    print(" eps   V ou F   I ou P   centro")
    for k in range(5):
        eps = k / 4
        vf = ip = 0
        for i in range(n):
            for j in range(n):
                d = diagnostico((i + 0.5) / n, (j + 0.5) / n, eps)
                if d in ("V", "F"):
                    vf += 1
                elif d in ("I", "P"):
                    ip += 1
        t = n * n
        print(f"{eps:.2f}   {100 * vf / t:5.1f}%   "
              f"{100 * ip / t:5.1f}%   "
              f"{100 * (t - vf - ip) / t:5.1f}%")


if __name__ == "__main__":
    principal([programa1, programa2, programa3, programa4])
