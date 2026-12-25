#include <vector>
#include <iostream>
#include <fstream>
#include <cstdint>
#include <cmath>
#include <string>
#include <algorithm>
using namespace std;
constexpr int W=800,H=448;
constexpr double pi=3.14159265359;
struct C {double r=0,g=0,b=0;C operator+(const C& a) const{return {r+a.r,g+a.g,b+a.b};} C operator*(double x)const{return {r*x,g*x,b*x};}};
double sat(double x){return clamp(x,0.,1.);}
double step(double a,double b,double x){double t=sat((x-a)/(b-a));return t*t*(3-2*t);}
C mix(C a,C b,double t){t=sat(t);return a*(1.-t)+b*t;}
using Byte=uint8_t;
struct F{
 vector<Byte> a;
 F():a(W*H*3){}
 C get(int x,int y)const{int k=3*(W*clamp(y,0,H-1)+clamp(x,0,W-1));return {double(a[k]),double(a[k+1]),double(a[k+2])};}
 C at(double x,double y)const{int i=floor(x),j=floor(y);return mix(mix(get(i,j),get(i+1,j),x-i),mix(get(i,j+1),get(i+1,j+1),x-i),y-j);}
 void set(int x,int y,C c){int k=3*(y*W+x);a[k]=Byte(clamp(c.r+.5,0.,255.));a[k+1]=Byte(clamp(c.g+.5,0.,255.));a[k+2]=Byte(clamp(c.b+.5,0.,255.));}
 void save(ofstream& stream){stream.write((char*)a.data(),a.size());}
};
vector<F> load(const char* n,int count){
 ifstream f(n,ios::binary);vector<F>v(count);
 for(F& im:v){if(!f.read((char*)im.a.data(),im.a.size()))abort();}
 return v;
}
double rail(const F& i){
 for(int x=380;x<500;++x)for(int y=209;y<225;y++){C c=i.get(x,y);if(c.r>165&&c.r>c.b-7)return x;}return -1;
}
double shift(int frame){
 double t=frame-32;
 // Position of a point on the stern. The fixed quay remains on the left.
 if(t<=7)return 429+4.0857*t;
 if(t<=14)return 457.6+2.76*(t-7)-.177*(t-7)*(t-7);
 return 468.24+.28*(t-14);
}
double ropecenter(const F& im,int x){
 for(int y=153;y<=219;y++){auto c=im.get(x,y);if(c.r>c.b+23&&c.r>104&&c.g>85)return y+5.5;}
 return 216.;
}
double bell(double x){return exp(-x*x);}
void departure(vector<F>& a,int n,F& res){
 int curr=(n==42?41:(n==43?44:max(n,38)));
 const auto &s=a[curr-32],&land=a[0];
 // The deck and its railing move as a single solid with the sailor in the original footage.
 double x0=rail(s);int move=round(shift(n)-x0);
 double y0=ropecenter(a[45],201),t=max(0.,(39-n)/8.);
 int first=201,second=n<=39?252:225;
 double y1=ropecenter(s,second), chord=(second+move)-first;
 double slack=15.5*pow(t,1.4);
 // Track each fingertip past the edge of the old background. Retain a one-pixel ink contour.
 bool hand[245][357]={};
 for(int y=211;y<=239;y++)for(int u=286;u<352;u++){
  C k=s.get(u,y);
  if(k.r<171||k.r<k.b+49||k.g<116||k.g<k.b+11)continue;
  if(y<=216)hand[y][u]=true;
  else if(k.g>129 && k.r>184 && (y<218||k.g>144))
    for(int j=-1;j<=1;j++)if(hand[y-1][u+j])hand[y][u]=true;
 }
 
 for(int y=0;y<H;++y)for(int x=0;x<W;++x){
  int u=x-move; C z=s.get(u,y);
  if(u>=409){res.set(x,y,z);continue;}
  // Open ocean between the separate mattes, with moving wake below the fender.
  double xp=x-move*step(137.,335.+move,x);
  C ocean=s.at(263+0.59*(x-280)+6*sin(.043*y+n*.1),102+19*sin(.081*y+n*.07)+6*cos(.027*x+.11*y));
  ocean=mix(ocean,C{10,29,56},.12+.31*step(172,279,y)+.45*step(259,415,y));
  C bg=mix(s.at(xp,y),ocean,step(110,155,y));if (x>185&&x<248&&y<189)bg=mix(bg,a[45].get(x,y),step(247,194,x)*step(101,140,y));
  if(y>128&&x>=203){
   // The steel grating has a stationary return face and receding edge.
   double right=355.-.217*(y-220);
   double edge=max(right,354.-.077*(y-224));
   if(y>=218&&x<=edge){
    C pier=land.get(x,y);
    if(x>right+3&&y>225)pier=mix(pier,land.at(min(347.,right+7+(x-right)*.23),y),step(3,13,x-right));
    bg=mix(bg,pier,step(217,220,y)*step(edge+.6,edge-.6,x));
   }
  }
  // The ship-side fender, spray and the hand are part of the moving plate.
  double tire=337-.084*(y-278)+10*exp(-pow((y-250)*.064,2));
  double wheel=step(tire-.9,tire+.9,u)*step(241.,251.,y);
  double m=step(354.,367.,u);
  if(y<133)m=step(320,382,u);
  if(y>=233)m=max(m,wheel);
  if(u>281&&u<=355&&y>212&&y<242&&n>=40){
    double cov=0;
    for(int dx=-1;dx<=1;dx++)for(int dy=-2;dy<=1;dy++){
     if(hand[y+dy][u+dx])cov=max(cov,dy==-2?.38:.97);
    }
    m=max(m,cov);
  }
  if(y<=212)m=max(m,step(second-1,second+1,u)*max(step(second,second+43,u),step(21.,4.,abs(y-y1))));
  if(y>212&&y<219&&u>345)m=max(m,step(345,353,u)*step(219,212,y));
  if(x<203)bg=mix(bg,a[45].get(x,y),max(step(203,187,x),step(188,206,y)));
  if(x<first) m=0;
  C c=mix(bg,z,m);
  if(x>=first&&x<=second+move+2&&y>145&&y<256){
    // The slack lives in the free span. Gravity bows that span until the eye takes the load.
    double r=sat((x-first)/chord);
    double cy=y0+(y1-y0)*r+4.*slack*r*(1-r);
    double slope=(y1-y0+4.*slack*(1.-2.*r))/chord;
    double h=(y-cy)/sqrt(1+slope*slope);
    double mask=step(7.7,4.55,abs(h));
    double st=208.+fmod((x-first)*sqrt(1+slope*slope),31.);
    C fiber=a[6].at(st,194.1-.293*(st-204)+h*1.042);
    if(r<.08)fiber=mix(a[45].at(first, y0+h),fiber,r*12.5);
    c=mix(c,fiber,mask);
  }
  res.set(x,y,c);
 }
 // Recover the wrist just beyond the tan loop using the observed span of bare forearm.
 // Pin the projected working radius after take-up, allowing a few pixels for parallax.
 int a0=0,len=0,best=0;
 for(int x=320;x<510;x++){
   int count=0;
   for(int y=120;y<194;y++){
     C k=res.get(x,y);
     if(k.r>210 && k.r-k.b>62 && k.g-k.b>14 && k.g>136) count++;
   }
   len=count>9?len+1:0;
   if(len>best){best=len;a0=x+1-len;}
 }
 int count=0;double yy=0;
 for(int y=120;y<204;y++){
   C k=res.get(a0+1,y);
   if(k.r>210 && k.r-k.b>62 && k.g-k.b>14 && k.g>136){count++;yy+=y;}
 }
 if(best<26||!count)abort();
 yy/=count;
 double span=295.5;
 double target=138.+sqrt(span*span-(yy-237.)*(yy-237.));
 double correction=n<39?(n-31)*(-1.05):.91*(target-a0);
 F hold=res;
 for(int y=95;y<250;y++)for(int x=209;x<622;x++){
    // Track the sleeve to the bend in the arm. Keep the lower rail, knotted line and pier separate.
    double w=step(209,a0-45,x)*step(565,a0+3,x);
    double front=step(95,yy-18,y)*step(248,216,y);
    front*=1.-step(192,207,y)*step(x0+move-18,x0+move-1,x);
    if(y>212)front*=1.-step(212.,217.,y)*step(375.,356.,x);
    double pull=correction*front*w;
    if(abs(pull)>.001)res.set(x,y,hold.at(y>215&&x>=356?max(356.,x-pull):x-pull,y));
 }
}
// Contact with the rising waterline. Three small splashes follow ballistic paths.
// Shape the spreading surface and its highlights before the original ice flash.
void water(F& im,int n){
 if(n<109||n>153)return;
 const F src=im;
 double t=n-116.,rise=step(-5.,1.,t)*step(21.,7.,t),chill=step(8,15,t);
 double tip=527-min(11.,max(0.,t-1)*.78);
 if(n>=118){for(int x=536;x>495;x--){int ct=0;for(int y=229;y<256;y++){auto c=im.get(x,y);if(c.r-c.b>=44&&c.g-c.b>12&&c.r>167)ct++;}if(ct>=2){tip=x+.5;break;}}}
 double cx=tip-9,cy=245.4+2.3*sin(.095*t);
 for(int y=187;y<343;y++)for(int x=381;x<570;x++){
  C c=src.get(x,y);
  double u=x-cx,v=y-cy,ang=atan2(v*.77,u);
  double dist=hypot(.93*u,v);
  double wv=.85*sin(.25*v+.25*t)+.98*cos(.14*v-.5*t);
  // Project the foam boundary up the steel side with the swell.
  double fx=494.+.104*(y-210.);
  double h=(35.5+1.75*wv)*bell((y-249.)/38.)*rise;
  double d=x-fx-h;
  double dx=h*step(-40.,-1.,x-fx)*step(11,-1,d);
  if(dx>.001){
   double sleeve=0;
   for(int j=-3;j<=3;j++)for(int k=-3;k<=3;k++){
    C s=src.get(x+j,y+k);
    if(s.r-s.b>28&&s.r>120&&s.g>s.b+2)
      sleeve=max(sleeve,step(4,2,hypot(j,k)));
   }
   double wet=step(1.,-2.,d);
   C brine=mix(C{28,57,93},C{45,98,144},.5+.34*sin(y*.18+x*.06));
   double rim=step(-18.-wv*2.,-13.-wv*2.,d);
   C foam=mix(brine,C{159,189,222},rim);
   foam=mix(foam,C{213,237,255},.89*bell((d+2)*.59));
   double line=fx+h-15.+2*wv;
   double over=step(line-2.,line+1.,x);
   double a=step(0.,12.,h)*step(214,236,y)*step(297,270,y)*wet*step(0.,6.,dx);
   c=mix(c,foam,a*(1-sleeve+.53*sleeve*over));
   c=mix(c,C{215,244,255},a*.91*bell((x-line)*.61));
  }
  // Let concentric broken crests travel through the sea only.
  if(src.get(x,y).b>src.get(x,y).r+50 && src.get(x,y).r>15 && x<499+.07*v && y>215){
   double offset=dist+sin(ang*8.+.2*t)*1.8+sin(ang*13.-t*.34)*1.8;
   double k=bell((offset-4-4.3*t)*.42)+.56*bell((offset+6-3.4*t)*.77);
   c=mix(c,C{193,234,255},step(-.5,.86,sin(4*ang+t*.32)+.6)*k*.91*step(0,2,t)*step(22,10,t));
  }
  for(int j=0;j<5;j++){
   double a=t-.75*(j%3);
   double dx=(j==0?-3.5:j==1?1.5:j==2?2.8:j==3?-2.55:-4.3);
   double vy=(j==0?-9:j==1?-6.8:j==2?-8.8:j==3?-4.3:-3.5);
   double ex=u-dx*a-((j&1)?1.:7.);
   double ey=v-vy*a-.78*a*a+(j%3-1)*4;
   double d=hypot(ex-.5*ey*dx/vy,ey/(1.35+.5*(j%2)));
   c=mix(c,C{207,242,255},step(2.3,.6,d)*step(0,2,a)*step(10,7,a));
  }
  im.set(x,y,c);
 }
}
// The quay and the access ramp remain on the far side of the railing, under the coat.
void bridge(F& im,const F& back,int n){
 double t=(n-386.)/59.;
 double zoom=1.-.157*t;
 for(int y=65;y<326;y++){
  double edge=204;
  if(y<170)edge=205.;
  else if(y<233)edge=207.-.36*(y-170);
  else edge=203.-.15*(y-233);
  if(y>=164){
   for(int x=max(175,int(edge)-10);x<225;x++){
    auto a=im.get(x,y),b=im.get(x+1,y);
    if(a.b-a.r<31 && b.b-b.r<34){edge=x;break;}
   }
  }
  for(int x=0;x<=edge;x++){
    double u=185-x/(1.92*zoom),v=145.+(y-164.)/(1.083*zoom);
    if(u>183)u=183.+(u-183.)*.13;
    if(v>184&&u>184)u=184+(u-184)*.25;
    double mask=step(0,1.7,edge-x)*step(68.,129.,y);
    if(y<164)mask*=step(edge,168,x);
    // Pier edge crosses the vanishing point behind the V03 deck.
    double foot=280.+(106.-u)*.07;
    double reflect=step(foot-1.,foot+1.,v);
    C under=back.at(u,min(v,foot));
    if(v>foot-1)under=mix(under,mix(back.at(u+3*sin(.31*y+n*.13),2*foot-v-3),im.get(x,y),.55),reflect);
    C current=im.get(x,y);
    if(y>=164&&v>228&&current.b-current.r<36)mask=0;
    mask*=step(foot+19,foot+1,v);
    mask*=max(step(206.,143.,x),step(161.,180.,y));
    
    im.set(x,y,mix(current,under,mask));
  }
 }
}
// The hand and the wrist move back toward the post. A small amount of slack appears on the shore side.
void unload(F& im,int n){
 F source=im;
 double k=step(206.,212.,n);
 if(n<226){
  for(int x=122;x<W;++x)for(int y=0;y<H;y++){
   double slide=step(144.,255.,x)*step(801.,674.,x)*step(24.,160.,y)*k;
   double u=x+15*slide;
   double arc=step(139.,208.,u)*step(264.,211.,u);
   double sag=17.*arc*step(85.,148.,y)*step(268.,213.,y)*k;
   im.set(x,y,source.at(u,y-sag));
  }
 }else{
  // A single cut on the hot glove keeps the release and the loose short end in view.
  double left=273.+step(226,248,n)*6.;
  double scale=(W-left)/W;
  for(int x=0;x<W;x++)for(int y=0;y<H;y++)im.set(x,y,source.at(left+x*scale,92.+y*scale+step(226,239,n)*46.));
 }
}

int main(int argc,char**argv){
 const string part=argc>1?argv[1]:"";
 if(part=="intro"){
  auto a=load("intro.rgb",139);ofstream out("first.fx",ios::binary);
  for(int n=31;n<162;n++){F r=a[max(0,n-32)];if(n<=108)departure(a,n,r);else water(r,n);r.save(out);}
 }
 if(part=="unload"){
  auto a=load("release.rgb",43);ofstream out("release.fx",ios::binary);
  for(int i=0;i<43;i++){auto&r=a[i];unload(r,i+206);r.save(out);}
 }
 if(part=="boat"){
  auto d=load("boat.rgb",104),back=load("land.rgb",60);
  ofstream out("next.fx",ios::binary);for(int n=344;n<446;n++){F r=d[n-344];if(n>=386)bridge(r,back[0],n);r.save(out);}
 }
}
