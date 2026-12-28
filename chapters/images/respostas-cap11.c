/* Confere as respostas do capitulo 11 (apendice B). gcc -O2 -w -lm; -DN=100 para 100 cidades */
#include <stdio.h>
#include <math.h>

#ifndef N
#define N 20
#endif
//                    /* numero de cidades */
#ifndef M
#define M N
#endif
//                    /* numero de formigas */

double x[N], y[N], d[N][N], tau[N][N], total[N][N];
double alfa = 1, beta = 2, rho = 0.1;
int rota[M][N];                  /* a rota de cada formiga */
double comp[M];                  /* o comprimento de cada rota */
int melhorrota[N];               /* a melhor rota ate aqui */
double melhor = 1e30;
unsigned int semente = 42;

double sorteio(void) {           /* numero em [0, 1) */
    semente = (semente * 1103515245u + 12345u) & 0x7fffffffu;
    return semente / 2147483648.0;
}

void sorteiacidades(void) {      /* e calcula as distancias */
    int i, j;
    double dx, dy;
    for (i = 0; i < N; i++) {
        x[i] = (int) (sorteio() * 100 + 0.5) / 10.0;
        y[i] = (int) (sorteio() * 100 + 0.5) / 10.0;
    }
    for (i = 0; i < N; i++)
        for (j = 0; j < N; j++) {
            dx = x[i] - x[j];
            dy = y[i] - y[j];
            d[i][j] = sqrt(dx * dx + dy * dy);
        }
}

double comprimento(int r[]) {
    int i;
    double c = 0;
    for (i = 0; i < N; i++)
        c += d[r[i]][r[(i + 1) % N]];
    return c;
}

double vizinhomaisproximo(void) {
    int visitada[N] = {1}, r[N] = {0}, passo, i, j, prox;
    for (passo = 1; passo < N; passo++) {
        i = r[passo - 1];
        prox = -1;
        for (j = 0; j < N; j++)
            if (!visitada[j] && (prox < 0 || d[i][j] < d[i][prox]))
                prox = j;
        r[passo] = prox;
        visitada[prox] = 1;
    }
    return comprimento(r);
}

void calculatotal(void) {
    int i, j;
    for (i = 0; i < N; i++)
        for (j = 0; j < N; j++)
            total[i][j] = i == j ? 0
                : pow(tau[i][j], alfa) * pow(1 / d[i][j], beta);
}

void iniciaferomonio(double valor) {
    int i, j;
    for (i = 0; i < N; i++)
        for (j = 0; j < N; j++)
            tau[i][j] = i == j ? 0 : valor;
    calculatotal();
}

int escolheproximo(int i, int visitada[]) {
    int j, livres = 0, ultima = -1;
    double soma = 0, r, acumulado = 0;
    for (j = 0; j < N; j++)
        if (!visitada[j]) {
            soma += total[i][j];
            livres++;
            ultima = j;
        }
    if (livres == 1)
        return ultima;
    r = sorteio() * soma;
    for (j = 0; j < N; j++)
        if (!visitada[j]) {
            acumulado += total[i][j];
            if (acumulado > r)
                return j;
        }
    return ultima;
}

void constroisolucoes(void) {
    int visitada[M][N] = {{0}};
    int k, passo, j;
    for (k = 0; k < M; k++) {
        rota[k][0] = (int) (sorteio() * N);
        visitada[k][rota[k][0]] = 1;
    }
    for (passo = 1; passo < N; passo++)
        for (k = 0; k < M; k++) {
            j = escolheproximo(rota[k][passo - 1], visitada[k]);
            rota[k][passo] = j;
            visitada[k][j] = 1;
        }
    for (k = 0; k < M; k++)
        comp[k] = comprimento(rota[k]);
}

void evapora(void) {
    int i, j;
    for (i = 0; i < N; i++)
        for (j = 0; j < N; j++)
            tau[i][j] = (1 - rho) * tau[i][j];
}

/* soma q ao feromonio das arestas da rota r */
void deposita(int r[], double q) {
    int i, a, b;
    for (i = 0; i < N; i++) {
        a = r[i];
        b = r[(i + 1) % N];
        tau[a][b] += q;
        tau[b][a] = tau[a][b];
    }
}

/* acha a melhor formiga da iteracao e guarda a melhor rota */
int melhordaiteracao(void) {
    int i, k, ib = 0;
    for (k = 1; k < M; k++)
        if (comp[k] < comp[ib])
            ib = k;
    if (comp[ib] < melhor) {
        melhor = comp[ib];
        for (i = 0; i < N; i++)
            melhorrota[i] = rota[ib][i];
    }
    return ib;
}

void mostra(int t) {
    int k;
    double soma = 0;
    for (k = 0; k < M; k++)
        soma += comp[k];
    printf("%3d  media %.2f  melhor %.2f\n", t, soma / M, melhor);
}

double taumax, taumin;

void calculalimites(double comprimentomelhor) {
    taumax = 1 / (rho * comprimentomelhor);
    taumin = taumax / (2 * N);
}

void atualizammas(int ib) {
    int i, j;
    evapora();
    deposita(rota[ib], 1 / comp[ib]);
    calculalimites(melhor);
    for (i = 0; i < N; i++)
        for (j = 0; j < N; j++)
            if (i != j) {
                if (tau[i][j] > taumax)
                    tau[i][j] = taumax;
                if (tau[i][j] < taumin)
                    tau[i][j] = taumin;
            }
    calculatotal();
}

/* numero de arestas da rota r que nao estao na rota s */
int distancia(int r[], int s[]) {
    int viz[N][2], i, a, b, comuns = 0;

    for (i = 0; i < N; i++) {            /* os dois vizinhos em s */
        viz[s[i]][0] = s[(i + N - 1) % N];
        viz[s[i]][1] = s[(i + 1) % N];
    }
    for (i = 0; i < N; i++) {
        a = r[i];
        b = r[(i + 1) % N];
        if (viz[a][0] == b || viz[a][1] == b)
            comuns++;
    }
    return N - comuns;
}

/* media sobre todos os pares de formigas */
double distanciamedia(void) {
    int k, l;
    double soma = 0;
    for (k = 0; k < M; k++)
        for (l = k + 1; l < M; l++)
            soma += distancia(rota[k], rota[l]);
    return soma / (M * (M - 1) / 2);
}
#include <stdlib.h>
/* Descrenca de que a melhor cidade deva ser a escolhida.
   x, z e y: atracao da melhor, da segunda e da pior. */
double descrenca(double x, double z, double y) {
    return (z - y) / (x - y);
}

/* Com crenca 1, o diagnostico e V se 1 - la >= eps */
int decideV(double la, double eps) {
    return 1 - la >= eps - 1e-9;
}
int modo = 0;  /* 0 livro, 1 z/x, 2 q0 cego */
long dir2 = 0;
int diretas = 0, escolhas = 0;   /* para acompanhar a colonia */

int escolheparaconsistente(int i, int visitada[], double eps) {
    double x = -1, z = -1, y = 1e30, t;
    int j, m = -1, livres = 0;

    for (j = 0; j < N; j++)
        if (!visitada[j]) {
            t = total[i][j];
            livres++;
            if (t > x) {
                z = x;           /* a antiga melhor vira segunda */
                x = t;
                m = j;
            } else if (t > z)
                z = t;
            if (t < y)
                y = t;
        }
    if (livres == 1)
        return m;
    escolhas++;
    if (modo == 0 ? x > y && decideV(descrenca(x, z, y), eps) : modo == 1 ? decideV(z / x, eps) : sorteio() < 1 - eps) {
        diretas++;
        if (livres == 2) dir2++;
        return m;                /* segue direto para a melhor */
    }
    return escolheproximo(i, visitada);          /* a roleta */
}

void constroiparaconsistente(double eps) {
    int visitada[M][N] = {{0}};
    int k, passo, j;
    for (k = 0; k < M; k++) {
        rota[k][0] = (int) (sorteio() * N);
        visitada[k][rota[k][0]] = 1;
    }
    for (passo = 1; passo < N; passo++)
        for (k = 0; k < M; k++) {
            j = escolheparaconsistente(rota[k][passo - 1],
                                       visitada[k], eps);
            rota[k][passo] = j;
            visitada[k][j] = 1;
        }
    for (k = 0; k < M; k++)
        comp[k] = comprimento(rota[k]);
}

double ultimad; int zerou;
/* delta < 0: MAX-MIN; delta == 0: eps = distancia media / n */
double executa(double delta, int it) {
    int t; double eps, dm = N;
    melhor = 1e30; zerou = 0;
    calculalimites(vizinhomaisproximo()); iniciaferomonio(taumax);
    for (t = 1; t <= it; t++) {
        eps = delta == 0 ? dm / N : 1 - pow((double) t / it, delta);
        if (delta < 0) constroisolucoes(); else constroiparaconsistente(eps);
        atualizammas(melhordaiteracao());
        dm = distanciamedia();
        if (dm < 0.5 && !zerou) zerou = t;
    }
    ultimad = dm;
    return melhor;
}
void tabela6(double bt, int tirar) {
    double cx[6] = {2, 0, 4, 5, 5, 7}, cy[6] = {2, 5, 3, 0, 7, 3}, T[6][6], a, v[6], x, y, z;
    int r[6] = {4, 5, 3, 0, 1, 2}, i, j;
    for (i = 0; i < 6; i++) for (j = 0; j < 6; j++) T[i][j] = .49;
    for (i = 0; i < 6; i++) { T[r[i]][r[(i + 1) % 6]] += 1 / 23.884; T[r[(i + 1) % 6]][r[i]] = T[r[i]][r[(i + 1) % 6]]; }
    for (i = 0; i < 6; i++) {
        if (tirar && i != 3) continue;
        x = z = -1; y = 1e30;
        for (j = 0; j < 6; j++) if (j != i && !(tirar && (j == 1 || j == 4))) {
            a = T[i][j] / pow(hypot(cx[i] - cx[j], cy[i] - cy[j]), bt);
            if (x < a) { z = x; x = a; } else if (z < a) z = a;
            if (y > a) y = a;
        }
        printf("  c%d x %.5f z %.5f y %.5f la %.3f %s\n", i + 1, x, z, y, descrenca(x, z, y), decideV(descrenca(x, z, y), .6) ? "V" : "I");
    }
}
int main(int argc, char *argv[]) {
    int cs = atoi(argv[1]), it = argc > 2 ? atoi(argv[2]) : 100, R = argc > 3 ? atoi(argv[3]) : 30, k, r, t, ot[8] = {0};
    if (argc > 4) rho = atof(argv[4]);
    double s[8] = {0}, dd[8] = {0}, zz[8] = {0}, ds[8] = {0}, ref[1000], v;
    if (cs == 4) { puts("4: beta 5"); tabela6(5, 0); puts("5: c4 sem c2 e c5"); tabela6(2, 1); return 0; }
    if (cs == 8) {
        sorteiacidades(); semente = 42;
        for (modo = 0; modo < 2; modo++) { semente = 42; melhor = 1e30; calculalimites(vizinhomaisproximo()); iniciaferomonio(taumax);
        for (t = 1; t <= it; t++) { diretas = escolhas = 0; dir2 = 0; constroiparaconsistente(1 - pow((double) t / it, 5)); atualizammas(melhordaiteracao());
            if (t == 1 || t % 10 == 0) printf("modo %d t %3d diretas %3d/%d (%.1f%%) com duas %ld (%.0f%%) melhor %.2f\n", modo, t, diretas, escolhas, 100. * diretas / escolhas, dir2, diretas ? 100. * dir2 / diretas : 0, melhor); } }
        return 0; }
    /* 7 e 10: MAX-MIN; livro 0.5, 1, 5; cego 0.5, 1, 5; distancia */
    double de[8] = {-1, .5, 1, 5, .5, 1, 5, 0};
    sorteiacidades();
    int r0 = argc > 5 ? atoi(argv[5]) : 0;
    for (r = 1 + r0; r <= R + r0; r++) {
        if (N > 20) { semente = r * 1009; sorteiacidades(); }
        for (k = 0; k < 8; k++) { modo = k >= 4 && k < 7 ? 2 : 0; semente = r * 7919; v = executa(de[k], it); s[k] += v; if (argc > 5) printf("D %d %d %.4f\n", r, k, v); if (v < 34.385) ot[k]++; if (k == 0) ref[r] = v; dd[k] += 100 * (v / ref[r] - 1); ds[k] += ultimad; zz[k] += zerou; }
    }
    for (k = 0; k < 8; k++) printf("N %d it %d rho %.2f delta %4.1f %s media %.2f  vs MMAS %+.2f%%  otimos %d  dist final %.1f  zera em %.0f\n", N, it, rho, de[k], k == 7 ? "distancia" : k == 0 ? "maxmin" : k < 4 ? "livro" : "cego", s[k] / R, dd[k] / R, ot[k], ds[k] / R, zz[k] / R);
    return 0;
}
