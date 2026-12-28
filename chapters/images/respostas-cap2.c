/* Confere as respostas do capitulo 2 (apendice B). gcc -O2 -w respostas-cap2.c -lm */
#define N 20                     /* numero de cidades */
#include <stdio.h>
#include <math.h>

double x[N], y[N], d[N][N];
unsigned int semente = 42;

double sorteio(void) {           /* numero em [0, 1) */
    semente = (semente * 1103515245u + 12345u) & 0x7fffffffu;
    return semente / 2147483648.0;
}

void calculadistancias(void) {
    int i, j;
    double dx, dy;
    for (i = 0; i < N; i++)
        for (j = 0; j < N; j++) {
            dx = x[i] - x[j];
            dy = y[i] - y[j];
            d[i][j] = sqrt(dx * dx + dy * dy);
        }
}

void sorteiacidades(void) {      /* num quadrado de lado 10 */
    int i;
    for (i = 0; i < N; i++) {
        x[i] = (int) (sorteio() * 100 + 0.5) / 10.0;
        y[i] = (int) (sorteio() * 100 + 0.5) / 10.0;
    }
    calculadistancias();
}

double comprimento(int r[]) {
    int i;
    double c = 0;
    for (i = 0; i < N; i++)
        c += d[r[i]][r[(i + 1) % N]];
    return c;
}

void mostra(int r[]) {
    int i;
    for (i = 0; i < N; i++)
        printf(" %d", r[i] + 1);
    printf(":  %.3f\n", comprimento(r));
}
/* monta em r a rota do vizinho mais proximo */
void vizinhomaisproximo(int inicio, int r[]) {
    int visitada[N] = {0}, passo, i, j, prox;

    r[0] = inicio;
    visitada[inicio] = 1;
    for (passo = 1; passo < N; passo++) {
        i = r[passo - 1];
        prox = -1;
        for (j = 0; j < N; j++)
            if (!visitada[j] && (prox < 0 || d[i][j] < d[i][prox]))
                prox = j;
        r[passo] = prox;
        visitada[prox] = 1;
    }
}
/* inverte o trecho de r entre as posicoes p e q */
void inverte(int r[], int p, int q) {
    int aux;
    while (p < q) {
        aux = r[p];
        r[p++] = r[q];
        r[q--] = aux;
    }
}

/* troca pares de arestas enquanto isso encurtar a rota;
   devolve o numero de trocas */
int doisopt(int r[]) {
    int i, j, a, b, c, e, trocas = 0, mudou = 1;

    while (mudou) {
        mudou = 0;
        for (i = 0; i < N - 1; i++)
            for (j = i + 2; j < N; j++) {
                a = r[i];
                b = r[i + 1];
                c = r[j];
                e = r[(j + 1) % N];
                if (e != a && d[a][c] + d[b][e]
                              < d[a][b] + d[c][e] - 1e-9) {
                    inverte(r, i + 1, j);
                    trocas++;
                    mudou = 1;
                }
            }
    }
    return trocas;
}
void rotaaoacaso(int r[]) {
    int i, j, aux;
    for (i = 0; i < N; i++)
        r[i] = i;
    for (i = N - 1; i > 0; i--) {
        j = (int) (sorteio() * (i + 1));
        aux = r[i];
        r[i] = r[j];
        r[j] = aux;
    }
}
/* corta s em quatro trechos A B C D e monta em r A C B D */
void perturba(int s[], int r[]) {
    int p[3], i, k = 0, aux;

    do {                         /* tres cortes diferentes */
        for (i = 0; i < 3; i++)
            p[i] = 1 + (int) (sorteio() * (N - 1));
    } while (p[0] == p[1] || p[0] == p[2] || p[1] == p[2]);
    if (p[0] > p[1]) { aux = p[0]; p[0] = p[1]; p[1] = aux; }
    if (p[1] > p[2]) { aux = p[1]; p[1] = p[2]; p[2] = aux; }
    if (p[0] > p[1]) { aux = p[0]; p[0] = p[1]; p[1] = aux; }

    for (i = 0; i < p[0]; i++)
        r[k++] = s[i];
    for (i = p[1]; i < p[2]; i++)
        r[k++] = s[i];
    for (i = p[0]; i < p[1]; i++)
        r[k++] = s[i];
    for (i = p[2]; i < N; i++)
        r[k++] = s[i];
}
#include <string.h>
#include <time.h>
long av;
int melhortroca(int r[]){int i,j,t=0,bi,bj;double b,g;for(;;){b=-1e-9;bi=-1;for(i=0;i<N-1;i++)for(j=i+2;j<N;j++){int a=r[i],B=r[i+1],c=r[j],e=r[(j+1)%N];if(e==a)continue;g=d[a][c]+d[B][e]-d[a][B]-d[c][e];if(g<b){b=g;bi=i;bj=j;}}if(bi<0)return t;inverte(r,bi+1,bj);t++;}}
int insere(int r[]){int i,j,k,t=0,mudou=1;while(mudou){mudou=0;for(i=0;i<N;i++){int a=r[(i+N-1)%N],c=r[i],b=r[(i+1)%N];double g=d[a][c]+d[c][b]-d[a][b];int s[N],m=0;for(k=1;k<N;k++)s[m++]=r[(i+k)%N];for(j=0;j<m-1;j++)if(d[s[j]][c]+d[c][s[j+1]]-d[s[j]][s[j+1]]<g-1e-9){int q=0;for(k=0;k<m;k++){r[q++]=s[k];if(k==j)r[q++]=c;}t++;mudou=1;break;}}}return t;}
double agora(){return clock()/(double)CLOCKS_PER_SEC;}
int main(){int r[N],r0[100][N],i,k,b,q;double c;sorteiacidades();int ok=0;double m1=1e9,m2=1e9;
for(i=0;i<N;i++){vizinhomaisproximo(i,r);double a=comprimento(r);doisopt(r);c=comprimento(r);printf("ini %d: %.3f -> %.3f\n",i+1,a,c);if(c<34.378)ok++;}printf("ok %d\n",ok);
for(k=0;k<100;k++)rotaaoacaso(r0[k]);
for(int v=0;v<5;v++){double s=0;long t=0;int o=0;double t0=agora();for(int rep=0;rep<200;rep++)for(k=0;k<100;k++){memcpy(r,r0[k],sizeof r);int z=0;if(v==0)z=doisopt(r);if(v==1)z=melhortroca(r);if(v==2)z=insere(r);if(v==3)do{z=doisopt(r);q=insere(r);}while(q);if(v==4)z=0;if(!rep){t+=z;c=comprimento(r);s+=c;o+=c<34.378;}}printf("%s media %.3f trocas %.1f otimos %d tempo %.3f\n",(char*[]){"primeira","melhor","insercao","2opt+ins","acaso"}[v],s/100,t/100.,o,agora()-t0);}
/* 8: iterada: cortes, uma troca 2-opt, nova */
for(int v=0;v<4;v++){int o=0;double s=0;for(k=0;k<1000;k++){int at[N],nv[N];semente=k*7919+1;rotaaoacaso(at);doisopt(at);double m=comprimento(at);if(v<3){for(i=0;i<200;i++){if(v==0)perturba(at,nv);if(v==1){memcpy(nv,at,sizeof nv);int p,q;do{p=sorteio()*N;q=sorteio()*N;}while(p>=q||q-p>=N-2);inverte(nv,p+0,q);}if(v==2)rotaaoacaso(nv);doisopt(nv);c=comprimento(nv);if(c<m-1e-9){m=c;memcpy(at,nv,sizeof nv);}}}
else {double T=5;rotaaoacaso(at);m=1e9;double cur=comprimento(at);for(i=0;i<20000;i++){int p,q;do{p=sorteio()*N;q=sorteio()*N;}while(p>=q||q-p>=N-2);/* inverte p..q */int a=at[(p+N-1)%N],B=at[p],C=at[q],e=at[(q+1)%N];if(a!=C){double g=d[a][C]+d[B][e]-d[a][B]-d[C][e];if(g<0||sorteio()<exp(-g/T)){inverte(at,p,q);cur+=g;if(cur<m)m=cur;}}T*=.999;}}
o+=m<34.378;s+=m;}printf("v%d otimos %d/1000 media %.3f\n",v,o,s/1000);}
}
