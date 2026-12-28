/* Confere as respostas do capitulo 3 (apendice B). gcc -O2 -w respostas-cap3.c -lm */
#include <string.h>
#include <stdlib.h>
#include <stdio.h>

unsigned int semente = 42;

double sorteio(void) {           /* numero em [0, 1) */
    semente = (semente * 1103515245u + 12345u) & 0x7fffffffu;
    return semente / 2147483648.0;
}

/* probabilidade de escolher o ramo que tem feromonio a,
   quando o outro tem b */
double chance(double a, double b) {
    double pa = (20 + a) * (20 + a);
    double pb = (20 + b) * (20 + b);
    return pa / (pa + pb);
}
int K=20,EX=2; double potc(double v){double r=1;for(int i=0;i<EX;i++)r*=v;return r;}
double ch2(double a,double b){double p=potc(K+a),q=potc(K+b);return p/(p+q);}
#define chance ch2
#define CURTO 0
#define LONGO 1
#define MAXT 128
int volta=0;
double simula(int longo,double rho,int sozinho,int total){double f[2][2]={{0}};int chega[2][2][MAXT]={{{0}}};int dura[2],t,p,r,n=0,conta=0;dura[0]=20;dura[1]=longo;
for(t=0;n<total;t++)for(p=0;p<2;p++){for(r=0;r<2;r++){f[p][r]*=1-rho;if(!volta||p==0)f[p][r]+=chega[p][r][t%MAXT];chega[p][r][t%MAXT]=0;}
if(t%2==0){r=1;if(n>=sozinho&&sorteio()<chance(f[p][0],f[p][1]))r=0;if(!volta||p==1)f[p][r]++;chega[1-p][r][(t+dura[r])%MAXT]++;n++;if(n>total-500&&r==0)conta++;}}return conta/5.0;}
void resume(int l,double rho,int s,int tot){int fx[5]={0},k,i;for(k=0;k<1000;k++){i=simula(l,rho,s,tot)/20;fx[i>4?4:i]++;}for(i=0;i<5;i++)printf("%6d",fx[i]);puts("");}
void tres(int d2,int d3){int dur[3]={20,d3,d2},g[3]={0},g5[3]={0};for(int k=0;k<1000;k++){double f[2][3]={{0}};int c[2][3][MAXT]={{{0}}};int n=0,ct[3]={0};for(int t=0;n<1000;t++)for(int p=0;p<2;p++){for(int r=0;r<3;r++){f[p][r]+=c[p][r][t%MAXT];c[p][r][t%MAXT]=0;}if(t%2==0){double w[3],s=0;for(int r=0;r<3;r++)s+=w[r]=potc(20+f[p][r]);double x=sorteio()*s;int r=0;while(r<2&&(x-=w[r])>=0)r++;f[p][r]++;c[1-p][r][(t+dur[r])%MAXT]++;if(++n>500)ct[r]++;}}for(int r=0;r<3;r++){g[r]+=ct[r]>400;g5[r]+=ct[r]>250;}}printf("tres 20/%d/%d: >80%% %d %d %d  >50%% %d %d %d\n",d3,d2,g[0],g[1],g[2],g5[0],g5[1],g5[2]);}
double art(double rho,double tl,double min){double tc=1;for(int t=1;t<=200;t++){int nc=0;for(int k=0;k<10;k++)if(sorteio()<tc/(tc+tl))nc++;tc=(1-rho)*tc+nc;tl=(1-rho)*tl+(10-nc)*.5;if(tc<min)tc=min;if(tl<min)tl=min;}return tc/(tc+tl);}
int main(){printf("%.3f %.3f %.3f\n",chance(10,0),chance(100,90),chance(200,0));
/* 5 e 6 : 1000 colonias, 1000 formigas, ramos iguais */
for(int cf=0;cf<5;cf++){K=(int[]){20,20,20,1,100}[cf];EX=(int[]){2,1,4,2,2}[cf];semente=42;double fim[8];int ext=0,conc=0;double med=0;for(int c=0;c<5000;c++){int a=0,b=0,cima=0,a10=0;for(int k=1;k<=1000;k++){if(sorteio()<chance(a,b)){a++;if(k>500)cima++;}else b++;if(k==10)a10=a;}double p=cima/5.;if(c<8)fim[c]=p;ext+=p>90||p<10;if(a10!=5)conc+=(a10>5)==(p>50),med++;}printf("K%d EX%d: ",K,EX);for(int c=0;c<8;c++)printf("%.1f ",fim[c]);printf(" extremos(<10,>90) %.1f%%  10 primeiras acertam o lado %.1f%%\n",ext/50.,100*conc/med);}
K=20;EX=2;semente=42;puts("7 volta:");volta=1;resume(20,0,0,1000);resume(40,0,0,1000);volta=0;resume(40,0,0,1000);
tres(40,30);
double R[6]={0,.01,.05,.1,.5,.9};for(int m=0;m<2;m++)for(int i=0;i<6;i++){int c=0,c5=0;for(int k=0;k<1000;k++){double v=art(R[i],50,m);c+=v>.9;c5+=v>.5;}printf("min %d rho %.2f: >.9 %d  >.5 %d\n",m,R[i],c,c5);}
for(int tot=4000;tot<=12000;tot+=8000)for(double r=.010;r<.0301;r+=.002){printf("tot %d rho %.3f",tot,r);resume(40,r,1000,tot);}
/* linha 2 */ {semente=42;double tc=1,tl=1;for(int t=1;t<=2;t++){int nc=0;for(int k=0;k<10;k++)nc+=sorteio()<tc/(tc+tl);tc=.9*tc+nc;tl=.9*tl+(10-nc)*.5;printf("%d %d %.2f %.2f %.3f\n",t,nc,tc,tl,tc/(tc+tl));}}
}
