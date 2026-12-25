#pragma once
#include "rime.hpp"

// Split rows of feathers on the leading wing of Art16a. A quill is a
// tapered prism with a raised spine. Translate and rotate it as a rigid
// object from the moment it parts with the wing. Gravity is positive in
// the plate's downwards Y direction. Camera motion is applied last.
struct Pinions {
    using Stream=std::vector<Rime::Corner>;
    static constexpr int first=3646,stop=3696;
    static constexpr float plane=4.37f,aspect0=16.f/9.f;
    // Contact between the canine and the main spar, in original take UV.
    static V contact(float f){
        static constexpr float keys[][3]={
            {3635,.598f,.466f},{3636,.592f,.461f},{3640,.578f,.463f},
            {3644,.499f,.437f},{3646,.404f,.406f},{3648,.298f,.374f},
            {3652,.306f,.397f},{3654,.316f,.43f},{3655,.345f,.476f},{3656,.345f,.476f},
            {3663,.404f,.51f},{3666,.426f,.534f},{3675,.426f,.534f},
            {3676,.474f,.574f},{3680,.474f,.574f},{3681,.508f,.596f},
            {3682,.554f,.62f},{3684,.554f,.62f},{3686,.556f,.632f},
            {3690,.556f,.632f},{3692,.609f,.657f},{3693,.645f,.69f},{3695,.732f,.716f}};
        const auto *prev=&keys[0];
        for(auto& key:keys){
            if(key[0]>f)break;
            prev=&key;
        }
        auto a=*prev;
        V p={a[1],a[2],0.f};
        if(f>=stop-1)return p;
        auto b=*(prev+1);
        V q={b[1],b[2],0.f};
        return mix(p,q,ramp(a[0],b[0],f));
    }
    static float clock(float f){
        float pause=ramp(3676.f,3680.f,f)*3.68f+ramp(3682.f,3684.f,f)*1.81f;
        pause+=4.221f*ramp(3686.f,3692.f,f)+1.46f*ramp(3666.f,3668.778f,f);
        return f-pause;
    }
    static Q project(V p,Q lens,float aspect){
        const float x=p.x-(lens.x-.5f)*p.z*aspect0;
        const float y=p.y-(lens.y-.5f)*p.z;
        return Q{2.f*(cos(lens.w)*x+sin(lens.w)*y)/(aspect*lens.z),
                -2.f*(cos(lens.w)*y-sin(lens.w)*x)/lens.z,p.z-.25f,p.z};
    }
    static void build(int f,Q lens,float aspect,Stream& mesh){
        mesh.clear();
        if(f<first||f>=stop)return;
        for(int i=0;i<295;i++){
            int seed=83*i+3145;
            bool sheet=i>=182,primary=i>=255;
            float birth=i==0?first:primary?3684.f+9.1f*rnd(seed+32):sheet?3681.f+rnd(seed+1)*12.13f:
                        3646.f+rnd(seed+1)*41.f;
            float age=(clock(f)-clock(birth))/60.f;
            if(age<0.f||f<birth)continue;
            float lifetime=primary?.612f:.238f+.318f*rnd(seed+2);
            if(age>=lifetime)continue;
            float u=age/lifetime;
            float phase=(sheet?.177f:1.f)*sn(seed+3);
            float angle=sheet?4.731f+.647f*sn(seed+7):2.114f+2.025f*phase;
            if(!sheet&&i%4==0)angle+=kPi;
            float speed=1.97f+4.82f*rnd(seed+4);
            V stem=norm(V{cos(angle),sin(angle),-.296f+.494f*sn(seed+6)});
            V e=contact(birth);
            V centre={(e.x-.5f)*aspect0*plane,(e.y-.5f)*plane,plane};
            centre.x+=(sheet?.517f:.121f)*sn(seed+9);
            centre.y+=.13f*sn(seed+10)+.112f;
            V velocity=stem*speed+V{.47f,-1.171f,-.361f};
            // The long vanes stay together as a fan until they shear off.
            // The nearest row arcs into the lens, the second recedes.
            if(primary){
                float row=(i-255)%20;
                float across=(row-9.5f)*.105f;
                float skew=.244f*sn(seed+22)+.419f*across;
                stem=norm(V{skew,-1.f,.18f*sn(seed+2)});
                centre=V{.916f+across*1.39f,.919f+.35f*sq(across)+.261f*sn(seed+17),
                         (i<275?3.617f:4.11f)+.106f*sn(seed+21)};
                velocity=stem*(2.49f+.972f*rnd(seed+16))+V{.677f,-.42f,i<275?-1.974f:.316f};
            }
            float drag=.81f;
            // Exact solution of linear drag with a constant acceleration.
            V terminal=Y*(9.81f/drag);
            float dt=-expm1f(-drag*age)/drag;
            centre+=velocity*dt+terminal*(age-dt);
            float extent=(sheet?.161f:.078f)+(sheet?.428f:.256f)*sq(rnd(seed+11));
            if(primary)extent=.616f+.624f*rnd(seed+31);
            float thickness=extent*(.087f+.149f*rnd(seed+8));
            V axis=norm(randomVec(seed+12));
            float spin=age*(primary?1.77f*sn(seed+13):2.4f+6.58f*rnd(seed+13));
            V dir=turn(stem,axis,spin);
            V side=turn(norm(cross(stem,Z)),axis,spin);
            side=turn(side,dir,2.66f*age*sn(seed+15));
            V radial=norm(cross(dir,side));
            V a=centre-dir*(extent*.71f);
            V b=centre+dir*extent+side*(.52f*thickness);
            V m=centre-dir*(.267f*extent);
            V ring[]={m+side*thickness,m+radial*(.463f*thickness),
                      m-side*(thickness*.84f),m-radial*(.392f*thickness)};
            float alpha=ease(0.f,.089f,u)*ease(1.f,.731f,u);
            float hot=rnd(seed+19);
            float intensity=ease(3647.f,3686.f,f)*ease(.78f,.23f,u);
            if(primary){
                intensity=ease(3686.f,3705.f,f);
                alpha*=ease(3687.f+1.62f*rnd(seed+4),3693.f,f);
            }
            auto face=[&](V p,V q,V r,float along,int j){
                V normal=norm(cross(q-p,r-p));
                if(normal.z>0)normal=-normal;
                Q data={hot,intensity,alpha,primary?11.f:10.f};
                auto put=[&](V v,float t,float s){
                    mesh.push_back({project(v,lens,aspect),data,vec(normal,rnd(seed+22)),
                                    Q{t,s,float(j),float(i)}});
                };
                put(p,along,0.f);
                put(q,.277f,0.f);
                put(r,.277f,1.f);
            };
            for(int j=0;j<4;j++){
                face(a,ring[j],ring[(j+1)%4],0.f,j);
                face(b,ring[(j+1)%4],ring[j],1.f,j);
            }
        }
    }
};
