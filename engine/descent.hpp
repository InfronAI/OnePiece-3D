#pragma once
#include "flight.hpp"

// The ball and its occupant leave the upper shelf for the lower beach.
// Units are metres and seconds. The two collisions after the initial
// fall use shorter flight times as energy is absorbed by the basalt.
struct Descent {
    static constexpr int first=1630,impact=1660,second=1686,rest=1695,landing=1682,stop=1749;
    static constexpr float ground=-4.25f,ice=-4.111f,water=-4.513f;
    static constexpr float g=9.81f;
    static float lift(float f,float altitude){
        if(f<impact){
            float t=(f-first+1)/60.f;
            float end=(impact-first+1)/60.f;
            float v=(altitude-.5f*g*sq(end))/end;
            return altitude-v*t-.5f*g*sq(t);
        }
        if(f>=rest)return 0;
        float t=(f-(f<second?impact:second))/60.f;
        float end=(f<second?second-impact:rest-second)/60.f;
        return .5f*g*t*(end-t);
    }
    static float run(float f){
        // The horizontal velocity is constant before touching the bank.
        // Friction opposes the rolling motion until the last rebound.
        float t=(f-first+1)/60.f;
        float end=(rest-impact)/60.f;
        float contact=std::clamp((f-impact)/60.f,0.f,end);
        return 1.153f*(min(t,(impact-first+1)/60.f)+contact-.5f*sq(contact)/end);
    }
    static V path(V release,float f,float radius){
        V p=release+V{1,0,.106f}*run(f);
        p.y=ground+radius+lift(f,release.y-ground-radius);
        return p;
    }
    static float jolt(float f){
        float t=(f-impact)/60.f;
        return t<0?0:sin(t*57.f)*expf(-t*13.73f);
    }
    struct Lens {V eye,target;float focal,azimuth,elevation,roll;};
    static Lens camera(V p,float f,float ratio){
        float follow=ease(1632,1664,f);
        float lower=.273f*ease(1640,1664,f)+.727f*ease(1648,1667,f);
        float coast=ease(1653,1695,f);
        float pull=ease(1724,1748,f);
        float impactWave=jolt(f);
        float a=-.112f+.253f*follow-.173f*coast+.059f*pull;
        float e=-.464f+.282f*lower+.311f*coast-.056f*pull-.014f*impactWave;
        float roll=.044f-.114f*follow+.064f*coast-.041f*impactWave;
        V axis={sin(a)*cos(e),sin(e),cos(a)*cos(e)};
        V x=turn(norm(cross(-axis,Y)),-axis,roll);
        V y=cross(x,-axis);
        float shift=0.f;
        if(f>=1689){
            // Pan fractionally each time the guard finds his footing.
            float u=(f-1688.f)*.2f;
            shift=(floorf(u)+ease(.03f,.461f,frac(u)))*.0024f;
        }
        float u=.487f+.129f*follow+.115f*coast-.011f*pull+shift;
        float v=.338f+.104f*follow+.155f*lower-.061f*coast+.014f*pull+.039f*impactWave;
        v+=.019f*sin(shift*432.f);
        float d=6.486f-1.611f*follow-.317f*coast+.046f*pull-.103f*impactWave;
        float field=44.34f-.536f*follow-.3f*coast;
        float inv=tan(field*kPi/360.f);
        V aim=p-x*((2*u-1)*ratio*d*inv)-y*((1-2*v)*d*inv);
        aim.y-=.58f*lift(f,0.f)*(f>=impact);
        return {aim+axis*d,aim,field,a,e,roll};
    }
    static V foot(float f){
        float t=(f-first+1)/60.f;
        float end=(landing-first+1)/60.f;
        float u=min(t,end);
        float v=(-ice-.5f*g*sq(end))/end;
        return V{-.897f-.223f*ease(1630,1682,f),f<landing?-v*u-.5f*g*u*u:ice,
                 -.816f-1.633f*ease(1629,1672,f)};
    }
    static void guard(float f,Flight& view,Flight::Mesh &mesh,float sole){
        auto &s=view.actor;
        V p=foot(f);
        float leap=ease(1629,1653,f),unfold=ease(1656,1682,f);
        float bend=ease(1676,1684,f)*(1-ease(1684,1701,f));
        float raise=ease(1687,1732,f);
        float stance=ease(1667,1681,f);
        float lean=ease(1718,1748,f);
        V forward=norm(X+Z*.117f);
        Scene::Act act;
        act.energy=.512f+.221f*lean;
        act.punch=.621f-.327f*unfold+.17f*raise;
        act.crouch=.317f+.361f*leap-.419f*unfold+.543f*bend-.173f*raise;
        act.tilt=-.096f-.263f*leap+.347f*unfold;
        act.turn=.319f-.631f*leap+.424f*stance;
        act.lean=-.111f-.417f*leap+.59f*unfold+.263f*bend-.21f*lean;
        act.spread=.721f-.511f*stance;act.yield=leap*(1-.831f*stance);
        act.footLock=true;act.brace=true;
        act.toe=p+V{.312f,sole+.409f*leap*(1.f-stance),.202f};
        act.support=p+V{-.317f,sole+.372f*(1.f-stance),-.192f};
        act.lock=true;
        act.target=p+V{.642f-.331f*leap+.438f*unfold,1.29f+.513f*leap-.927f*unfold+.44f*raise,.167f};
        s.fighter(false,p,forward,act);
        view.emit(mesh,0);
    }
    static void beach(Flight& view,Flight::Mesh& mesh,float f){
        auto& s=view.actor;
        for(int side:{-1,1}){
            int material=side<0?SURFACE:BASALT;
            V pigment=rgb(side<0?0xa0e4fd:0x2a2034);
            auto point=[&](int i,int j){
                int hash=17*i+741*j+147;
                float z=.433f*(i-22);
                float x=side*(.361f+.204f*sin(z*2.131f)+.081f*sn(hash));
                x+=side*j*.607f;
                float height=side<0?ice:ground;
                float dist=side<0?len(V{x+1.451f,0,z+2.308f}):len(V{x-3.01f,0,z+.306f});
                float amp=ease(1.63f,2.46f,dist);
                float y=height+amp*(.066f*sn(hash+3)+.11f*sin(.871f*x+.7f*z));
                return V{x,y,z};
            };
            for(int i=0;i<32;i++)for(int j=0;j<14;j++){
                V a=point(i,j),b=point(i+1,j),c=point(i+1,j+1),d=point(i,j+1);
                if(side<0)s.quad(a,d,c,b,pigment,material);
                else s.quad(a,b,c,d,pigment,material);
                if(j==0)s.quad(a,b,b-Y*1.15f,a-Y*1.15f,pigment,material);
            }
            view.emit(mesh,side<0?21:22);
        }
        s.quad(V{-13,water,-35},V{-13,water,12},V{15,water,12},V{15,water,-35},rgb(0x386887),WAVE);
        view.emit(mesh,23);
        // Three rows of glacial peaks. Down-slope edges share their end
        // points along the entire front, so there are no gaps at the toes.
        for(int layer=0;layer<3;layer++){
            auto ridge=[&](int i,int j){
                float x=(i-37)*.574f;
                int key=layer*1697+i*43+j*129;
                float detail=.069f*sn(i*311+layer)+.213f*sn(i*214+layer*49);
                float h=1.211f+.603f*sin(x*.641f-1.8f*layer)
                       +.419f*cos(x*1.06f+.55f*layer)+.336f*sin(.233f*x)+detail;
                float crest=2.491f*expf(-sq((x+1.694f+layer*3.11f)/(2.339f+.367f*layer)));
                h+=crest+.421f*layer+.286f;
                float slope=j*.25f;
                float z=-13.126f-8.47f*layer+4.286f*slope+.424f*sn(key+9);
                float y=water+max(.621f,h)*(1.f-slope)-.184f-.535f*sq(slope);
                y+=.147f*sn(key)*sin(kPi*slope);
                return V{x+.173f*sn(key+2)-slope*1.32f,y,z};
            };
            for(int i=0;i<74;i++)for(int j=0;j<4;j++){
                V a=ridge(i,j),b=ridge(i+1,j),c=ridge(i+1,j+1),d=ridge(i,j+1);
                s.quad(a,d,c,b,rgb(0xb5dff1),SHELF);
            }
        }
        view.emit(mesh,21);
        for(int i=0;i<21;i++){
            int seed=551+i*16;
            float w=.317f+.674f*rnd(seed+3);
            float x=4.611f+.746f*rnd(seed+4)+.051f*i;
            V p=V{x,ground-.431f,-4.107f+i*.327f};
            s.crag(p,Y*(.898f+.811f*rnd(seed+12)),X,Z,w*.819f,w*.966f,true,seed);
        }
        view.emit(mesh,22);
    }
    static void eject(Flight& view,Flight::Mesh &mesh,float f,V origin){
        if(f<impact)return;
        auto &s=view.actor;
        for(int i=0;i<83;i++){
            int seed=81*i+179;
            float t=(f-impact)/60.f-.038f*rnd(seed+3);
            if(t<=0)continue;
            float a=2.399963f*i+.34f*sn(seed);
            V dir=X*cos(a)+Z*sin(a);
            V v=dir*(1.36f+1.833f*rnd(seed+6))+Y*(1.14f+2.271f*rnd(seed+9));
            V p=origin+dir*(.41f+.263f*rnd(seed+10))+v*t-Y*(.5f*g*t*t);
            float r=.024f+.063f*rnd(seed+4);
            if(p.y<ground-r)continue;
            V x=turn(X,dir,t*4.31f*sn(seed+11)),y=turn(Y,dir,t*4.31f*sn(seed+11));
            s.gem(p,V{.846f,.621f,1.284f}*r,rgb(0x322637),BASALT,6,4,x,y,cross(x,y),.183f);
        }
        view.emit(mesh,22);
    }
};
