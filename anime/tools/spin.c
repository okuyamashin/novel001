#include <stdio.h>
#include <math.h>
#define W 1280
#define H 720
#define A 1774
#define B 887
unsigned char src[B][A][3],dst[H][W][3];
double x[W],y[H][W];
int main(){
if(fread(src,1,sizeof src,stdin)!=sizeof src)return 1;
double f=640/tan(53*M_PI/180);
for(int i=0;i<W;i++){
double u=(i-639.5)/f;
x[i]=A*(.5+atan(u)/(2*M_PI))-.5;
for(int j=0;j<H;j++)y[j][i]=B*(.5+atan((j-359.5)/f/sqrt(1+u*u))/M_PI)-.5;
}
for(int k=0;k<480;k++){
double t=k/479.,a=.30,u=fmin(t,1-t);
// Integrate a raised cosine speed ramp at both ends.
double s=u<a ? (u-a*sin(M_PI*u/a)/M_PI)/2 : u-a/2;
if(t>.5)s=1-a-s;
for(int i=0;i<W;i++){
double q=x[i]+A*s/(1-a);int l=(int)q%A,r=(l+1)%A;double b=q-floor(q);
for(int j=0;j<H;j++){
int h=y[j][i];double v=y[j][i]-h;
for(int c=0;c<3;c++)dst[j][i][c]=.5+(1-v)*((1-b)*src[h][l][c]+b*src[h][r][c])+v*((1-b)*src[h+1][l][c]+b*src[h+1][r][c]);}}
fwrite(dst,1,sizeof dst,stdout);}
}
