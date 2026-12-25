#pragma once
#include "quay.hpp"
#include "vessel.hpp"
#include "forces.hpp"
inline void drydock(Mesh &m) {town(m);quay(m);}
inline void dynamics(Mesh &m,const Frame &f) {
    vessel(m,f.eye.w);
    quayWall(m,f.eye.w);
    rim(m,f);
    cooling(m,f.eye.w);
    winter(m,f);
    stack(m,f.eye.w);
    trestle(m,f.eye.w);
    fracture::shatter(m,f.eye.w);
    if(f.lens.y==1||f.lens.y==15||f.lens.y==2)chain(m,f.eye.w);
}
