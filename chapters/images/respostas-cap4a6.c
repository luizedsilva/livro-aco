/* Confere as respostas dos capitulos 4 a 6 (apendice B). gcc -O2 -w respostas-cap4a6.c -lm
   Uso: ./a.out caso. As funcoes seguem as do livro, com n e m variaveis. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#define X 200
int n=20,m=20; double d[X][X],eta[X][X],tau[X][X],tot[X][X],comp[X],melhor,alfa=1,beta=2,rho=.1,tmax,tmin,tau0;
int rota[X][X],mr[X],cand[X][X],ncand=0; unsigned semente=42;
double u(void){semente=(semente*1103515245u+12345u)&0x7fffffffu;return semente/2147483648.0;}
double P(double a,double b){return b==1?a:b==2?a*a:pow(a,b);}
void cidades(void){double x[X],y[X];int i,j;for(i=0;i<n;i++){x[i]=(int)(u()*100+.5)/10.;y[i]=(int)(u()*100+.5)/10.;}
 for(i=0;i<n;i++)for(j=0;j<n;j++){d[i][j]=sqrt((x[i]-x[j])*(x[i]-x[j])+(y[i]-y[j])*(y[i]-y[j]));}}
void prep(void){int i,j,a;for(i=0;i<n;i++)for(j=0;j<n;j++)eta[i][j]=i==j?0:P(1/(d[i][j]+(d[i][j]==0)*1e-3),beta);
 for(i=0;i<n;i++){int k=0;for(j=0;j<n;j++)if(j!=i){for(a=k++;a>0&&d[i][cand[i][a-1]]>d[i][j];a--)cand[i][a]=cand[i][a-1];cand[i][a]=j;}}}
double L(int*r){double c=0;for(int i=0;i<n;i++)c+=d[r[i]][r[(i+1)%n]];return c;}
double vmp(void){int v[X]={1},r[X]={0};for(int p=1;p<n;p++){int i=r[p-1],q=-1;for(int j=0;j<n;j++)if(!v[j]&&(q<0||d[i][j]<d[i][q]))q=j;r[p]=q;v[q]=1;}return L(r);}
void calc(void){for(int i=0;i<n;i++)for(int j=0;j<n;j++)tot[i][j]=i==j?0:P(tau[i][j],alfa)*eta[i][j];}
void ini(double v){for(int i=0;i<n;i++)for(int j=0;j<n;j++)tau[i][j]=i==j?0:v;calc();}
int esc(int i,int*v){int j,l=0,ul=-1;double s=0,r,a=0;
 if(ncand){int c;for(c=0;c<ncand;c++){j=cand[i][c];if(!v[j]){s+=tot[i][j];l++;ul=j;}}if(l){r=u()*s;for(c=0;c<ncand;c++){j=cand[i][c];if(!v[j]&&(a+=tot[i][j])>r)return j;}return ul;}
  for(j=0;j<n;j++)if(!v[j]&&(ul<0||tot[i][j]>tot[i][ul]))ul=j;return ul;}
 for(j=0;j<n;j++)if(!v[j]){s+=tot[i][j];l++;ul=j;}if(l==1)return ul;r=u()*s;for(j=0;j<n;j++)if(!v[j]&&(a+=tot[i][j])>r)return j;return ul;}
int passoapasso=0; double qq;
void soma1(int a,int b){double q=passoapasso==1?qq:qq/d[a][b];tau[a][b]+=q;tau[b][a]=tau[a][b];tot[a][b]=tot[b][a]=P(tau[a][b],alfa)*eta[a][b];}
void constroi(void){static int v[X][X];int k,p;memset(v,0,sizeof v);for(k=0;k<m;k++){rota[k][0]=u()*n;v[k][rota[k][0]]=1;}
 for(p=1;p<n;p++)for(k=0;k<m;k++){int a=rota[k][p-1],j=esc(a,v[k]);rota[k][p]=j;v[k][j]=1;if(passoapasso)soma1(a,j);}
 for(k=0;k<m;k++){comp[k]=L(rota[k]);if(passoapasso)soma1(rota[k][n-1],rota[k][0]);}}
void evap(void){for(int i=0;i<n;i++)for(int j=0;j<n;j++)tau[i][j]*=1-rho;}
void dep(int*r,double q){for(int i=0;i<n;i++){int a=r[i],b=r[(i+1)%n];tau[a][b]+=q;tau[b][a]=tau[a][b];}}
int mit(void){int ib=0;for(int k=1;k<m;k++)if(comp[k]<comp[ib])ib=k;if(comp[ib]<melhor){melhor=comp[ib];memcpy(mr,rota[ib],sizeof mr);}return ib;}
void lim(double c){tmax=1/(rho*c);tmin=tmax/(2*n);}
int seminf=0,usamelhor=0;
void mm(int ib){evap();if(usamelhor)dep(mr,1/melhor);else dep(rota[ib],1/comp[ib]);lim(melhor);for(int i=0;i<n;i++)for(int j=0;j<n;j++)if(i!=j){if(tau[i][j]>tmax)tau[i][j]=tmax;if(!seminf&&tau[i][j]<tmin)tau[i][j]=tmin;}calc();}
void as(void){evap();for(int k=0;k<m;k++)dep(rota[k],1/comp[k]);calc();}
double media(void){double s=0;for(int k=0;k<m;k++)s+=comp[k];return s/m;}
int dist(int*r,int*s){int v[X][2],i,c=0;for(i=0;i<n;i++){v[s[i]][0]=s[(i+n-1)%n];v[s[i]][1]=s[(i+1)%n];}for(i=0;i<n;i++){int a=r[i],b=r[(i+1)%n];c+=v[a][0]==b||v[a][1]==b;}return n-c;}
double dm(void){double s=0;for(int k=0;k<m;k++)for(int l=k+1;l<m;l++)s+=dist(rota[k],rota[l]);return s/(m*(m-1)/2);}
void opt2(int*r){int i,j,mu=1;while(mu){mu=0;for(i=0;i<n-1;i++)for(j=i+2;j<n;j++){int a=r[i],b=r[i+1],c=r[j],e=r[(j+1)%n];if(e!=a&&d[a][c]+d[b][e]<d[a][b]+d[c][e]-1e-9){int p=i+1,q=j;while(p<q){int t=r[p];r[p++]=r[q];r[q--]=t;}mu=1;}}}}
void acs(double q0,int M){static int v[X][X];memset(v,0,sizeof v);int k,p,j;for(k=0;k<M;k++){rota[k][0]=u()*n;v[k][rota[k][0]]=1;}
 for(p=1;p<=n;p++)for(k=0;k<M;k++){int a=rota[k][p-1],b;if(p<n){int q=-1,ul=-1;double s=0,ac=0,r;for(j=0;j<n;j++)if(!v[k][j]){double w=tau[a][j]*eta[a][j];s+=w;ul=j;if(q<0||w>tau[a][q]*eta[a][q])q=j;}
  if(u()<=q0)b=q;else{r=u()*s;b=ul;for(j=0;j<n;j++)if(!v[k][j]&&(ac+=tau[a][j]*eta[a][j])>r){b=j;break;}}rota[k][p]=b;v[k][b]=1;}else b=rota[k][0];tau[a][b]=.9*tau[a][b]+.1*tau0;tau[b][a]=tau[a][b];}
 int z=m;m=M;for(k=0;k<M;k++)comp[k]=L(rota[k]);mit();m=z;for(int i=0;i<n;i++){int a=mr[i],b=mr[(i+1)%n];tau[a][b]=(1-rho)*tau[a][b]+rho/melhor;tau[b][a]=tau[a][b];}}
#define OT 34.3775
int main(int c,char**v){int k,r,t;semente=42;int caso=atoi(v[1]);
if(caso==48||caso==49){if(caso==48){double x[6]={2,0,4,5,5,7},y[6]={2,5,3,0,7,3};n=m=6;for(int i=0;i<6;i++)for(int j=0;j<6;j++)d[i][j]=hypot(x[i]-x[j],y[i]-y[j]);}else cidades();semente=42;prep();ini(m/vmp());melhor=1e9;int ult=0;for(t=1;t-ult<=20;t++){constroi();double a=melhor;mit();if(melhor<a-1e-9){ult=t;printf("%d: t %d %.3f\n",caso,t,melhor);}as();}printf("para em %d melhor %.3f vmp %.3f\n",t-1,melhor,vmp());}
cidades();prep();
if(caso==410)for(int b=0;b<2;b++){printf("2opt=%d:",b);for(r=1;r<=10;r++){semente=r*7919;ini(m/vmp());melhor=1e9;int ult=0;for(t=1;t<=100;t++){constroi();if(b){int ib=0;for(k=1;k<m;k++)if(comp[k]<comp[ib])ib=k;opt2(rota[ib]);comp[ib]=L(rota[ib]);}double a=melhor;mit();if(melhor<a-1e-9)ult=t;as();}printf(" %d(%.2f)",ult,melhor);}puts("");}
if(caso==411)for(int N=20;N<=50;N+=30){semente=42;n=m=N;cidades();prep();for(int b=0;b<3;b++)for(int I=60;I<=300;I+=240){double s=0,sm=0;int o=0;for(r=1;r<=50;r++){semente=r*7919;ini(m/vmp());melhor=1e9;passoapasso=b;qq=b==1?1/vmp():1./n;for(t=1;t<=I;t++){constroi();mit();if(b){evap();calc();}else as();}s+=melhor;sm+=media();o+=melhor<OT;}passoapasso=0;printf("411 n%d %s it%d melhor %.2f media %.2f otimos %d/50\n",N,(char*[]){"ciclo 1/L","constante","1/d"}[b],I,s/50,sm/50,o);}}
if(caso==56)for(int b=0;b<2;b++){double s=0,sm=0,D=0;for(r=1;r<=50;r++){semente=r*7919;seminf=b;melhor=1e9;lim(vmp());ini(tmax);for(t=1;t<=500;t++){constroi();mm(mit());}s+=melhor;sm+=media();D+=dm();}printf("56 sem inferior=%d: melhor %.2f media da colonia %.2f distancia %.2f\n",b,s/50,sm/50,D/50);seminf=0;}
if(caso==57)for(int N=20;N<=50;N+=30){semente=42;n=m=N;cidades();prep();for(int b=0;b<2;b++)for(int I=60;I<=(caso==58?3000:1000);I=I==60?1000:3*I){if(caso==58&&I==60)continue;double s=0;int o=0,R=N==20?100:40,re=0;double mn=1e9;for(r=1;r<=R;r++){semente=r*7919;usamelhor=caso==57&&b;melhor=1e9;lim(vmp());ini(tmax);int ult=0;for(t=1;t<=I;t++){constroi();double a=melhor;int ib=mit();if(melhor<a-1e-9)ult=t;mm(ib);if(caso==58&&b&&t-ult>=100){lim(melhor);ini(tmax);ult=t;re++;}}s+=melhor;o+=melhor<(n==20?OT:56.54);}printf("%d n%d versao%d it%d: media %.3f otimos %d/%d reinicios %.1f\n",caso,N,b,I,s/R,o,R,re/(double)R);usamelhor=0;}}
if(caso==58){int b=atoi(v[2]);n=m=50;semente=42;cidades();prep();double s=0;int o=0,re=0;for(r=1;r<=25;r++){semente=r*7919;melhor=1e9;lim(vmp());ini(tmax);int ult=0;for(t=1;t<=2000;t++){constroi();double a=melhor;int ib=mit();if(melhor<a-1e-9)ult=t;mm(ib);if(b&&t-ult>=100){lim(melhor);ini(tmax);ult=t;re++;}}s+=melhor;o+=melhor<56.54;}printf("58 n50 2000 it reinicio=%d: media %.3f otimos %d/25 reinicios %.1f\n",b,s/25,o,re/25.);}
if(caso==59)for(int N=20;N<=50;N+=30){semente=42;n=m=N;cidades();prep();for(int b=0;b<2;b++){double s=0;int o=0;for(r=1;r<=100;r++){semente=r*7919;melhor=1e9;lim(vmp());ini(tmax);for(t=1;t<=10;t++){constroi();int ib=0;if(b)for(k=1;k<m;k++)if(comp[k]<comp[ib])ib=k;for(k=0;k<m;k++)if(!b||k==ib){opt2(rota[k]);comp[k]=L(rota[k]);}mm(mit());}s+=melhor;o+=melhor<(n==20?OT:56.54);}printf("59 n%d so a melhor=%d: media %.2f otimos %d/100\n",N,b,s/100,o);}}
if(caso==510){n=m=200;semente=42;cidades();prep();for(int b=0;b<2;b++){ncand=b*10;double s=0,T=clock();for(r=1;r<=3;r++){semente=r*7919;melhor=1e9;lim(vmp());ini(tmax);for(t=1;t<=100;t++){constroi();mm(mit());}s+=melhor;}printf("510 lista %d: %.2f s por execucao, media %.2f\n",ncand,(clock()-T)/CLOCKS_PER_SEC/3,s/3);}}
if(caso==511){int A=atoi(v[2]);semente=atoi(v[3]);n=m=50;cidades();prep();double s[3]={0},s2=0,mn=1e9;int r0=atoi(v[4]),r1=atoi(v[5]);for(r=r0;r<=r1;r++){semente=r*7919;melhor=1e9;if(A==5)rho=.02;double nn=vmp();lim(nn);tau0=1/(n*nn);ini(A==3?tau0:A>3?tmax:m/nn);int f=A==3?10:50;for(t=1;t<=100000/f;t++){if(A==3)acs(.9,10);else{constroi();int ib=mit();if(A>3)mm(ib);else if(A==2){evap();int us[X]={0};for(int q=1;q<6;q++){int z=-1;for(k=0;k<m;k++)if(!us[k]&&(z<0||comp[k]<comp[z]))z=k;us[z]=1;dep(rota[z],(6-q)/comp[z]);}dep(mr,6/melhor);calc();}else{evap();for(k=0;k<m;k++)dep(rota[k],1/comp[k]);if(A==1)dep(mr,50/melhor);calc();}}if(t*f==1000)s[0]=melhor;if(t*f==10000)s[1]=melhor;}printf("%d %.4f %.4f %.4f\n",A,s[0],s[1],melhor);}}
if(caso==63||caso==64){double al[]={1,1,2,4,4,6,10,4},rh[]={.5,.5,.5,.5,.3,.3,.3,.9};for(int b=0;b<8;b++){alfa=al[b];rho=rh[b];int mmv=b==1;semente=42;melhor=1e9;lim(vmp());ini(mmv?tmax:m/vmp());int z=0;printf("63 a%.0f r%.1f %s:",alfa,rho,mmv?"MM":"AS");for(t=1;t<=100;t++){constroi();int ib=mit();if(mmv)mm(ib);else as();double D=dm();if(D==0&&!z)z=t;if(t==1||t==10||t==30||t==50||t==100)printf(" %d:%.1f",t,D);}printf(" zero em %d melhor %.2f\n",z,melhor);}
 /* 64: 100 sementes */ for(int b=3;b<8;b++){alfa=al[b];rho=rh[b];int ok=0;double s=0,mx=0;int o=0;for(r=1;r<=100;r++){semente=r*7919;melhor=1e9;ini(m/vmp());int z=0;for(t=1;t<=29;t++){constroi();mit();as();if(!z&&dm()==0)z=t;}ok+=z>0;s+=melhor;o+=melhor<OT;}printf("64 a%.0f r%.1f: zero antes de 30 em %d/100, melhor medio %.2f, otimos %d\n",alfa,rho,ok,s/100,o);}}
if(caso==69)for(int N=20;N<=50;N+=30){alfa=1;semente=42;n=m=N;cidades();prep();alfa=4;for(int b=0;b<2;b++){double s=0;int o=0,re=0,I=500;for(r=1;r<=25;r++){semente=r*7919;melhor=1e9;ini(m/vmp());for(t=1;t<=I;t++){constroi();mit();as();if(b&&dm()<1){ini(m/vmp());re++;}}s+=melhor;o+=melhor<(n==20?OT:56.54);}printf("69 n%d reinicio=%d: media %.2f otimos %d/25 reinicios %.1f\n",N,b,s/25,o,re/25.);}}
}
