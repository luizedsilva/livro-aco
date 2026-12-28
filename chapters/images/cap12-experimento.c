/* Experimentos do capitulo 12: restabelecimento na rede de 201 barras (rede.h e gerado por cap12-experimento.py).
   Compilado com -DBUSCA, faz a busca exaustiva:   x y capacidade maxops
   Sem ela, a colonia:  x y capacidade metodo heuristica candidatas formigas iteracoes delta rho alfa execucoes maxops
     metodo      0 roleta; 1 paraconsistente; 2 paraconsistente com (x-z)/(x-y); 3 sem feromonio
     heuristica  0 nenhuma; 1 chaves NF perto da fonte; 2 longe da fonte
     candidatas  0 todas as NF; 1 so as do trecho sobrecarregado */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include "rede.h"
int on[NL],gr[NB+1],ad[NB+1][16],al[NB+1][16],base[NL],cap,pai[NB+1],pl[NB+1],o[NB+1],nt,f[NB+1],prof[NB+1],d0[NL]; long av;
double tau[NL],eta[NL],alfa; unsigned long long s;
double U(){s^=s<<13;s^=s>>7;s^=s<<17;return(s>>11)/9007199254740992.0;}
int pior; /* barra de cima da linha mais sobrecarregada */
int fluxo(){int h=0,i,v,ex=0,m=0;av++;memset(pai,-1,sizeof pai);nt=0;pai[1]=0;pl[1]=-1;prof[1]=0;o[nt++]=1;while(h<nt){v=o[h++];for(i=0;i<gr[v];i++){int l=al[v][i],w=ad[v][i];if(!on[l]||l==pl[v])continue;if(pai[w]>=0){puts("ciclo");exit(1);}pai[w]=v;pl[w]=l;prof[w]=prof[v]+1;o[nt++]=w;}}
 memcpy(f,P,sizeof f);pior=0;for(i=nt-1;i>0;i--){v=o[i];if(f[v]>cap){ex+=f[v]-cap;if(f[v]>=m){m=f[v];pior=v;}}f[pai[v]]+=f[v];}return ex;}
int abaixo(int v,int a){while(v>0){if(v==a)return 1;v=pai[v];}return 0;}
int met; double lim;
int escolhe(int c[],int n,int usaPara){double w[NL],x=-1,z=-1,y=1e99,soma=0;int i,m=0;for(i=0;i<n;i++){w[i]=(met==3?1:pow(tau[c[i]],alfa))*eta[c[i]];soma+=w[i];if(w[i]>x){z=x;x=w[i];m=i;}else if(w[i]>z)z=w[i];if(w[i]<y)y=w[i];}
 if(usaPara&&n>1&&x>y&&(met==1||met==2)){double la=met==1?(z-y)/(x-y):(x-z)/(x-y);if(la<=lim)return c[m];}
 double r=U()*soma;for(i=0;i<n-1;i++)if((r-=w[i])<0)break;return c[i];}
#ifdef BUSCA
int usa[NL];long ns_[10];int achou;
void dfs(int k,int max){int c[NL],n=0,i,l;fluxo();if(k%2==0){for(l=0;l<NL;l++)if(T[l]==0&&!on[l]&&!usa[l]&&(pai[A[l]]>=0)!=(pai[B[l]]>=0))c[n++]=l;}
else for(l=0;l<NL;l++)if(T[l]==10&&on[l]&&!usa[l]){int b=prof[A[l]]>prof[B[l]]?A[l]:B[l];if(abaixo(b,pior))c[n++]=l;}
for(i=0;i<n;i++){l=c[i];on[l]=!on[l];usa[l]=1;if(k%2)dfs(k+1,max);else if(fluxo()==0){achou=k+1;ns_[k+1]++;}else if(k+2<max)dfs(k+1,max);on[l]=!on[l];usa[l]=0;}}
int main(int k,char**a){int X=atoi(a[1]),Y=atoi(a[2]),i,fa,mx;cap=atoi(a[3]);for(i=0;i<NL;i++){ad[A[i]][gr[A[i]]]=B[i];al[A[i]][gr[A[i]]++]=i;ad[B[i]][gr[B[i]]]=A[i];al[B[i]][gr[B[i]]++]=i;on[i]=T[i]!=0;if((A[i]==X&&B[i]==Y)||(A[i]==Y&&B[i]==X))fa=i;}
on[fa]=0;for(mx=1;mx<=atoi(a[4])&&!achou;mx+=2){av=0;dfs(0,mx);printf("%d-%d cap%d ate %d op: %ld avaliacoes, %ld seqs\n",X,Y,cap,mx,av,ns_[mx]);}return 0;}
#else
int main(int k,char**a){int X=atoi(a[1]),Y=atoi(a[2]);cap=atoi(a[3]);met=atoi(a[4]);int he=atoi(a[5]),tr=atoi(a[6]),M=atoi(a[7]),N=atoi(a[8]);double de=atof(a[9]),rho=atof(a[10]);alfa=atof(a[11]);int R=atoi(a[12]),MX=atoi(a[13]);int i,t,q,r,fa=-1;
 for(i=0;i<NL;i++){ad[A[i]][gr[A[i]]]=B[i];al[A[i]][gr[A[i]]++]=i;ad[B[i]][gr[B[i]]]=A[i];al[B[i]][gr[B[i]]++]=i;base[i]=T[i]!=0;if((A[i]==X&&B[i]==Y)||(A[i]==Y&&B[i]==X))fa=i;}
 memcpy(on,base,sizeof on);fluxo();int mx=0;for(i=0;i<NL;i++)if(T[i]==10){d0[i]=prof[A[i]]<prof[B[i]]?prof[A[i]]:prof[B[i]];if(d0[i]>mx)mx=d0[i];}
 for(i=0;i<NL;i++)eta[i]=T[i]!=10||he==0?1:he==1?mx-d0[i]+1:d0[i]+1;
 int hist[20]={0};double avm=0;for(r=0;r<R;r++){s=88172645463325252ULL^((r+1)*0x9E3779B97F4A7C15ULL);for(i=0;i<9;i++)U();av=0;long ach=0;int mel=1<<30,ms[20],mn=0;for(i=0;i<NL;i++)tau[i]=1;
  for(t=1;t<=N;t++){lim=pow((double)t/N,de);for(q=0;q<M;q++){int c[NL],n,sq[20],ns=0,usa[NL]={0},ex;memcpy(on,base,sizeof on);on[fa]=0;fluxo();
    for(;;){n=0;for(i=0;i<NL;i++)if(T[i]==0&&!on[i]&&!usa[i]&&(pai[A[i]]>=0)!=(pai[B[i]]>=0))c[n++]=i;if(!n){ex=1<<20;break;}
     i=escolhe(c,n,0);usa[i]=1;on[i]=1;sq[ns++]=i;ex=fluxo();if(!ex||ns+2>MX)break;
     n=0;for(i=0;i<NL;i++)if(T[i]==10&&on[i]&&!usa[i]){int b=prof[A[i]]>prof[B[i]]?A[i]:B[i];if(!tr||abaixo(b,pior)||0)c[n++]=i;}if(!n)break;
     i=escolhe(c,n,1);usa[i]=1;on[i]=0;sq[ns++]=i;fluxo();}
    int cu=ex?100+ex:ns;if(cu<mel){mel=cu;mn=ns;memcpy(ms,sq,sizeof ms);ach=av;}}
   for(i=0;i<NL;i++)tau[i]*=1-rho;for(i=0;i<mn;i++)tau[ms[i]]+=rho;for(i=0;i<NL;i++)if(tau[i]<.01)tau[i]=.01;}
  hist[mel>19?19:mel]++;avm+=ach;}
 printf("%d-%d met%d h%d tr%d:",X,Y,met,he,tr);for(i=0;i<20;i++)if(hist[i])printf(" %d:%d",i,hist[i]);printf("  aval ate a melhor %.0f\n",avm/R);return 0;}
#endif
