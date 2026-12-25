#pragma once
#include "floes.hpp"
// Night. The anchor points of the two fronts are the loads on the same
// girder that subsequently bends. Distances in metres, times in seconds.
namespace fracture {
inline float arrive(int side,float d){
    float t0=side<0?freeze:flow;
    float u=(sqrtf(.4096f+1.44f*sat(1.f-d/head))-.64f)/.72f;
    return blend(t0,contact,u);
}
inline F3 seat(int side,float d){
    return pipeCenter+xAxis*(d*side);
}
inline void crust(Mesh &m,float t,int side){
    if(t<freeze || t>54.f || (side>0 && t<flow))return;
    const bool cold=side<0;
    // Frost's axial cracks sprint ahead of the denser mantle on the pipe.
    // Liquid runs back behind the hot nose and forms detached drips on the sill.
    for(int i=0;i<290;i++){
        int k=i*211+77133+side;
        float d=(i+fr(k+3))*head/290;
        float a=t-arrive(side,d);
        float radius=fr(k+79);
        float length=fr(k+872);
        float v=ease(-.08f+.12f*fs(k+17),.19f+.16f*fr(k+48),a);
        if(v<.01f)continue;
        float scorch=ease(47.74f,49.19f,t)*ease(70,0,d);
        float sign=fr(k+22)>.45f?1.f:-1.f;
        F3 p=seat(side,d)+zAxis*(sign*(12.f+5.5f*fr(k+276)));
        if(cold){
            bool pendant=(k%5<=1);
            F3 n=unit((pendant?-1.f:1.f)*yAxis*(.46f+.24f*fr(k+284))
                      -side*xAxis*(-.16f+.9f*fr(k+66))+zAxis*(-.14f+.77f*fr(k+106))*sign);
            float reach=(7.2f+6.8f*length+22.f*length*length*length);
            n=unit(n+yAxis*(pendant?-.82f:.24f));
            float m0=fr(k+177);
            p.y+=pendant?-9.f:2.f;
            float crack=ease(48.34f+.012f*d,49.32f+.012f*d,t);
            float size=v*(.87f+.19f*cosf(.17f*d))*(1.f-.32f*scorch)*(1.f-.72f*crack*fr(k+55));
            shard(m,p,p+n*(size*reach),(.86f+3.68f*radius*radius)*size,Glacier,k,.97f+1.41f*m0,6,.73f);
            if(i%3==1)shard(m,p,p+(n+zAxis*.28f)*reach*size*.78f,1.3f*size,Glacier,k+6,1.72f,4,.88f);
        }else{
            float heat=(.44f+.48f*expf(-max(0.f,a)*1.21f))*(1.f-.41f*scorch);
            float spill=fr(k+55);
            float w=(1.46f+2.62f*radius)*v;
            p.y+=1.7f+2.23f*fs(k+58);
            m.rock(p,F3{2.1f,1.34f,1.16f}*w,Magma,k,.86f*heat,3,7);
            if(spill>.59f){
                p.z+=sign*3.07f;
                float down=min(1.f,.16f+.713f*max(0.f,a)*max(0.f,a));
                float retreat=1.f-(.52f+.23f*fr(k))*ease(.83f+spill,3.2f+.27f*spill,a);
                down*=retreat*(.81f+.13f*sinf(3.712f*t+twopi*radius));
                float g=(10.f+31.f*length*length*length)*v*down;
                F3 tail=p-yAxis*g;
                tail.x+=side*(.126f*g);
                F3 elbow=blend(p,tail,.49f)+F3{w*.16f,0,sign*w*.42f};
                m.sweep(p,elbow,w*.64f,w*.29f,Magma,7,.843f*heat);
                m.sweep(elbow,tail,w*.29f,max(.032f,w*.091f),Magma,6,1.04f*heat);
                // Separate droplets move ballistically even after the bulk crust has cooled.
                if(a>.43f && a<4.6f)for(int bead=0;bead<3;bead++) {
                    float life=1.92f;
                    float phase=(a-.43f)/life-fr(k+bead+888);
                    if(phase<0.f)continue;
                    float tau=life*(phase-floorf(phase));
                    float bulb=w*(.048f+.084f*fr(k+49+bead))*ease(life,1.01f,tau)*ease(0,.08f,tau);
                    if(bulb<.018f)continue;
                    F3 pos=tail+F3{.54f*fs(k+bead+200), -8.36f-7.94f*tau,sign*1.89f}*tau;
                    m.rock(pos,F3{1.,1.29f+1.91f*tau,1.}*bulb,Magma,k+bead,.96f,2,5);
                }
                m.rock(tail,F3{.17f,.34f,.17f}*w,Magma,k+537,1.27f*heat,3,5);
            }
        }
    }
    // The fronts build up at the joint instead of passing through each other.
    float d=approach(side,t);
    float energy=ease(199,139,d)*ease(49.7f,48.56f,t);
    if(energy<.003f)return;
    for (int j=0;j<66;j++){
        int k=44961+j*113+side;
        float a=fr(k+52);
        float back=43.f*a*a;
        if(d+back>204.f)continue;
        float z=fs(k+141)*17.f;
        F3 p=seat(side,d+back)+F3{0,4.1f+.17f*fabsf(z),z};
        float front=.43f+.57f*ease(42.,0.,back);
        float lift=(14.7f+26.6f*fr(k+4))*front*energy;
        float efflux=cold?1.f-.29f*ease(48.52f,48.79f,t):.95f+.21f*sinf(t*6.71f+6.28f*fr(k+82));
        lift*=efflux;
        float r=(2.31f+4.93f*fr(k+525))*energy;
        if(cold){
            F3 to=p+yAxis*lift+F3{lift*(.295f+.363f*fr(k+77)),0,fs(k+9)*lift*.412f};
            shard(m,p,to,r*.737f,Glacier,k,2.42f,6,.66f);
        }else{
            p.y+=.203f*lift;
            float dist=max(.03f,fr(k+714));
            m.rock(p,F3{1.8,1.21,1.02}*r,Core,k,.67f+.19f*dist,4,8);
            F3 crest=p+lift*F3{-.34f,.52f+.254f*fs(k+84),.16f*fs(k+531)};
            m.sweep(p,crest,r*.81f,.041f,Magma,7,.67f+.17f*fr(k+28));
            m.rock(crest,F3{.14f,.252f,.138f}*r,Magma,k+170,.91,2,6);
            if(j%3==0)m.rock(p+F3{.1f,.58f,.57f}*r,F3{.62f,.82f,.78f}*r,Coal,k+201,.54,3,6);
        }
    }
}
// Glass breaks loose near the crown, leaves the deck and tumbles against the hot bank.
// Unlike the remaining icicles, it no longer inherits the deck's fall or rotation.
inline void shatter(Mesh &m,float t){
    if(t<47.61f || t>51.74f)return;
    for(int j=0;j<194;++j){
        int k=j*127+340987;
        bool initial=(j%3)==0;
        float u=t-(initial?47.632f:48.603f)-fr(k+773)*(initial?.194f:.419f);
        float age=1.213f+1.479f*fr(k+17);
        if(u<0 || u>=age)continue;
        float heat=fr(k+209);
        bool ice=heat>.31f;
        float s=ice?-1.f:1.f;
        F3 p0=pipeCenter+F3{s*(6.f+fr(k+713)*16.f),13.1f+fr(k+51)*13.f,14.f*fs(k+88)};
        float speed=32.f+fr(k+245)*68.f;
        F3 v=unit(F3{(initial?1.f:.86f)*fs(k+111)-.38f,.89f*fs(k+513)+.526f,
                    .93f*fs(k+249)+.21f})*speed;
        if(!initial && j%7==4)v.x=-83.f-21.f*fr(k+572);
        F3 p=p0+v*u-yAxis*(u*u*30.57f);
        if(p.y<.13f)continue;
        F3 axis=turn(sphere(k-306),sphere(k+302),u*(4.13f+9.8f*fr(k)));
        float size=(.19f+1.67f*sq(fr(k+63)))*ease(0,.087,u)*ease(age,age*.64f,u);
        if(size<.036f)continue;
        if(ice){
            shard(m,p-axis*size*2.07f,p+axis*size*2.71f,size,Glacier,k,1.41f,4,.753f);
        }else{
            size_t before=m.checkpoint();
            m.rock(p,F3{1.481f,1.14f,.746f}*size,(j%2)?Magma:Coal,k,1.08f-.67f*sat(u/age),3,6);
            m.warp(before,p,axis,3.751f*u);
        }
    }
}
} // namespace fracture
