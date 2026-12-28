/* Confere as respostas do capitulo 13 (apendice B). gcc -O2 -w -lm; argumento: exercicio */
#include <stdio.h>
#include <math.h>

#define PI 3.14159265358979

struct gerador {
    double min, max;             /* limites, em MW */
    double a, b, c;              /* a parte quadratica do custo */
    double e, f;                 /* o ponto de valvula */
};

struct gerador tres[3] = {
    {100, 600, 0.001562, 7.92, 561, 300, 0.0315},
    {100, 400, 0.001940, 7.85, 310, 200, 0.042},
    { 50, 200, 0.004820, 7.97,  78, 150, 0.063}
};

struct gerador *g = tres;        /* os geradores em uso */
int n = 3;
double demanda = 850;

double custode(int i, double p) {
    return g[i].a * p * p + g[i].b * p + g[i].c
         + fabs(g[i].e * sin(g[i].f * (g[i].min - p)));
}

double custo(double x[]) {
    double soma = 0;
    int i;
    for (i = 0; i < n; i++)
        soma += custode(i, x[i]);
    return soma;
}
/* os treze geradores; os iguais ficam lado a lado */
struct gerador treze[13] = {
    { 0, 680, 0.00028, 8.10, 550, 300, 0.035},
    { 0, 360, 0.00056, 8.10, 309, 200, 0.042},
    { 0, 360, 0.00056, 8.10, 307, 150, 0.042},
    {60, 180, 0.00324, 7.74, 240, 150, 0.063},
    {60, 180, 0.00324, 7.74, 240, 150, 0.063},
    {60, 180, 0.00324, 7.74, 240, 150, 0.063},
    {60, 180, 0.00324, 7.74, 240, 150, 0.063},
    {60, 180, 0.00324, 7.74, 240, 150, 0.063},
    {60, 180, 0.00324, 7.74, 240, 150, 0.063},
    {40, 120, 0.00284, 8.60, 126, 100, 0.084},
    {40, 120, 0.00284, 8.60, 126, 100, 0.084},
    {55, 120, 0.00284, 8.60, 126, 100, 0.084},
    {55, 120, 0.00284, 8.60, 126, 100, 0.084}
};
double potencias(double l, double x[]) {
    double soma = 0;
    int i;
    for (i = 0; i < n; i++) {
        x[i] = (l - g[i].b) / (2 * g[i].a);
        if (x[i] < g[i].min)
            x[i] = g[i].min;
        if (x[i] > g[i].max)
            x[i] = g[i].max;
        soma += x[i];
    }
    return soma;
}
double x[13], xm[13], minimo;
double v[13][12];                /* valvulas e limites */
int nv[13];
long avaliacoes;

int igual(int i) {               /* gerador i igual ao i - 1? */
    return i > 0 && g[i].a == g[i-1].a && g[i].e == g[i-1].e
        && g[i].min == g[i-1].min;
}

/* Decide o gerador i. livre: o que fecha o balanco, ou -1.
   maxk: em geradores iguais, a ordem nao importa */
void tenta(int i, double soma, double c, int livre, int maxk) {
    int t;
    if (i == n) {
        if (livre < 0)
            return;
        avaliacoes++;
        x[livre] = demanda - soma;
        if (x[livre] < g[livre].min || x[livre] > g[livre].max)
            return;
        c += custode(livre, x[livre]);
        if (c < minimo) {
            minimo = c;
            for (t = 0; t < n; t++)
                xm[t] = x[t];
        }
        return;
    }
    if (!igual(i))
        maxk = 99;
    for (t = 0; t < nv[i] && t <= maxk; t++) {
        x[i] = v[i][t];
        tenta(i + 1, soma + x[i], c + custode(i, x[i]), livre, t);
    }
    if (livre < 0 && maxk == 99)
        tenta(i + 1, soma, c, i, 99);
}

void resolve(void) {
    int i;
    double p;

    for (i = 0; i < n; i++) {
        nv[i] = 0;
        for (p = g[i].min; p < g[i].max; p += PI / g[i].f)
            v[i][nv[i]++] = p;
        v[i][nv[i]++] = g[i].max;
    }
    minimo = 1e30;
    avaliacoes = 0;
    tenta(0, 0, 0, -1, 99);
    printf("%d geradores, %.0f MW: %.2f $/h, %ld avaliacoes\n", n,
           demanda, minimo, avaliacoes);
    for (i = 0; i < n; i++)
        printf(" %.2f%s", xm[i], i % 7 == 6 ? "\n" : "");
    printf("\n");
}

unsigned int semente = 42;

double sorteio(void) {           /* numero em [0, 1) */
    semente = (semente * 1103515245u + 12345u) & 0x7fffffffu;
    return semente / 2147483648.0;
}

double normal(double mi, double sigma) {
    double a = 1 - sorteio(), b = sorteio();
    return mi + sigma * sqrt(-2 * log(a)) * cos(2 * PI * b);
}

#define MAXK 100                 /* maior arquivo */
#define MAXN 13                  /* maior numero de variaveis */

struct solucao {
    double x[MAXN];
    double f;
};

struct solucao arq[MAXK + 1];    /* ordenado: arq[0] e a melhor */
double p[MAXK];                  /* probabilidade de cada posicao */
int k = 50, m = 10;              /* tamanho do arquivo, formigas */
double q = 0.5, csi = 0.6;

double objetivo(double x[]);     /* definida mais adiante */

/* poe s no lugar certo; se ja ha 'usadas' = k, a pior sai */
void insere(struct solucao s, int usadas) {
    int i = usadas;
    while (i > 0 && arq[i - 1].f > s.f) {
        arq[i] = arq[i - 1];
        i--;
    }
    arq[i] = s;
}

void inicia(void) {
    int i, j;
    double soma = 0;
    struct solucao s;

    for (i = 0; i < k; i++) {    /* pesos pela posicao */
        p[i] = exp(-(i * i) / (2 * q * q * k * k));
        soma += p[i];
    }
    for (i = 0; i < k; i++)
        p[i] /= soma;
    for (i = 0; i < k; i++) {    /* solucoes ao acaso */
        for (j = 0; j < n; j++)
            s.x[j] = g[j].min + sorteio() * (g[j].max - g[j].min);
        s.f = objetivo(s.x);
        insere(s, i);
    }
}

double desvio(int i, int j) {
    int r;
    double soma = 0;
    for (r = 0; r < k; r++)
        soma += fabs(arq[r].x[j] - arq[i].x[j]);
    return csi * soma / (k - 1);
}

int escolheguia(void) {
    double u = sorteio(), ac = p[0];
    int i = 0;
    while (i < k - 1 && ac <= u)
        ac += p[++i];
    return i;
}

void itera(void) {
    struct solucao nova[10];
    int a, i, j;

    for (a = 0; a < m; a++) {
        i = escolheguia();
        for (j = 0; j < n; j++) {
            nova[a].x[j] = normal(arq[i].x[j], desvio(i, j));
            if (nova[a].x[j] < g[j].min)
                nova[a].x[j] = g[j].min;
            if (nova[a].x[j] > g[j].max)
                nova[a].x[j] = g[j].max;
        }
        nova[a].f = objetivo(nova[a].x);
    }
    for (a = 0; a < m; a++)      /* as m piores saem */
        insere(nova[a], k);
}
struct solucao melhor;

/* varias partidas do zero; a melhor fica em 'melhor' */
void busca(int partidas, int iteracoes) {
    int r, t;

    melhor.f = 1e30;
    for (r = 0; r < partidas; r++) {
        inicia();
        for (t = 0; t < iteracoes; t++)
            itera();
        if (arq[0].f < melhor.f)
            melhor = arq[0];
    }
}
/* Fecha o balanco: a partir de um gerador sorteado, cada um
   absorve o que puder da diferenca */
void fecha(double x[]) {
    double falta = demanda, antes;
    int i, j = sorteio() * n;

    for (i = 0; i < n; i++)
        falta -= x[i];
    for (i = 0; i < n && falta != 0; i++) {
        antes = x[j];
        x[j] += falta;
        if (x[j] < g[j].min)
            x[j] = g[j].min;
        if (x[j] > g[j].max)
            x[j] = g[j].max;
        falta -= x[j] - antes;
        j = (j + 1) % n;
    }
}
/* Leva cada potencia a valvula, ou ao limite, mais proxima */
void encosta(double x[]) {
    double passo, v;
    int i;

    for (i = 0; i < n; i++) {
        passo = PI / g[i].f;
        v = g[i].min + passo * floor((x[i] - g[i].min) / passo + 0.5);
        if (v > g[i].max || g[i].max - x[i] < fabs(v - x[i]))
            v = g[i].max;
        x[i] = v;
    }
}

#include <stdlib.h>
int modo; double q1 = 1500, q2 = 100, psegunda = 0;
/* divide a diferenca igualmente entre os que tem folga */
void fechaigual(double x[]) {
    int i, c, v; double falta, parte, a;
    for (v = 0; v < 60; v++) {
        falta = demanda; for (i = 0; i < n; i++) falta -= x[i];
        if (fabs(falta) < 1e-9) return;
        for (c = i = 0; i < n; i++) c += falta > 0 ? x[i] < g[i].max : x[i] > g[i].min;
        if (!c) return;
        parte = falta / c;
        for (i = 0; i < n; i++) if (falta > 0 ? x[i] < g[i].max : x[i] > g[i].min) { x[i] += parte; if (x[i] < g[i].min) x[i] = g[i].min; if (x[i] > g[i].max) x[i] = g[i].max; }
    }
}
void encosta2(double x[]) {        /* as vezes, a segunda valvula mais proxima */
    int i, t, a, b; double pp;
    for (i = 0; i < n; i++) { a = b = -1;
        for (t = 0; t < nv[i]; t++) if (a < 0 || fabs(v[i][t] - x[i]) < fabs(v[i][a] - x[i])) { b = a; a = t; } else if (b < 0 || fabs(v[i][t] - x[i]) < fabs(v[i][b] - x[i])) b = t;
        x[i] = v[i][b >= 0 && sorteio() < psegunda ? b : a]; }
}
double objetivo(double x[]) {      /* 0 penalidade 1 reparo 2 reparo igual 3 encosta 4 encosta2 */
    double s = 0; int i;
    if (modo == 0) { for (i = 0; i < n; i++) s += x[i]; return custo(x) + (s < demanda ? q1 * (demanda - s) : q2 * (s - demanda)); }
    if (modo == 3) encosta(x); if (modo == 4) encosta2(x);
    if (modo == 2) fechaigual(x); else fecha(x);
    return custo(x);
}
void teste(char *nome, int R, int part, int it, double otimo) {
    int r, i, c = 0; double s = 0, mn = 1e30, bal = 0, b;
    for (r = 0; r < R; r++) { busca(part, it); s += melhor.f; if (melhor.f < mn) mn = melhor.f; if (melhor.f < otimo + .01) c++; for (b = i = 0; i < n; i++) b += melhor.x[i]; bal += fabs(b - demanda); }
    printf("  %-34s melhor %.2f media %.2f otimos %d/%d erro medio do balanco %.3f\n", nome, mn, s / R, c, R, bal / R);
}
void usa13(double d) { g = treze; n = 13; demanda = d; }
int main(int argc, char *argv[]) {
    int cs = atoi(argv[1]), i, t; double x[13], lo, hi, a, b, s, e;
    if (cs == 1) {
        double y[3] = {400, 300, 150}; a = custo(y); printf("1: com valvula %.2f sem ", a);
        for (s = i = 0; i < 3; i++) { e = g[i].a * y[i] * y[i] + g[i].b * y[i] + g[i].c; s += e; printf("[%.2f + %.2f] ", e, custode(i, y[i]) - e); } printf(" %.2f\n", s);
        printf("2:"); for (a = 100; a < 500; a += PI / .042) printf(" %.2f", a); puts("");
        demanda = 700; lo = 0; hi = 100; for (t = 0; t < 60; t++) if (potencias((lo + hi) / 2, x) < demanda) lo = (lo + hi) / 2; else hi = (lo + hi) / 2;
        a = custo(x); for (s = i = 0; i < 3; i++) s += g[i].a * x[i] * x[i] + g[i].b * x[i] + g[i].c;
        printf("3: bissecao %.2f %.2f %.2f lambda %.4f sem %.2f com %.2f\n", x[0], x[1], x[2], hi, s, a); resolve();
        printf("4:"); for (s = a = i = 0; i < 3; i++) s += g[i].min, a += g[i].max; printf(" tres %.0f a %.0f;", s, a); usa13(1800); for (s = a = i = 0; i < 13; i++) s += g[i].min, a += g[i].max; printf(" treze %.0f a %.0f\n", s, a);
        g = tres; n = 3; demanda = 850; { double B = .00003, y[3] = {300.27, 400, 149.73}, ant; for (t = 0; t < 8; t++) { double pl = B * (y[0] * y[0] + y[1] * y[1] + y[2] * y[2]); ant = y[0]; y[0] = 850 + pl - y[1] - y[2]; printf("9: passo %d perda %.4f P1 %.4f\n", t, pl, y[0]); if (fabs(y[0] - ant) < 1e-4) break; } printf("   custo %.2f\n", custo(y)); }
        return 0; }
    if (cs == 6) { m = 4; q = .1; csi = .85; modo = 0; teste("6: 1500/100", 20, 32, 150, 8234.07); q1 = q2 = 20; teste("6: 20/20", 20, 32, 150, 8234.07); q1 = q2 = 8; teste("   8/8", 20, 32, 150, 8234.07); return 0; }
    if (cs == 7) { m = 4; q = .1; csi = .85; modo = 1; teste("7: tres, reparo", 100, 8, 150, 8234.07); modo = 2; teste("7: tres, igual", 100, 8, 150, 8234.07); m = 10; q = .5; csi = .6; usa13(1800); modo = 1; teste("7: treze, reparo", 20, 10, 200, 17960.37); modo = 2; teste("7: treze, igual", 20, 10, 200, 17960.37); return 0; }
    usa13(2520); resolve(); a = minimo; if (argc > 2) semente = atoi(argv[2]);
    if (cs == 10) { modo = 3; teste("10: 10 x 200", 20, 10, 200, a); teste("10: 10 x 50", 20, 10, 50, a); teste("10: 32 x 50 (mesmo custo)", 20, 32, 50, a); return 0; }
    if (cs == 11) { modo = 4; double P[4] = {0, .05, .1, .3}; for (i = 0; i < 4; i++) { char nm[40]; psegunda = P[i]; sprintf(nm, "11: p %.2f, 10 x 200", psegunda); teste(nm, 20, 10, 200, a); sprintf(nm, "11: p %.2f, 32 x 50", psegunda); teste(nm, 20, 32, 50, a); } }
    if (cs == 12) { double P[3] = {0, .1, .3}; for (i = 0; i < 3; i++) { modo = 4; semente = atoi(argv[2]); psegunda = P[i]; char nm[40]; sprintf(nm, "p %.1f 32 x 50", psegunda); teste(nm, 25, 32, 50, a); } modo = 3; semente = atoi(argv[2]); teste("livro 10 x 50", 25, 10, 50, a); teste("livro 10 x 200", 25, 10, 200, a); }
    return 0;
}
