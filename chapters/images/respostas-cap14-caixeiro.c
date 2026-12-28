/* Confere as respostas do capitulo 14 (apendice B). Caixeiro viajante no modelo generico: exercicio 10. gcc -O2 -w -lm */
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

#define NC 20
double X[NC], Y[NC], D[NC][NC], comp; int vis[NC], ini, atual, falta;
void comeca(void) { int i; for (i = 0; i < NC; i++) vis[i] = 0; ini = atual = (int) (sorteio() * NC); vis[ini] = 1; falta = NC - 1; comp = 0; }
int opcoes(int c[], double eta[]) { int j, n = 0; if (falta < 0) return 0; if (falta == 0) { c[0] = atual * NC + ini; eta[0] = 1; return 1; }
    for (j = 0; j < NC; j++) if (!vis[j]) { c[n] = atual * NC + j; eta[n++] = 1 / (D[atual][j] * D[atual][j]); } return n; }
void aplica(int c) { int j = c % NC; comp += D[atual][j]; vis[j] = 1; atual = j; falta--; }
double custo(void) { return comp; }
int main(void) { int i, j, r, it, k; semente = 42; for (i = 0; i < NC; i++) { X[i] = (int) (sorteio() * 100 + .5) / 10.; Y[i] = (int) (sorteio() * 100 + .5) / 10.; }
    for (i = 0; i < NC; i++) for (j = 0; j < NC; j++) D[i][j] = hypot(X[i] - X[j], Y[i] - Y[j]);
    componentes = NC * NC; formigas = 20; nv0 = NC;
    for (k = 0; k < 2; k++) for (it = 60; it <= 300; it += 240) { int c = 0; double s = 0; doissentidos = k; for (r = 1; r <= 50; r++) { semente = r * 7919; colonia(it); s += melhor; c += melhor < 34.385; } printf("caixeiro, %d sentido(s), %d iteracoes: media %.2f otimos %d/50\n", k + 1, it, s / 50, c); }
    return 0; }
