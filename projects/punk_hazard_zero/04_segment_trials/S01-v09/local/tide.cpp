#define main unusedmain
#include "weave.cpp"
#undef main
void clearline(int n){
 const double m=-.093+.00030*n;
 for(int x=203;x<587;x++){
  double cy=(n<5?289.35:289.98)+m*x;
  int l=floor(cy-5.4),r=ceil(cy+5.4);
  for(int y=l+1;y<r;y++){
   double t=(y-l)*1./(r-l);
   auto a=src[l][x],b=src[r][x];
   double k=sat(5.5-abs(y-cy));
   paint(x,y,a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1]),a[2]+t*(b[2]-a[2]),k);
  }
 }
}
double pr(int x){
 unsigned int u=unsigned(x)*0x239387a9U+7687;
 u=(u^(u>>13))*0x5bd1e995U;
 return (u^(u>>11))%50000/50000.;
}
double rnd(double x){
 int i=floor(x);double t=x-i;
 return pr(i)+(pr(i+1)-pr(i))*t*t*(3-2*t);
}
double crest(double x,double t){
 double v=x-1.7*t;
 return -97.+7.65*t-.114*x+23*sin(v*.012+t*.052)+12*sin(v*.03+.3)+4.*sin(.114*v-t*.09)
       +14*rnd(.06*v+.16*t)+7*rnd(.18*v-.06*t)+3*rnd(.63*v+.011*t);
}
void swell(int n){
 // Incoming swell. Original cel pixels containing the hat, skin, sleeve or line have priority.
 double t=n;
 for(int x=0;x<800;x++){
  double y0=crest(x,t),var=rnd(x*.044-t*.07);
  for(int y=0;y<195;y++){
   auto c=src[y][x];double R=c[0],G=c[1],B=c[2];
   if((x>490&&y>53&&(R<34||B<100))||x>709||B-G<22||G-R<25||R>129||B<94)continue;
   double mask=sat((G-R-23)/17.)*sat((B-G-20)/10.)*sat((195.-y)/24.)*sat((666.-x)/150.);
   if(mask<.01)continue;
   double d=y-y0;
   double v=x-.27*y-1.9*t;
   double k=sat(.67+(d/150.));
   double layer=8+11*var+6*rnd(v*.103)+11*sin(v*.012)+6*sin(v*.032+t*.21);
   double lower=layer+10+8*rnd(v*.08)+6*sin(v*.016+.08*t);
   double a=sat((y0-y+9)/15.0)*sat(1.-(y0-y)/124.);
   double tip=sin(.046*v-y*.046+.8*sin(v*.104))+sin(v*.022-y*.014);
   double z=sin(.042*v-.037*y+.33)+.32*sin(v*.08-y*.028);
   double c1=sat((tip-1.35)*2.8);
   double c2=sat((z-1.02)*3.2);
   double shine=sat((d+72)/100.)*(.24+.56*c1+.24*c2);
   paint(x,y,42+shine*130,117+shine*96,175+shine*66,.8*mask*a);
   double light=18*rnd(.032*v+t*.23)+4*sin(y*.8);
   double streak=abs(sin(v*.028+t*.07)+.5*sin(v*.058-.9)+.22*sin(v*.14));
   double b=sat(.85-abs(d-15-streak*26)/13.);
   double l=1+sin(.017*v-.03*y);
   double r1=R*.48+12+light*.84+b*45;
   double g1=G*.68+3+light*1.1+b*66;
   double b1=B*.71+14+light*.91+b*61;
   double ch=sat(1-d/95.)*sat((d+4)/15.);
   double lip=sat(min(d+1.,layer-d)),foam=sat(min(d+1.,lower-d));
   double bubbles=rnd(floor(x*.23)*7+floor((y-t*2)*.22))+rnd((x*.2)+.04*y+2.3*t);
   double spray=d<1&&d>-35 ?sat((35+d)/25.)*sat((bubbles-1.4)*6.):0;
   paint(x,y, r1,g1,b1,.84*ch*mask);
   paint(x,y,113+12*l,163+8*l,205+7*l,.83*mask*foam);
   paint(x,y,222,238,252,mask*max(.88*lip,.95*spray));
  }
 }
}
int main(int argc,char**argv){
 int i=0;
 while(fread(src,1,sizeof(src),stdin)==sizeof(src)){
  memcpy(im,src,sizeof(src));
  if(atoi(argv[1])==1)clearline(i);else swell(i);
  if(fwrite(im,1,sizeof(im),stdout)!=sizeof(im))return 2;
  i++;
 }
 return 0;
}
