// S01 original camera. Continue the existing running line to the sliding eye,
// on the same two-frame exposure as the cel. Coordinates are in source pixels.
#include <cstdio>
#include <cmath>
#include <algorithm>
using namespace std;
constexpr int W=800,H=448;
struct Point {
 double x, y;
 Point operator+(Point b)const{return {x+b.x,y+b.y};}
 Point operator-(Point b)const{return {x-b.x,y-b.y};}
 Point operator*(double t)const{return {x*t,y*t};}
 double len()const{return hypot(x,y);}
};
struct Arc{Point joint,control,lead;};
const Arc guide[]={
 {{333,201},{298,218},{274,257}},
 {{336,205},{270,250},{208,359}},
 {{339,215},{248,266},{146,476}},
 {{353,242},{252,292},{83,470}},
 {{355,261},{230,324},{-30,488}},
 {{345,302},{220,369},{-32,462}},
 {{339,336},{181,428},{-30,413}},
 {{347,349},{173,398},{-30,379}}
};
unsigned char rgb[H][W][3];
double unit(double x){return clamp(x,0.,1.);}
void blend(int x,int y,double r,double g,double b,double alpha){
 if(x<0||x>=W||y<0||y>=H)return;
 auto &q=rgb[y][x];
 int i=0;
 for(double z:{r,g,b}){q[i]=clamp((int)round(z*alpha+q[i]*(1.-alpha)),0,255);++i;}
}
void draw(Arc a,int id){
 auto pos=[&](double t){return a.joint*((1-t)*(1-t))+a.control*(2*t*(1-t))+a.lead*(t*t);};
 const int count=180;
 double lens[count+1]={};
 for(int i=1;i<=count;i++)lens[i]=lens[i-1]+(pos(i*1./count)-pos((i-1.)/count)).len();
 for(int y=155;y<H;y++)for(int x=0;x<385;x++){
  Point p={x+.5,y+.5};
  double t=unit((a.joint.x-p.x)/max(1.,a.joint.x-a.lead.x));
  for(int i=0;i<5;i++){
   Point v=(a.control-a.joint)*(2*(1-t))+(a.lead-a.control)*(2*t);
   Point e=p-pos(t);
   t=unit(t+(e.x*v.x+e.y*v.y)/(v.x*v.x+v.y*v.y));
  }
  Point d=p-pos(t);
  if(d.len()>11)continue;
  Point v=(a.control-a.joint)*(1-t)+(a.lead-a.control)*t;
  double cross=(d.x*v.y-d.y*v.x)/v.len();
  double s=lens[min(int(t*count),count-1)]+(t*count-floor(t*count))*(lens[min(int(t*count)+1,count)]-lens[min(int(t*count),count-1)]);
  double rad=7.5-1.45*t;
  double phi=s/14.0+cross/14.+id*.13;
  double notch=abs(phi-round(phi));
  double dist=rad-d.len()-.65*unit(1-notch*6);
  double fiber=.48+.30*cross/rad+.072*sin(s*1.7-cross)+.055*cos(6.283*phi);
  double lit=unit(dist/1.15)*(.99-.75*unit(1-notch*13));
  double alpha=unit(dist+.9)*(id<2?unit((lens[count]-s)/6.5):1.);
  blend(x,y,58+lit*(83+fiber*67),37+lit*(55+fiber*60),28+lit*(17+fiber*37),alpha);
 }
}
int main(){
 for(int i=0;i<16;++i){
  if(fread(rgb,1,sizeof rgb,stdin)!=sizeof rgb)return 1;
  draw(guide[i/2],i/2);
  if(fwrite(rgb,1,sizeof rgb,stdout)!=sizeof rgb)return 2;
 }
}
