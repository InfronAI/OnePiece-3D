#include <metal_stdlib>
using namespace metal;
constant float PI=3.14159265359;
constant float TAU=6.28318530718;
constant float3 X=float3(1,0,0),Y=float3(0,1,0),Z=float3(0,0,1);
struct Frame {
    float4 eye,look,right,up;
    float4 sun,key,sky,haze;
    float4 state,film,shadow,lens;
    float4 nearSun,chart;
    float4 tremor,hit,bright,cutter;
    float4 surge;
};
struct Vertex {
    packed_float3 p;
    uint tag;
    packed_float3 n;
    float shade;
};
struct Puff {float4 pos,tint,axis;};
struct Canvas {float4 clip [[position]];float2 uv;};
struct World {
    float4 clip [[position]];
    float3 p,n;
    float shade;
    float3 data;
    uint tag [[flat]];
};
using Tex=texture2d<float>;
constexpr sampler loopS(coord::normalized,address::repeat,filter::linear);
constexpr sampler clampS(coord::normalized,address::clamp_to_edge,filter::linear);
constexpr sampler rawS(coord::normalized,address::clamp_to_edge,filter::nearest);
constexpr sampler wideS(coord::normalized,address::clamp_to_edge,filter::linear,mip_filter::linear);
inline float sq(float a){return a*a;}
inline float ramp(float a,float b,float x){return saturate((x-a)/(b-a));}
inline float sm(float a,float b,float x){float u=ramp(a,b,x);return u*u*(3.-2.*u);}
inline float3 safe(float3 a){return a*rsqrt(max(dot(a,a),.0000001));}
inline float2 perp(float2 p){return float2(p.y,-p.x);}
inline float2 spin(float2 p){return float2(.80*p.x+.60*p.y,.80*p.y-.60*p.x);}
inline float2 rot(float2 p,float a){return p*cos(a)-perp(p)*sin(a);}
inline float hash(float2 p){
    float3 p3=fract(p.xyx*float3(.1031,.103,.0973));
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
inline float2 cell(float2 p){float2 q=fract(p);return floor(p)+q*q*(3.-2.*q)+.5;}
inline float2 rand2(Tex r,float2 p){return r.sample(loopS,cell(p)*(1./512.),level(0)).rb;}
inline float ns(Tex r,float2 p){return r.sample(loopS,cell(p)*(1./512.),level(0)).r;}
inline float linearNoise(Tex r,float2 p){return r.sample(loopS,p*(1./512.),level(0)).b;}
inline float ns3(Tex r,float3 p){
    float3 u=fract(p);
    u=u*u*(3.-2.*u);
    float2 q=floor(p.xy)+u.xy+float2(37,17)*floor(p.z);
    float2 rg=r.sample(loopS,(q+.5)*(1./512.),level(0)).rg;
    return mix(rg.x,rg.y,u.z);
}
inline float cloudNoise(Tex r,float3 p){
    float a=.557*ns3(r,p);
    p=p.yzx*2.03+36.13;a+=.261*ns3(r,p);
    p=p.zxy*2.17-15;a+=.123*ns3(r,p);
    return a+.059*ns3(r,p*2.26);
}
inline float detail(Tex r,float2 p){
    float a=.561*ns(r,p);
    p=spin(p*2.09)+17.;a+=.26*ns(r,p);
    p=spin(p*2.03)+23.;a+=.124*ns(r,p);
    p=spin(p*2.23)-37.;return a+.055*ns(r,p);
}
inline float ridged(Tex r,float2 p){
    float a=0.,m=.506;
    for(int i=0;i<6;i++){
        float q=1.-abs(ns(r,p)*2.-1.);
        a+=m*q*q;
        p=spin(p)*2.07+7.21;
        m*=.501;
    }
    return a;
}
inline float2 shear(float2 p){return float2(p.x*.006+p.y*.001,p.y*.004-p.x*.00061);}
inline float seam(float z){return sin(z*.0072)*53.+32.*cos(z*.012)-14.;}
inline float2 terrainUV(constant Frame &f,float2 xz){return xz/f.chart.y+.5;}
inline float4 earth(Tex land,constant Frame &f,float2 xz){return land.sample(clampS,terrainUV(f,xz),level(0));}
inline float4 project(float3 pos,constant Frame &f){
    float3 a=pos-f.eye.xyz;
    float z=dot(a,f.look.xyz);
    float2 xy=float2(dot(a,f.right.xyz)/f.right.w,dot(a,f.up.xyz)/f.look.w);
    return float4(xy+f.film.zw*(2.*z/f.film.xy),f.up.w,z);
}
inline float3 unproject(float2 uv,constant Frame &f){
    float2 q=float2(uv.x-.5,.5-uv.y)*2.-f.film.zw*(2./f.film.xy);
    return f.look.xyz+f.right.xyz*(q.x*f.right.w)+f.up.xyz*(q.y*f.look.w);
}
inline float4 solar(float3 p,constant Frame &f,float4 field){
    float3 z=f.sun.xyz,x=normalize(cross(Y,z)),y=cross(z,x);
    float3 v=p-field.xyz;
    return float4(2.*float2(dot(x,v),dot(y,v))/field.w,.5-dot(v,z)/4900.,1.);
}
inline float3 solarUV(float4 clip){return float3(clip.xy*float2(.5,-.5)+.5,clip.z);}
inline float distFrom(float z,constant Frame &f){return f.up.w/max(z,.000009);}
vertex Canvas cover(uint id [[vertex_id]]){
    Canvas s;
    s.uv=float2((id<<1)&2,id&2);
    s.clip=float4(s.uv*float2(2,-2)+float2(-1,1),0,1);
    return s;
}
inline float3 fire(float h){
    float3 b=float3(.96,.025,.002)*sm(0.,.4,h);
    b+=float3(2.6,.349,.018)*sm(.16,.81,h);
    b+=float3(3.7,1.5,.129)*sm(.47,.947,h);
    return b+float3(3.1,2.87,.85)*sm(.81,1.,h);
}
inline float3 vapor(float3 c,float3 p,constant Frame &f){
    float3 d=p-f.eye.xyz;
    float l=length(d);
    float scatter=saturate(dot(d/max(.1,l),f.sun.xyz));
    float warm=pow(scatter,8.)*.21+pow(scatter,34.)*.12;
    float x=sm(82.,1420.,max(0.,f.eye.y));
    float h=f.haze.w*l*(1.-.65*x)*.58;
    h+=.16*sm(3600.,12780.,l);
    float3 v=mix(f.haze.rgb,f.sky.rgb*float3(.27,.43,.52),x*.85)+warm*f.key.rgb*(1.-x*.71)*.71;
    return mix(v,c,exp(-h*float3(1.05,.98,.86)));
}
