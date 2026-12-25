#pragma once
#include "floes.hpp"
#include "refinery.hpp"
// All paths in this file are evaluated from shot time, without history or a particle cache.
inline float arc(float start,float stop,float t){return (t-start)/(stop-start);}
inline F3 flight(F3 a,F3 b,float u,float rise){return blend(a,b,u)+yAxis*(rise*4.f*u*(1.f-u));}
inline float startBomb(int j){
    return j==0?22.16f:22.19f+.87f*fr(j+4516);
}
inline float stopBomb(int j){
    if(j==0)return 27.23;
    if(j==1)return 28.35;
    return 27.51f+fr(76094+j)*2.7f;
}
inline F3 origin(int j){
    if(j==0)return F3{734,329,-384};
    if(j%5==1)return F3{872,244,-73};
    return F3{734,331,-384}+compass(j*3.751f)*28.f*fr(6734+j);
}
inline F3 impact(int j){
    if(j==0)return hitA;
    if(j==1)return F3{63,51,264};
    return F3{-172.f+588.f*fr(884+j),55.f,-441.f+1116.f*fr(552+j)};
}
inline float roundSize(int j){
    return (j==0?17.76f:(j==1?12.85f:2.82f+8.89f*powf(fr(81239+j),2.f)));
}
inline F3 route(int j,float t){
    float v=arc(startBomb(j),stopBomb(j),t);
    return flight(origin(j),impact(j),v,j?208.f+fr(712+j)*292.f:250.75f);
}
inline void splatter(Mesh &m,F3 vent,float time,float height,float span,int seed,int count,float width,float gravity=15.1f){
    if(time<=0)return;
    float life=sqrtf(8.f*height/gravity);
    for (int i=0;i<count;i++){
        int index=i+seed;
        float off=fr(index+238);
        float s=time/life-off;
        if(s<0)continue;
        int k=(int)floorf(s);
        index+=k*871;
        float t=s-k;
        float scale=.13f+.87f*fr(index+143);
        float size=width*(.27f+.73f*fr(index+679))*sqrtf(scale);
        F3 dir=compass(fr(index-99)*twopi);
        F3 offset=dir*(fr(index+7)*span);
        F3 p=vent+offset*t+4*t*(1.f-t)*scale*height*yAxis;
        p.y-=t*len(offset)*.59f;
        float hot=.92f*ease(1.09,.04,t)+.36f;
        F3 velocity=unit(offset+yAxis*(4*height*scale*(1-2*t)));
        shard(m,p-velocity*size*3.f,p+velocity*size*1.1f,size,Magma,index,hot,4);
    }
}
inline void bombs(Mesh &m,float t){
    if(t<22.05f||t>=30.5f)return;
    for(int j=0;j<26;j++){
        float a=startBomb(j),b=stopBomb(j);
        if(t<a||t>b+.097f)continue;
        F3 center=route(j,t);
        float radius=roundSize(j);
        F3 speed=unit(route(j,t+.02f)-route(j,t-.02f));
        size_t at=m.checkpoint();
        m.rock(center,F3{1.07,.93,.92}*radius,Core,6417+j*3,.98,5,11);
        // Cooling basalt fragments form the broken, rotating outer crust.
        int shell=j==0?47:12;
        for(int k=0;k<shell;k++){
            int seed=j*517+k+3417;
            F3 u=sphere(seed);
            float sz=.1f+.31f*fr(seed+551);
            F3 p=center+radius*u*(.938f+.19f*fr(seed+428));
            m.rock(p,F3{.88f,.98f,1.22f}*radius*sz,Basalt,seed,.36f+.47f*fr(seed+12),3,6);
        }
        m.warp(at,center,unit(F3{.62,.23,-.73}),t*2.45f+j*.82f);
        F3 stalk=center-speed*radius*.4f;
        for(int k=0;k<17;k++){
            float size=radius*(.47f+.55f*fr(j*141+k));
            F3 p=stalk+sphere(k+j*446)*radius*.62;
            float past=(.18f+.34f*fr(k+89))*size/radius;
            F3 q=route(j,max(a,t-past));
            if(len(q-p)>1.6*size)shard(m,p,q+sphere(k+73)*.53f*radius,.54f*size,Fire,j+k,.945f,4);
        }
        int sparks=(j==0)?170:17;
        for(int k=0;k<sparks;k++){
            int seed=k*31+j+5716;
            float delay=fmodf(t*1.78f+fr(seed+373),1.f);
            F3 p=route(j,t-delay*.508f)+sphere(seed)*radius*(.54f+delay*1.71f);
            float h=radius*(.026f+fr(seed*481+716)*.104f)*(1.f-delay);
            m.rock(p,F3{1.f,.71f,1.f}*h,k%3?Magma:Coal,seed,1.f-delay*.54f,2,4);
        }
    }
}
inline void cooling(Mesh &m,float t){
    F3 o={-54.f,91.1f,351.f};
    size_t bottom=m.checkpoint();
    for(int s:{-1,1}) {
        F3 corner=o+xAxis*(s*151.f);
        fin(m,corner,corner-yAxis*65.f,5.92f,Zinc);
        m.ball(corner,F3{6.5f,6.5f,6.5f},Zinc,7,18);
        size_t at=m.checkpoint();
        F3 head=o+xAxis*s*(.76f+ease(19.11f,19.71f,t)*8.5f);
        fin(m,corner,head,5.63f,s>0?Zinc:Salt,1);
        m.tube(head,head-xAxis*s*.14f,4.97f,Cellar,25);
        m.ring(head,zAxis,yAxis,6.12f,.38f,Rust,28,7);
        for(int j=0;j<14;j++) {
            float d=j*twopi/14;
            F3 n=yAxis*cosf(d)+zAxis*sinf(d);
            F3 p=head+n*5.78f;
            m.tube(p,p-xAxis*s*1.49f,.24,Iron,7);
            if(t>19.22f && s==-1){
                shard(m,p,p+n*(1.4f+fr(j)*2.9f)+yAxis*fr(j+1)*1.65f,1.09f,Crystal,11176+j,.94);
            }
        }
        float separate=ease(19.12,19.8,t);
        float fall=ease(26.8,30.08,t);
        float angle=separate*(s>0?.061f:-.068f)+.532f*fall*s;
        m.warp(at,corner,zAxis,angle);
        for(int j=0;j<3;j++) {
            F3 st=corner-s*xAxis*(25.f+48.f*j);
            if(j>0)st.y-=111*ease(26.94,28.27,t);
            for(int k:{-1,1}) {
                m.box(st+zAxis*k*6.19f-yAxis*25,F3{1.13f,54.f,1.42f},Iron);
                m.beam(st+zAxis*k*6.19f-yAxis*19,st-zAxis*k*6.19f-yAxis*39,1.12,1.19,Rust);
            }
            m.box(st-yAxis*6.81f,F3{5.26f,1.8f,17.f},Rust);
        }
    }
    float buckle=ease(32.32f,36.09f,t);
    m.warp(bottom,o,zAxis,-.059f*buckle,-yAxis*(137.f*buckle));
    if(t<17.8 || t>=31.4)return;
    for(int j=0;j<153;j++){
        int seed=j+3414;
        float a=twopi*fr(seed+229);
        F3 n=yAxis*cosf(a)+zAxis*sinf(a);
        float u=ease(17.89+1.1*fr(seed+743),19.11+fr(seed+386)*.86,t);
        F3 p=o+n*5.34f-xAxis*(21.57f*fr(seed+99)+ease(19.,19.76,t)*9.3f);
        p.y-=ease(26.,29.78,t)*81.f+ease(30.f,31.4f,t)*45.f;
        F3 uv=unit(n+F3{.59f,.38f,.0f}+.35f*sphere(seed));
        shard(m,p,p+uv*(1.68f+fr(seed+73)*5.38f)*u,2.36f*u,Crystal,seed,.89f,5);
    }
    if(t<19.17||t>=22.)return;
    float strength=ease(19.16,19.49,t);
    for(int i=0;i<398;i++){
        int seed=4617+i;
        float v=fmodf((t-19.12f)*(.747f+fr(seed+166)*.42f)+fr(seed+96),1.f);
        float d=fr(seed+523)*1.36f;
        F3 dir=unit(F3{.37f+.4f*fs(seed),1.28f+d,.49f+.89f*fs(seed+242)});
        F3 start=o+F3{-.27f,1.4f,.12f}+sphere(seed+13)*3.46f;
        F3 now=start+dir*v*strength*(21.f+d*28.f)-yAxis*sq(v)*44.f;
        float radius=(1.f-v)*(.18f+1.28f*fr(seed+416))*strength;
        if(radius>.02)m.rock(now,F3{.96f,1.45f,.916f}*radius,Waterfall,seed,.85f+fr(seed)*.3f,2,5);
    }
}
inline void debris(Mesh &m,float t,F3 origin,float at,float speed,float life,int count,int seed,float size,unsigned tag,float accel=11.7f){
    if(t<at||t>at+life+.3f)return;
    for(int i=0;i<count;i++){
        int k=i+seed;
        float age=t-at-.242f*fr(k+726);
        if(age<0.f||age>life)continue;
        F3 dir=sphere(k*37);
        dir.y=fabsf(dir.y)*.81f+.37f;
        float travel=speed*age*(.294f+.715f*fr(k+374));
        F3 p=origin+dir*travel-yAxis*(.5f*age*age*accel);
        float r=size*(.067f+.933f*powf(fr(k+143),2.9f))*ease(life,life*.84f,age);
        if(r<.001)continue;
        size_t layer=m.checkpoint();
        if(tag==Glacier)shard(m,p-dir*r,p+dir*r*2.4f,.61f*r,tag,k,.97,5);
        else m.rock(p,F3{r*.841f,r,r*1.56f},(i%7==0&&tag==Coal)?Magma:tag,k,.47f+fr(k)*.42f,2,5);
        m.warp(layer,p,sphere(seed*k),age*(1.3f+fr(k+31)*4.7f));
    }
}
inline void rim(Mesh &m,const Frame &f){
    float t=f.eye.w;
    if(t<21.9f)return;
    float active=t<30?1.f:.36f;
    F3 a=origin(0),b=origin(1);
    splatter(m,a,t-21.94f,176*active,208,64361,228,3.2,68);
    splatter(m,b,t-22.38f,116*active,129,3451,174,2.3,52);
    splatter(m,F3{584,159,266},t-27.4f,72*active,108,9524,145,1.97,33);
    bombs(m,t);
    debris(m,t,hitA,27.215f,119.f,3.76f,448,6921,9.13f,Coal,72.f);
    debris(m,t,impact(1),28.35f,81.f,3.54f,199,3605,6.2f,Coal,56.f);
    debris(m,t,pipeCenter,49.47f,61.32f,3.7f,226,7191,3.5f,Iron,43.);
    debris(m,t,F3{-51,78,231},36.12f,114.f,3.77f,300,235,9.72f,Glacier,77.);
    debris(m,t,stackBase+75*yAxis,59.23f,21.f,4.49f,203,5431,1.88f,Cement,18.);
    debris(m,t,F3{40,73,-61},62.02f,42.f,3.17f,289,213,3.67f,Cement,33.);
}
