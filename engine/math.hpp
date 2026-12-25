#pragma once
#include <simd/simd.h>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <sstream>
#include <string>
#include <vector>
#include <stdexcept>

// Leave older cuts and comparison targets bit-for-bit opt-out. Read once per process.
// STRAIT_RETAKE=3 enables v3 action choreography; STRAIT_RETAKE=4 enables v3 action + Admiral cast;
// STRAIT_RETAKE=5 enables pure 2D One Piece Sakuga video pass (zero coarse 3D mannequins, full 60fps flow + anime impact FX).
inline bool performancePass(){
    static const bool active=[](){
        const char* key=std::getenv("STRAIT_RETAKE");
        return key && (key[0]=='3' || key[0]=='4' || key[0]=='5') && !key[1];
    }();
    return active;
}
inline bool admiralCast(){
    static const bool active=[](){
        const char* key=std::getenv("STRAIT_RETAKE");
        return key && (key[0]=='4' || key[0]=='5') && !key[1];
    }();
    return active;
}
inline bool sakugaPass(){
    static const bool active=[](){
        const char* key=std::getenv("STRAIT_RETAKE");
        return key && key[0]=='5' && !key[1];
    }();
    return active;
}
using V = simd_float3;
using Q = simd_float4;
using std::sin, std::cos, std::pow, std::max, std::min;
constexpr float kPi=3.14159265f, tau=kPi*2;
constexpr V X={1,0,0}, Y={0,1,0}, Z={0,0,1}, O={0,0,0};
inline float dot(V a,V b){ return simd_dot(a,b); }
inline V cross(V a,V b){ return simd_cross(a,b); }
inline float len(V v){ return simd_length(v); }
inline V norm(V v){ return v/max(len(v),1.e-6f); }
inline float sat(float x){ return std::clamp(x,0.f,1.f); }
inline float ramp(float a,float b,float x){return sat((x-a)/(b-a));}
inline float smooth(float x){x=sat(x);return x*x*(3-2*x);}
inline float ease(float a,float b,float x){return smooth((x-a)/(b-a));}
inline float sq(float x){return x*x;}
inline float frac(float x){return x-floorf(x);}
template<class T> T mix(T a,T b,float u){return a+(b-a)*u;}
inline V rgb(unsigned c){return V{float(c>>16 & 255),float(c>>8 & 255),float(c&255)}/255.f;}
inline Q vec(V p,float f){return Q{p.x,p.y,p.z,f};}
inline V turn(V p,V axis,float a){return p*cos(a)+cross(axis,p)*sin(a)+axis*dot(p,axis)*(1-cos(a));}
inline float rnd(int seed){
    uint32_t a=uint32_t(seed)*747796405u+2891336453u;
    a=((a>>((a>>28)+4))^a)*277803737u;
    return (a^(a>>22))*(1.f/4294967296.f);
}
inline float sn(int n){return rnd(n)*2-1;}
inline V randomVec(int n){return V{sn(3*n),sn(3*n+1),sn(3*n+2)};}
struct Shot {
    int frame,end; std::string slug;
    Q trim={0,0,0,1}; float drive=0;
    float progress(int f)const{return sat(float(f-frame)/max(1,end-frame-1));}
};
inline std::vector<Shot> readShots(const char *src){
    std::ifstream in(src);std::string s;std::vector<Shot> list;std::getline(in,s);
    while(std::getline(in,s)){
        if(s.empty())continue;
        std::stringstream ss(s);std::string a,b,id;
        getline(ss,a,',');getline(ss,b,',');getline(ss,id,',');
        Shot cut{stoi(a),stoi(b),id};
        if((list.empty()?0:list.back().end)!=cut.frame||cut.end<=cut.frame)throw std::runtime_error("Invalid cut "+id);
        list.push_back(cut);
    }
    if(list.empty())throw std::runtime_error("Missing timeline");
    // Per-shot grades are independent of image resolution. The final column
    // controls the amount of motion in the virtual camera.
    std::ifstream grades("film/palette.csv");
    std::getline(grades,s);
    while(std::getline(grades,s)){
        for(char &c:s)if(c==',')c=' ';
        std::stringstream ss(s);std::string id;
        float r,g,b,k,d;
        ss>>id>>r>>g>>b>>k>>d;
        if(!ss||k<.5f||k>1.6f)throw std::runtime_error("Invalid palette row "+id);
        for(auto &cut:list)if(cut.slug==id){
            cut.trim=Q{r,g,b,k};cut.drive=sat(d);
        }
    }
    return list;
}
