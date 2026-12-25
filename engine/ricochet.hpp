#pragma once
#include "flight.hpp"
#include "keelice.hpp"

// The first block falls between the two shoulders. The second is lifted by
// the ice guard from below, then rides the impact back to the broken ledge.
// Generate the same solid facets every time, including on a random seek.
struct Ricochet {
    static constexpr int first=2191,cut=2206,reverse=2221,stop=2281;
    static constexpr int letsGo=2247,landing=2272;
    static V shelfTop(){return {-3.029f,.789f,-1.921f};}
    static float exposure(int f){
        if(performancePass()){
            float t=f;
            if(f<cut||f>=reverse){
                auto wind=[&](float a,float b,float k){
                    return k*sq(sin(kPi*ramp(a,b,f)));
                };
                t+=wind(2191,2206,-1.22f)+wind(2221,2233,.88f)
                   +wind(2233,2242,-.837f)+wind(2242,2254,-1.95f)
                   +wind(2254,2272,.61f)+wind(2272,2280,-.947f);
            }
            return t;
        }
        if(f==2191)return 2191.f;
        if(f<2197)return 2193.074f+.208f*(f-2192);
        if(f<2199)return 2195.265f+1.911f*(f-2197);
        if(f<2206)return 2198.072f+.986f*(f-2199);
        if(f<2221)return float(f);
        if(f<2223)return 2221.f+1.921f*(f-2221);
        if(f<2227)return 2223.67f+.427f*(f-2223);
        if(f<2232)return 2225.973f+1.074f*(f-2227);
        if(f<2237)return 2231.59f+.174f*(f-2232);
        if(f<2242)return 2234.f+1.727f*(f-2237);
        if(f<2247)return 2242.2f+.523f*(f-2242);
        if(f<2253)return 2247.f+1.417f*(f-2247);
        if(f<2257)return 2254.647f+.589f*(f-2253);
        if(f<2263)return 2257.366f+1.015f*(f-2257);
        if(f<2267)return 2262.57f+.104f*(f-2263);
        if(f<2272)return 2263.556f+1.937f*(f-2267);
        if(f<2277)return 2273.f+.127f*(f-2272);
        if(f<2279)return 2276.024f+2.518f*(f-2277);
        return 2278.831f+.163f*(f-2279);
    }
    static void floes(Scene& s,V p,float radius,float roll,float spin,int seed){
        auto rotate=[&](V v){return turn(turn(v,Y,spin),Z,roll);};
        V x=rotate(X),y=rotate(Y),z=rotate(Z);
        s.gem(p,V{.693f,.931f,.732f}*radius,rgb(0x6bcfff),SHELF,8,4,x,y,z,.161f);
        for(int i=0;i<8;i++){
            float a=i*tau/8;
            V radial=x*cos(a)+z*sin(a);
            V m=p+radial*radius*(.436f+.081f*rnd(seed+i));
            m+=y*sn(i+seed*37)*radius*.298f;
            s.gem(m,V{.293f,.57f,.312f}*radius,rgb(0x5bcbfe),ICE,6,4,x,y,z,.184f);
        }
    }
    static void build(int frame,float aspect,Flight &view,Flight::Mesh &mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=exposure(frame);
        auto& s=view.actor;
        s.begin(frame,60,1902,1080,false);
        s.t=f/60.f;
        view.tick=f;view.aspect=aspect;
        bool opening=frame<cut+2;
        bool drawing=!opening&&frame<reverse;
        float enter=ease(2190,2205,f);
        float rush=ease(2197,2206,f);
        float swing=ease(2200,2206,f);
        float turnBack=ease(2221,2232,f);
        float lift=ease(2224,2243,f);
        float stopHand=ease(2238,2247,f);
        float clock=max(0.f,(f-letsGo)/60.f);
        float rebound=ease(2247,2266,f);
        float release=ease(2258,2271,f);
        float open=ease(2247,2269,f);
        float ground=ease(2267,2272,f);
        float duck=ease(2221,2227,f)*(1.f-ease(2227,2234,f));
        float distant=ease(2270,2279,f);
        // First drop, assembly in a rising column, then a free trajectory.
        V stone=opening?V{.004f,2.447f-.924f*enter,.127f}:
                    V{.043f-1.469f*min(clock,.39f)-.742f*release,
                      .653f+.717f*lift+2.227f*clock-4.905f*sq(clock)-.581f*release,
                      .163f-.414f*rebound-.221f*release};
        V target={.043f,1.378f,.163f};
        if(opening)target=V{.012f,1.36f,.041f};
        if(drawing){target=V{0,1.339f,0};stone=target;}
        float radius=opening?.559f+.047f*enter:.631f*lift-.143f*rebound-.201f*release;
        if(frame==2207)radius*=.892f;
        V aim=opening?target+Y*(.078f+.017f*enter):
            V{.049f-.102f*lift-.027f*rebound+.265f*release,
              1.363f+.114f*turnBack-.153f*lift+.171f*rebound+.254f*release,.086f};
        V cameraAxis=opening?V{-.121f+.253f*enter,-.193f+.087f*enter,1.f}:
            V{-.219f+.412f*turnBack+.121f*lift+.411f*open+.135f*release,
              .419f-.183f*lift-.237f*rebound+.161f*release,1.f};
        float dolly=opening?2.543f-.614f*enter:
            2.129f-.114f*turnBack+.167f*lift-.046f*stopHand+.698f*rebound-.858f*release-.291f*distant;
        float roll=opening?.047f-.13f*rush:
            -.183f+.117f*turnBack-.122f*lift+.26f*rebound-.103f*release;
        if(drawing){aim=target;cameraAxis=Z;roll=0;dolly=2.479f;}
        if(frame==2207)dolly-=.183f;
        V eye=aim+norm(cameraAxis)*dolly;
        float rumble=expf(-sq((f-2242.f)*.431f));
        s.camera(eye+.033f*rumble*randomVec(frame+91),aim,44.81f,roll);
        if(!drawing){
            V cold=opening?V{-1.671f+.72f*enter,.046f,.013f}:
                V{-1.017f+.168f*turnBack-.331f*lift-1.01f*rebound-1.1f*release,
                  .061f-.144f*lift+1.134f*rebound+.22f*sin(kPi*release),-.031f-.393f*rebound-1.61f*release};
            V red=opening?V{1.637f-.71f*enter,.061f,-.041f}:
                V{.938f-.123f*turnBack+.226f*lift+.211f*rebound-.363f*release,
                   .053f+.069f*rebound,.176f+.221f*release};
            Scene::Act ice;
            ice.punch=opening?.136f:.341f+.464f*lift;
            ice.energy=.612f+.26f*lift;
            ice.run=opening?.467f-.361f*enter:0.f;
            ice.stride=.317f+.066f*enter;
            ice.crouch=opening?.047f:.294f+.461f*duck-.169f*lift+.22f*rebound-.195f*release;
            ice.turn=.344f-.86f*enter+.18f*turnBack+.811f*lift-.708f*rebound;
            ice.tilt=-.113f*enter+.311f*lift+.137f*rebound;
            ice.lean=.176f*enter+.071f*turnBack-.336f*lift-.373f*rebound+.217f*duck;
            ice.yield=.678f*rebound+.059f;
            ice.lock=true;
            ice.target=cold+V{.59f+.287f*turnBack-.238f*lift,
                               .988f+.269f*enter+.316f*lift-.354f*duck-.361f*release,.208f};
            ice.stance=release>.01f?.37f-.148f*release:-1.f;
            if(performancePass()){
                float gather=ease(2225.f,2235.f,f)*(1.f-ease(2237.f,2243.f,f));
                float shock=ease(2242.f,2247.f,f)*(1.f-ease(2258.f,2270.f,f));
                float landing=ease(2268,2273,f)*(1.f-ease(2273,2281,f));
                ice.target+=V{-.276f,-.108f,-.038f}*gather;
                ice.spread=.672f*gather+.451f*shock;
                ice.eyelids=.991f*ease(2223,2226,f)*(1.f-ease(2227,2231,f))
                         +.781f*ease(2241,2243,f)*(1.f-ease(2244,2249,f));
                ice.look=.16f*turnBack+.164f*duck-.38f*shock;
                ice.pitch=-.31f*duck+.139f*lift-.29f*shock-.21f*landing;
                ice.sink=.108f*landing;
                ice.lean+=.28f*landing-.107f*gather;
                ice.draft=V{-.494f,.291f,-.461f}*duck+V{.671f,.236f,.073f}*shock
                        +V{-.413f,.426f,.211f}*landing;
                ice.hairLag=V{-.193f,.07f,.112f}*duck+V{.258f,.093f,-.131f}*shock
                         +V{-.178f,.191f,.071f}*landing;
                ice.otherGuard=cold+V{.223f,1.161f,-.33f}
                                 +V{-.394f,.389f,-.088f}*duck;
                ice.secondWeight=opening?ease(first,2205,f):1-ease(2266,2276,f);
            }
            V palm=s.fighter(false,cold,norm(X+Z*(.237f+.213f*turnBack)),ice);
            if(ground>0){
                float bottom=10.f;
                for(auto& v:s.vertices)if(int(v.pigment.w)==HIDE)bottom=min(bottom,v.p.y);
                V shift=Y*((shelfTop().y-bottom)*ground);
                auto plant=[=](V p){return p+shift;};
                for(auto& v:s.vertices)v.p=plant(v.p);
                s.transformPose(false,plant);
                palm=plant(palm);
            }
            Scene::Act fire;
            fire.punch=opening?.174f+.654f*swing:.846f-.18f*turnBack-.129f*rebound;
            fire.energy=.591f-.223f*rebound;
            fire.run=opening?.512f-.413f*enter:0.f;
            fire.stride=.641f+.174f*enter;
            fire.crouch=opening?.121f:.217f-.135f*lift;
            fire.turn=opening?-.326f+.47f*swing:.391f-.248f*turnBack-.346f*rebound+.176f*release;
            fire.lean=.213f*enter-.083f*lift-.51f*rebound+.227f*release+.149f*duck;
            fire.tilt=.271f*swing-.267f*lift-.18f*rebound;
            fire.lock=true;
            fire.target=opening?red+V{-.181f-.726f*swing,.942f+.481f*swing,.351f}:
                red+V{-1.231f+.372f*turnBack-.084f*lift+.444f*rebound-.412f*release,
                      1.459f+.18f*turnBack-.339f*lift+.235f*rebound-.157f*release,.192f};
            if(performancePass()){
                float load=ease(2224,2235,f)*(1-ease(2235,2242.33f,f));
                float catchBack=ease(2242,2248,f)*(1-ease(2253,2267,f));
                fire.turn+=.443f*load-.297f*catchBack;
                fire.lean-=.222f*load;
                fire.look=-.117f*load+.316f*catchBack;
                fire.pitch=.078f*swing-.167f*load+.217f*catchBack;
                fire.eyelids=.937f*ease(2203,2205,f)*(1-ease(2206,2207.8f,f))
                             +.731f*ease(2241,2243,f)*(1-ease(2244,2249,f));
                fire.jawOpen=.432f*catchBack;
                fire.otherGuard=red+mix(V{-.419f,1.39f,-.22f},V{.206f,.858f,-.413f},lift);
                fire.secondWeight=opening?.56f*ease(first,2205,f):.947f*(1-release);
                fire.target+=V{.421f,-.161f,.108f}*load+V{.293f,-.046f,.216f}*catchBack;
                fire.draft=V{.447f,.245f,.371f}*load+V{.493f,-.106f,-.639f}*catchBack;
                fire.hairLag=V{-.141f,.041f,-.131f}*load+V{.139f,.08f,.109f}*catchBack;
            }
            V fist=s.fighter(true,red,norm(-X+Z*.27f),fire);
            view.emit(mesh,0);
            view.cues.hand=view.screen(palm);
            view.cues.beak=view.screen(fist);
            if(performancePass())KeelIce::draw(view,mesh,f,opening);
            else if(radius>.001f){
                float spin=opening?(f-first)*.023f:-.39f+.468f*lift+clock*2.716f;
                floes(s,stone,radius,.12f+.37f*rebound+.411f*release,spin,671);
            }
            if(f>=2256){
                V top=shelfTop()-Y*(1.254f*(1.f-ease(2255,2270,f)));
                s.floe(top,Z,X,Y,2.811f,2.361f,2.046f,75,false,0);
                s.crag(top+V{.762f,-1.571f,.621f},V{.553f,1.689f,-.069f},Z,X,.491f,.314f,false,87);
                for(int i=0;i<13;i++){
                    float a=tau*i/13.f;
                    V base=top+V{1.03f*cos(a),-1.9f,1.176f*sin(a)};
                    V rise={.591f*cos(a),1.859f+.73f*rnd(i+1541),.361f*sin(a)};
                    s.crag(base,rise,Z,X,.37f+.09f*rnd(i+173),.348f,false,i*41+31);
                }
            }
        }else{view.cues.hand={};view.cues.beak={};}
        // Upward ejecta from the leading edge. Retain local axes through
        // every part of the flight so each shard spins as a rigid body.
        float age=opening?((f-first)/60.f):drawing?((f-cut)/60.f):((f-reverse)/60.f);
        for(int i=0;i<(drawing?186:103);i++){
            int seed=i*91+288;
            V dir=norm(V{sn(seed),sn(seed+1),sn(seed+2)});
            V pos=target+V{sn(seed+11)*2.61f,.421f+sn(seed+31)*1.624f,sn(seed+12)*.93f-.453f};
            float size=.019f+.124f*sq(rnd(seed+5));
            if(performancePass()&&!drawing){
                if(i<64&&!opening)continue;
                size*=.696f;
            }
            if(drawing){
                V v=dir*(2.173f+8.448f*rnd(seed+3));
                pos=target+V{.508f+.37f*sn(seed+1),-.16f+.431f*sn(seed+22),.439f};
                pos+=v*(age+.041f)-Y*(4.905f*sq(age))-X*(age*5.24f);
                size*=.774f-.422f*ramp(.0f,.24f,age);
            }else if(!opening&&i<64){
                float dt=max(.0f,age-.216f);
                pos=V{.96f*sn(seed+9),.718f+.52f*sn(seed+13),.196f+.312f*sn(seed+15)};
                pos+=dir*dt*(1.01f+3.481f*rnd(seed+17));
                pos+=Y*(3.074f*dt-4.905f*sq(dt));
                size*=.47f+.71f*lift;
            }else pos+=dir*.591f*age-Y*(1.137f*sq(age));
            float distance=dot(pos-s.eye,s.look);
            if(distance<.39f)continue;
            size*=.912f*ease(.39f,1.49f,distance)*(1.f-.49f*release);
            if(size<.001f)continue;
            V axis=turn(dir,Y,age*6.76f*sn(seed+4));
            V across=Scene::sideOf(axis,Y);
            float width=.38f+.403f*rnd(seed+13);
            s.gem(pos,V{size*width,size*.73f,size*1.31f},rgb(0x6bc8fd),ICE,5,3,axis,across,cross(axis,across),.216f);
        }
        view.emit(mesh,10);
        view.cues.centre=view.screen(stone);
        view.cues.clock={f,lift,rebound,release};
        view.cues.wind={s.look.x,s.look.y,roll,s.view.eye.w};
    }
};
