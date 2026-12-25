#pragma once
#include "frame.hpp"
// An original two-masted iron dispatch vessel. All positions in model space are in metres.
struct Cutter {
    F3 center,bow,port;
    float pitch,heel;
    inline F3 world(float x,float z,float h=0.f)const{
        return center+x*bow+z*port+yAxis*(h+x*pitch+z*heel);
    }
};
inline Cutter steamship(float t){
    bool leave=t<18.f;
    float elapsed=leave?t:(t-64.f);
    F3 center=leave?F3{-404.f-16.f*t,.35f,1237.f+11.f*t}:F3{869.f-19.f*elapsed,.36f,1161.f-10.51f*elapsed};
    float yaw=leave?2.542f:3.635f;
    center.y+=sinf(1.11f*t+.45f)*.72f;
    return {center,compass(yaw),compass(yaw+piF*.5f),sinf(.713f*t)*.012f,sinf(t*.95f+2.f)*.024f};
}
inline bool underway(float t){return (t<18.f || t>=64.f)&& !getenv("DRIFT_MAP");}
