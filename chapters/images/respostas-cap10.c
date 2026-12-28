/* Confere as respostas do capitulo 10 (apendice B) */
#include <stdio.h>

#define TOL 1e-9                 /* folga de arredondamento */

double modulo(double x) { return x < 0 ? -x : x; }

double certeza(double mu, double la) { return mu - la; }
double incerteza(double mu, double la) { return mu + la - 1; }

/* Estado de uma proposicao com crenca mu e descrenca la.
   eps: grau de especialidade, de 0 a 1.
   I = inconsistente, P = paracompleto, ~ = nao */
char *diagnostico(double mu, double la, double eps) {
    double gc = certeza(mu, la), gi = incerteza(mu, la);
    int domina;

    if (gc >= eps - TOL)        return "V";
    if (gc <= -eps + TOL)       return "F";
    if (gi >= 1 - eps - TOL)    return "I";
    if (gi <= -(1 - eps) + TOL) return "P";
    if (modulo(gc) < TOL && modulo(gi) < TOL)
        return "?";
    /* regioes centrais: quem esta mais perto do seu limite? */
    domina = modulo(gc) * (1 - eps) > modulo(gi) * eps + TOL;
    if (gc > -TOL && gi > -TOL) return domina ? "V->qV" : "I->qV";
    if (gi > -TOL)              return domina ? "F->qF" : "I->qF";
    if (gc < -TOL)              return domina ? "F->q~V" : "P->q~V";
    return domina ? "V->q~F" : "P->q~F";
}
/* Estado de uma proposicao com crenca mu e descrenca la.
   eps: grau de especialidade, de 0 a 1.
   I = inconsistente, P = paracompleto, ~ = nao */
char *semfolga(double mu, double la, double eps) {
    double gc = certeza(mu, la), gi = incerteza(mu, la);
    int domina;

    if (gc >= eps - 0.0)        return "V";
    if (gc <= -eps + 0.0)       return "F";
    if (gi >= 1 - eps - 0.0)    return "I";
    if (gi <= -(1 - eps) + 0.0) return "P";
    if (modulo(gc) < 0.0 && modulo(gi) < 0.0)
        return "?";
    /* regioes centrais: quem esta mais perto do seu limite? */
    domina = modulo(gc) * (1 - eps) > modulo(gi) * eps + 0.0;
    if (gc > -0.0 && gi > -0.0) return domina ? "V->qV" : "I->qV";
    if (gi > -0.0)              return domina ? "F->qF" : "I->qF";
    if (gc < -0.0)              return domina ? "F->q~V" : "P->q~V";
    return domina ? "V->q~F" : "P->q~F";
}
#include <string.h>
int main(void) { double p[7][2] = {{.8,.1},{.3,.9},{.6,.5},{.2,.2},{.9,.8},{.4,.2},{.7,.4}}; int i, j, k, n = 0, ext = 0, novo = 0;
    for (i = 0; i < 7; i++) printf("(%.1f;%.1f) GC %.2f GI %.2f %s\n", p[i][0], p[i][1], certeza(p[i][0], p[i][1]), incerteza(p[i][0], p[i][1]), diagnostico(p[i][0], p[i][1], .5));
    printf("5:"); for (k = 0; k <= 20; k++) printf(" %.2f:%s", k / 20., diagnostico(.7, .4, k / 20.)); puts("");
    printf("5: 0.74 %s 0.76 %s; 9: dois sensores: %s\n", diagnostico(.7,.4,.74), diagnostico(.7,.4,.76), diagnostico(.9,.8,.5));
    printf("7: estados com mu=1:"); { char v[300] = ""; for (k = 0; k <= 20; k++) for (j = 0; j <= 20; j++) { char *d = diagnostico(1, j / 20., k / 20.), z[20]; sprintf(z, " %s ", d); if (!strstr(v, z)) strcat(v, z); } puts(v); }
    for (i = 0; i <= 100; i++) for (j = 0; j <= 100; j++) { char *a = diagnostico(i / 100., j / 100., .5), *b = semfolga(i / 100., j / 100., .5); if (strcmp(a, b)) { n++; ext += (strlen(a) == 1) != (strlen(b) == 1); if (n <= 0) printf("   (%.2f;%.2f) %s / %s\n", i / 100., j / 100., a, b); } }
    printf("8: mudam %d de 10201; passam de extremo a centro ou o contrario: %d\n", n, ext); return 0; }
