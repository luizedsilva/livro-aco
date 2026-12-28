/* Confere as respostas do capitulo 1 (apendice B). gcc -O2 -w respostas-cap1.c -lm */
#include <stdio.h>
#include <math.h>

#define N 6

double x[N] = {2, 0, 4, 5, 5, 7};
double y[N] = {2, 5, 3, 0, 7, 3};

double distancia(int i, int j) {
    double dx = x[i] - x[j], dy = y[i] - y[j];
    return sqrt(dx * dx + dy * dy);
}

double comprimento(int r[]) {
    int i;
    double c = 0;
    for (i = 0; i < N; i++)
        c += distancia(r[i], r[(i + 1) % N]);
    return c;
}

void mostra(int r[]) {
    int i;
    for (i = 0; i < N; i++)
        printf("%d ", r[i] + 1);
    printf("%d", r[0] + 1);
}
int melhor[N], pior[N];
double cmelhor = 1e30, cpior = 0, soma = 0;
long testadas = 0;

void avalia(int r[]) {
    int i;
    double c = comprimento(r);

    testadas++;
    soma += c;
    if (c < cmelhor - 1e-9) {
        cmelhor = c;
        for (i = 0; i < N; i++)
            melhor[i] = r[i];
    }
    if (c > cpior + 1e-9) {
        cpior = c;
        for (i = 0; i < N; i++)
            pior[i] = r[i];
    }
}

void troca(int r[], int i, int j) {
    int aux = r[i];
    r[i] = r[j];
    r[j] = aux;
}

/* as posicoes antes de k estao decididas; tenta em k
   cada uma das cidades que sobraram */
void permuta(int r[], int k) {
    int i;

    if (k == N) {
        if (r[1] < r[N - 1])     /* descarta o sentido inverso */
            avalia(r);
        return;
    }
    for (i = k; i < N; i++) {
        troca(r, k, i);
        permuta(r, k + 1);
        troca(r, k, i);          /* desfaz */
    }
}
long ch=0,chp=0; double lim; int c5=0;
void p5(int r[],int k){int i; ch++; if(k==N){if(r[1]<r[N-1]&&comprimento(r)<=lim){c5++;mostra(r);printf(" %.3f\n",comprimento(r));}return;}for(i=k;i<N;i++){troca(r,k,i);p5(r,k+1);troca(r,k,i);}}
double best; void poda(int r[],int k,double c){int i;chp++; if(c>=best)return; if(k==N){double t=c+distancia(r[N-1],r[0]);if(r[1]<r[N-1]&&t<best)best=t;return;} for(i=k;i<N;i++){troca(r,k,i);poda(r,k+1,c+distancia(r[k-1],r[k]));troca(r,k,i);}}
int main(){int r[N]={0,3,5,4,1,2},i;mostra(r);printf(" %.3f\n",comprimento(r));for(i=0;i<N;i++)printf("%.3f ",distancia(r[i],r[(i+1)%N]));puts("");for(i=0;i<N;i++)r[i]=i;permuta(r,1);lim=cmelhor*1.05;printf("lim %.3f\n",lim);p5(r,1);printf("ate 5%%: %d; chamadas %ld\n",c5,ch);best=1e30;poda(r,1,0);printf("poda %ld melhor %.3f\n",chp,best);
/* ex8 */ for(double D=450;D<=500;D+=50){double b=1e9,p=0;for(double q=50;q<=250;q+=.01){double w=D-q;if(w<50||w>250)continue;printf("");}}
}
