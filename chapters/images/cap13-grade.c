/* Referencia do capitulo 13: programacao dinamica em grade. uso: geradores passos_por_MW valvula(0|1) demanda */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
typedef struct{double lo,hi,a,b,c,e,f;}G;
G g3[]={{100,600,.001562,7.92,561,300,.0315},{100,400,.00194,7.85,310,200,.042},{50,200,.00482,7.97,78,150,.063}};
G g13[]={{0,680,.00028,8.1,550,300,.035},{0,360,.00056,8.1,309,200,.042},{0,360,.00056,8.1,307,150,.042},{60,180,.00324,7.74,240,150,.063},{60,180,.00324,7.74,240,150,.063},{60,180,.00324,7.74,240,150,.063},{60,180,.00324,7.74,240,150,.063},{60,180,.00324,7.74,240,150,.063},{60,180,.00324,7.74,240,150,.063},{40,120,.00284,8.6,126,100,.084},{40,120,.00284,8.6,126,100,.084},{55,120,.00284,8.6,126,100,.084},{55,120,.00284,8.6,126,100,.084}};
double F(G g,double p,int v){return g.a*p*p+g.b*p+g.c+(v?fabs(g.e*sin(g.f*(g.lo-p))):0);}
int main(int c,char**a){int n=atoi(a[1]),R=atoi(a[2]),v=atoi(a[3]);double D=atof(a[4]);G*g=n==3?g3:g13;int N=(int)(D*R+.5);double*t=malloc((N+1)*8),*u=malloc((N+1)*8);int*w=malloc((size_t)n*(N+1)*4);
for(int s=0;s<=N;s++)t[s]=1e18;t[0]=0;for(int i=0;i<n;i++){int lo=g[i].lo*R,hi=g[i].hi*R;double*h=malloc((hi-lo+1)*8);for(int p=lo;p<=hi;p++)h[p-lo]=F(g[i],(double)p/R,v);for(int s=0;s<=N;s++){double m=1e18;int k=0;for(int p=lo;p<=hi&&p<=s;p++){double q=t[s-p]+h[p-lo];if(q<m){m=q;k=p;}}u[s]=m;w[i*(size_t)(N+1)+s]=k;}double*z=t;t=u;u=z;}
printf("n%d R%d v%d D%g: %.4f |",n,R,v,D,t[N]);int s=N;double x[13];for(int i=n-1;i>=0;i--){x[i]=(double)w[i*(size_t)(N+1)+s]/R;s-=w[i*(size_t)(N+1)+s];}for(int i=0;i<n;i++)printf(" %.3f",x[i]);puts("");}
