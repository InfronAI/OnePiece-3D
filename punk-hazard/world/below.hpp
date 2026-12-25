#pragma once
#include "quay.hpp"
// A 3.6 metre bight, viewed below the floe. The bend spans exactly five link
// pitches. The last link inside the wall remains fixed during the pressure pulse.
namespace below {
constexpr float pitch=.3657f,bend=5.f*pitch/piF;
constexpr float crack=56.497f;
inline float onset(float j){return crack+(j-9.81f)*.0583f;}
inline F3 centre(float j,float t){
    float wave=ease(-7.f,2.f,j)*ease(10.f,3.f,j);
    float delay=max(0.f,t-crack-max(0.f,(9.7f-j)*.0131f));
    float kick=wave*.054f*sinf(delay*37)*expf(-7.19f*delay);
    if(j<0.f)return F3{.747f+j*pitch,.054f-.091f*j+.003f*j*j+kick,-bend+.058f*j};
    if(j>5.f)return F3{.747f-(j-5.f)*pitch,-.221f-.019f*(j-5.f)+kick,bend+.016f*(j-5.f)};
    float a=j*piF/5.f;
    return F3{.747f+bend*sinf(a),blend(.054f,-.221f,sstep(j*.2f))+kick,-bend*cosf(a)};
}
inline void forged(Mesh &m,float t){
    for(int j=-17;j<=17;++j){
        F3 p=centre(j,t);
        F3 axis=unit(centre(j+.048f,t)-centre(j-.048f,t));
        F3 across=unit(cross(yAxis,axis));
        float a=.47f+(j&1)*piF*.5f+.071f*sinf(j*.742f);
        F3 wide=across*cosf(a)+unit(cross(axis,across))*sinf(a);
        float intensity=ease(-.039f,.072f,t-onset(j))*ease(11.46f,9.79f,j);
        mooring(m,p,axis,wide,intensity,t,49|(unsigned(j+21)<<8),143+j);
    }
}
inline void fissure(Mesh &m,F3 start,F3 toward,float length,float r,int seed,int depth,float clock){
    if(clock<=0 || length<.002f)return;
    F3 a=start;
    const int n=8;
    for(int j=0;j<n;++j){
        int k=seed*13+j;
        float ph=ease(float(j)/n,float(j+1)/n,clock);
        if(ph<.0001f)return;
        F3 step=unit(toward+yAxis*.624f*fs(k+912)+zAxis*.653f*fs(k+9521));
        F3 b=a+step*(ph*length/n);
        if(b.z<.194f)return;
        float w0=r*(1.f-.83f*j/n);
        m.sweep(a,b,w0,w0*.89f,52,5,1.f-j*.041f,false);
        F3 slip=unit(cross(toward,xAxis))*w0;
        m.quad(a-slip,b-slip,b-slip*2.36f,a-slip*2.74f,53,.79f);
        m.quad(a+slip,b+slip,b+slip*3.47f,a+slip*2.2f,53,.95f);
        if(depth>0 && (j==2||j==5)){
            F3 fork=turn(toward,xAxis,(j==2?1.f:-1.f)*(.54f+.49f*fr(k+326)));
            fissure(m,b,fork,length*(.32f+.32f*fr(k+511)),r*.551f,k+5421,depth-1,
                (clock-float(j+1)/n)*1.64f);
        }
        a=b;
    }
}
inline void shelf(Mesh &m,float t){
    F3 origin=centre(10.f,0);
    // The exposed face is chamfered towards the approaching lens.
    F3 outward=unit(F3{1,.054,.557});
    F3 up=unit(cross(zAxis,outward)),along=unit(cross(outward,up));
    size_t first=m.checkpoint();
    m.brick(origin-outward*.41f+along*.478f,outward*.365f,up*2.31f,along*.986f,50,.42);
    for(int j=0;j<105;j++){
        int k=12173+j*517;
        F3 axis=unit(-outward+up*(.53f*fs(k+83))+along*(.42f*fs(k+7)));
        float a=twopi*fr(k+419);
        float r=.47f+1.12f*fr(k+93);
        F3 p=origin+(up*cosf(a)+along*sinf(a))*r-outward*(.21f+fs(k+482)*.12f);
        if(dot(p-origin,along)<-.52f)continue;
        shard(m,p+axis*.316f,p-axis*(.13f+.36f*fr(k+331)),.068f+.241f*fr(k+13),50,k,.9f,6,.64f);
    }
    int cols=40,rows=59;
    for(int j=0;j<rows;j++)for(int i=0;i<cols;i++){
        float v=(j-rows/2)*.049f,u=(i-11)*.049f;
        float dy=.012f*sinf(v*12.73f+u*2.29f)*cosf(u*9.298f)+.009f*fs(17931+i*38+j);
        F3 p=origin+v*up+u*along+outward*dy;
        if(i<3)p+=along*.101f*(1-i/3.f)*sinf(v*11.833f);
        auto id=m.point(p,outward,50,.94f);
        if(j>0 && i>0)m.quad(id-cols-1,id-cols,id,id-1);
    }
    for(int j=0;j<13;j++){
        int k=j*179+43518;
        float theta=twopi*(j+.29f*fs(k+117))/13.f;
        F3 dir=unit(up*cosf(theta)+along*sinf(theta));
        float clock=(t-crack-.024f*fr(k+148))/(.139f+.32f*fr(k+671));
        fissure(m,origin+outward*.021f,dir,.51f+.74f*fr(k+966),.0028f+.0042f*fr(k+811),k%1701,2,clock);
    }
    for(int j=0;j<111;j++){
        int k=j*27+94333;
        float tau=t-crack-.169f*fr(k+1);
        if(tau<0)continue;
        F3 v=sphere(k)+outward*1.34f;
        F3 p=origin+outward*.083f+v*(.081f+tau*(.61f+1.58f*fr(k+644)))+yAxis*.69f*tau*tau;
        F3 n=turn(sphere(k+119),sphere(k+1471),tau*4.17f);
        float radius=(.0043f+.021f*sq(fr(k+11)))*ease(.0,.044,tau);
        shard(m,p-n*radius,p+n*(3.7f*radius),radius,50,k,.92f,5,.54f);
    }
    // Hairline cracks remain in the face of the large submerged block.
    for(int j=0;j<448;++j){
        int k=113414+j*117;
        float d=.11f+.912f*fr(k+733);
        float a=twopi*fr(k+81);
        F3 p=origin+(along*cosf(a)+up*sinf(a))*d+outward*.018f;
        if(p.z<.22f)continue;
        float rad=.0015f+.0091f*sq(fr(k+745));
        m.ball(p,F3{.775f,1.14f,.85f}*rad,54,4,7,.65f);
    }
    m.warp(first,origin,yAxis,-.041f);
}
inline void eddies(Mesh &m,float t){
    float tide=t-55.5f;
    for(int j=0;j<2680;++j){
        int k=j*131+7704;
        bool wake=j<2050;
        float a=fr(k+61);
        float link=blend(-7.f,10.67f,a);
        float age=t-onset(link)-.39f*fr(k+613);
        if(wake && age<0.f)continue;
        float d=fr(k+649);
        float r=(wake?.0035f:.00188f)+(wake?.013f:.008f)*d*d*d;
        F3 p;
        if(wake){
            p=centre(link,t)+sphere(k+291)*.073f;
            p+=yAxis*age*(.38f+d*.69f+.34f*age);
            p+=F3{.14f*fs(k+73),0,.13f*fs(k+683)}*age;
            p.x+=.057f*age*sinf(13.39f*age+link);
            r*=ease(0,.062f,age)*(.82f+.37f*age);
        }else p=F3{1.91f*fs(k+742)+tide*.036f,1.33f*fs(k+38)+tide*.044f,2.43f*fs(k+641)-1.16f};
        if(p.y>.873f || r<.00052f)continue;
        m.ball(p,F3{1.f,.91f+.13f*fs(k+483),1.f}*r,51,4,7,wake?1.f:.68f);
    }
}
inline void build(Mesh &m,float t){
    forged(m,t);
    shelf(m,t);
    eddies(m,t);
    for(int j=0;j<239;++j){
        int k=j*847+34331;
        F3 p={4.64f*fs(k+71),1.138f+.29f*fr(k+433),2.07f*fs(k+893)-2.46f};
        F3 dir=unit(F3{fs(k+783)*.44f,-1.f,fs(k+146)*.55f});
        shard(m,p,p+dir*(.12f+.47f*sq(fr(k+68))),.047f+.19f*fr(k+61),50,k,1.21f,6,.8f);
    }
}
} // namespace below
