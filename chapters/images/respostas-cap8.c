/* Confere as respostas do capitulo 8 (apendice B) */
#include <stdio.h>

#define F 0                      /* falso */
#define A 1                      /* ambos: verdadeiro e falso */
#define V 2                      /* verdadeiro */

int menor(int a, int b) { return a < b ? a : b; }
int maior(int a, int b) { return a > b ? a : b; }

/* Valor da formula escrita em notacao pos-fixa. Letras: p, q, r.
   Conectivos: ~ nao, & e, | ou, > implica.
   val[0], val[1] e val[2] sao os valores de p, q e r. */
int imp2 = 0;
int avalia(char *f, int val[]) {
    int pilha[50], topo = 0, b;

    for (; *f != '\0'; f++)
        if (*f >= 'p' && *f <= 'r')
            pilha[topo++] = val[*f - 'p'];
        else if (*f == '~')
            pilha[topo - 1] = 2 - pilha[topo - 1];
        else {
            b = pilha[--topo];
            if (*f == '&')
                pilha[topo - 1] = menor(pilha[topo - 1], b);
            else if (*f == '|')
                pilha[topo - 1] = maior(pilha[topo - 1], b);
            else                 /* a > b e o mesmo que ~a | b */
                pilha[topo - 1] = imp2 ? (pilha[topo - 1] == F ? V : b) : maior(2 - pilha[topo - 1], b);
        }
    return pilha[0];
}
/* Procura uma interpretacao em que as n premissas sao aceitas
   e a conclusao nao e. passo = 2: valores F e V (classica);
   passo = 1: valores F, A e V. Devolve 1 se nao ha nenhuma. */
int so_v = 0;   /* 1: so V e aceito */
int segue(char *prem[], int n, char *concl, int passo, int val[]) {
    int i, ok;

    for (val[0] = 0; val[0] <= 2; val[0] += passo)
        for (val[1] = 0; val[1] <= 2; val[1] += passo)
            for (val[2] = 0; val[2] <= 2; val[2] += passo) {
                ok = 1;
                for (i = 0; i < n; i++)
                    if ((so_v ? avalia(prem[i], val) != V : avalia(prem[i], val) == F))
                        ok = 0;
                if (ok && (so_v ? avalia(concl, val) != V : avalia(concl, val) == F))
                    return 0;    /* val e o contraexemplo */
            }
    return 1;
}

void t(char *n, char *a, char *b, int k, char *c) { char *p[2] = {a, b}; int v[3]; printf("  %-26s classica %d  tres %d\n", n, segue(p, k, c, 2, v), segue(p, k, c, 1, v)); }
void bateria(void) { t("terceiro excluido", "", "", 0, "pp~|"); t("explosao", "p", "p~", 2, "q"); t("silogismo", "pq|", "p~", 2, "q"); t("modus ponens", "p", "pq>", 2, "q"); t("identidade", "", "", 0, "pp>"); }
int main(void) {
    char *f[3] = {"pq&p>", "pqq~|&", "pq>qp>|"}, *b[4] = {"p", "p~", "q", "qr>"}, *b1[2] = {"p", "p~"}, *b2[2] = {"p", "q"}; int v[3], i, a, c;
    for (i = 0; i < 3; i++) { printf("1: %s", f[i]); for (v[0] = 2; v[0] >= 0; v[0] -= 2) for (v[1] = 2; v[1] >= 0; v[1] -= 2) printf(" %d", avalia(f[i], v)); puts(""); }
    printf("5: A&x:"); for (a = 0; a < 3; a++) for (c = 0; c < 3; c++) printf(" %c%c&=%c |=%c", "FAV"[a], "FAV"[c], "FAV"[menor(a, c)], "FAV"[maior(a, c)]); puts("");
    printf("7: r classica %d tres %d; nao r classica %d tres %d\n", segue(b, 4, "r", 2, v), segue(b, 4, "r", 1, v), segue(b, 4, "r~", 2, v), segue(b, 4, "r~", 1, v));
    segue(b, 4, "r", 1, v); printf("   contraexemplo p=%c q=%c r=%c\n", "FAV"[v[0]], "FAV"[v[1]], "FAV"[v[2]]);
    printf("8: trivial(p,nao p)=%d trivial(p,q)=%d\n", segue(b1, 2, "pp~&", 2, v), segue(b2, 2, "pp~&", 2, v));
    puts("9: so V aceito"); so_v = 1; bateria(); so_v = 0; puts("10: outra implicacao"); imp2 = 1; bateria(); return 0; }
