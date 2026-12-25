#pragma once
#include <simd/simd.h>
#include <cstdint>
#include <string>
#include <vector>
#include <cmath>
#include <ctime>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <algorithm>
#include <sstream>
#include <fstream>
#include <random>
using F3=simd_float3;
using F4=simd_float4;
using std::max,std::min;
constexpr float piF=3.141592653589793f,twopi=piF*2,rad=piF/180.f;
constexpr F3 xAxis={1,0,0},yAxis={0,1,0},zAxis={0,0,1},zero={0,0,0};
inline float len(F3 p){return simd_length(p);}
inline float dot(F3 a,F3 b){return simd_dot(a,b);}
inline F3 cross(F3 a,F3 b){return simd_cross(a,b);}
inline F3 unit(F3 p){return p/max(len(p),1.e-7f);}
inline F4 v4(F3 a,float b){return F4{a.x,a.y,a.z,b};}
inline F3 color(unsigned rgb){return F3{float(rgb>>16 & 255),float(rgb>>8 & 255),float(rgb & 255)}/255.f;}
inline float sq(float n){return n*n;}
inline float sat(float t){return min(1.f,max(0.f,t));}
inline float sstep(float t){t=sat(t);return t*t*(3.f-2.f*t);}
inline float ramp(float a,float b,float t){return sat((t-a)/(b-a));}
inline float ease(float a,float b,float t){return sstep((t-a)/(b-a));}
template<typename T> inline T blend(T a,T b,float t){return a+(b-a)*t;}
inline F3 turn(F3 p,F3 axis,float r){return p*cosf(r)+cross(axis,p)*sinf(r)+axis*(dot(p,axis)*(1-cosf(r)));}
inline unsigned hash32(unsigned n){
    n^=n>>16;n*=0x7feb352du;n^=n>>15;n*=0x846ca68bu;n^=n>>16;return n;
}
inline float fr(int k){return (hash32(k)>>8)*(1.f/16777216.f);}
inline float fs(int k){return fr(k)*2.f-1.f;}
inline F3 sphere(int n){return unit(F3{fs(n),fs(n+693),fs(n*11-9891)});}
inline F3 compass(float angle){return F3{cosf(angle),0,sinf(angle)};}
inline float pulse(float t,float d){return t<0?0:expf(-t/d);}
inline float channel(float z){return sinf(z*.0072f)*53.f+32.f*cosf(z*.012f)-14.f;}
struct Frame {
    F4 eye,look,right,up;
    F4 sun,key,sky,haze;
    F4 state,film,shadow,lens;
    F4 nearSun,chart;
    F4 tremor,hit,bright,cutter;
    F4 surge; // advancing frost and lava x, joint flare and pressure pulse
};
struct Vertex {
    float x,y,z; uint32_t tag;
    float nx,ny,nz; float shade;
};
struct Puff {
    F4 pos;  // radius
    F4 tint; // opacity
    F4 axis; // material
};
static_assert(sizeof(Vertex)==32,"mesh vertex layout");
static_assert(sizeof(Frame)==19*16,"uniform layout");
struct Screen {
    float time=0;
    int w,h,grid,quality;
    float jx,jy;
};
struct Take {
    float start,end;
    F3 a,b,from,to;
    float fov,zf,roll,tilt;
    int light;
};
inline float grow(float t,float at,float speed){return max(0.f,t-at)*speed;}
