// Video composite on the project's S01 edit at 24fps, 800x448. Input/output RGB24 pipe.
// Front/back depth of the running eye is computed against original cel colours.
#include <cmath>
#include <algorithm>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
using namespace std;
constexpr int W=800,H=448;
using byte3=unsigned char[3];
byte3 im[H][W],src[H][W],water[H][W];
struct P{double x,y;
 P operator+(P b)const{return {x+b.x,y+b.y};}
 P operator-(P b)const{return {x-b.x,y-b.y};}
 P operator*(double b)const{return{x*b,y*b};}
 double d()const{return hypot(x,y);}
 double dot(P b)const{return x*b.x+y*b.y;}
};
inline double sat(double v){return max(0.,min(1.,v));}
inline P lerp(P a,P b,double x){return a*(1.-x)+b*x;}
void paint(int x,int y,double r,double g,double b,double a){
 int k=0;for(double u:{r,g,b}){auto &v=im[y][x][k];v=clamp(int(.5+u*a+v*(1-a)),0,255);k++;}
}
void erase(int x,int y,int sx,int sy,double a){
 auto c=src[sy][sx];paint(x,y,c[0],c[1],c[2],a);
}
bool glove(int x,int y){
 auto c=src[y][x];return x<386 && x>162&&y<218&&c[0]<78&&c[0]<c[1]+25&&c[1]<65&&c[2]<60;
}
// Occlusion of a span behind the fingers, sleeve or the glove in front.
double visible(int x,int y,int depth){
 if(!depth)return 1;
 auto c=src[y][x];int R=c[0],G=c[1],B=c[2];
 if(depth==3)return y>302?1:sat((B-R-7)/19.);
 if(glove(x,y))return 0;
 if(depth==1)return 1;
 bool cuff=x>=426&&y>=91&&y<=218&&R>103&&G>90&&abs(R-B)<49;
 bool skin=x>=211&&x<473&&y<296&&y>119&&R>69&&R-B>20&&G>49&&G>.45*R;
 if(cuff||skin)return 0;
 return 1;
}
double phase;
template<typename F> void line(F curve,double r,int depth=0,double alpha=1.){
 const int N=72;P c[N+1];double length[N+1]={};double x0=W,x1=0,y0=H,y1=0;
 for(int j=0;j<=N;j++){
  c[j]=curve(j*1./N);if(j)length[j]=length[j-1]+(c[j]-c[j-1]).d();
  x0=min(x0,c[j].x);x1=max(x1,c[j].x);y0=min(y0,c[j].y);y1=max(y1,c[j].y);
 }
 for(int y=max(0,int(y0-r-3));y<min(H,int(y1+r+4));y++)for(int x=max(0,int(x0-r-3));x<min(W,int(x1+r+4));x++){
  P z={x+.5,y+.5};double dist=(r+3)*(r+3),s=0,cross=0;
  for(int j=0;j<N;j++){
   if(abs(c[j].x-z.x)>r+15||abs(c[j].y-z.y)>r+15)continue;
   P v=c[j+1]-c[j],a=z-c[j];double t=sat(a.dot(v)/max(.001,v.dot(v)));
   P b=a-v*t;double d=b.dot(b);if(d>=dist)continue;
   dist=d;s=length[j]+t*(length[j+1]-length[j]);cross=(v.x*b.y-v.y*b.x)/max(.01,v.d());
  }
  if(dist>=(r+2)*(r+2))continue;
  double mask=alpha*visible(x,y,depth); if(mask<.01)continue;
  double a=s/(r*1.9)+cross/(r*2.23)+phase,groove=abs(a-round(a));
  double edge=r-sqrt(dist)-.8*sat(1-6*groove);
  double lit=sat(edge/1.2)*(1-.78*sat(1-11*groove));
  double k=.62+.34*cross/r-.23*(cross*cross)/(r*r)+.065*cos(6.28*a)+.045*cos(1.1*s-cross*1.2);
  double shine=lit*(depth==2?.84:1.);
  paint(x,y,54+shine*(75+82*k),33+shine*(49+67*k),20+shine*(19+52*k),sat(edge+.9)*mask);
 }
}
void arc(P a,P b,P c,double r,int depth=0){line([=](double u){return lerp(lerp(a,b,u),lerp(b,c,u),u);},r,depth);}
void knot(P p,double r,int dep=0){
 arc(p+P{-1.05*r,-.9*r},p+P{.64*r,-.94*r},p+P{1.24*r,.48*r},r*.86,dep);
 arc(p+P{-.84*r,1.2*r},p+P{.33*r,.3*r},p+P{1.13*r,-.9*r},r*.84,dep);
}
void board(int f){
 // Keep the knot at the eye. Re-lay a piece of the moving line below it.
 struct A{int start;P joint;P ctrl;P end;};
 const A key[]={
 {121,{329,189},{219,330},{-18,391}}, {124,{330,204},{242,329},{-18,448}},
 {126,{330,210},{248,348},{-15,455}}, {128,{329,216},{263,359},{76,469}},
 {130,{329,216},{265,363},{137,476}},{132,{329,215},{273,338},{164,473}},
 {134,{330,215},{256,360},{199,479}},{136,{325,210},{233,329},{185,480}},
 {138,{321,205},{200,346},{182,479}},
 {140,{334,204},{},{ }},{142,{336,205},{},{}},{144,{339,215},{},{}},{146,{353,242},{},{}},{148,{355,261},{},{}},{150,{345,302},{},{}},{152,{339,336},{},{}},{154,{347,349},{},{}}};
 A a=key[0];for(auto k:key)if(f>=k.start)a=k;
 if(f<121)return;
 if(f<140){
  for(int y=int(a.joint.y)-8;y<H;y++)for(int x=0;x<a.joint.x+3;x++){
   double t=sat((y-a.joint.y)/(a.end.y-a.joint.y));
   double bound=min(a.joint.x+3.,a.joint.x-1.5+.14*(y-a.joint.y));
   if(x>bound)continue;
   if(f>=136 && x<326 && y<228)continue;
   auto c=src[y][x];
   if(c[2]>c[0]+38)continue;
   if(f>=136&&y<248&&x<272)continue;
   if(y<250 && f>=138&&x<300 && y<229)continue;
   if(f>=136 && y<265 && ((f<138 && x<282)||(f>=138&&x<241)))continue;
   int fx=(x+141)%211;
   if((y>270&&x>310)||(y<238&&x>300&&x>a.joint.x-8))continue;
   if(y<275&&f<126)fx=30+x%96;
   if(src[y][fx][2]<src[y][fx][0]+39)fx=(x+31)%75;
   erase(x,y,fx,y,1);
  }
  arc(a.joint,a.ctrl,a.end,7.25);
 }
 phase=0;knot(a.joint,7.1);
}
void tighten(int f){
 // Advance hanging loop into the volume hidden behind the arm.
 double t=(f-155)/8.,u=t*t*(3.-2.*t);
 // Patch over the hanging bight using the moving wake in the matching reaction shot.
 static FILE* wake=fopen("wake.rgb","rb");
 if(!wake || fread(water,1,sizeof(water),wake)!=sizeof(water))exit(3);
 for(int y=235;y<H;y++)for(int x=0;x<448;x++){
  double a=sat((y-310)/26.);
  if(x>330&&x<395)a=max(a,sat((y-242)/5.)*sat((x-330)/6));
  if(x>=380 && x<436)a=max(a,sat((y-234)/4.)*sat((435-x)/5.)*sat((x-380)/15.));
  a*=sat((541-.27*y-x)/9.);
  if(!a)continue;
  int sy=max(277, y+min(24,int((448-y)*.18)));
  int sx=min(x,440);
  auto c=water[sy][sx];
  paint(x,y,c[0],c[1],c[2],a);
 }
 P j={347+10*u,350-95*u},bottom={374,429-162*u};
 arc(P{360,243},P{347,294-48*u},j,7.1);
 arc(j,P{350,431-165*u},bottom,7.2);
 arc(bottom,P{423,419-149*u},P{420,235},7.3);
 arc(j,P{204,392-133*u},P{-12,382-157*u},7.15,3);
 knot(j,7.2);
}
// The loosened eye follows the contact path from the rolled sleeve to the fingertips.
// The far span passes behind the hand, and the near span passes under the rescuer's glove.
void release(int frame){
 struct Pose{int f;P center,axisX,axisY;};
 const Pose keys[]={
 {456,{484,156},{21,-1},{13,55}},
 {460,{469,158},{26,-6},{18,63}},
 {464,{426,165},{34,-11},{21,73}},
 {468,{355,175},{39,5},{24,79}},
 {472,{302,193},{36,41},{-40,66}},
 {476,{260,218},{12,52},{-66,20}},
 {480,{250,252},{7,49},{-62,8}},
 {483,{249,282},{5,38},{-61,7}},
 {486,{244,335},{6,36},{-57,6}},
 {489,{235,419},{12,38},{-55,9}},
 {493,{220,537},{15,43},{-51,13}}};
 int i=1;while(keys[i].f<frame)++i;
 auto a=keys[i-1],b=keys[i];double t=(frame-a.f)*1./(b.f-a.f);
 P center=lerp(a.center,b.center,t),ax=lerp(a.axisX,b.axisX,t),ay=lerp(a.axisY,b.axisY,t);
 auto hoop=[=](double u){return center+ax*cos(u)+ay*sin(u);};
 const double rad=7.8;
 phase=(frame-456)*.071;
 P root=hoop(.68-.96*sat((frame-465)/14.));
 P end=root+P{9*sin(.19*(frame-456))-25.,204.+18*cos(.15*frame)};
 arc(root,root+P{-18,104},end,rad*.96,1);
 for(int q=-1;q<=1;q++)arc(end+P{q*4.,-2.},end+P{q*5.+4,7},end+P{q*7.+2,12.-q*2.},1.75,1);
 line([=](double u){return hoop(M_PI*(.5+u));},rad,2);
 line([=](double u){return hoop(M_PI*(1.5+u));},rad,1);
 knot(root,rad,1);
}
int main(int argc,char**argv){
 int f=atoi(argv[1]);
 while(fread(src,1,sizeof(src),stdin)==sizeof(src)){
  memcpy(im,src,sizeof(src));phase=.075*f;
  if(f>=117&&f<=155)board(f);
  if(f>=156&&f<=163)tighten(f);
  if(f>=456&&f<=493)release(f);
  if(fwrite(im,1,sizeof(im),stdout)!=sizeof(im))return 2;
  ++f;
 }
 return 0;
}
