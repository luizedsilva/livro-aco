/* Confere as respostas do capitulo 9 (apendice B) */
#include <stdio.h>

enum { P, F, V, I };             /* paracompleto, falso,
                                    verdadeiro, inconsistente */
char nome[] = "PFVI";

/* menorig[x][y] = 1 se x <= y no reticulado */
int menorig[4][4] = { {1, 1, 1, 1},
                      {0, 1, 0, 1},
                      {0, 0, 1, 1},
                      {0, 0, 0, 1} };

/* O menor dos elementos que estao acima de x e de y */
int supremo(int x, int y) {
    int z, w, ok;

    for (z = 0; z < 4; z++) {
        ok = menorig[x][z] && menorig[y][z];
        for (w = 0; w < 4 && ok; w++)
            if (menorig[x][w] && menorig[y][w] && !menorig[z][w])
                ok = 0;          /* w tambem esta acima, e z <= w
                                    nao vale: z nao e o menor */
        if (ok)
            return z;
    }
    return -1;                   /* nao existe: nao e reticulado */
}
int nega(int mu) {               /* troca V e F, I e P */
    if (mu == V) return F;
    if (mu == F) return V;
    return mu == I ? P : I;
}

/* p com anotacao mu, se a interpretacao de p for ip */
int vale(int ip, int mu) { return menorig[mu][ip]; }

/* a negacao de p com anotacao mu */
int valenao(int ip, int mu) { return vale(ip, nega(mu)); }

int infimo(int x, int y) { int z, w, ok; for (z = 0; z < 4; z++) { ok = menorig[z][x] && menorig[z][y]; for (w = 0; w < 4 && ok; w++) if (menorig[w][x] && menorig[w][y] && !menorig[w][z]) ok = 0; if (ok) return z; } return -1; }
int mn(int a, int b) { return a < b ? a : b; } int mx(int a, int b) { return a > b ? a : b; }
int main(void) { int a, b, c, d, e, f; long casos = 0, falhas = 0, m1 = 0, m2 = 0;
    printf("1: %c%c %c%c %c%c\n", nome[supremo(F, P)], nome[infimo(F, P)], nome[supremo(V, I)], nome[infimo(V, I)], nome[supremo(I, P)], nome[infimo(I, P)]);
    puts("4:"); for (a = P; a <= V; a++) { for (b = P; b <= V; b++) printf(" %c", nome[infimo(a, b)]); puts(""); }
    printf("5: pV %d pF %d pI %d pP %d ~pV %d ~pI %d\n", vale(F, V), vale(F, F), vale(F, I), vale(F, P), valenao(F, V), valenao(F, I));
    for (a = 0; a <= 10; a++) for (b = 0; b <= 10; b++) for (c = 0; c <= 10; c++) for (d = 0; d <= 10; d++) {
        { int n[2] = { mx(b, d), mn(a, c) }, u[2] = { b, a }, w[2] = { d, c }; m1 += n[0] != mx(u[0], w[0]) || n[1] != mn(u[1], w[1]); } m2 += 10 - mn(a, c) != mx(10 - a, 10 - c) || 10 - mx(b, d) != mn(10 - b, 10 - d);
        for (e = 0; e <= 10; e++) for (f = 0; f <= 10; f++) { casos++; falhas += mn(a, mx(c, e)) != mx(mn(a, c), mn(a, e)) || mx(b, mn(d, f)) != mn(mx(b, d), mx(b, f)); } }
    printf("7: De Morgan com 1 - grau, falhas %ld; com a troca, %ld\n10: %ld casos, %ld falhas\n", m2, m1, casos, falhas);
    { double x; int n = 0; for (x = 0; x <= 1; x += 0.1) n++; printf("   laco double de 0 a 1 passo 0.1: %d voltas\n", n); } return 0; }
