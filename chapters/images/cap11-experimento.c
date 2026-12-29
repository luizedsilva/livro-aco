/* Experimentos do capitulo 11: MAX-MIN Ant System e formiga paraconsistente em instancias
   no formato da TSPLIB (EUC_2D, distancias arredondadas). Segue o ParaAnts: uma formiga por
   cidade, 20 cidades candidatas, reforco da melhor rota desde o inicio, sem busca local.
   Limites do feromonio como em Stutzle e Hoos, com p = 0,05. alfa = 1 e beta = 2.
   Compilado com -DDIVZERO, repete o defeito do ParaAnts quando duas cidades coincidem (a280): 1/d da infinito, e
   a roleta devolve sempre a ultima candidata, mesmo ja visitada; o roteiro pode repetir uma cidade e pular outra.
   uso: cap11 arquivo semente delta tentativas iteracoes rho [medidas]   (delta 0 = MAX-MIN) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#define NMAX 460
#define C 20
#ifdef DIVZERO
#define ZERO 0.0
#else
#define ZERO .1
#endif
static int n, d[NMAX][NMAX], cand[NMAX][NMAX], rota[NMAX][NMAX], comp[NMAX], melhorrota[NMAX], melhor = 1 << 30;
static double x[NMAX], y[NMAX], tau[NMAX][NMAX], eta[NMAX][NMAX], total[NMAX][NMAX], taumax, taumin, limiar;
static long diretas, escolhas;
static unsigned long long s;
static double sorteio(void) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return (s >> 11) / 9007199254740992.0; }
static int atual;
static int porperto(const void *a, const void *b) { int i = *(int *) a, j = *(int *) b; return d[atual][i] != d[atual][j] ? d[atual][i] - d[atual][j] : i - j; }
static void le(char *arq) {
    FILE *f = fopen(arq, "r"); char l[200]; int i, j, k;
    if (!f) exit(1);
    while (fgets(l, 200, f) && !strstr(l, "NODE_COORD_SECTION"));
    while (fgets(l, 200, f) && sscanf(l, "%d %lf %lf", &i, &x[n], &y[n]) == 3) n++;
    fclose(f);
    for (i = 0; i < n; i++) for (j = 0; j < n; j++) { d[i][j] = (int) (hypot(x[i] - x[j], y[i] - y[j]) + .5); eta[i][j] = 1 / pow(d[i][j] ? d[i][j] : ZERO, 2); }
    for (i = 0; i < n; i++) { k = 0; for (j = 0; j < n; j++) if (j != i) cand[i][k++] = j; atual = i; qsort(cand[i], n - 1, sizeof(int), porperto); }
}
static int comprimento(int r[]) { int i, c = 0; for (i = 0; i < n; i++) c += d[r[i]][r[(i + 1) % n]]; return c; }
static int vizinho(void) { static int v[NMAX]; int r[NMAX], p, k; memset(v, 0, sizeof v); r[0] = 0; v[0] = 1; for (p = 1; p < n; p++) for (k = 0; k < n - 1; k++) if (!v[cand[r[p - 1]][k]]) { v[r[p] = cand[r[p - 1]][k]] = 1; break; } return comprimento(r); }
static int escolhe(int i, char v[]) {
    int k, j, q = 0, viz[C], a = -1; double soma = 0, x1 = -1, z = -1, y1 = 1e300, r;
    for (k = 0; k < C && k < n - 1; k++) { j = cand[i][k]; if (!v[j]) { double w = total[i][j]; viz[q++] = j; soma += w; if (w > x1) { z = x1; x1 = w; a = j; } else if (w > z) z = w; if (w < y1) y1 = w; } }
    if (!q) { for (j = 0; j < n; j++) if (!v[j] && total[i][j] > x1) { x1 = total[i][j]; a = j; } return a; }
    if (q == 1) return a;
    escolhas++;
    if (limiar > 0 && x1 > y1 && (z - y1) / (x1 - y1) <= limiar) { diretas++; return a; }
    if (isinf(soma)) return cand[i][C - 1];
    r = sorteio() * soma;
    for (k = 0; k < q - 1; k++) if ((r -= total[i][viz[k]]) < 0) break;
    return viz[k];
}
static double distancia(void) {      /* media de arestas diferentes entre pares de formigas */
    static int c[NMAX][NMAX]; int k, i; double comuns = 0; memset(c, 0, sizeof c);
    for (k = 0; k < n; k++) for (i = 0; i < n; i++) { int a = rota[k][i], b = rota[k][(i + 1) % n]; if (a > b) { int t = a; a = b; b = t; } c[a][b]++; }
    for (i = 0; i < n; i++) for (k = i + 1; k < n; k++) comuns += c[i][k] * (c[i][k] - 1.0) / 2;
    return n - comuns / (n * (n - 1.0) / 2);
}
int main(int argc, char **argv) {
    int t, T, N, tt, i, j, k, p, nn, ib; double delta, rho; int med = argc > 7;
    le(argv[1]); s = 88172645463325252ULL ^ (atoi(argv[2]) * 0x9E3779B97F4A7C15ULL); for (i = 0; i < 20; i++) sorteio();
    delta = atof(argv[3]); T = atoi(argv[4]); N = atoi(argv[5]); rho = atof(argv[6]); nn = vizinho();
    for (tt = 0; tt < T; tt++) {
        taumax = 1 / (rho * nn); taumin = taumax / (2 * n);
        for (i = 0; i < n; i++) for (j = 0; j < n; j++) { tau[i][j] = taumax; total[i][j] = tau[i][j] * eta[i][j]; }
        for (t = 1; t <= N; t++) {
            limiar = delta > 0 ? pow((double) t / N, delta) : 0; diretas = escolhas = 0; ib = 0;
            for (k = 0; k < n; k++) {
                char v[NMAX] = {0}; rota[k][0] = (int) (sorteio() * n); v[rota[k][0]] = 1;
                for (p = 1; p < n; p++) v[rota[k][p] = escolhe(rota[k][p - 1], v)] = 1;
                comp[k] = comprimento(rota[k]); if (comp[k] < comp[ib]) ib = k;
            }
            if (comp[ib] < melhor) { double px = exp(log(.05) / n); melhor = comp[ib]; memcpy(melhorrota, rota[ib], sizeof melhorrota); taumax = 1 / (rho * melhor); taumin = taumax * (1 - px) / (px * ((C + 1) / 2)); }
            for (i = 0; i < n; i++) for (j = 0; j < n; j++) tau[i][j] *= 1 - rho;
            for (i = 0; i < n; i++) { int a = melhorrota[i], b = melhorrota[(i + 1) % n]; tau[a][b] = tau[b][a] = tau[a][b] + 1.0 / melhor; }
            for (i = 0; i < n; i++) for (j = 0; j < n; j++) { if (tau[i][j] > taumax) tau[i][j] = taumax; if (tau[i][j] < taumin) tau[i][j] = taumin; total[i][j] = tau[i][j] * eta[i][j]; }
            if (med) printf("%d %.3f %.4f %d\n", t, distancia(), escolhas ? (double) diretas / escolhas : 0, melhor);
        }
        if (!med) printf("%d ", melhor);
    }
    return 0;
}
