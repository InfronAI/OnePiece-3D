// A soft pass for steam, smoke, incandescent gas, sea spray and distant mist.
// The quads use world-space positions and the opaque depth buffer. Size and
// movement are measured in world units, including for very close inserts.
enum Veil { CLOUD,SOOT,SPRAY,GAS,GLOW,HAZE };
struct Vapour {Q center,style,wind;};
std::vector<Vapour> veils;
void haze(V p,float r,float ratio,float angle,Veil type,float opacity,float seed,float heat=0){
    if(clay||r<.001f||opacity<.001f||dot(look,p-eye)<.054f)return;
    veils.push_back({vec(p,r),Q{float(type),ratio,angle,min(1.f,opacity)},Q{seed,heat,dot(look,p-eye),0}});
}
void mist(V p,float radius,float height,int seed,bool smoke=false,int count=35){
    if(height<.001f)return;
    for(int i=seed;i<seed+count;i++){
        float u=frac(rnd(i)+t*(.29f+.43f*rnd(i*17)));
        V q=randomVec(i+715);
        float w=(.112f+.26f*rnd(i*43))*(.76f+.39f*u)*height;
        V a=p+V{radius*q.x,height*u*(.78f+.26f*q.y),q.z*radius*.41f};
        a.x+=sin(t*2+q.y)*w*.44f+height*u*u*.24f;
        float fade=ease(0,.13f,u)*(1-ease(.57f,1,u));
        if(clay&&fade>.23f&&i%4==0)gem(a,{w,w*1.23f,w},rgb(0xbcd5ea),STEAM,6,4);
        haze(a,w*1.34f,1.11f+.28f*q.x,q.y+u,smoke?SOOT:CLOUD,fade*.86f,i,smoke?.54f*(1-u):0);
    }
}
void vaporTrail(V p,V tail,float r,int seed,float intensity=1.f){
    V d=norm(tail-p),s=sideOf(d,Y);
    V rise=cross(s,d);
    for(int i=0;i<24;i++){
        int k=seed+i*93;
        float life=frac(rnd(k)+t*(1.13f+.53f*rnd(k+39)));
        float a=(i*2.399f+.45f*sin(life*4));
        V radial=s*cos(a)+rise*sin(a);
        V v=mix(p,tail,life*.83f)+radial*r*(.66f+.24f*sin(a*5)+.36f*life*life);
        float radius=r*(.36f+.47f*rnd(k+36))*(1-life*.67f);
        float alpha=sin(kPi*life)*intensity;
        haze(v,radius,1.11f,a,GAS,.97f*alpha,k,.57f+.26f*cos(a));
        if(i%4==1)haze(v+rise*radius*.23f,1.51f*radius,.86f,a,SOOT,.54f*alpha,k+56,.63f);
    }
    haze(p-look*(.52f*r),r*2.7f,.92f,0,GLOW,.23f*intensity,seed,1);
}
