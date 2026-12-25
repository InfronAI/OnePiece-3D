#include "direction.hpp"
#include "clasp.hpp"
#include "landfall.hpp"
#include "ricochet.hpp"
#include "ridgerun.hpp"
#include "delivery.hpp"
#include <cassert>
#include <iomanip>
#include <iostream>

// Print an end-to-end sample sheet for acoustic contacts. Timings are
// interpolated through the actual exposure map, not the unretimed clock.
constexpr float filmAspect=1902.f/1080.f;
using namespace std;
static void hit(const char* kind,int id,float f,float pan,float size=1.f,float speed=0.f){
    assert(isfinite(f)&&isfinite(pan)&&isfinite(size)&&isfinite(speed));
    cout<<kind<<','<<id<<','<<f<<','<<clamp(pan,-.91f,.91f)<<','<<size<<','<<speed<<'\n';
}
static float pan(Flight &view,V p){return view.screen(p).x*2.f-1.f;}
static void fingers(){
    int samples=0;
    for(int frame=Clasp::first;frame<Clasp::stop;frame++){
        float f=Clasp::exposure(frame);
        for(int i=0;i<4;i++){
            auto cc=Clasp::finger(f,i),steady=Clasp::finger(31.f,i);
            for(int j=0;j<3;j++)
                assert(fabsf(len(cc.joint[j+1]-cc.joint[j])-len(steady.joint[j+1]-steady.joint[j]))<.000002f);
            if(frame>=Clasp::touch){
                assert(len(steady.joint[3]-cc.joint[3])<.000002f);
                assert(fabsf(simd_length(cc.joint[3].yz)-Clasp::sleeve-cc.radius)<.000002f);
                samples++;
            }
        }
    }
    assert(samples==280);
    hit("clasp",0,Clasp::touch,0);
    cerr<<samples<<" fixed fingertip samples, invariant phalanx lengths.\n";
}
static void landing(){
    Flight v;Flight::Mesh m;
    TurnKick::build(TurnKick::contact,filmAspect,v,m);
    auto &s=v.actor;
    V boot=s.poses[0].toe[1];
    assert(fabsf(len(boot-s.poses[1].collar)-.13f)<.0001f);
    hit("collar",0,TurnKick::contact,pan(v,boot));
    auto mark=Landfall::knuckles();
    assert(fabsf(mark.touch.y)<.000001f);
    int held=0;
    for(int f=Landfall::back; f<=668; f++){
        Landfall::build(f,filmAspect,v,m);
        if(f==Landfall::back||f==Landfall::plant){
            int i=f==Landfall::back?0:1;
            hit("ledge",i,f,pan(v,Landfall::contact(i)));
        }
        V palm=s.poses[1].palm[1];
        V low=Y*2;
        // Read unprojected skin vertices, including knuckles behind the
        // near plane. The camera is moving through a banked landing.
        Scene sensor;
        sensor.begin(f,60,1902,1080,false);
        sensor.t=Landfall::clock(f)/60.f;
        Landfall::hot(sensor,Landfall::clock(f));
        assert(len(sensor.poses[1].palm[1]-palm)<.00001f);
        for(auto& vertex:sensor.vertices){
            if(vertex.pigment.w!=PEN&&vertex.pigment.w!=SKIN)continue;
            if(len(vertex.p-palm)<.18f&&vertex.p.y<low.y)low=vertex.p;
        }
        if(f>=Landfall::catchFrame){
            assert(len(palm-mark.palm)<.00002f);
            assert(fabsf(low.y)<.00002f);
            assert(fabsf(Landfall::height(low.x,low.z))<.00002f);
            held++;
        }else assert(low.y>.00001f);
        if(f==Landfall::catchFrame)hit("brace",0,f,pan(v,low));
    }
    assert(held==5);
    cerr<<held<<" frames bearing weight on the ground, f664–668.\n";
    Counterturn::build(Grip::touch,filmAspect,v,m,true);
    hit("catch",0,Grip::touch,pan(v,s.poses[0].palm[1]));
    Counterturn::build(Counterturn::contact,filmAspect,v,m,true);
    V belt=Counterturn::belt(s);
    assert(len(s.poses[0].toe[1]-belt)<.0001f);
    hit("belt",0,Counterturn::contact,pan(v,belt));
    Counterturn::build(Counterturn::frost,filmAspect,v,m,true);
    hit("freeze",0,Counterturn::frost,pan(v,Counterturn::core(v.tick)));
}
static float releaseFrame(float f,bool opening){
    int n=opening?2191:2221;
    while(Ricochet::exposure(n+1)<f)n++;
    return n+ramp(Ricochet::exposure(n),Ricochet::exposure(n+1),f);
}
static void fracture(){
    const auto &slab=KeelIce::body();
    double volume=0;
    for(auto &c:slab.cells)volume+=c.volume;
    assert(slab.cells.size()==58&&fabs(slab.volume-volume)<.00001);
    Flight v;Flight::Mesh mesh;
    for(bool opening:{true,false}){
        int contact=opening?2204:2242;
        Ricochet::build(contact,filmAspect,v,mesh);
        hit("break",opening?0:1,contact,pan(v,opening?KeelIce::incoming(v.tick):V{-.187f,1.374f,.221f}));
        for(int i=0;i<58;i++){
            auto &cell=slab.cells[i];
            V c=cell.centre;
            float onset=KeelIce::trigger(opening,cell,49139+97*i);
            float frame=releaseFrame(onset,opening);
            auto at=[&](float dt){return KeelIce::locate(cell,i,onset+dt,opening);};
            auto pt=[&](float dt){return at(dt).apply(c,c);};
            float r=at(0).scale;
            V point=pt(0);
            V velocity=(pt(1)-point)*60.f+Y*(4.905f/60.f);
            assert(len(pt(6)-point-velocity*.1f+Y*.04905f)<.00001f);
            assert(fabsf(r-at(10).scale)<.000001f);
            float size=cbrtf(cell.volume)*r;
            float p=pan(v,point+velocity*.042f);
            hit(opening?"firstIce":"secondIce",i,frame,p,size,len(velocity));
        }
    }
    cerr<<"58 fracture cells, combined volume "<<setprecision(9)<<volume
        <<", hull "<<slab.volume<<". Both releases checked for free fall.\n";
    Ricochet::build(Ricochet::landing,filmAspect,v,mesh);
    hit("shelf",0,Ricochet::landing,pan(v,Ricochet::shelfTop()));
}
static void chase(){
    Flight v;Flight::Mesh mesh;
    Delivery::build(Delivery::ground,filmAspect,v,mesh);
    hit("set",0,Delivery::ground,pan(v,v.actor.poses[1].ankle[1]));
    bool down[2]={};int steps=0,firm=0;
    for(int f=Pursuit::land;f<Pursuit::reverse;f++){
        Pursuit::build(f,filmAspect,v,mesh);
        for(int i=0;i<2;i++){
            bool support=frac(Pursuit::stride(v.tick)+(i?0.f:.5f))<.34f;
            if(support&&!down[i])hit("run",steps++,f,pan(v,v.actor.poses[1].ankle[i]));
            down[i]=support;
            firm+=int(support);
        }
    }
    assert(steps==6&&firm==47);
    for(int f:{Pursuit::launch,Pursuit::impact}){
        Pursuit::build(f,filmAspect,v,mesh);
        if(f==Pursuit::launch)hit("cast",0,f,pan(v,v.tip));
        else hit("spear",0,f,pan(v,v.fist));
    }
    for(int f:{Intercept::block,Intercept::wall}){
        Intercept::build(f,filmAspect,v,mesh);
        hit(f==Intercept::block?"glove":"wall",0,f,v.cues.hand.x*2-1);
    }
    cerr<<firm<<" planted samples over "<<steps<<" steps.\n";
}
int main(){
    assert(performancePass());
    cout<<fixed<<setprecision(7)<<"material,id,frame,pan,size,speed\n";
    fingers();landing();fracture();chase();
    int voiced=0,active=0;
    for(int f=0;f<4551;f++)for(bool hot:{false,true}){
        auto cue=StraitVoice::at(f,hot);
        voiced+=int(cue.jaw>0);
        active+=int(cue.jaw>50);
    }
    assert(active>500);
    cerr<<voiced<<" voice controls with jaw movement, "<<active<<" accented frames.\n";
}
