/* Confere as respostas do capitulo 7 (apendice B). gcc -O2 -w respostas-cap7.c -lm */
#include <stdio.h>
#include <math.h>

#define PI 3.14159265358979

unsigned int semente = 42;

double sorteio(void) {           /* numero em [0, 1) */
    semente = (semente * 1103515245u + 12345u) & 0x7fffffffu;
    return semente / 2147483648.0;
}

/* sorteio com distribuicao normal, media mi e desvio sigma */
double normal(double mi, double sigma) {
    double a = 1 - sorteio(), b = sorteio();
    return mi + sigma * sqrt(-2 * log(a)) * cos(2 * PI * b);
}
#include <string.h>
#include <stdlib.h>
int fun=0; double c=1000; double dem=450; long av=0;
double custo(double x[]){return .02*x[0]*x[0]+10*x[0]+.04*x[1]*x[1]+8*x[1]+.03*x[2]*x[2]+9*x[2];}
extern int n;
double objetivo(double x[]){double s=0;int j;av++;
if(fun==0){double d=x[0]-6.5;return .15*d*d+1.5*(1-cos(2.4*d));}
if(fun==1)return x[0]*x[0]*x[0]*x[0]-4*x[0]*x[0]+x[0];
if(fun==2){for(j=0;j<n;j++)s+=x[j]*x[j];return s;}
if(fun==3){for(j=0;j<n;j++)s+=x[j]*x[j]-10*cos(2*PI*x[j])+10;return s;}
if(fun==4){for(j=0;j<n-1;j++)s+=100*(x[j+1]-x[j]*x[j])*(x[j+1]-x[j]*x[j])+(1-x[j])*(1-x[j]);return s;}
if(fun==5)return custo(x)+c*fabs(x[0]+x[1]+x[2]-dem);
if(fun==6){double f=0;x[2]=dem-x[0]-x[1];if(x[2]<50)f=50-x[2];if(x[2]>250)f=x[2]-250;return custo(x)+1000*f;}return 0;}
#define MAXK 100                 /* maior arquivo */
#define MAXN 10                  /* maior numero de variaveis */

struct solucao {
    double x[MAXN];
    double f;
};

struct solucao arq[MAXK + 1];    /* ordenado: arq[0] e a melhor */
double p[MAXK];                  /* probabilidade de cada posicao */
double inf[MAXN], sup[MAXN];     /* limites das variaveis */
int n = 1, k = 10, m = 2;        /* variaveis, arquivo, formigas */
double q = 0.2, csi = 0.85;

/* poe s no lugar certo; se ja ha 'usadas' = k, a pior sai */
void insere(struct solucao s, int usadas) {
    int i = usadas;
    while (i > 0 && arq[i - 1].f > s.f) {
        arq[i] = arq[i - 1];
        i--;
    }
    arq[i] = s;
}

void inicia(void) {
    int i, j;
    double soma = 0;
    struct solucao s;

    for (i = 0; i < k; i++) {    /* pesos pela posicao */
        p[i] = exp(-(i * i) / (2 * q * q * k * k));
        soma += p[i];
    }
    for (i = 0; i < k; i++)
        p[i] /= soma;
    for (i = 0; i < k; i++) {    /* solucoes ao acaso */
        for (j = 0; j < n; j++)
            s.x[j] = inf[j] + sorteio() * (sup[j] - inf[j]);
        s.f = objetivo(s.x);
        insere(s, i);
    }
}
/* distancia media da solucao i as outras, na variavel j */
double desvio(int i, int j) {
    int r;
    double soma = 0;
    for (r = 0; r < k; r++)
        soma += fabs(arq[r].x[j] - arq[i].x[j]);
    return csi * soma / (k - 1);
}

int escolheguia(void) {
    double u = sorteio(), ac = p[0];
    int i = 0;
    while (i < k - 1 && ac <= u)
        ac += p[++i];
    return i;
}

void itera(void) {
    struct solucao nova[10];
    int a, i, j;

    for (a = 0; a < m; a++) {
        i = escolheguia();
        for (j = 0; j < n; j++) {
            nova[a].x[j] = normal(arq[i].x[j], desvio(i, j));
            if (nova[a].x[j] < inf[j])
                nova[a].x[j] = inf[j];
            if (nova[a].x[j] > sup[j])
                nova[a].x[j] = sup[j];
        }
        nova[a].f = objetivo(nova[a].x);
    }
    for (a = 0; a < m; a++)      /* as m piores saem */
        insere(nova[a], k);
}
int cmp(const void*a,const void*b){double x=*(double*)a-*(double*)b;return x<0?-1:x>0;}
void iterav(void){struct solucao nv[10];int a,i,j;for(a=0;a<m;a++){for(j=0;j<n;j++){i=escolheguia();double z=normal(arq[i].x[j],desvio(i,j));nv[a].x[j]=z<inf[j]?inf[j]:z>sup[j]?sup[j]:z;}nv[a].f=objetivo(nv[a].x);}for(a=0;a<m;a++)insere(nv[a],k);}
double local(double h){struct solucao s=arq[0];int j,g;for(j=0;j<n;j++)for(g=-1;g<=1;g+=2){double o=s.x[j];s.x[j]=o+g*h;if(s.x[j]<inf[j]||s.x[j]>sup[j]){s.x[j]=o;continue;}double f=objetivo(s.x);if(f<s.f){s.f=f;break;}s.x[j]=o;}int ok=s.f<arq[0].f;if(ok)arq[0]=s;return ok;}
int main(){int s,t,i,j;
/*4*/fun=1;inf[0]=-2.5;sup[0]=2.5;for(int z=0;z<2;z++){int o=0;q=z?1:.2;semente=42;for(s=0;s<100;s++){inicia();for(t=0;t<60;t++)itera();o+=arq[0].x[0]<0;}printf("74 q%.1f: %d de 100\n",q,o);}q=.2;
/*6*/fun=0;inf[0]=0;sup[0]=10;for(int z=0;z<2;z++){double tol=z?.005:.05;static double e[1000];int f=0,nn=0;semente=42;for(s=0;s<1000;s++){av=0;inicia();while(av<2000&&fabs(arq[0].x[0]-6.5)>tol)itera();if(av<2000)e[nn++]=av;else f++;}qsort(e,nn,8,cmp);printf("76 tol %.3f: mediana %.0f, p90 %.0f, falhas %d\n",tol,e[nn/2],e[nn*9/10],f);}
/*5*/for(n=2;n<=10;n+=n==2?3:5)for(int z=0;z<2;z++){fun=4;k=50;q=.1;for(j=0;j<n;j++)inf[j]=-5,sup[j]=5;double e[30];for(s=0;s<30;s++){semente=(s+1)*7919;av=0;inicia();while(av<10000)z?iterav():itera();e[s]=arq[0].f;}qsort(e,30,8,cmp);printf("75 n%d guia por variavel=%d: mediana %.3g\n",n,z,(e[14]+e[15])/2);}
/*8*/n=3;k=50;q=.2;fun=5;for(j=0;j<3;j++)inf[j]=50,sup[j]=250;for(int z=0;z<4;z++){double e[100],er=0;for(s=0;s<100;s++){semente=(s+1)*7919;c=z==1||z==2?20:z==3?20:1000;inicia();for(t=0;t<2000;t++){if((z==1||z==2)&&t%100==0){c=20+980.*t/1900;if(z==2)for(i=1;i<=k-0;i++);struct solucao b[50];memcpy(b,arq,sizeof b);for(i=0;i<k;i++){b[i].f=objetivo(b[i].x);insere(b[i],i);}}itera();}er+=fabs(arq[0].x[0]+arq[0].x[1]+arq[0].x[2]-450);e[s]=custo(arq[0].x);}qsort(e,100,8,cmp);printf("78 versao %d (0:1000 1,2:crescente 3:20): mediana %.3f media-erro %.4f pior %.2f\n",z,(e[49]+e[50])/2,er/100,e[99]);}
/*9*/fun=6;n=2;dem=700;semente=42;inicia();for(t=0;t<=1000;t++){if(t%200==0)printf("79 %d %.3f %.3f %.3f f %.3f custo %.3f\n",t,arq[0].x[0],arq[0].x[1],arq[0].x[2],arq[0].f,custo(arq[0].x));itera();}
/*10*/k=50;q=.1;csi=.85;for(fun=2;fun<=4;fun++)for(n=5;n<=10;n+=5)for(int z=0;z<2;z++){for(j=0;j<n;j++)inf[j]=-5,sup[j]=5;double e[30];int o=0;for(s=0;s<30;s++){semente=(s+1)*7919;av=0;inicia();double h=.5;for(t=1;av<10000;t++){itera();if(z&&t%20==0){if(!local(h))h/=2;if(h<1e-9)h=.5;}}e[s]=arq[0].f;o+=arq[0].f<1e-6;}qsort(e,30,8,cmp);printf("710 f%d n%d local=%d: mediana %.3g zeros %d\n",fun,n,z,(e[14]+e[15])/2,o);}
}
