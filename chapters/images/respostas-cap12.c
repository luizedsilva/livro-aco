/* Confere as respostas do capitulo 12 (apendice B). gcc -O2 -w -lm */
#include <stdio.h>

#define NB 12                    /* barras; a barra 1 e a fonte */
#define NL 15                    /* linhas */

/* tipo da linha: 0 = sem chave, 1 = chave NF, 2 = chave NA */
int de[NL]   = {1,2,3,4, 1,6,7,8, 1,10,11, 5,3, 9, 8};
int para[NL] = {2,3,4,5, 6,7,8,9, 10,11,12, 9,7, 12, 11};
int tipo[NL] = {0,1,1,1, 0,1,1,1, 0,1,1, 2,2, 2, 2};
int carga[NB + 1] = {0, 0,3,1,1,1, 1,2,2,2, 1,4,1};
int capacidade = 10;             /* a mesma em todas as linhas */

int ligada[NL];                  /* a linha conduz? */
int pai[NB + 1], fluxo[NB + 1];  /* pai 0: barra sem energia */
int ordem[NB + 1], energizadas;
int pior;                        /* barra abaixo da linha pior */

/* Rede normal: so as linhas com chave NA ficam desligadas */
void redenormal(void) {
    int l;
    for (l = 0; l < NL; l++)
        ligada[l] = tipo[l] != 2;
}

/* Numero da linha entre a e b, ou -1 */
int acha(int a, int b) {
    int l;
    for (l = 0; l < NL; l++)
        if ((de[l] == a && para[l] == b) ||
            (de[l] == b && para[l] == a))
            return l;
    return -1;
}
/* Percorre a arvore em largura, a partir da fonte */
void percorre(void) {
    int i, l, v, w;

    for (v = 1; v <= NB; v++)
        pai[v] = 0;
    pai[1] = 1;
    ordem[0] = 1;
    energizadas = 1;
    for (i = 0; i < energizadas; i++) {
        v = ordem[i];
        for (l = 0; l < NL; l++) {
            if (!ligada[l] || (de[l] != v && para[l] != v))
                continue;
            w = de[l] + para[l] - v;         /* a outra ponta */
            if (pai[w] == 0) {
                pai[w] = v;
                ordem[energizadas++] = w;
            }
        }
    }
}

/* Soma as cargas das folhas para a fonte. Devolve o excesso
   total e guarda em pior a linha mais sobrecarregada. */
int sobrecarga(void) {
    int i, v, excesso = 0;

    percorre();
    pior = 0;
    for (v = 1; v <= NB; v++)
        fluxo[v] = carga[v];
    for (i = energizadas - 1; i > 0; i--) {
        v = ordem[i];
        fluxo[pai[v]] += fluxo[v];
        if (fluxo[v] > capacidade) {
            excesso += fluxo[v] - capacidade;
            if (pior == 0 || fluxo[v] >= fluxo[pior])
                pior = v;
        }
    }
    return excesso;
}
/* A linha l liga uma barra com energia a uma sem? */
int fronteira(int l) {
    return (pai[de[l]] == 0) != (pai[para[l]] == 0);
}

/* A linha l esta na sobrecarga ou abaixo dela? */
int todasNF = 0, semlogica = 0;
int notrecho(int l) {
    if (todasNF) return 1;
    int v = pai[para[l]] == de[l] ? para[l] : de[l];
    while (v != pior && v > 1)
        v = pai[v];
    return v == pior;
}

int usada[NL];                   /* chaves ja operadas */

/* Chaves que podem ser operadas agora. fechar = 1: as NA que
   religam a area apagada; 0: as NF que aliviam a sobrecarga */
int candidatas(int fechar, int c[]) {
    int l, n = 0;
    for (l = 0; l < NL; l++) {
        if (usada[l])
            continue;
        if (fechar && tipo[l] == 2 && fronteira(l))
            c[n++] = l;
        if (!fechar && tipo[l] == 1 && ligada[l] && notrecho(l))
            c[n++] = l;
    }
    return n;
}
#include <math.h>
#define M 10                     /* formigas */
#define MAXOP 7                  /* maximo de operacoes */

double tau[NL];                  /* feromonio de cada chave */
int seq[MAXOP], nseq;            /* operacoes da formiga */
int melhorseq[MAXOP], nmelhor;
double melhor;
unsigned long semente = 1;

double sorteio(void) {
    semente = (semente * 1103515245UL + 12345UL) % 2147483648UL;
    return semente / 2147483648.0;
}

/* Escolhe entre n chaves. limite: maior descrenca que ainda
   permite seguir direto; negativo desliga a logica */
int escolhe(int c[], int n, double limite) {
    double x = -1, z = -1, y = 1e30, t, soma = 0, r;
    int i, m = 0;
    if (semlogica) limite = -1;

    for (i = 0; i < n; i++) {
        t = tau[c[i]] * tau[c[i]];           /* alfa = 2 */
        soma += t;
        if (t > x) {
            z = x;
            x = t;
            m = i;
        } else if (t > z)
            z = t;
        if (t < y)
            y = t;
    }
    if (n > 1 && x > y && (z - y) / (x - y) <= limite)
        return c[m];
    r = sorteio() * soma;
    for (i = 0; i < n - 1; i++) {
        r -= tau[c[i]] * tau[c[i]];
        if (r < 0)
            break;
    }
    return c[i];
}

void opera(int l) {
    ligada[l] = !ligada[l];
    usada[l] = 1;
    seq[nseq++] = l;
}

/* Uma formiga: fecha uma NA; se houver sobrecarga, abre uma NF
   e repete. Devolve o custo da solucao. */
double constroi(int falha, double limite) {
    int c[NL], n, l, excesso;

    redenormal();
    ligada[falha] = 0;
    for (l = 0; l < NL; l++)
        usada[l] = 0;
    nseq = 0;
    percorre();
    while (1) {
        n = candidatas(1, c);
        if (n == 0)
            return 1000;                     /* nao religou tudo */
        opera(escolhe(c, n, -1));
        excesso = sobrecarga();
        if (excesso == 0)
            return nseq;
        if (nseq + 2 > MAXOP)
            return 100 + excesso;
        n = candidatas(0, c);
        if (n == 0)
            return 100 + excesso;
        opera(escolhe(c, n, limite));
        percorre();
    }
}

/* So as chaves da melhor sequencia recebem deposito */
void atualiza(double rho) {
    int i, l;
    for (l = 0; l < NL; l++)
        tau[l] *= 1 - rho;
    for (i = 0; i < nmelhor; i++)
        tau[melhorseq[i]] += rho;
    for (l = 0; l < NL; l++)
        if (tau[l] < 0.01)
            tau[l] = 0.01;
}

void colonia(int falha, int iteracoes, double delta, double rho) {
    int t, k, i, l;
    double custo;

    for (l = 0; l < NL; l++)
        tau[l] = 1;
    melhor = 1e30;
    for (t = 1; t <= iteracoes; t++) {
        for (k = 0; k < M; k++) {
            custo = constroi(falha,
                             pow((double) t / iteracoes, delta));
            if (custo < melhor) {
                melhor = custo;
                nmelhor = nseq;
                for (i = 0; i < nseq; i++)
                    melhorseq[i] = seq[i];
            }
        }
        atualiza(rho);
    }
}

/* forca bruta: todos os conjuntos de chaves */
int ch[NL], nch;
int bruta(int f1, int f2, int *nsol, int lista, int semchave) {
    int s, i, best = 99, c, lig; *nsol = 0; nch = 0;
    for (i = 0; i < NL; i++) if (tipo[i] && i != f1 && i != f2 && i != semchave) ch[nch++] = i;
    for (s = 0; s < 1 << nch; s++) {
        redenormal(); ligada[f1] = 0; if (f2 >= 0) ligada[f2] = 0;
        for (c = i = 0; i < nch; i++) if (s >> i & 1) { ligada[ch[i]] = !ligada[ch[i]]; c++; }
        for (lig = i = 0; i < NL; i++) lig += ligada[i];
        if (lig != NB - 1 || c > best) continue;
        if (sobrecarga() || energizadas != NB) continue;
        if (c < best) { best = c; *nsol = 0; }
        (*nsol)++;
        if (lista) { printf("   [%d]", c); for (i = 0; i < nch; i++) if (s >> i & 1) printf(" %s %d-%d", tipo[ch[i]] == 2 ? "fecha" : "abre", de[ch[i]], para[ch[i]]); for (i = 2; i <= NB; i++) if (pai[i] == 1) printf("  1-%d:%d", i, fluxo[i]); puts(""); }
    }
    return best;
}
int minimo, solucoes; long avaliacoes;
void busca(int k, int max) {
    int c[NL], n, i, l; percorre(); if (k % 2) sobrecarga(); n = candidatas(k % 2 == 0, c);
    for (i = 0; i < n; i++) { l = c[i]; ligada[l] = !ligada[l]; usada[l] = 1;
        if (k % 2) busca(k + 1, max); else { avaliacoes++; if (sobrecarga() == 0) { minimo = k + 1; solucoes++; } else if (k + 2 < max) busca(k + 1, max); }
        ligada[l] = !ligada[l]; usada[l] = 0; }
}
/* duas falhas: fecha enquanto houver area apagada; abre se ha sobrecarga */
double constroi2(int f1, int f2, double lim, int maxop) {
    int c[NL], n, l, ex; redenormal(); ligada[f1] = ligada[f2] = 0; for (l = 0; l < NL; l++) usada[l] = 0; nseq = 0; percorre();
    while (1) { ex = sobrecarga(); if (!ex && energizadas == NB) return nseq; if (nseq >= maxop) return (energizadas < NB) * 1000 + 100 + ex;
        n = candidatas(ex == 0, c); if (n == 0) return 1000; opera(escolhe(c, n, ex ? lim : -1)); }
}
int main(void) {
    int f, g, ns, m, r, i, falhas, a, b, sem, tot, imp;
    puts("1 e 2: solucoes minimas"); bruta(acha(1, 6), -1, &ns, 1, -1); puts(" 1-2:"); bruta(acha(1, 2), -1, &ns, 1, -1);
    puts("3: uma NA na falha 1-2"); for (i = 0; i < NL; i++) if (tipo[i] == 2) { redenormal(); ligada[0] = 0; ligada[i] = 1; r = sobrecarga(); printf("  %d-%d energizadas %d excesso %d 1-6:%d 6-7:%d 7-8:%d 1-10:%d\n", de[i], para[i], energizadas, r, fluxo[6], fluxo[7], fluxo[8], fluxo[10]); }
    puts("5: barra 5 com 3"); carga[5] = 3; for (f = 0; f < NL; f++) if (tipo[f] != 2) { m = bruta(f, -1, &ns, 0, -1); printf("  %d-%d: %d (%d)\n", de[f], para[f], m == 99 ? -1 : m, ns); }
    redenormal(); printf("  rede normal excesso %d, 1-2: %d\n", sobrecarga(), fluxo[2]); carga[5] = 1;
    puts("7: avaliacoes livro / qualquer NF");
    for (f = 0; f < NL; f++) if (tipo[f] != 2) { printf("  %d-%d:", de[f], para[f]); for (todasNF = 0; todasNF < 2; todasNF++) { int mx; redenormal(); ligada[f] = 0; solucoes = avaliacoes = 0; for (mx = 1; mx <= 7 && !solucoes; mx += 2) busca(0, mx); printf("  min %d sol %d aval %ld", minimo, solucoes, avaliacoes); } puts(""); } todasNF = 0;
    puts("8: falha 1-10, 3 iteracoes");
    for (tot = 100; tot <= 10000; tot *= 10) { a = b = 0; for (r = 1; r <= tot; r++) { semente = r * 7919; colonia(acha(1, 10), 3, 4, .1); a += melhor < 100; semlogica = 1; semente = r * 7919; colonia(acha(1, 10), 3, 4, .1); semlogica = 0; b += melhor < 100; } printf("  %d execucoes: para %d, so roleta %d\n", tot, a, b); }
    puts("10: minimo sem uma chave (se ela for manual)");
    for (f = 0; f < NL; f++) if (tipo[f] != 2) { m = bruta(f, -1, &ns, 0, -1); for (i = 0; i < NL; i++) if (tipo[i] && i != f) { r = bruta(f, -1, &ns, 0, i); if (r > m) printf("  falha %d-%d: %d; sem operar %d-%d: %d\n", de[f], para[f], m, de[i], para[i], r); } }
    puts("  falha 1-2 sem 7-8:"); bruta(0, -1, &ns, 1, acha(7, 8)); puts("11: barra 2"); redenormal(); ligada[0] = ligada[acha(2, 3)] = 0; ligada[acha(3, 7)] = 1; r = sobrecarga(); printf("  3-7: excesso %d energizadas %d 1-6 %d\n", r, energizadas, fluxo[6]);
    ligada[acha(3, 7)] = 0; ligada[acha(5, 9)] = 1; r = sobrecarga(); printf("  5-9: excesso %d energizadas %d 1-6 %d\n", r, energizadas, fluxo[6]);
    puts("12: duas falhas"); { int h[10] = {0}, pares = 0, okp = 0, n100 = 0; double pior = 101; for (f = 0; f < NL; f++) for (g = f + 1; g < NL; g++) if (tipo[f] != 2 && tipo[g] != 2) { pares++; m = bruta(f, g, &ns, 0, -1); if (m == 99) { h[9]++; continue; } h[m]++; a = 0;
        for (r = 1; r <= 100; r++) { int t, k; double c, mel = 1e30; semente = r * 7919; for (i = 0; i < NL; i++) tau[i] = 1; for (t = 1; t <= 10; t++) { for (k = 0; k < M; k++) { c = constroi2(f, g, pow(t / 10., 4), MAXOP); if (c < mel) { mel = c; nmelhor = nseq; for (i = 0; i < nseq; i++) melhorseq[i] = seq[i]; } } atualiza(.1); } a += mel == m; }
        n100 += a == 100; if (a < 100) printf("  %d-%d e %d-%d: minimo %d (%d sol), colonia %d/100\n", de[f], para[f], de[g], para[g], m, ns, a); }
      printf("  pares %d; minimo 2: %d, 4: %d, 6: %d, 8: %d, sem solucao %d; colonia 100/100 em %d\n", pares, h[2], h[4], h[6], h[8], h[9], n100); }
    return 0;
}
