/* Confere as respostas do capitulo 14 (apendice B). Entregas: exercicios 7, 8 e 11. gcc -O2 -w -lm */
#include <stdio.h>
#include <math.h>

#include <stdlib.h>
#include <string.h>
double DELTA = 5;
#define MAXC 400                 /* maior numero de componentes */
#define MAXP 100                 /* mais passos em uma solucao */

/* O modelo: quatro funcoes, uma para cada problema */
void comeca(void);                       /* solucao vazia */
int opcoes(int c[], double eta[]);       /* o que cabe; 0: fim */
void aplica(int c);                      /* poe c na solucao */
double custo(void);                      /* quanto menor, melhor */

/* A colonia: nada aqui depende do problema */
double tau[MAXC], melhor;
int sol[MAXP], nsol, melhorsol[MAXP], nmelhor;
int componentes, formigas = 10;
double rho = 0.05;
unsigned int semente = 42;

double sorteio(void) {
    semente = (semente * 1103515245u + 12345u) & 0x7fffffffu;
    return semente / 2147483648.0;
}

/* extras dos exercicios 7, 8, 11 */
int doissentidos = 0, usa2opt = 0, para = 0, nv0 = 0; double limiar = 0; void (*local)(void) = 0;
int inicial[MAXP], ninicial = 0; double finicial;
double constroi(void) {
    int c[MAXP], n, i;
    double eta[MAXP], soma, r;

    comeca();
    nsol = 0;
    while ((n = opcoes(c, eta)) > 0) {
        soma = 0;
        for (i = 0; i < n; i++)
            soma += tau[c[i]] * eta[i];
        if (para && n > 1) {
            double w, x = -1, z = -1, y = 1e30; int b = 0;
            for (i = 0; i < n; i++) { w = tau[c[i]] * eta[i]; if (w > x) { z = x; x = w; b = i; } else if (w > z) z = w; if (w < y) y = w; }
            if (x > y && (z - y) / (x - y) <= limiar) { aplica(c[b]); sol[nsol++] = c[b]; continue; }
        }
        r = sorteio() * soma;
        for (i = 0; i < n - 1; i++) {
            r -= tau[c[i]] * eta[i];
            if (r < 0)
                break;
        }
        aplica(c[i]);
        sol[nsol++] = c[i];
    }
    if (local) local();
    return custo();
}

void colonia(int iteracoes) {
    int t, a, i;
    double f;

    melhor = 1e30;
    if (ninicial) { melhor = finicial; nmelhor = ninicial; for (i = 0; i < ninicial; i++) melhorsol[i] = inicial[i]; }
    for (i = 0; i < componentes; i++)
        tau[i] = 1;
    for (t = 0; t < iteracoes; t++) {
        limiar = pow((t + 1.0) / iteracoes, DELTA);
        for (a = 0; a < formigas; a++) {
            f = constroi();
            if (f < melhor) {
                melhor = f;
                nmelhor = nsol;
                for (i = 0; i < nsol; i++)
                    melhorsol[i] = sol[i];
            }
        }
        for (i = 0; i < componentes; i++)
            tau[i] *= 1 - rho;
        for (i = 0; i < nmelhor; i++)
            { tau[melhorsol[i]] += rho; if (doissentidos) { int u = melhorsol[i] / nv0, w = melhorsol[i] % nv0; if (u != w) tau[w * nv0 + u] += rho; } }
        for (i = 0; i < componentes; i++)
            if (tau[i] < 0.01)
                tau[i] = 0.01;
    }
}
#define NV 16                    /* deposito (0) e 15 clientes */
#define CARGA 15                 /* o que cabe em um veiculo */
double px[NV] = {50, 12, 25, 40, 71, 88, 93, 80, 62, 45,
                 30,  8, 18, 55, 70, 36};
double py[NV] = {50, 82, 60, 90, 85, 70, 45, 20, 10, 28,
                 12, 25, 40, 72, 55, 45};
int pede[NV] = {0, 4, 3, 5, 6, 2, 5, 4, 3, 6, 5, 4, 2, 3, 5, 2};

int visitado[NV], onde, cabe, faltam;
double percurso;

double dist(int i, int j) {
    double a = px[i] - px[j], b = py[i] - py[j];
    return sqrt(a * a + b * b);
}

void comeca(void) {
    int i;
    for (i = 0; i < NV; i++)
        visitado[i] = 0;
    onde = 0;
    cabe = CARGA;
    faltam = NV - 1;
    percurso = 0;
}

int opcoes(int c[], double eta[]) {
    int j, n = 0;
    double d;
    for (j = 1; j < NV; j++)     /* clientes que ainda cabem */
        if (!visitado[j] && pede[j] <= cabe) {
            d = dist(onde, j);
            c[n] = onde * NV + j;
            eta[n++] = 1 / (d * d);
        }
    if (onde != 0) {             /* ou voltar ao deposito */
        d = dist(onde, 0);
        c[n] = onde * NV;
        eta[n++] = 1 / (d * d);
    }
    return n;
}

void aplica(int c) {
    int j = c % NV;
    percurso += dist(onde, j);
    cabe -= pede[j];
    if (j == 0)
        cabe = CARGA;
    else {
        visitado[j] = 1;
        faltam--;
    }
    onde = j;
}

double custo(void) {
    return percurso;
}

/* 2-opt em cada viagem; refaz sol e percurso */
void doisopt(void) {
    int s[MAXP], ns = 0, i, j, a, b, m, t; s[ns++] = 0; for (i = 0; i < nsol; i++) s[ns++] = sol[i] % NV;
    for (a = 0; a < ns - 1; a = b) { for (b = a + 1; s[b]; b++);
        do { m = 0; for (i = a; i < b - 1; i++) for (j = i + 2; j <= b - 1; j++) if (dist(s[i], s[j]) + dist(s[i + 1], s[j + 1]) < dist(s[i], s[i + 1]) + dist(s[j], s[j + 1]) - 1e-9) { int u = i + 1, w = j; while (u < w) { t = s[u]; s[u++] = s[w]; s[w--] = t; } m = 1; } } while (m); }
    percurso = 0; for (i = 1; i < ns; i++) { percurso += dist(s[i - 1], s[i]); sol[i - 1] = s[i - 1] * NV + s[i]; }
}
void teste(char *nm, int R) { int r, c = 0; double s = 0; for (r = 1; r <= R; r++) { semente = r * 7919; colonia(300); s += melhor; c += melhor < 531.505; } printf("%-34s media %.2f otimos %d/%d\n", nm, s / R, c, R); }
int main(void) { int R; componentes = NV * NV; formigas = 15; nv0 = NV;
    for (R = 20; R <= 100; R += 80) { doissentidos = 0; teste("um sentido", R); doissentidos = 1; teste("dois sentidos", R); }
    doissentidos = 0; local = doisopt; teste("2-opt", 100); doissentidos = 1; teste("2-opt e dois sentidos", 100); doissentidos = 0; local = 0;
    double D[4] = {.5, 1, 2, 5}; int i; char nmm[40]; para = 1; for (i = 0; i < 4; i++) { DELTA = D[i]; sprintf(nmm, "para delta %.1f", DELTA); teste(nmm, 100); }
    return 0; }
