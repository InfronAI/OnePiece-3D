#pragma once
#include "mesh.hpp"
// Trigonal glacier splinters with a broad buried heel and an asymmetric bevel.
inline void shard(Mesh &m,F3 heel,F3 crown,float radius,unsigned material,int seed,float light=1.f,int order=5,float depth=1.f){
    float len0=len(crown-heel);
    if (len0<.0008f || radius<.00003f)return;
    F3 n=unit(crown-heel);
    if((order&1)!=0)++order;
    auto code=[&](int u,int v){return unsigned(material)|((u&255u)<<8)|((v&255u)<<16)|((hash32(seed)&255u)<<24);};
    F3 side=turn(unit(cross(n,fabsf(n.y)>.88f?xAxis:yAxis)),n,fr(seed+603)*twopi);
    F3 w=cross(n,side);
    unsigned first=m.vertices.size();
    float slant=.16f+.34f*fr(57+seed);
    float yaw=twopi*fr(87+seed);
    for(int j=0;j<3;j++){
        for(int k=0;k<order;k++){
            int index=seed*113+k*39;
            float a=twopi*(k+.04f*fs(index))/order;
            F3 u=side*cosf(a)+w*(depth*sinf(a));
            float t=j==0?0.f:(j==1?.18f+.23f*fr(index+17):.99f-slant*(.57f+.41f*cosf(a+yaw)));
            F3 pt=blend(heel,crown,t);
            float s=(1.f+.186f*fs(index+247))*(j==0?1.06f:(j==1?.91f:.396f+fr(index-134)*.13f));
            float h=light*(j==0?.546f:(j==1?.81f:1.f))*(.9f+.19f*fr(index+17));
            m.point(pt+u*radius*s,unit(u+n*(t*.48f)),code(k%2==0?0:255,int(t*255.f)),h);
            if(j>0){
                unsigned i=first+(j-1)*order+k;
                unsigned v=first+(j-1)*order+(k+1)%order;
                m.quad(i,v,v+order,i+order);
            }
        }
    }
    unsigned last=m.point(crown,n,code(128,255),light*1.236f);
    for(int i=0;i<order;i++)m.tri(first+2*order+i,first+2*order+(i+1)%order,last);
}
inline void glaze(Mesh &m,float t){
    if(t<8.03f)return;
    float melt=ease(54.19,56.58,t);
    float shell=ease(8.02,8.81,t);
    for(int j=0;j<111;j++){
        int seed=14781+j;
        float a=twopi*fr(seed+9);
        float phase=.37f*fs(seed);
        F3 r=compass(a);
        F3 near=pier+yAxis*.836f;
        float h=fr(seed+98);
        float length=.070f+.367f*h*h;
        float u=ease(8.18f+phase,8.56f+phase,t)*(1.f-.52f*melt);
        if(u<.021f)continue;
        F3 p=near+r*(.092f+fr(seed+91)*.346f)-yAxis*.026f;
        F3 dir=unit(yAxis*(.42f+.49f*fr(seed+223))+r*(.42f+.57f*fr(seed+192))-xAxis*.27f);
        shard(m,p,p+dir*(length*u),(.023f+.067f*fr(seed+88))*u,Rime,seed,1.12f,6,.73f);
    }
    for(int j=0;j<64;j++){
        int seed=43039+j;
        float a=twopi*j/64.f+.019f*fs(seed);
        F3 r=compass(a);
        float h=fr(seed+771);
        float u=ease(8.25f+h*.26f,8.91f+h*.41f,t);
        u*=1.f-melt;
        if(u<.002f)continue;
        F3 root=pier+r*.475f+yAxis*.811f;
        F3 aim=root+(r*.14f-yAxis)*(.075f+.59f*h*h)*u;
        shard(m,root,aim,(.015f+fr(seed+88)*.027f)*u,Rime,seed,1.1f,5);
    }
    if(shell>.002){
        m.ball(pier+yAxis*.853f,F3{.512f,.108f,.511f}*shell,Glacier,5,33,.9f);
        m.torus(pier+yAxis*.181f,.376f,.061f*shell,Rime,47,7,.93f);
    }
    for(int j=0;j<286;j++){
        int seed=9114+j;
        float length=.304f+2.41f*powf(fr(seed),2.f);
        float a=twopi*fr(seed+13);
        F3 x=compass(a);
        float u=ease(8.39+.428f*length,8.58f+.562f*length,t);
        u*=1.f-melt*(.59f+.4f*fr(seed+9667));
        if(u<.02f)continue;
        F3 p=pier+length*x-yAxis*.017f;
        float h=(.029f+.289f*powf(fr(seed+73),4.f))*u;
        h*=.94f-.72f*ease(.5,1.41,length);
        shard(m,p,p+(yAxis*.81f+x)*h,h*(.34f+.72f*fr(seed+543)),Crystal,seed,.96f,5,.68f);
    }
    // A frozen runnel meets the chain and travels along the concrete joints.
    for(int j=0;j<28;j++){
        int seed=j+42142;
        float u=ease(8.48f+fs(seed)*.27f,10.12f+fs(seed)*.15f,t);
        if(u<.014f)continue;
        float a=twopi*j/28.f;
        F3 p=pier+compass(a)*.414f;
        std::vector<F3> pts={p};
        for(int k=1;k<=9;k++){
            p+=compass(a+.391f*fs(seed*31+k))*(.16f+.19f*fr(seed+43))*u;
            pts.push_back(p);
        }
        m.pipe(pts,(.004f+.018f*fr(seed+297))*u,Rime,5,1.07f);
    }
}
inline void needles(Mesh &m,float t){
    if(t<9.54f)return;
    // The shelf buckles outward from the old pier.
    float radius=344.f*ease(9.46,13.76,t)+386.f*ease(13.36,17.3,t);
    for(int j=0;j<402;j++){
        int seed=9414+j;
        float a=twopi*fr(seed+14),r=8.2f+341.f*powf(fr(seed+991),1.7f);
        F3 u=compass(a);
        F3 p=pier+u*r;
        p.y=-1.f;
        if(p.x>12.f||p.z>1146.f+95.f*fr(seed+31))continue;
        float c=ease(r-5.f,r+43.f,radius);
        if(c<.002f)continue;
        float scale=min(1.f,r/47.f);
        float h=(6.2f+22*powf(fr(seed),3.f))*scale*c;
        if(p.z>1095 && p.x>-172) h*=.27f;
        shard(m,p,p+(yAxis*.97f+u*.63f)*h,(2.3f+4.82f*fr(seed+83))*c*scale,Spear,seed,.84f,5,.75f);
    }
}
inline void ridgeline(Mesh &m,float t){
    if(t<13.44)return;
    for(int j=0;j<1271;++j){
        int seed=15135+j;
        float r=.52f+.44f*fr(seed+42);
        float a=piF*.5f+(.069f+.87f*fr(seed+24))*piF;
        F3 foot=F3{1250,0,1008}*compass(a)*r;
        if(foot.x>-272.f||foot.z>808.f)continue;
        float start=13.42f+len(pier-foot)/68.4f;
        float amount=ease(min(32.47f,start),min(35.6f,start+2.18f),t);
        if(amount<.015f)continue;
        foot.y=15.f+33.f*fr(seed+9202);
        float swell=1.f-ease(-433,-341,foot.x);
        float h=(72.f+166.f*powf(fr(seed+103),3.4f))*(.39f+.74f*swell)*amount;
        F3 dir=unit(yAxis*(.87f+.08f*fs(seed+1))+xAxis*(.25f+.23f*fs(seed+7))+zAxis*(.16f+.38f*fs(seed+31)));
        F3 aim=foot+dir*h;
        float base=(8.f+42.f*powf(fr(seed+392),.76f))*amount;
        shard(m,foot,aim,base,Spear,seed,.87f,5,.665f);
    }
}
// A crest erupts into a row of cooling fins, then shears off into the new strait.
inline void seawall(Mesh &m,float t){
    if(t<32.19f)return;
    for(int j=0;j<462;j++){
        int seed=60931+j;
        float z=-563.f+1281.f*fr(seed+32);
        float u=fr(seed+631),k=fr(seed+22);
        float x=channel(z)-68.f-72.f*u;
        F3 p=F3{x,-9.f,z};
        float t0=32.91f+(479.f-z)/365.f+fs(seed+43)*.199f;
        float g=ease(t0,t0+.771f+.24f*k,t);
        if(g<.001f)continue;
        float top=(63.f+162.f*powf(fr(seed+337),1.867f))*(.71f+.31f*u);
        float crumble=(.23f+.61f*k)*ease(36.08+u*1.39f,37.75f+u*1.13f,t);
        float sway=ease(t0+.31f,t0+1.06f,t);
        float ang=fs(seed+2)*.18f;
        F3 dir=unit(yAxis+xAxis*(.18f+ang-.3f*sway-.27f*crumble)+zAxis*(.03f+fs(seed+91)*.19f));
        float amount=g*(1.f-crumble);
        if(z>510)amount*=.79f;
        if(fabs(z-174.f)<96.f)amount*=.47f;
        F3 head=p+dir*top*amount;
        float wide=10.f+26.f*fr(seed+17);
        shard(m,p,head,wide*g,Glacier,seed,.97f,5,.46f);
        shard(m,p+zAxis*8.f,p+(head-p)*.72f+15.f*xAxis,wide*g*.61f,Spear,seed+55,.89f,6,.61f);
    }
}
inline void winter(Mesh &m,const Frame &f){
    float t=f.eye.w;
    int cut=(int)f.lens.y;
    if(cut==1||cut==15)glaze(m,t);
    needles(m,t);ridgeline(m,t);seawall(m,t);
}
