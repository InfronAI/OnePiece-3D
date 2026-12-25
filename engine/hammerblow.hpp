#pragma once
#include "outrush.hpp"
#include "crossing.hpp"

// Collision insert. Fit the two rendered knuckle surfaces to one
// another along the line of attack before placing them under the lens.
// All distances are metres. A positive run-up is clear space, measured
// along the same line, including during the blurred exposures.
struct Confront {
    using Patch=Crossing::Patch;
    enum Part {ICE_HAND=149,ICE_PLUME,FURNACE,VAPOUR,SPALL};
    static constexpr int first=2448,hit=2455,stop=2485;
    struct Key {float x,y,span,left,right,shutter;};
    static Key camera(int frame){
        constexpr Key keys[]={
            {.493f,.484f,2.061f,.512f,.552f,.39f},
            {.493f,.483f,2.019f,.457f,.441f,.68f},
            {.495f,.479f,1.97f,.341f,.286f,.029f},
            {.497f,.485f,1.958f,.239f,.156f,.69f},
            {.499f,.47f,1.928f,.129f,.041f,.047f},
            {.499f,.475f,1.927f,.101f,.026f,.73f},
            {.499f,.477f,1.916f,.067f,.007f,.996f},
            {.504f,.491f,1.874f,0,0,.748f},
            {.51f,.502f,1.839f,0,0,.091f},
            {.489f,.494f,1.619f,0,0,.868f},
            {.472f,.477f,1.286f,0,0,.017f},
            {.501f,.439f,1.269f,0,0,.987f},
            {.478f,.487f,1.244f,0,0,.146f},
            {.461f,.511f,1.254f,0,0,.951f},
            {.489f,.478f,1.138f,0,0,.136f},
            {.501f,.465f,1.097f,0,0,.331f},
            {.513f,.453f,1.052f,0,0,.046f}};
        if(frame<first+int(sizeof(keys)/sizeof(*keys)))return keys[frame-first];
        float phase=ease(15.63f,23.32f,shutter(frame));
        return {.513f+.0117f*phase,.453f+.0121f*phase,1.052f-.026f*phase,0,0,.048f};
    }
    // Change the drawing rate as the pan settles. Shards, hot ash and
    // the wandering edges of the melt all run from this same clock.
    static float shutter(int frame){
        constexpr float ticks[]={0,1,2,3,4,5,6,7,8,9,10,10.84f,11.77f,12.41f,13.31f,14.71f,
            15.63f,16.21f,16.39f,17.13f,17.58f,18.62f,19.41f,19.63f,19.97f,20.16f,
            21.33f,21.81f,21.84f,21.87f,21.9f,22.93f,23.32f,23.38f,23.41f,23.94f,24.56f};
        static_assert(sizeof(ticks)/sizeof(*ticks)==stop-first);
        return ticks[frame-first];
    }
    static constexpr float scale=10.5200f;
    struct Pair {
        std::vector<Vertex> cold;
        size_t wrist;
        V point=O;
        float travel=-10;
        int material=-1;
        void fit(Scene& s,float tick){
            // The ice is the same closed surface seen growing over the
            // fingers. Enlarge the entire shell and its wake together.
            Encase::glaze(s,first);
            wrist=s.vertices.size();
            Outrush::column(s,first);
            V f=norm(V{1,0.0800f,0.1930f}),u=turn(norm(cross(Y,f)),f,0.2680f);
            V v=cross(f,u);
            auto apply=[&](V p){return u*p.x+v*p.y+f*p.z;};
            const V gain={1.123f,1.f,1.f};
            for(auto& p:s.vertices){
                p.p=apply(p.p*gain)*scale;
                p.n=norm(apply(p.n/gain));
            }
            cold.swap(s.vertices);
            V line=norm(V{-1.f,0.0300f,0.2030f}),up=turn(Y,line,-0.5140f);
            s.moltenFist(V{.011f,0.0130f,0.2070f},line,up,1.1230f,3.71f,1.f,149,false);
            std::vector<Patch> blue,red;
            for(size_t i=0;i<wrist;i+=3)blue.emplace_back(cold.data()+i);
            for(size_t i=0;i<s.vertices.size();i+=3){
                if(int(s.vertices[i].pigment.w)==LAVA)red.emplace_back(s.vertices.data()+i);
            }
            std::sort(blue.begin(),blue.end(),[](auto& a,auto& b){return a.hi.x>b.hi.x;});
            std::sort(red.begin(),red.end(),[](auto& a,auto& b){return a.lo.x<b.lo.x;});
            for(auto& r:red){
                if(blue.front().hi.x-r.lo.x<=travel)break;
                for(auto& b:blue){
                    if(b.hi.x-r.lo.x<=travel)break;
                    b.fit(r,travel,point,material);
                }
            }
            // Hot gas is free to arc back along the arm, with the leading
            // edge of the basalt still visible beneath it.
            for(int i=0;i<28;i++){
                int k=93+i*17;
                float a=tau*i/28;
                V n=turn(Y,line,a);
                V p=n*(.673f+.162f*rnd(k)) - line*(.312f+.264f*rnd(k+4));
                s.flameTongue(p,-line*(1.07f+1.81f*rnd(k+8))+n*.156f,cross(n,line),n,
                             .081f+.084f*rnd(k+1),.036f*tick+i*1.9f,k,.97f);
            }
        }
    };
    // The film of melt is squeezed sideways through the widening gap
    // either side of the contact. Double back over the cold knuckles as
    // the stream rolls up. The dark vent and the lip have separate inks.
    static void vent(Scene& s,V root,float age){
        if(age<0)return;
        float reach=.352f+.617f*ease(-.26f,1.69f,age);
        float press=ease(2,11,age);
        auto section=[&](float a,float u){
            V arm=Y*cos(a)+Z*sin(a);
            float rim=sin(13*a+.386f*age+u*1.9f)+.419f*sin(29*a+u*9.3f+age*.856f);
            float phase=u*(.97f+.047f*rim);
            float curl=ease(.433f,1.016f,u);
            float depth=.119f-(.154f+.294f*sq(cos(a)))*curl+.027f*rim*curl+.014f*sin(a*5+u*11+age*.697f);
            float y=1.f-.117f*press;
            return root+(arm*V{1,y,1}*phase+X*depth)*reach;
        };
        constexpr int sectors=103,rings=16;
        for(int i=0;i<sectors;i++){
            float a=tau*i/sectors,b=tau*((i+1)%sectors)/sectors;
            V p=section(a,0),q=section(b,0);
            for(int k=1;k<=rings;k++){
                float u=float(k)/rings;
                V r=section(b,u),t=section(a,u);
                s.quad(p,q,r,t,rgb(gold),k>14?EMBER:LAVA);
                p=t;q=r;
            }
        }
    }
    static void eject(Scene& s,V origin,float age){
        for(int j=0;j<86;j++){
            int k=14837+j*53;
            float t=age/60.f-.104f*rnd(k);
            if(t<0)continue;
            float a=tau*rnd(k+19);
            V dir=norm(V{-.186f-.617f*rnd(k+6),sin(a),cos(a)});
            float speed=1.91f+6.39f*rnd(k+4);
            float r=(.0024f+.0137f*sq(rnd(k+11)))*ease(0,.023f,t);
            V p=origin+dir*speed*t-Y*(4.903f*t*t);
            V axis=turn(norm(cross(dir,Z)),dir,t*17.f);
            if(j%3==2)s.gem(p,V{1.f,.52f,4.16f}*r,rgb(white),GLASS,5,3,axis,cross(dir,axis),dir,.19f);
            else s.slash(p,p-dir*(.018f+6.73f*r),r*.763f,rgb(gold),EMBER);
        }
    }
    static void build(int frame,float aspect,Flight& v,Flight::Mesh& mesh){
        mesh.clear();if(frame<first||frame>=stop)return;
        auto k=camera(frame);
        float tick=shutter(frame);
        auto& s=v.actor;
        s.begin(frame,60,1902,1080,false);
        s.t=tick/60.f;
        v.aspect=aspect;
        v.tick=tick;
        s.camera(Z*6.73f,O,360.f/kPi*atanf(.5f*k.span/6.73f));
        Pair pair;
        pair.fit(s,tick);
        V aim=V{(k.x-.5f)*aspect,.5f-k.y,0.f}*k.span;
        v.fist=aim-X*k.span*aspect*k.left;
        v.tip=aim+X*k.span*aspect*k.right;
        for(auto& p:s.vertices)p.p+=v.tip-pair.point+X*pair.travel;
        v.emit(mesh,FURNACE);
        size_t start=mesh.size();
        for(auto& p:pair.cold)p.p+=v.fist-pair.point;
        pair.cold.swap(s.vertices);
        v.emit(mesh,ICE_HAND);
        for(size_t i=start+pair.wrist;i<mesh.size();i++)mesh[i].drawing.y=ICE_PLUME;
        // All three materials are lit with the same origin. Translation
        // leaves the crystal inclusions fixed in the fist.
        for(size_t i=0;i<mesh.size();i++)
            mesh[i].impulse.w=i<start?mesh[i].impulse.x-v.tip.x:mesh[i].impulse.x-v.fist.x;
        if(frame>=hit){
            vent(s,aim,tick-7);
            v.emit(mesh,VAPOUR);
            eject(s,aim,tick-7);
            v.emit(mesh,SPALL);
        }
        v.cues.clock={float(frame),tick,tick-7,k.span};
        v.cues.hand=v.screen(v.fist);
        v.cues.beak=v.screen(v.tip);
        v.cues.centre=v.screen(aim);
        v.cues.wind={k.shutter,pair.travel,float(pair.material),float(pair.wrist)};
    }
};
