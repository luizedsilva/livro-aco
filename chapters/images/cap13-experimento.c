/* Experimentos do capitulo 13: ACO continuo no despacho economico.
   uso: n demanda balanco para k m csi q delta iteracoes reinicios execucoes
   balanco  0 penalidade (1500 falta, 100 sobra)  1 reparo  2 penalidade forte (1500, 1500)
            3 encosta na valvula mais proxima e repara
   para     0 roleta; 1 lambda=(z-y)/(x-y) do livro; 2 lambda=(x-z)/(x-y) da tese */
#include <stdio.h>
#include <string.h>
#include <math.h>
#include <stdlib.h>
typedef struct{double lo,hi,a,b,c,e,f;}G;
static G g3[]={{100,600,.001562,7.92,561,300,.0315},{100,400,.00194,7.85,310,200,.042},{50,200,.00482,7.97,78,150,.063}};
static G g13[]={{0,680,.00028,8.1,550,300,.035},{0,360,.00056,8.1,309,200,.042},{0,360,.00056,8.1,307,150,.042},{60,180,.00324,7.74,240,150,.063},{60,180,.00324,7.74,240,150,.063},{60,180,.00324,7.74,240,150,.063},{60,180,.00324,7.74,240,150,.063},{60,180,.00324,7.74,240,150,.063},{60,180,.00324,7.74,240,150,.063},{40,120,.00284,8.6,126,100,.084},{40,120,.00284,8.6,126,100,.084},{55,120,.00284,8.6,126,100,.084},{55,120,.00284,8.6,126,100,.084}};
static G*g;static int n,bal;static double D;
static unsigned long long st;static double u(void){st^=st<<13;st^=st>>7;st^=st<<17;return (st>>11)/9007199254740992.0;}
static double nor(double m,double s){double a=1-u(),b=u();return m+s*sqrt(-2*log(a))*cos(2*M_PI*b);}
static double custo(double*x){double s=0;for(int i=0;i<n;i++)s+=g[i].a*x[i]*x[i]+g[i].b*x[i]+g[i].c+fabs(g[i].e*sin(g[i].f*(g[i].lo-x[i])));return s;}
static double obj(double*x){double s=0;int i;if(bal==3)for(i=0;i<n;i++){double w=M_PI/g[i].f,v=g[i].lo+w*floor((x[i]-g[i].lo)/w+.5);if(v>g[i].hi||g[i].hi-x[i]<fabs(v-x[i]))v=g[i].hi;x[i]=v;}for(i=0;i<n;i++)s+=x[i];if(bal==1||bal==3){double d=D-s;int j=u()*n;for(i=0;i<n&&d!=0;i++,j=(j+1)%n){double v=x[j]+d;if(v<g[j].lo)v=g[j].lo;if(v>g[j].hi)v=g[j].hi;d-=v-x[j];x[j]=v;}return custo(x);}
 return custo(x)+(s<D?1500:bal==2?1500:100)*fabs(s-D);}
typedef struct{double x[13],f;}S;static S A[260];
static int cmp(const void*a,const void*b){double d=*(double*)a-*(double*)b;return d<0?-1:d>0;}
int main(int c,char**a){n=atoi(a[1]);D=atof(a[2]);g=n==3?g3:g13;bal=atoi(a[3]);int para=atoi(a[4]),k=atoi(a[5]),m=atoi(a[6]);double csi=atof(a[7]),q=atof(a[8]),del=atof(a[9]);int N=atoi(a[10]),RR=atoi(a[11]),E=atoi(a[12]);
 double p[200],sp=0;for(int i=0;i<k;i++)sp+=p[i]=exp(-i*(double)i/(2*q*q*k*k));for(int i=0;i<k;i++)p[i]/=sp;
 double*r=malloc(E*8),soma=0;double med=0;
 for(int e=0;e<E;e++){st=88172645463325252ull+7919ull*e;for(int i=0;i<20;i++)u();double best=1e18;
  for(int R=0;R<RR;R++){
   #define INS(s,us) {int i_=us;while(i_>0&&A[i_-1].f>(s).f){A[i_]=A[i_-1];i_--;}A[i_]=s;}
   for(int i=0;i<k;i++){S s;for(int j=0;j<n;j++)s.x[j]=g[j].lo+u()*(g[j].hi-g[j].lo);s.f=obj(s.x);INS(s,i);}
   for(int t=1;t<=N;t++){S nv[64];double x=A[0].f,z=A[1].f,y=A[k-1].f,lam=y>x?(para==1?(y-z)/(y-x):(z-x)/(y-x)):1;int dir=para&&lam<=pow((double)t/N,del);
    for(int h=0;h<m;h++){int gu=0;if(!dir){double v=u(),ac=p[0];while(gu<k-1&&ac<=v)ac+=p[++gu];}
     for(int j=0;j<n;j++){double d=0;for(int r2=0;r2<k;r2++)d+=fabs(A[r2].x[j]-A[gu].x[j]);double v=nor(A[gu].x[j],csi*d/(k-1)),w=.05*(g[j].hi-g[j].lo);if(v>g[j].hi)v=g[j].hi-(bal&1?0:w*u());if(v<g[j].lo)v=g[j].lo+(bal&1?0:w*u());nv[h].x[j]=v;}
     nv[h].f=obj(nv[h].x);}
    for(int h=0;h<m;h++)INS(nv[h],k);}
   double s=0;for(int j=0;j<n;j++)s+=A[0].x[j];if(A[0].f<best)best=A[0].f;}
  r[e]=best;soma+=best;}
 qsort(r,E,8,cmp);double ot=n==3?8234.0717:(D==1800?17960.3661:24164.0508);int ok=0,ok1=0;for(int e=0;e<E;e++){ok+=r[e]<ot+1;ok1+=r[e]<ot*1.001;}
 if(c>13){for(int e=0;e<E;e++)printf("%.4f\n",r[e]);return 0;}
 for(int i=3;i<13;i++)printf("%s ",a[i]);printf("aval %d: min %.2f med %.2f media %.2f max %.2f | a 1$ %d, a 0,1%% %d de %d\n",RR*(k+N*m),r[0],r[E/2],soma/E,r[E-1],ok,ok1,E);}
