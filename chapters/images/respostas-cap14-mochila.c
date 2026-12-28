/* Confere as respostas do capitulo 14 (apendice B). Mochila: exercicios 3, 4, 5 e 11. gcc -O2 -w -lm; -DNI=50 */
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
#ifndef NI
#define NI 20
#endif
//                   /* numero de itens */
int peso[NI], valor[NI], capacidade, total;
double expo = 2;
int dentro[NI], livre, fora;     /* a mochila da formiga */

void comeca(void) {
    int i;
    for (i = 0; i < NI; i++)
        dentro[i] = 0;
    livre = capacidade;
    fora = total;
}

int opcoes(int c[], double eta[]) {
    int i, n = 0;
    double r;
    for (i = 0; i < NI; i++)
        if (!dentro[i] && peso[i] <= livre) {
            r = (double) valor[i] / peso[i];
            c[n] = i;
            eta[n++] = pow(r, expo);
        }
    return n;
}

void aplica(int i) {
    dentro[i] = 1;
    livre -= peso[i];
    fora -= valor[i];
}

double custo(void) {             /* o valor que ficou de fora */
    return fora;
}
int exata(void) {                /* programacao dinamica */
    int m[1201], i, w;
    for (w = 0; w <= capacidade; w++)
        m[w] = 0;
    for (i = 0; i < NI; i++)
        for (w = capacidade; w >= peso[i]; w--)
            if (m[w - peso[i]] + valor[i] > m[w])
                m[w] = m[w - peso[i]] + valor[i];
    return m[capacidade];
}

int ng;
int gulosa(void) {               /* maior valor por peso primeiro */
    int c[MAXP], n, i, b;
    double eta[MAXP];
    comeca(); ng = 0;
    while ((n = opcoes(c, eta)) > 0) {
        b = 0;
        for (i = 1; i < n; i++)
            if (eta[i] > eta[b])
                b = i;
        aplica(c[b]); inicial[ng++] = c[b];
    }
    return total - fora;
}


int fluxo = 0;               /* 1: sorteios em sequencia, como no programa do texto */
void teste(char *nm, double ex, int comgulosa, int pa) {
    int r, i, e, gu, f, cg = 0, cf = 0, pior = 0, mel = 0; double pg = 0, pf = 0; semente = 42; componentes = NI; para = pa;
    for (r = 0; r < 100; r++) { capacidade = total = 0;
        if (!fluxo) { semente = 1000 + r * 7919; for (i = 0; i < 5; i++) sorteio(); }
        for (i = 0; i < NI; i++) { peso[i] = 10 + (int) (sorteio() * 40); valor[i] = peso[i] + (int) (sorteio() * 20); capacidade += peso[i]; total += valor[i]; }
        capacidade /= 2; e = exata(); expo = 2; gu = gulosa(); expo = ex; ninicial = 0; if (comgulosa) { ninicial = ng; finicial = total - gu; }
        colonia(50); f = total - (int) melhor; cg += gu == e; cf += f == e; pior += f < gu; mel += f > gu; pg += 100. * (e - gu) / e; pf += 100. * (e - f) / e; }
    printf("NI %d %-26s gulosa %d (%.2f%%)  colonia %d (%.2f%%)  pior que a gulosa %d, melhor %d\n", NI, nm, cg, pg / 100, cf, pf / 100, pior, mel);
}
int main(void) { char s[40]; double E[8] = {0, 2, 4, 8, 16, 32, 64, 1e9}; int i;
    fluxo = 1; for (i = 0; i < 7; i++) { sprintf(s, "texto, expoente %.0f", E[i]); teste(s, E[i], 0, 0); } fluxo = 0;
    for (i = 0; i < 7; i++) { sprintf(s, "expoente %.0f", E[i]); teste(s, E[i], 0, 0); }
    teste("inicio guloso, exp 2", 2, 1, 0); teste("inicio guloso, exp 16", 16, 1, 0);
    double D[4] = {.5, 1, 2, 5}; for (i = 0; i < 4; i++) { DELTA = D[i]; sprintf(s, "para delta %.1f exp 2", DELTA); teste(s, 2, 0, 1); sprintf(s, "para delta %.1f exp 16", DELTA); teste(s, 16, 0, 1); }
    return 0; }
