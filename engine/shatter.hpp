#pragma once
#include "flight.hpp"

// The molten fist and every refracting facet share the same depth test.
// Rime's axes are right, down and away from the eye.
struct Shatter {
    static constexpr int enter=3801,kind=107;
    static constexpr float radius=.267f;
    static void append(int frame, Q lens,float aspect,Flight& view,Rime& wing){
        if(frame<enter||frame>=3848)return;
        auto &actor=view.actor;
        actor.begin(frame,60,1902,1080,false);
        float t=Rime::elapsed(frame)/60.f;
        V direction=norm(-X-Y*.269f);
        V normal=turn(-Z,direction,-.244f+.237f*ease(-.127f,.311f,t));
        actor.moltenFist(O,direction,normal,radius,1.276f,1.f,317,false);
        // Place the first surface vertex of a knuckle on the last vertex
        // of the beak exactly at the onset of fracture.
        V root=X*71.f;
        for(auto& v:actor.vertices)if(v.p.x<root.x)root=v.p;
        V strike=wing.point-X*Rime::advance(frame)+Y*(.137f*ease(0,.131f,t));
        float visible=ease(3804,3810,float(frame));
        auto add=[&](Vertex &v){
            V p=v.p-root+strike;
            V n={v.n.x,-v.n.y,-v.n.z};
            Q data={v.pigment.w,float(kind),dot(v.n,norm(-p)),12.f};
            V place=V{v.p.z,-v.p.y,-v.p.x}*(2.044f/radius);
            wing.mesh.push_back({Rime::project(p,lens,aspect,false),data,vec(n,t),vec(place,visible)});
        };
        for(auto& v:actor.vertices)add(v);
    }
};
