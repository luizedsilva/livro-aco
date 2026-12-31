/* Exercicios 10 e 11 do capitulo 11, em instancias no formato da TSPLIB (EUC_2D).
   Mesmo protocolo e mesmos sorteios de cap11-experimento.c: com modo mmas, a saida e identica.
   uso: cap11-exercicios arquivo semente modo parametro tentativas iteracoes rho [medidas]
   modos:  mmas       MAX-MIN; o parametro nao e usado
           relogio    capitulo: eps = 1 - (t/N)^delta; parametro = delta
           distancia  exercicio 10: eps = distancia media da iteracao anterior / n; parametro = piso de eps
           crenca     exercicio 11: mu = tau(mais proxima) / tau(maior); parametro = eps, fixo
           crenca2    igual, mas no estado paracompleto a formiga gira a roleta
   Saida: a melhor rota ao fim de cada tentativa (acumulada). Com medidas, uma linha por iteracao:
   t eps distancia diretas V F I P central melhor (os estados sao fracoes das decisoes). */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define NMAX 460
#define C 20                     /* cidades candidatas */
#define TOL 1e-9
enum { MMAS, RELOGIO, DISTANCIA, CRENCA, CRENCA2, MODOS };
enum { V, F, I, P, CENTRAL, ESTADOS };
static const char *nomes[MODOS] = {"mmas", "relogio", "distancia", "crenca", "crenca2"};
static int n, nc, modo, d[NMAX][NMAX], cand[NMAX][NMAX], rota[NMAX][NMAX], comp[NMAX];
static int melhorrota[NMAX], melhor = 1 << 30, atual;
static double x[NMAX], y[NMAX], tau[NMAX][NMAX], eta[NMAX][NMAX], total[NMAX][NMAX], eps, taumax, taumin;
static double tauc[NMAX][C], totalc[NMAX][C];       /* so as candidatas, em posicoes vizinhas na memoria */
static long escolhas, diretas, estados[ESTADOS];
static unsigned long long s;

static double sorteio(void) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (s >> 11) / 9007199254740992.0; }
static void semeia(int k) { int i; s = 88172645463325252ULL ^ (k * 0x9E3779B97F4A7C15ULL); for (i = 0; i < 20; i++) sorteio(); }
static int porperto(const void *a, const void *b) {
    int i = *(int *) a, j = *(int *) b;
    return d[atual][i] != d[atual][j] ? d[atual][i] - d[atual][j] : i - j;
}
static void prepara(void) {      /* distancias e candidatas, a partir de x, y e n */
    int i, j, k;
    nc = n - 1 < C ? n - 1 : C;
    for (i = 0; i < n; i++)
        for (j = 0; j < n; j++) {
            d[i][j] = (int) (hypot(x[i] - x[j], y[i] - y[j]) + .5);
            eta[i][j] = 1 / pow(d[i][j] ? d[i][j] : .1, 2);        /* cidades repetidas: sem dividir por zero */
        }
    for (i = 0; i < n; i++) {
        for (j = k = 0; j < n; j++) if (j != i) cand[i][k++] = j;
        atual = i;
        qsort(cand[i], n - 1, sizeof(int), porperto);
    }
}
static int le(const char *arq) {
    FILE *f = fopen(arq, "r"); char l[200]; int i;
    if (!f) return 0;
    n = 0;
    while (fgets(l, 200, f) && !strstr(l, "NODE_COORD_SECTION"));
    while (n < NMAX && fgets(l, 200, f) && sscanf(l, "%d %lf %lf", &i, &x[n], &y[n]) == 3) n++;
    fclose(f);
    if (n < 3) return 0;
    prepara();
    return 1;
}
static int comprimento(int r[]) { int i, c = 0; for (i = 0; i < n; i++) c += d[r[i]][r[(i + 1) % n]]; return c; }
static int valida(int r[]) {     /* cada cidade aparece uma vez? */
    char v[NMAX] = {0}; int i;
    for (i = 0; i < n; i++) if (r[i] < 0 || r[i] >= n || v[r[i]]++) return 0;
    return 1;
}
static int vizinho(void) {
    char v[NMAX] = {1}; int r[NMAX] = {0}, p, k;
    for (p = 1; p < n; p++)
        for (k = 0; k < n - 1; k++) if (!v[cand[r[p - 1]][k]]) { v[r[p] = cand[r[p - 1]][k]] = 1; break; }
    return comprimento(r);
}

/* Os estados extremos do capitulo 10; os outros pontos ficam na regiao central. */
static int diagnostico(double mu, double la, double e) {
    double gc = mu - la, gi = mu + la - 1;
    if (gc >= e - TOL) return V;
    if (gc <= -e + TOL) return F;
    if (gi >= 1 - e - TOL) return I;
    if (gi <= -(1 - e) + TOL) return P;
    return CENTRAL;
}
/* Exercicio 10: a especialidade medida. */
static double epsdistancia(double dm, double piso) { double e = dm / n; return e < piso ? piso : e; }

/* Exercicio 11: q cidades livres, da mais proxima a mais distante, com feromonio t e atracao w.
   Crenca: o feromonio da mais proxima em relacao ao maior. */
static double crenca(int q, const double t[]) {
    double maior = 0; int k;
    for (k = 0; k < q; k++) if (t[k] > maior) maior = t[k];
    return t[0] / maior;
}
/* Descrenca do capitulo: (z - y) / (x - y). Se todas empatam, a conta nao existe: devolve 2. */
static double descrenca(int q, const double w[]) {
    double a = -1, z = -1, b = 1e300; int k;
    for (k = 0; k < q; k++) { if (w[k] > a) { z = a; a = w[k]; } else if (w[k] > z) z = w[k]; if (w[k] < b) b = w[k]; }
    return a > b ? (z - b) / (a - b) : 2;
}
static int roleta(int q, const double w[], double soma) {
    double r = sorteio() * soma; int k;
    for (k = 0; k < q - 1; k++) if ((r -= w[k]) < 0) break;
    return k;
}
/* A posicao escolhida, conforme o estado:
   V, a de maior atracao; I, sorteio entre as duas melhores; F e regiao central, roleta entre todas;
   P, a mais proxima (crenca) ou a roleta (crenca2). */
static int age(int estado, int q, const double w[], double soma) {
    int k, a = 0, b = -1;
    for (k = 1; k < q; k++) if (w[k] > w[a]) { b = a; a = k; } else if (b < 0 || w[k] > w[b]) b = k;
    if (estado == V) return a;
    if (estado == I) return sorteio() * (w[a] + w[b]) < w[a] ? a : b;
    if (estado == P && modo == CRENCA) return 0;
    return roleta(q, w, soma);
}
static int escolhe(int i, const char v[]) {
    int k, j, q = 0, viz[C], a = -1; double soma = 0, w[C], t[C], x1 = -1;
    for (k = 0; k < nc; k++) { j = cand[i][k]; if (!v[j]) { viz[q] = j; t[q] = tauc[i][k]; soma += w[q++] = totalc[i][k]; } }
    if (!q) { for (j = 0; j < n; j++) if (!v[j] && total[i][j] > x1) { x1 = total[i][j]; a = j; } return a; }
    if (q == 1) return viz[0];
    escolhas++;
    if (modo == RELOGIO || modo == DISTANCIA) {     /* crenca 1: V se a descrenca nao passa de 1 - eps */
        if (eps < 1 && descrenca(q, w) <= 1 - eps) { diretas++; return viz[age(V, q, w, soma)]; }
    } else if (modo == CRENCA || modo == CRENCA2) {
        double la = descrenca(q, w);
        int e = diagnostico(crenca(q, t), la > 1 ? 1 : la, eps);       /* empate total: nada se destaca */
        estados[e]++;
        if (e == V || (e == P && modo == CRENCA)) diretas++;
        return viz[age(e, q, w, soma)];
    }
    return viz[roleta(q, w, soma)];
}
/* Media, entre os pares de formigas, do numero de arestas que uma tem e a outra nao. */
static double distancia(void) {
    static int c[NMAX][NMAX]; int k, i; double comuns = 0;
    memset(c, 0, sizeof c);
    for (k = 0; k < n; k++)
        for (i = 0; i < n; i++) { int a = rota[k][i], b = rota[k][(i + 1) % n]; if (a > b) { int t = a; a = b; b = t; } c[a][b]++; }
    for (i = 0; i < n; i++) for (k = i + 1; k < n; k++) comuns += c[i][k] * (c[i][k] - 1.0) / 2;
    return n - comuns / (n * (n - 1.0) / 2);
}
static void juntacandidatas(void) {
    int i, k;
    for (i = 0; i < n; i++) for (k = 0; k < nc; k++) { tauc[i][k] = tau[i][cand[i][k]]; totalc[i][k] = total[i][cand[i][k]]; }
}
static void tentativa(double par, int N, double rho, int medidas) {
    int t, i, j, k, p, ib; double dm = n;
    taumax = 1 / (rho * vizinho()); taumin = taumax / (2 * n);
    for (i = 0; i < n; i++) for (j = 0; j < n; j++) { tau[i][j] = taumax; total[i][j] = tau[i][j] * eta[i][j]; }
    juntacandidatas();
    for (t = 1; t <= N; t++) {
        eps = modo == RELOGIO ? 1 - pow((double) t / N, par) : modo == DISTANCIA ? epsdistancia(dm, par) : modo == MMAS ? 1 : par;
        escolhas = diretas = 0; memset(estados, 0, sizeof estados);
        for (k = ib = 0; k < n; k++) {
            char v[NMAX] = {0};
            v[rota[k][0] = (int) (sorteio() * n)] = 1;
            for (p = 1; p < n; p++) v[rota[k][p] = escolhe(rota[k][p - 1], v)] = 1;
            comp[k] = comprimento(rota[k]);
            if (comp[k] < comp[ib]) ib = k;
        }
        if (comp[ib] < melhor) {
            double px = exp(log(.05) / n);
            melhor = comp[ib]; memcpy(melhorrota, rota[ib], sizeof melhorrota);
            taumax = 1 / (rho * melhor); taumin = taumax * (1 - px) / (px * ((C + 1) / 2));
        }
        for (i = 0; i < n; i++) for (j = 0; j < n; j++) tau[i][j] *= 1 - rho;
        for (i = 0; i < n; i++) { int a = melhorrota[i], b = melhorrota[(i + 1) % n]; tau[a][b] = tau[b][a] = tau[a][b] + 1.0 / melhor; }
        for (i = 0; i < n; i++) for (j = 0; j < n; j++) {
            if (tau[i][j] > taumax) tau[i][j] = taumax;
            if (tau[i][j] < taumin) tau[i][j] = taumin;
            total[i][j] = tau[i][j] * eta[i][j];
        }
        juntacandidatas();
        if (modo == DISTANCIA || medidas) dm = distancia();
        if (medidas) {
            printf("%d %.4f %.3f %.4f", t, eps, dm, escolhas ? (double) diretas / escolhas : 0);
            for (k = 0; k < ESTADOS; k++) printf(" %.4f", escolhas ? (double) estados[k] / escolhas : 0);
            printf(" %d\n", melhor);
        }
    }
}
int main(int argc, char **argv) {
    int k;
    if (argc < 8) { fprintf(stderr, "uso: %s arquivo semente modo parametro tentativas iteracoes rho [medidas]\n", argv[0]); return 1; }
    if (!le(argv[1])) { fprintf(stderr, "instancia invalida: %s\n", argv[1]); return 1; }
    for (modo = 0; modo < MODOS && strcmp(argv[3], nomes[modo]); modo++);
    if (modo == MODOS) { fprintf(stderr, "modo desconhecido: %s\n", argv[3]); return 1; }
    semeia(atoi(argv[2]));
    for (k = atoi(argv[5]); k > 0; k--) { tentativa(atof(argv[4]), atoi(argv[6]), atof(argv[7]), argc > 8); if (argc <= 8) printf("%d ", melhor); }
    if (!valida(melhorrota) || comprimento(melhorrota) != melhor) { fprintf(stderr, "rota invalida\n"); return 2; }
    return 0;
}
