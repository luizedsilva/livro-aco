/* Testes de cap11-exercicios.c.
   gcc -O3 -Wall -o teste cap11-exercicios-teste.c -lm && ./teste [diretorio com os .tsp e .opt.tour da TSPLIB]
   Sem o diretorio, os testes que dependem da TSPLIB sao pulados. */
#define main programa
#include "cap11-exercicios.c"
#undef main
static int feitos, falhas;
static void confere(int ok, const char *nome) { feitos++; if (!ok) falhas++; printf("%s  %s\n", ok ? "ok   " : "FALHA", nome); }
static int perto(double a, double b) { return fabs(a - b) < 1e-9; }

static void mapa(int cidades, int semente) {      /* cidades ao acaso, com um par repetido */
    int i;
    semeia(semente); n = cidades;
    for (i = 0; i < n; i++) { x[i] = (int) (sorteio() * 1000); y[i] = (int) (sorteio() * 1000); }
    x[1] = x[0]; y[1] = y[0];
    prepara();
}
static double distanciaingenua(void) {            /* compara as rotas par a par, aresta a aresta */
    int k, l, i, j, comuns; double soma = 0;
    for (k = 0; k < n; k++) for (l = k + 1; l < n; l++) {
        for (comuns = i = 0; i < n; i++) for (j = 0; j < n; j++) {
            int a = rota[k][i], b = rota[k][(i + 1) % n], c = rota[l][j], e = rota[l][(j + 1) % n];
            comuns += (a == c && b == e) || (a == e && b == c);
        }
        soma += n - comuns;
    }
    return soma / (n * (n - 1) / 2);
}
static void testaexercicio10(void) {
    int i, k;
    mapa(12, 7);
    for (k = 0; k < n; k++) for (i = 0; i < n; i++) rota[k][i] = i;
    confere(perto(distancia(), 0), "10: rotas iguais, distancia 0");
    for (i = 0; i < n; i++) rota[3][i] = (i + 5) % n;
    for (i = 0; i < n; i++) rota[4][i] = n - 1 - i;
    confere(perto(distancia(), 0), "10: partida e sentido nao mudam a rota");
    for (k = 0; k < n; k++) for (i = n - 1; i > 0; i--) { int j = sorteio() * (i + 1), t = rota[k][i]; rota[k][i] = rota[k][j]; rota[k][j] = t; }
    confere(distancia() > 0 && perto(distancia(), distanciaingenua()), "10: distancia igual a da conta par a par");
    confere(perto(epsdistancia(n, 0), 1), "10: na primeira iteracao, eps = 1");
    confere(perto(epsdistancia(n / 4., 0), .25), "10: eps = distancia / n");
    confere(perto(epsdistancia(0, 0), 0) && perto(epsdistancia(0, .3), .3), "10: o piso segura eps");
}
static void testaexercicio11(void) {
    double igual[3] = {2, 2, 2}, t[3] = {1, 4, 2}, w[4] = {.8, .5, .3, .2}, dois[2] = {3, 1};
    int k, c[3] = {0};
    confere(diagnostico(.9, .2, .5) == V, "11: (0,9; 0,2) e V");
    confere(diagnostico(.9, .8, .5) == I, "11: (0,9; 0,8) e inconsistente");
    confere(diagnostico(.2, .9, .5) == F, "11: (0,2; 0,9) e F");
    confere(diagnostico(.2, .1, .5) == P, "11: (0,2; 0,1) e paracompleto");
    confere(diagnostico(.5, .5, .5) == CENTRAL, "11: (0,5; 0,5) e central");
    confere(diagnostico(.7, .2, .5) == V, "11: (0,7; 0,2) e V, na fronteira");
    confere(perto(crenca(3, igual), 1), "11: feromonio igual, crenca 1");
    confere(perto(crenca(3, t), .25), "11: crenca = tau(proxima) / tau(maior)");
    confere(perto(descrenca(4, w), .5), "11: descrenca do exercicio 1 e 0,5");
    confere(perto(descrenca(2, dois), 0), "11: com duas cidades, descrenca 0");
    confere(descrenca(3, igual) > 1, "11: empate total nao tem descrenca");
    modo = CRENCA; semeia(1);
    confere(age(V, 3, t, 7) == 1, "11: V escolhe a de maior atracao");
    confere(age(P, 3, t, 7) == 0, "11: paracompleto escolhe a mais proxima");
    for (k = 0; k < 60000; k++) c[age(I, 3, t, 7)]++;
    confere(c[0] == 0 && fabs(c[1] / 60000. - 4 / 6.) < .01, "11: inconsistente sorteia entre as duas melhores");
    memset(c, 0, sizeof c);
    for (k = 0; k < 60000; k++) c[age(F, 3, t, 7)]++;
    confere(fabs(c[0] / 60000. - 1 / 7.) < .01 && fabs(c[1] / 60000. - 4 / 7.) < .01, "11: F gira a roleta entre todas");
    modo = CRENCA2; memset(c, 0, sizeof c);
    for (k = 0; k < 60000; k++) c[age(P, 3, t, 7)]++;
    confere(fabs(c[0] / 60000. - 1 / 7.) < .01, "11: em crenca2, paracompleto gira a roleta");
}
static void testacolonia(void) {                  /* todas as rotas validas, com cidades repetidas */
    double par[MODOS] = {0, 5, 0, .5, .5}; char nome[80]; int k, ok, a;
    for (modo = 0; modo < MODOS; modo++) {
        mapa(60, 11); melhor = 1 << 30; semeia(3); tentativa(par[modo], 60, .02, 0);
        for (ok = valida(melhorrota) && comprimento(melhorrota) == melhor, k = 0; k < n; k++) ok = ok && valida(rota[k]) && comp[k] == comprimento(rota[k]);
        a = melhor; melhor = 1 << 30; semeia(3); tentativa(par[modo], 60, .02, 0);
        sprintf(nome, "colonia %s: rotas validas e resultado reproduzivel (%d)", nomes[modo], a);
        confere(ok && a == melhor, nome);
    }
    rota[0][1] = rota[0][0];
    confere(!valida(rota[0]), "cidade repetida na rota e detectada");
}
static void testatsplib(const char *dir) {
    const char *inst[3] = {"ch150", "a280", "pcb442"}; int dim[3] = {150, 280, 442}, otimo[3] = {6528, 2579, 50778}, esperado[4] = {6719, 6579, 6566, 6566}, k, i, r[NMAX], c, ok;
    char arq[500], l[200]; FILE *f;
    for (k = 0; k < 3; k++) {
        sprintf(arq, "%.400s/%s.tsp", dir, inst[k]);
        confere(le(arq) && n == dim[k], inst[k]);
        sprintf(arq, "%.400s/%s.opt.tour", dir, inst[k]);
        if (!(f = fopen(arq, "r"))) { printf("pulado %s\n", arq); continue; }
        while (fgets(l, 200, f) && !strstr(l, "TOUR_SECTION"));
        for (i = 0; i < n && fscanf(f, "%d", &c) == 1; i++) r[i] = c - 1;
        fclose(f);
        c = i == n && valida(r) ? comprimento(r) : 0;
        printf("       rota de %s.opt.tour: %d\n", inst[k], c);
        confere(c == otimo[k], "a rota otima mede o valor conhecido");
    }
    sprintf(arq, "%.400s/ch150.tsp", dir); le(arq);     /* o mesmo MAX-MIN de cap11-experimento.c */
    modo = MMAS; melhor = 1 << 30; semeia(1);
    for (ok = 1, k = 0; k < 4; k++) { tentativa(0, 500, .02, 0); ok = ok && melhor == esperado[k]; }
    confere(ok, "mmas na ch150, semente 1: 6719 6579 6566 6566, como em cap11-experimento.c");
}
int main(int argc, char **argv) {
    testaexercicio10(); testaexercicio11(); testacolonia();
    if (argc > 1) testatsplib(argv[1]); else puts("pulados os testes com a TSPLIB");
    printf("%d testes, %d falhas\n", feitos, falhas);
    return falhas > 0;
}
