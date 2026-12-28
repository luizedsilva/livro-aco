/* Experimentos do capitulo 14. Uso: ./x mochila | ./x veiculos
   A mesma colonia do capitulo (rho 0,05; feromonio em [0,01, 1]; deposito da melhor de todas), com outros modelos. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
static unsigned long long st = 88172645463325252ull;
static double u(void) { st ^= st << 13; st ^= st >> 7; st ^= st << 17; return (st >> 11) / 9007199254740992.0; }
#define X 60
static double tau[X * X];
static int esc(double *w, int n) { double s = 0, r; int i; for (i = 0; i < n; i++) s += w[i]; r = u() * s; for (i = 0; i < n - 1; i++) { r -= w[i]; if (r < 0) break; } return i; }
static void dep(int nc, int *b, int nb) { for (int i = 0; i < nc; i++) tau[i] *= .95; for (int i = 0; i < nb; i++) tau[b[i]] += .05; for (int i = 0; i < nc; i++) if (tau[i] < .01) tau[i] = .01; }

/* ---- mochila ---- modo: 0 sem feromonio, 1 no item, 2 no par (anterior, item) */
static int N, P[X], V[X], cap;
static int mochila(int modo, int its, int ants) {
  int melhor = -1, b[X], nb = 0, nc = modo == 2 ? (N + 1) * N : N;
  for (int i = 0; i < nc; i++) tau[i] = 1;
  for (int t = 0; t < its; t++) {
    for (int a = 0; a < ants; a++) {
      int in[X] = {0}, l = cap, v = 0, s[X], ns = 0, ant = N;
      for (;;) {
        int c[X], n = 0; double w[X];
        for (int i = 0; i < N; i++) if (!in[i] && P[i] <= l) { double r = (double) V[i] / P[i]; int k = modo == 2 ? ant * N + i : i; w[n] = r * r * (modo ? tau[k] : 1); c[n++] = i; }
        if (!n) break;
        int i = c[esc(w, n)]; s[ns++] = modo == 2 ? ant * N + i : i; in[i] = 1; l -= P[i]; v += V[i]; ant = i;
      }
      if (v > melhor) { melhor = v; nb = ns; memcpy(b, s, sizeof s); }
    }
    dep(nc, b, nb);
  }
  return melhor;
}
static int dp(void) { static int m[20000]; memset(m, 0, sizeof m); for (int i = 0; i < N; i++) for (int w = cap; w >= P[i]; w--) if (m[w - P[i]] + V[i] > m[w]) m[w] = m[w - P[i]] + V[i]; return m[cap]; }
static int guloso(void) { int in[X] = {0}, l = cap, v = 0; for (;;) { int b = -1; for (int i = 0; i < N; i++) if (!in[i] && P[i] <= l && (b < 0 || V[i] * P[b] > V[b] * P[i])) b = i; if (b < 0) return v; in[b] = 1; l -= P[b]; v += V[b]; } }

/* ---- veiculos ---- volta: 1 pode voltar ao deposito quando quiser; fer: usa feromonio; ls: 2-opt em cada viagem */
#define NC 15
#define F (1 << NC)
static double D[NC + 1][NC + 1]; static int Q[NC + 1], C = 15;
static double custo(int *r, int n) { double s = 0; for (int i = 0; i + 1 < n; i++) s += D[r[i]][r[i + 1]]; return s; }
static void doisopt(int *r, int n) { int m = 1; while (m) { m = 0; for (int i = 0; i + 3 < n; i++) for (int j = i + 2; j + 1 < n; j++) { int z = 0; for (int k = i + 1; k <= j; k++) z |= r[k] == 0; if (z) break; if (D[r[i]][r[j]] + D[r[i + 1]][r[j + 1]] < D[r[i]][r[i + 1]] + D[r[j]][r[j + 1]] - 1e-9) { for (int p = i + 1, q = j; p < q; p++, q--) { int t = r[p]; r[p] = r[q]; r[q] = t; } m = 1; } } } }
static double veic(int volta, int fer, int ls, int guloso, int its, int ants) {
  double melhor = 1e18; int b[X], nb = 0, nc = (NC + 1) * (NC + 1);
  for (int i = 0; i < nc; i++) tau[i] = 1;
  for (int t = 0; t < its; t++) {
    for (int a = 0; a < ants; a++) {
      int vis[NC + 1] = {0}, on = 0, l = C, r[X], n = 0; r[n++] = 0;
      for (;;) {
        int c[X], k = 0; double w[X];
        for (int j = 1; j <= NC; j++) if (!vis[j] && Q[j] <= l) { c[k] = j; w[k++] = (fer ? tau[on * (NC + 1) + j] : 1) / D[on][j] / D[on][j]; }
        if (on && (volta || !k)) { c[k] = 0; w[k++] = (fer ? tau[on * (NC + 1)] : 1) / D[on][0] / D[on][0]; }
        if (!k) break;
        int e; if (guloso) { e = 0; for (int i = 1; i < k; i++) if (w[i] > w[e]) e = i; } else e = esc(w, k);
        int j = c[e]; r[n++] = j; l = j ? l - Q[j] : C; vis[j] = j != 0; on = j;
      }
      if (ls) doisopt(r, n);
      double f = custo(r, n);
      if (f < melhor - 1e-9) { melhor = f; nb = n - 1; for (int i = 0; i < nb; i++) b[i] = r[i] * (NC + 1) + r[i + 1]; }
    }
    dep(nc, b, nb);
  }
  return melhor;
}
static double exato(void) {
  static double c[F][NC], m[F], rt[F]; static int p[F];
  for (int s = 1; s < F; s++) { int b = __builtin_ctz(s); p[s] = p[s & (s - 1)] + Q[b + 1]; rt[s] = 1e18; if (p[s] > C) continue;
    for (int j = 0; j < NC; j++) if (s >> j & 1) { int r = s ^ (1 << j); double v = r ? 1e18 : D[0][j + 1]; for (int k = 0; k < NC; k++) if (r >> k & 1 && c[r][k] + D[k + 1][j + 1] < v) v = c[r][k] + D[k + 1][j + 1]; c[s][j] = v; if (v + D[j + 1][0] < rt[s]) rt[s] = v + D[j + 1][0]; } }
  m[0] = 0;
  for (int s = 1; s < F; s++) { int b = s & -s, r = s ^ b; m[s] = 1e18; for (int t = r;; t = (t - 1) & r) { if (rt[t | b] < 1e17 && rt[t | b] + m[r ^ t] < m[s]) m[s] = rt[t | b] + m[r ^ t]; if (!t) break; } }
  return m[F - 1];
}
int main(int c, char **a) {
  if (a[1][0] == 'm') {
    for (N = 20; N <= 50; N += 30) { double g = 0, p[3] = {0}; int cg = 0, k[3] = {0};
      for (int r = 0; r < 200; r++) { cap = 0; for (int i = 0; i < N; i++) { P[i] = 10 + u() * 40; V[i] = P[i] + (int) (u() * 20); cap += P[i]; } cap /= 2; int e = dp(), h = guloso(); g += 100. * (e - h) / e; cg += h == e;
        for (int m = 0; m < 3; m++) { int f = mochila(m, 50, 10); p[m] += 100. * (e - f) / e; k[m] += f == e; } }
      printf("mochila n=%d, 200 instancias (perda %%, otimos): gulosa %.3f %d | sem feromonio %.3f %d | item %.3f %d | par %.3f %d\n", N, g / 200, cg, p[0] / 200, k[0], p[1] / 200, k[1], p[2] / 200, k[2]); }
  } else {
    char *nm[] = {"vizinho mais proximo", "sorteio, sem feromonio", "colonia, volta quando nada cabe", "colonia, volta quando quer", "idem, com 2-opt", "sem feromonio, com 2-opt"}; double g[6] = {0}; int k[6] = {0}, I = 60;
    for (int r = 0; r < I; r++) { double x[NC + 1], y[NC + 1]; x[0] = y[0] = 50; Q[0] = 0; for (int i = 1; i <= NC; i++) { x[i] = u() * 100; y[i] = u() * 100; Q[i] = 2 + u() * 5; } for (int i = 0; i <= NC; i++) for (int j = 0; j <= NC; j++) D[i][j] = hypot(x[i] - x[j], y[i] - y[j]) + 1e-9;
      double e = exato(), f[6] = {veic(0, 0, 0, 1, 1, 1), veic(1, 0, 0, 0, 300, 15), veic(0, 1, 0, 0, 300, 15), veic(1, 1, 0, 0, 300, 15), veic(1, 1, 1, 0, 300, 15), veic(1, 0, 1, 0, 300, 15)};
      for (int i = 0; i < 6; i++) { g[i] += 100 * (f[i] / e - 1); k[i] += f[i] < e + 1e-4; } }
    for (int i = 0; i < 6; i++) printf("veiculos, %d instancias: %-34s %.2f%% acima, %d otimos\n", I, nm[i], g[i] / I, k[i]);
  }
}
