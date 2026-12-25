#include "direction.hpp"
#include <cassert>
#include "shelf.hpp"
#include "pinions.hpp"
#include "bastion.hpp"
#include "takeoff.hpp"
#include "parry.hpp"
#include "turnkick.hpp"
#include "ricochet.hpp"
#include "delivery.hpp"
#include "encase.hpp"
#include "outrush.hpp"
#include "hammerblow.hpp"
#include <map>
#include <array>
#include "splinters.hpp"
#include "skimming.hpp"
#include "intercept.hpp"
#include "counterturn.hpp"
#include "hatch.hpp"
#include "uplift.hpp"
#include "snap.hpp"
#include "breakline.hpp"
#include "bore.hpp"
#include "ridgerun.hpp"
#include "plunge.hpp"
#include "vault.hpp"
#include "downpour.hpp"
#include "shorebreak.hpp"
#include "whitecap.hpp"
#include "subglacial.hpp"
#include "breakoff.hpp"
#include "uphill.hpp"
#include "narrows.hpp"
#include "landfall.hpp"
#include "glide.hpp"
#include "gust.hpp"
#include "skydive.hpp"
#include "salvo.hpp"
#include "bowspray.hpp"
#include "reentry.hpp"
#include "clasp.hpp"
#include "rupture.hpp"
#include "shatter.hpp"
#include <cstring>

bool finite3(V v){return std::isfinite(v.x)&&std::isfinite(v.y)&&std::isfinite(v.z);}

// Project and unproject the wing in a rolled view. No edge should grow
// or shrink as a fragment moves. Adjacent cells must separate under load.
static void checkWing(){
    Rime wing;
    constexpr float aspect=1902.f/1080.f;
    Q lens={.513f,.481f,.861f,.055f};
    auto world=[&](Q clip){
        float x=clip.x*(.5f*aspect*lens.z),y=-clip.y*(.5f*lens.z);
        return V{cos(lens.w)*x-sin(lens.w)*y+(lens.x-.5f)*clip.w*16.f/9.f,
                 sin(lens.w)*x+cos(lens.w)*y+(lens.y-.5f)*clip.w,clip.w};
    };
    std::vector<float> edges;
    std::vector<Rime::Corner> sample;
    for(int f=3753;f<=3848;f++){
        wing.build(f,lens,aspect);
        auto& mesh=wing.mesh;
        if(f==3753||f==3848){assert(mesh.empty());continue;}
        assert(wing.cells.size()>200&&mesh.size()%3==0&&!mesh.empty());
        int moving=0;
        for(size_t i=0;i<mesh.size();i++){
            auto v=mesh[i];
            assert(finite3(v.clip.xyz)&&finite3(v.drawing.xyz)&&finite3(v.facet.xyz));
            assert(finite3(v.impulse.xyz)&&v.impulse.w==f&&v.clip.w>.4f);
            assert(v.clip.z>0&&v.clip.z<v.clip.w);
            V here=world(v.clip),next=world(mesh[i-i%3+(i+1)%3].clip);
            float edge=len(next-here);
            if(f==3754)edges.push_back(edge);
            else assert(fabsf(edge-edges.at(i))<1.1e-5f);
            V uv=V{here.x/here.z*.5625f+.5f,here.y/here.z+.5f,0};
            float travel=len(uv-V{v.drawing.x,v.drawing.y,0});
            if(v.drawing.w<0||f<3809)assert(travel<1.e-5f);
            if(travel>.01f)moving++;
        }
        if(f<3809)assert(moving==0);
        if(f>=3825)assert(moving>1000);
        if(f==3825)sample=mesh;
    }
    wing.build(3825,lens,aspect);
    assert(wing.mesh.size()==sample.size());
    assert(std::memcmp(wing.mesh.data(),sample.data(),sample.size()*sizeof(Rime::Corner))==0);
    printf("Checked %zu rigid fragments over 94 frames and a random seek\n",wing.cells.size());
}

using Pieces=std::vector<Rime::Corner>;
static constexpr float ratio=1902.f/1080.f;
static void sameMesh(const Pieces& a,const Pieces& b){
    assert(!a.empty()&&a.size()==b.size()&&a.size()%3==0);
    assert(!std::memcmp(a.data(),b.data(),a.size()*sizeof(Rime::Corner)));
}
static void checkVertex(const Rime::Corner& v){
    for(Q field:{v.clip,v.drawing,v.facet,v.impulse})
        assert(finite3(field.xyz)&&std::isfinite(field.w));
}
// Small depth raster for measuring the advancing freeze line.
struct GloveCoverage {
    static constexpr int W=317,H=180;
    struct Pixel {int layer;float inverse;};
    int hand=0,ice=0,loose=0;
    GloveCoverage(const Pieces &mesh){
        std::vector<Pixel> pixels(W*H);
        for(size_t i=0;i<mesh.size();i+=3){
            Q a=mesh[i].clip,b=mesh[i+1].clip,c=mesh[i+2].clip;
            auto pos=[](Q p){return Rime::P{(.5f+.5f*p.x/p.w)*W,(.5f-.5f*p.y/p.w)*H};};
            if(min(a.w,min(b.w,c.w))<.081f)continue;
            auto u=pos(a),v=pos(b),w=pos(c);
            int l=max(0,int(floorf(min(u.x,min(v.x,w.x))))),r=min(W-1,int(max(u.x,max(v.x,w.x))));
            int t=max(0,int(floorf(min(u.y,min(v.y,w.y))))),z=min(H-1,int(max(u.y,max(v.y,w.y))));
            if(l>r||t>z)continue;
            float det=Rime::area(v-u,w-u);
            if(fabsf(det)<.000001f)continue;
            for(int y=t;y<=z;y++)for(int x=l;x<=r;x++){
                Rime::P pt={x+.5f,y+.5f};
                float h=Rime::area(pt-u,w-u)/det,k=Rime::area(v-u,pt-u)/det;
                if(h<0.f||k<0.f||h+k>1.f)continue;
                float q=(1.f-h-k)/a.w+h/b.w+k/c.w;
                auto &s=pixels[W*y+x];
                if(q>s.inverse)s={int(mesh[i].drawing.y),q};
            }
        }
        for(auto p:pixels){
            hand+=p.layer==Encase::HAND;
            ice+=p.layer==Encase::GLAZE;
            loose+=p.layer==Encase::SHARD;
        }
    }
};
// Drop-in geometry used for the close-up must close on itself. A second
// face must visit each edge in the opposite direction, even at the thumb.
static void closedGlove(int f){
    Scene s;
    s.begin(f,60,1902,1080,false);
    Encase::glaze(s,Encase::exposure(f));
    using Point=std::array<float,3>;
    auto key=[](V p){return Point{p.x,p.y,p.z};};
    std::map<std::pair<Point,Point>,std::pair<int,int>> edges;
    for(size_t i=0;i<s.vertices.size();i+=3)for(int j=0;j<3;j++){
        auto a=key(s.vertices[i+j].p),b=key(s.vertices[i+(j+1)%3].p);
        assert(a!=b);
        auto& e=edges[std::minmax(a,b)];
        ++e.first;e.second+=a<b?1:-1;
    }
    assert(!edges.empty());
    for(auto& e:edges)assert(e.second.first==2&&e.second.second==0);
}
static void checkEncase(){
    using E=Encase;
    Flight view;
    Pieces mesh,still;
    float last=0,area=-1;
    int lens=0,bare=0,covered=0;
    for(int frame=E::first-1;frame<=E::stop;frame++){
        E::build(frame,ratio,view,mesh);
        if(frame<E::first||frame>=E::stop){assert(mesh.empty());continue;}
        for(auto& p:mesh)checkVertex(p);
        float f=view.tick;
        assert(f>last);last=f;
        auto k=E::mark(f);
        E::Arm a(k,ratio);
        assert(len(view.fist-a.hand)<.00001f);
        assert(fabsf(len(a.shoulder-a.elbow)-Scene::upperArm)<.00001f);
        assert(fabsf(len(a.joint-a.elbow)-Scene::forearm)<.00001f);
        assert(fabsf(dot(a.x,a.y))+fabsf(dot(a.y,a.z))+fabsf(dot(a.x,a.z))<.00001f);
        for(int i=0;i<5;i++){
            E::Digit d=i==4?E::thumb():E::knuckle(i);
            for(int j=0;j<3;j++){
                auto b=d.part(j);
                float length=len(a.place(b.b)-a.place(b.a));
                assert(length>.014f&&length<.055f);
                assert(len(a.unplace(a.place(b.a))-b.a)<.00001f);
            }
        }
        if(frame>=E::face){
            V e=E::seat(frame,ratio,k,view.actor.eye,a.joint);
            assert(fabsf(len(e-a.joint)-Scene::forearm)<.00001f);
            Q p=view.screen(e),portrait=E::portrait(frame);
            float x=1-portrait.x+(p.x-.5f)*portrait.z;
            float y=portrait.y+(p.y-.5f)*portrait.z;
            assert(fabsf(x-.188f)+fabsf(y-.383f)<.00001f);
            ++lens;
        }
        GloveCoverage pixels(mesh);
        if(frame>=2301){
            assert(pixels.hand==0);
            if(frame<2338)assert(pixels.ice>9500);
            ++covered;
        }else{
            float fraction=float(pixels.ice)/(pixels.hand+pixels.ice);
            assert(pixels.hand>631&&fraction>=area-.003f);
            if(frame==2282)assert(fraction<.11f);
            if(frame==2292)assert(fraction>.31f&&fraction<.64f);
            if(frame==2298)assert(fraction>.693f);
            area=fraction;
            ++bare;
        }
        if(frame==2292)still=mesh;
    }
    for(int f:{2281,2282,2287,2288,2291,2292,2297,2298,2301,2302,2318})closedGlove(f);
    E::build(2292,ratio,view,mesh);sameMesh(still,mesh);
    assert(lens==6&&bare==20&&covered==43);
    printf("Checked 11 closed ice shells, %d partial and %d covered fists and %d elbow registrations\n",bare,covered,lens);
}
static void checkParry(){
    Flight stage;
    Pieces mesh,impact;
    float clock=-1;
    for(int f=Parry::first-1;f<=Parry::stop;f++){
        Parry::build(f,ratio,stage,mesh);
        if(f<Parry::first||f==Parry::stop){assert(mesh.empty());continue;}
        bool hot=false,cold=false;
        float left=2.f,right=-1.f;
        for(auto &v:mesh){
            checkVertex(v);
            auto x=.5f+.5f*v.clip.x/v.clip.w;
            if(v.drawing.y==7){left=min(left,x);hot=true;}
            if(v.drawing.y==4){right=max(right,x);cold=true;}
        }
        assert(stage.cues.clock.x>clock);
        clock=stage.cues.clock.x;
        if(f>=535)assert(hot&&cold);
        if(f==Parry::contact-1)assert(left>right);
        if(f==Parry::contact){
            assert(left<=right);
            assert(fabsf(stage.cues.beak.y-stage.cues.hand.y)<.09f);
            impact=mesh;
        }
    }
    Parry::build(Parry::contact,ratio,stage,mesh);
    sameMesh(impact,mesh);
    puts("Checked 38 frames of the shield, incoming glove and contact at 549");
}

static void checkTurnKick(){
    Flight stage;
    Pieces mesh,impact;
    float clock=-1.f,closest=10.f;
    int mark=-1;
    for(int f=TurnKick::first-1;f<=TurnKick::stop;f++){
        TurnKick::build(f,ratio,stage,mesh);
        if(f<TurnKick::first||f==TurnKick::stop){assert(mesh.empty());continue;}
        assert(!mesh.empty()&&mesh.size()%3==0);
        assert(stage.cues.clock.x>clock);
        clock=stage.cues.clock.x;
        for(auto &v:mesh)checkVertex(v);
        auto &s=stage.actor;
        assert(s.poses[0].active&&s.poses[1].active==(f>=615));
        for(auto &p:s.poses)if(p.active)for(int side=0;side<2;side++){
            assert(fabsf(len(p.knee[side]-p.leg[side])-Scene::femur)<.0001f);
            assert(fabsf(len(p.knee[side]-p.ankle[side])-Scene::tibia)<.0001f);
            assert(fabsf(len(p.elbow[side]-p.shoulder[side])-Scene::upperArm)<.0001f);
            assert(fabsf(len(p.elbow[side]-p.wrist[side])-Scene::forearm)<.0001f);
        }
        if(f>=615){
            const float distance=len(s.poses[0].toe[1]-s.poses[1].collar);
            if(distance<closest){closest=distance;mark=f;}
        }
        if(f==TurnKick::contact){
            auto &cue=stage.cues;
            assert(len(cue.beak.xyz-cue.centre.xyz)<.0001f);
            assert(fabsf(cue.beak.w-cue.centre.w)<.0001f);
            impact=mesh;
        }
    }
    assert(mark==622&&fabsf(closest-.13f)<.0001f);
    TurnKick::build(TurnKick::contact,ratio,stage,mesh);
    sameMesh(impact,mesh);
    puts("Checked both rigs, 70 frames through the slab and boot contact at 622");
}
// Broad-phase boxes followed by edge/triangle intersection on every
// actor and cliff face. Test loose clothing as well as the skeleton.
struct FaceBox {
    V a,b,c,lo,hi;
    FaceBox(V a,V b,V c):a(a),b(b),c(c),lo(simd_min(a,simd_min(b,c))),hi(simd_max(a,simd_max(b,c))){}
    bool touches(V u,V v)const{
        V d=v-u,e=b-a,r=c-a,h=cross(d,r);
        float k=dot(e,h);
        if(fabsf(k)<1.e-9f)return false;
        V q=u-a;
        float x=dot(q,h)/k;
        if(x<0||x>1)return false;
        V normal=cross(q,e);
        float y=dot(d,normal)/k;
        if(y<0||x+y>1)return false;
        float t=dot(r,normal)/k;
        return t>=0&&t<=1;
    }
    bool overlaps(const FaceBox& q)const{
        return hi.x>=q.lo.x&&hi.y>=q.lo.y&&hi.z>=q.lo.z&&
               q.hi.x>=lo.x&&q.hi.y>=lo.y&&q.hi.z>=lo.z;
    }
    bool hits(const FaceBox& q)const{
        if(!overlaps(q))return false;
        return touches(q.a,q.b)||touches(q.b,q.c)||touches(q.c,q.a)||
               q.touches(a,b)||q.touches(b,c)||q.touches(c,a);
    }
};
static int sweepClearance(const Flight& stage,const Flight::Mesh& m){
    auto& s=stage.actor;
    auto world=[&](size_t i){
        auto p=m[i].clip;
        return s.eye+s.look*p.w+(s.right*(p.x*stage.aspect)+s.up*p.y)/s.view.eye.w;
    };
    std::vector<FaceBox> body;
    V lo={999,999,999},hi=-lo;
    for(size_t i=0;i<m.size();i+=3)if(m[i].drawing.y==Takeoff::LANCER||m[i].drawing.w==15){
        FaceBox t(world(i),world(i+1),world(i+2));
        lo=simd_min(lo,t.lo);hi=simd_max(hi,t.hi);
        body.push_back(t);
    }
    assert(!body.empty());
    int count=0;
    FaceBox limit(lo,hi,hi);
    for(size_t i=0;i<m.size();i+=3){
        int k=int(m[i].drawing.y);
        if(k!=3&&k!=Takeoff::PINNACLE&&k!=Takeoff::VOLCANIC&&k!=5&&
           k!=Bulkhead::WALL&&k!=Bulkhead::SHELL&&k!=Bulkhead::CRATER)continue;
        FaceBox face(world(i),world(i+1),world(i+2));
        // These two horizontal surfaces support the hand and boots.
        if(face.hi.y<.028f)continue;
        if(!face.overlaps(limit))continue;
        for(const auto& t:body)if(t.hits(face))count++;
    }
    return count;
}
static void checkBastion(){
    Flight stage;
    Pieces mesh,held;
    float clock=-1;
    float peak=-1;
    for(int f=149;f<=201;f++){
        Bastion::build(f,ratio,stage,mesh);
        if(f==149||f==201){assert(mesh.empty());continue;}
        assert(!mesh.empty()&&mesh.size()%3==0);
        bool glove=false,wall=false;
        for(auto &v:mesh){
            checkVertex(v);
            if(v.drawing.y==3)wall=true;
            if(v.drawing.y==5)glove=true;
        }
        assert(glove&&wall);
        assert(!sweepClearance(stage,mesh));
        const Scene& s=stage.actor;
        float soles[2][2]={{10,10},{10,10}};
        float palm=100;
        for(auto& v:mesh)if(v.drawing.y==0){
            Q q=v.clip;
            V pos=s.eye+s.look*q.w+(s.right*q.x*ratio+s.up*q.y)/s.view.eye.w;
            assert(pos.y>=.01498f);
            if(v.drawing.x==HIDE)
                for(int h=0;h<2;h++)for(int k=0;k<2;k++)
                    if(len(pos-s.poses[h].ankle[k])<.229f)
                        soles[h][k]=min(soles[h][k],pos.y);
            if(v.drawing.x==SKIN&&len(pos-s.poses[0].palm[1])<.204f){
                if(pos.y<.021f)assert(fabs(pos.x-.981f)<1.273f&&fabs(pos.z-1.139f)<.98f);
                palm=min(palm,pos.y);
            }
        }
        for(int k=0;k<2;k++){
            assert(fabs(soles[1][k]-.019f)<.00002f);
            if(f>=154)assert(fabs(soles[0][k]-.015f)<.00002f);
        }
        if(f<160)assert(palm>.018f);
        else{
            assert(fabs(palm-.015f)<.00002f);
            assert(len(s.poses[0].wrist[1]-Bastion::pressWrist(Bastion::coldFoot(1)))<.00001f);
        }
        assert(stage.cues.clock.x>clock);
        clock=stage.cues.clock.x;
        Q tip=stage.cues.beak,impact=stage.cues.centre;
        assert(finite3(tip.xyz)&&finite3(impact.xyz)&&tip.z>0.f);
        if(f>=163&&f<=176)assert(len(tip.xyz-impact.xyz)<.001f);
        if(f>=186)assert(tip.x>impact.x+.15f&&tip.y<impact.y);
        if(f==163)held=mesh;
        peak=max(peak,tip.x-impact.x);
    }
    assert(peak>.18f);
    Bastion::build(163,ratio,stage,mesh);
    sameMesh(held,mesh);
    puts("Checked the glove, wall contact and recoil for 51 frames");
}

static void checkFlight(){
    Flight flight;
    Pieces mesh,held;
    V foot[2]{};
    float previous=-1;
    for(int f=3244;f<=3342;f++){
        flight.build(f,ratio,mesh);
        if(f==3244||f==3342){assert(mesh.empty());continue;}
        assert(!mesh.empty()&&mesh.size()%3==0);
        assert(flight.tick>previous&&flight.tick<=96);
        previous=flight.tick;
        for(auto q:{flight.cues.hand,flight.cues.beak,flight.cues.centre}){
            assert(finite3(q.xyz)&&q.w>.1f&&q.z>0);
        }
        bool parts[5]{};
        for(auto &v:mesh){
            checkVertex(v);
            assert(v.drawing.w==12.f&&v.drawing.y>=0&&v.drawing.y<=4);
            parts[int(v.drawing.y)]=true;
        }
        assert(parts[0]&&parts[1]&&parts[3]);
        assert(parts[2]==(flight.tick>=29.f));
        auto &pose=flight.actor.poses[0];
        assert(pose.active&&len(pose.palm[1]-flight.fist)<.0001f);
        for(int j=0;j<2;j++){
            assert(fabsf(len(pose.elbow[j]-pose.shoulder[j])-Scene::upperArm)<.0001f);
            assert(fabsf(len(pose.wrist[j]-pose.elbow[j])-Scene::forearm)<.0001f);
            if(f==3245)foot[j]=pose.ankle[j];
            assert(len(foot[j]-pose.ankle[j])<.0001f);
        }
        if(f==3323)held=mesh;
    }
    flight.build(3323,ratio,mesh);
    sameMesh(held,mesh);
    puts("Checked actor, ice armour, wing release and camera over 97 frames");
}

static void checkPinions(){
    Pieces mesh,sample;
    constexpr int split=8*3;
    float lengths[295][split]{};
    Q lens={.565f,.473f,.706f,-.19f};
    auto unproject=[&](Q v){
        float x=.5f*v.x*ratio*lens.z,y=-.5f*v.y*lens.z;
        return V{x*cos(lens.w)-y*sin(lens.w)+(lens.x-.5f)*v.w*Pinions::aspect0,
                 x*sin(lens.w)+y*cos(lens.w)+(lens.y-.5f)*v.w,v.w};
    };
    int seen=0;
    static_assert(Pinions::stop==Reentry::first);
    for(int f=3635;f<=Pinions::stop;f++){
        auto target=Pinions::contact(f);
        assert(target.x>0&&target.x<1&&target.y>0&&target.y<1);
        Pinions::build(f,lens,ratio,mesh);
        if(f<3646||f>=Pinions::stop){assert(mesh.empty());continue;}
        assert(!mesh.empty()&&mesh.size()%split==0);
        for(size_t i=0;i<mesh.size();i++){
            auto &v=mesh[i];
            checkVertex(v);
            assert((v.drawing.w==10||v.drawing.w==11)&&v.clip.w>0&&v.clip.z>0&&v.clip.z<v.clip.w);
            int id=int(v.impulse.w);
            assert(id>=0&&id<295);
            auto &distance=lengths[id][i%split];
            V p=unproject(v.clip),q=unproject(mesh[i-(i%3)+(i+1)%3].clip);
            if(distance==0.f){
                if(i%split==0)seen++;
                distance=len(p-q);assert(distance>0);
            }else assert(fabsf(distance-len(p-q))<1.e-5f);
        }
        if(f==3682)sample=mesh;
    }
    Pinions::build(3682,lens,ratio,mesh);
    sameMesh(sample,mesh);
    assert(seen==295);
    printf("Checked the motion of %d tapered quills over 50 frames\n",seen);
}

// Derive the point of contact from the raster input, not the ankle
// targets. Verify that actual support triangles exist under each boot.
static bool supported(const Pieces& mesh,V p,bool hot,bool raised=false,int material=-1){
    auto crossXZ=[](V a,V b){return a.x*b.z-a.z*b.x;};
    for(size_t i=0;i<mesh.size();i+=3){
        auto& v=mesh[i];
        if(raised){
            if(int(v.drawing.y)!=(material>=0?material:(hot?12:10))||
               int(v.drawing.x)!=(hot&&(material<0||material==22||material==6||material==Vault::STONE_FLOOR||material==Landfall::LEDGE||material==Crossing::ROCK)?BASALT:SURFACE))continue;
        }else if(int(v.drawing.w)!=int(hot?Shelf::ROCK:Shelf::ICE_TOP))continue;
        V a=v.impulse.xyz,b=mesh[i+1].impulse.xyz,c=mesh[i+2].impulse.xyz;
        float den=crossXZ(b-a,c-a);
        if(fabsf(den)<1.e-7f)continue;
        float u=crossXZ(p-a,c-a)/den,w=crossXZ(b-a,p-a)/den;
        if(u<0||w<0||u+w>1)continue;
        if(fabsf((a+(b-a)*u+(c-a)*w).y-p.y)<.0001f)return true;
    }
    return false;
}
static void checkRicochet(){
    Flight view;
    Pieces mesh,held;
    V still[2]{};
    float tick=-1;
    int boots=0;
    for(int f=Ricochet::first-1;f<=Ricochet::stop;f++){
        Ricochet::build(f,ratio,view,mesh);
        if(f<Ricochet::first||f==Ricochet::stop){assert(mesh.empty());continue;}
        assert(!mesh.empty()&&mesh.size()%3==0);
        assert(view.cues.clock.x>tick);tick=view.cues.clock.x;
        auto &s=view.actor;
        const bool drawn=f>=Ricochet::cut+2&&f<Ricochet::reverse;
        assert(s.poses[0].active==!drawn&&s.poses[1].active==!drawn);
        V soles[2]={Y*10.f,Y*10.f};
        for(auto &v:mesh){
            checkVertex(v);
            if(f<Ricochet::landing||int(v.drawing.x)!=HIDE||v.drawing.y!=0)continue;
            auto p=s.eye+s.look*v.clip.w+(s.right*(v.clip.x*ratio)+s.up*v.clip.y)/s.view.eye.w;
            if(p.x>-2.f)continue;
            assert(fabsf(p.y-v.impulse.w)<.0001f);
            auto &ankles=s.poses[0].ankle;
            const int boot=len(p-ankles[0])<len(p-ankles[1])?0:1;
            if(p.y<soles[boot].y)soles[boot]=p;
        }
        if(f>=Ricochet::landing)for(int b:{0,1}){
            assert(fabsf(soles[b].y-Ricochet::shelfTop().y)<.0001f);
            assert(supported(mesh,soles[b],false,true));
            if(f==Ricochet::landing)still[b]=s.poses[0].ankle[b];
            assert(len(still[b]-s.poses[0].ankle[b])<.0001f);
            boots++;
        }
        if(f==Ricochet::letsGo)held=mesh;
    }
    Ricochet::build(Ricochet::letsGo,ratio,view,mesh);
    sameMesh(held,mesh);
    printf("Checked falling ice, deflection and %d boot contacts on the ledge\n",boots);
}
// Signed barycentric tests locate the projection onto the face. If the
// projection is outside, the closest point is on one of the three edges.
static float triangleDistance(V p,V a,V b,V c){
    V n=cross(b-a,c-a);
    if(dot(n,n)>1.e-15f&&dot(n,cross(b-a,p-a))>=0.f&&
            dot(n,cross(c-b,p-b))>=0.f&&dot(n,cross(a-c,p-c))>=0.f)
        return fabsf(dot(n,p-a))/len(n);
    auto edge=[&](V u,V v){
        V d=v-u;
        return len(p-u-d*sat(dot(p-u,d)/max(1.e-16f,dot(d,d))));
    };
    return min(edge(a,b),min(edge(b,c),edge(c,a)));
}
// Resolve the first opaque triangle at a specific image point. Match
// perspective depth interpolation, even on steeply angled surfaces.
struct Sightline {
    float depth=1.e5f;
    int layer=-1,surface=-1,pigment=-1;
    Sightline(const Pieces &mesh,Q screen){
        Rime::P point={2*screen.x-1,1-2*screen.y};
        for(size_t i=0;i<mesh.size();i+=3){
            Q a=mesh[i].clip,b=mesh[i+1].clip,c=mesh[i+2].clip;
            if(min(a.w,min(b.w,c.w))<.081f)continue;
            Rime::P x=a.xy/a.w,k=b.xy/b.w,g=c.xy/c.w;
            float den=Rime::area(k-x,g-x);
            if(fabsf(den)<1.e-10f)continue;
            float u=Rime::area(point-x,g-x)/den,w=Rime::area(k-x,point-x)/den;
            if(u<0||w<0||u+w>1)continue;
            float d=1/((1-u-w)/a.w+u/b.w+w/c.w);
            if(d<depth){
                depth=d;layer=mesh[i].drawing.w;
                surface=mesh[i].drawing.y;pigment=mesh[i].drawing.x;
            }
        }
    }
};
static void checkOutrush(){
    using R=Outrush;
    static_assert(R::stop==Delivery::first);
    Flight view;Pieces mesh,sample;
    float last=-9;
    int clear=0,seen=0;
    for(int f=R::first-1;f<=R::stop;f++){
        R::build(f,ratio,view,mesh);
        if(f<R::first||f==R::stop){assert(mesh.empty());continue;}
        auto k=R::tracking(f);
        assert(view.tick==f&&fabsf(view.cues.hand.x-k.x)<.00001f);
        assert(view.cues.beak.x>last);last=view.cues.beak.x;
        for(auto& q:mesh){
            checkVertex(q);
            assert(q.clip.w>.36f);
        }
        if(f<R::clear){
            // The focus mark is the near iris on Art10a drawing 93.
            // Even at forward extension the fist cannot cover it.
            Q p=view.cues.wind;
            assert(p.x>.64f&&p.x<1.f&&p.y>.21f&&p.y<.416f);
            assert(Sightline(mesh,p).layer==-1);
            ++clear;
        }
        if(f==2358)sample=mesh;
        if(f>=2362)for(int j=0;j<29;j++){
            Sightline ray(mesh,Q{.004f+.992f*j/28.f,.5f,0,0});
            assert(ray.surface==Encase::GLAZE||ray.surface==R::WAKE||ray.surface==R::SALT);
            ++seen;
        }
    }
    R::build(2358,ratio,view,mesh);sameMesh(sample,mesh);
    assert(seen==290&&clear==8);
    printf("Checked the guard's %d clear eye positions and %d projections across the ice jet\n",clear,seen);
}
static void checkConfront(){
    using C=Confront;
    static_assert(Delivery::stop==C::first);
    Flight v;Pieces mesh,last;
    float prev=-1,gap=10;
    int open=0,meets=0;
    for(int frame=C::first-1;frame<=C::stop;frame++){
        C::build(frame,ratio,v,mesh);
        if(frame<C::first||frame==C::stop){assert(mesh.empty());continue;}
        assert(v.tick>prev&&v.cues.clock.x==frame);
        prev=v.tick;
        // Check the two points on the rendered triangle soup, including
        // after single-precision translation to the camera's frame.
        float dist[2]={10,10},right=2,left=-1;
        int vent=0,bits=0;
        for(size_t i=0;i<mesh.size();i+=3){
            for(int j=0;j<3;j++){checkVertex(mesh[i+j]);assert(mesh[i+j].clip.w>.1f);}
            int layer=int(mesh[i].drawing.y);
            if(layer==C::VAPOUR)++vent;
            if(layer==C::SPALL)++bits;
            if(layer!=C::ICE_HAND&&(layer!=C::FURNACE||int(mesh[i].drawing.x)!=LAVA))continue;
            int hot=layer==C::FURNACE;
            V a=mesh[i].impulse.xyz,b=mesh[i+1].impulse.xyz,c=mesh[i+2].impulse.xyz;
            for(V p:{a,b,c}){
                float x=v.screen(p).x;
                if(hot)right=min(right,x);else left=max(left,x);
            }
            dist[hot]=min(dist[hot],triangleDistance(hot?v.tip:v.fist,a,b,c));
        }
        assert(dist[0]<.00004f&&dist[1]<.00004f);
        assert(v.cues.wind.z==LAVA);
        if(frame<C::hit){
            assert(!vent&&!bits&&right>left);
            assert(len(v.fist-v.tip)<gap&&len(v.fist-v.tip)>.01f);
            gap=len(v.fist-v.tip);++open;
        }else{
            assert(vent&&(frame==C::hit||bits));
            assert(len(v.fist-v.tip)<.00001f);
            assert(left>=right&&fabsf(v.cues.hand.x-.5f)<.05f);
            ++meets;
        }
        if(frame==C::hit)last=mesh;
    }
    C::build(C::hit,ratio,v,mesh);sameMesh(last,mesh);
    assert(open==7&&meets==30);
    printf("Checked %d projected air gaps, %d ice/basalt contacts and repeatable ejecta\n",open,meets);
}
static void checkCrossing(){
    using C=Crossing;
    Flight v;
    Pieces mesh,sample;
    V planted[2][2]={};
    float last=0,prev=1.e5f;
    int locks=0,supports=0,aloft=0,sights=0;
    for(int f=C::first-1;f<=C::stop;f++){
        C::build(f,ratio,v,mesh);
        if(f<C::first||f==C::stop){assert(mesh.empty());continue;}
        assert(v.tick>last);last=v.tick;
        auto &s=v.actor;
        V soles[2][2]={{100.f*Y,100.f*Y},{100.f*Y,100.f*Y}};
        float touch[2]={10,10};
        for(size_t i=0;i<mesh.size();i+=3){
            auto &t=mesh[i];
            int k=t.drawing.y;
            if(f<C::crack&&(k==C::BLUE||k==C::HOUND)){
                int h=k==C::HOUND;
                V a=t.impulse.xyz,b=mesh[i+1].impulse.xyz,c=mesh[i+2].impulse.xyz;
                if(max(a.x,max(b.x,c.x))<v.fist.x-.01f||min(a.x,min(b.x,c.x))>v.fist.x+.01f)continue;
                touch[h]=min(touch[h],triangleDistance(v.fist,a,b,c));
            }
            for(int j=0;j<3;j++){
                auto &q=mesh[i+j];
                checkVertex(q);
                if(q.drawing.w!=4||q.drawing.x!=HIDE)continue;
                int h=q.drawing.y;
                Q e=q.clip;
                V p=s.eye+s.look*e.w+(s.right*ratio*e.x+s.up*e.y)/s.view.eye.w;
                const auto& a=s.poses[h];
                int side=len(p-a.ankle[0])>len(p-a.ankle[1]);
                if(p.y<soles[h][side].y)soles[h][side]=p;
            }
        }
        if(f<C::crack){
            assert(touch[0]<.00003f&&touch[1]<.00003f);
            ++locks;
        }
        for(int h=0;h<2;h++)for(int b=0;b<2;b++){
            auto &a=s.poses[h];
            assert(a.active);
            assert(fabsf(len(a.elbow[b]-a.shoulder[b])-Scene::upperArm)<.0001f);
            assert(fabsf(len(a.elbow[b]-a.wrist[b])-Scene::forearm)<.0001f);
            V p=soles[h][b];
            if(f<=C::release(h)){
                if(f==C::first)planted[h][b]=a.ankle[b];
                assert(len(planted[h][b]-a.ankle[b])<.0001f);
                assert(fabsf(p.y)<.0001f&&supported(mesh,p,h,true,h?C::ROCK:C::PIER));
                supports++;
            }else{
                assert(p.y>.001f&&p.y<1.14f);
                ++aloft;
            }
        }
        if(f>=2103)for(int h=0;h<2;h++)for(V target:{s.poses[h].head,s.poses[h].collar}){
            Q p=v.screen(target);
            assert(p.x>0&&p.x<1&&p.y>0&&p.y<1);
            Sightline sight(mesh,p);
            assert(sight.layer==4&&sight.surface==h);
            ++sights;
        }
        if(f>2143){
            float gap=C::center(f,true).x-C::center(f,false).x;
            assert(gap<=prev&&gap>3);
            if(f>2174)assert(gap<prev);
            prev=gap;
        }
        if(f==2137)sample=mesh;
    }
    assert(locks==42&&supports==338&&aloft==58&&sights==352);
    C::build(2137,ratio,v,mesh);sameMesh(sample,mesh);
    // Compare the full-size shot with the final wide pose on the cut.
    Flight wide;
    wide.actor.begin(C::stop,60,1902,1080,false);
    wide.aspect=ratio;
    C::cast(wide,mesh,C::stop);
    Ricochet::build(C::stop,ratio,v,mesh);
    for(int h=0;h<2;h++){
        auto &a=wide.actor.poses[h],&b=v.actor.poses[h];
        assert(len(a.head-b.head)<.0001f&&len(a.hip-b.hip)<.0001f);
        for(int j=0;j<2;j++){
            assert(len(a.palm[j]-b.palm[j])<.0001f);
            assert(len(a.ankle[j]-b.ankle[j])<.0001f);
        }
    }
    assert(len(C::block(C::stop)-V{.004f,2.447f-.924f*ease(2190,2205,C::stop),.127f})<.0001f);
    for(int j=0;j<119;j++){
        V p=4.31f*randomVec(j*47+158);
        C::Piece piece(p,j%2,C::shutter(2134+j%55));
        V b=p+randomVec(72*j);
        assert(fabsf(len(b-p)-len(piece.at(b)-piece.at(p)))<.00001f);
    }
    printf("Checked %d contacts between the beak and jaw, %d planted soles, %d free boots, %d sightlines and both actors at the cut\n",locks,supports,aloft,sights);
}
static void checkSplinters(){
    auto &sheet=Splinters::floe();
    assert(sheet.size()==Splinters::fragments);
    float total=0;
    for(auto &piece:sheet){
        assert(piece.rim.size()>=3);
        V p=piece.rim.back();
        for(V q:piece.rim){
            assert(len(piece.at(q,Splinters::breakAt)-q)<.00001f);
            float area=cross(p-piece.mid,q-piece.mid).z*.5f;
            assert(area>0);
            total+=area;
            for(float f:{1419.f,1424.f,1441.f,1475.f})
                assert(fabsf(len(piece.at(p,f)-piece.at(q,f))-len(p-q))<.00001f);
            p=q;
        }
        // After release every point shares the ballistic centre of mass.
        V a=piece.at(piece.mid,1430),b=piece.at(piece.mid,1436),c=piece.at(piece.mid,1442);
        assert(len(a-2.f*b+c+.0981f*Y)<.00001f);
    }
    assert(fabsf(total-3.28f*3.28f*1.41f)<.0001f);
    Flight view;
    Pieces mesh,still;
    float clock=-1,closest=10.f;
    for(int f=Splinters::first-1;f<=Splinters::stop;f++){
        Splinters::build(f,ratio,view,mesh);
        if(f<Splinters::first||f==Splinters::stop){assert(mesh.empty());continue;}
        assert(view.cues.clock.x>clock);clock=view.cues.clock.x;
        bool ice=false,hot=false;
        for(auto &v:mesh){
            checkVertex(v);
            ice|=v.drawing.y==13;hot|=v.drawing.y==14;
        }
        assert(ice&&hot==(f>Splinters::breakAt));
        auto &guard=view.actor.poses[0];
        assert(guard.active==(f>=Splinters::guardAt));
        if(guard.active){
            assert(len(view.screen(guard.head).xyz-view.cues.beak.xyz)<.00001f);
            for(size_t i=0;i<mesh.size();i+=3){
                if(mesh[i].drawing.y!=14||int(mesh[i].drawing.x)!=LAVA)continue;
                V a=mesh[i].impulse.xyz,b=mesh[i+1].impulse.xyz,c=mesh[i+2].impulse.xyz;
                closest=min(closest,triangleDistance(guard.head,a,b,c));
            }
        }
        if(f==1447)still=mesh;
    }
    assert(closest>.193f&&closest<.317f);
    Splinters::build(1447,ratio,view,mesh);
    sameMesh(still,mesh);
    printf("Checked %zu ice cells, flight paths and the guard's sidestep (head to lava %.4f)\n",
           sheet.size(),closest);
}
static void checkDelivery(){
    Flight view;
    Pieces mesh,held;
    V planted[2][2]{};
    int contacts[2]{},portrait=0,ice=0,lavaFaces=0,openings=0;
    float clock=-1.f;
    for(int f=Delivery::first-1;f<=Delivery::stop;f++){
        Delivery::build(f,ratio,view,mesh);
        if(f<Delivery::first||f==Delivery::stop){assert(mesh.empty());continue;}
        auto &s=view.actor;
        assert(view.cues.clock.x>clock);clock=view.cues.clock.x;
        assert(!mesh.empty()&&mesh.size()%3==0);
        assert(s.poses[0].active&&s.poses[1].active);
        // Check visibility on the final triangles, including the cape,
        // flying cinders and bending gas strands. The head must be in front
        // of its mark by at most one face radius for the entire shot.
        Q head=view.screen(s.poses[0].head);
        Sightline face(mesh,head);
        assert(head.x>.113f&&head.x<.214f&&head.y>.227f&&head.y<.389f);
        assert(face.surface==0&&fabsf(face.depth-head.w)<.192f);
        ++portrait;
        if(f>=2428){
            auto p=view.cues.beak;
            Sightline glove(mesh,p);
            assert(glove.surface==Encase::GLAZE&&fabsf(glove.depth-p.w)<.211f);
            assert(p.y>head.y+.025f);
            ++ice;
        }
        const int start[2]={Delivery::first,Delivery::ground};
        const V base[2]={Delivery::high(),Delivery::low()};
        V soles[2][2]={{10.f*Y,10.f*Y},{10.f*Y,10.f*Y}};
        bool lava=false;
        for(auto &v:mesh){
            checkVertex(v);
            if(int(v.drawing.y)==11)lava=true;
            if(int(v.drawing.x)!=HIDE||v.drawing.y!=0.f)continue;
            V p=s.eye+s.look*v.clip.w+(s.right*(v.clip.x*ratio)+s.up*v.clip.y)/s.view.eye.w;
            assert(fabsf(p.y-v.impulse.w)<.0001f);
            int who=p.x>-2.f;
            auto &ankles=s.poses[who].ankle;
            int boot=len(p-ankles[0])<len(p-ankles[1])?0:1;
            if(p.y<soles[who][boot].y)soles[who][boot]=p;
        }
        if(f<2388)assert(!lava);
        if(f>=2391)assert(lava);
        for(int hot:{0,1}){
            auto& actor=s.poses[hot];
            for(int b:{0,1}){
                assert(fabsf(len(actor.shoulder[b]-actor.elbow[b])-Scene::upperArm)<.0001f);
                assert(fabsf(len(actor.elbow[b]-actor.wrist[b])-Scene::forearm)<.0001f);
                if(f<start[hot]||(!hot&&f>2427))continue;
                if(f==start[hot])planted[hot][b]=actor.ankle[b];
                assert(len(actor.ankle[b]-planted[hot][b])<.0001f);
                // The flying camera overtakes the hot bank during the punch.
                if(view.project(actor.ankle[b]).w<.39f)continue;
                V p=soles[hot][b];
                assert(fabsf(p.y-base[hot].y)<.0001f);
                assert(supported(mesh,p,hot,true));
                contacts[hot]++;
            }
        }
        if(f==Delivery::release)held=mesh;
        auto fistClear=[&]{
            if(f<Delivery::release)return;
            auto p=view.cues.centre;
            Sightline fist(mesh,p);
            assert(fist.surface==11&&fist.depth<p.w+.064f);
            ++lavaFaces;
        };
        fistClear();
        if(Delivery::sampleBoth(f)){
            Delivery::build(f,ratio,view,mesh,true);
            assert(view.tick>Delivery::timing(f-1)&&view.tick<clock);
            Sightline visible(mesh,view.screen(view.actor.poses[0].head));
            assert(visible.surface==0);
            if(f>=2428){
                Sightline glove(mesh,view.cues.beak);
                assert(glove.surface==Encase::GLAZE);
            }
            fistClear();
            ++openings;
        }
    }
    assert(contacts[0]==2*(2428-Delivery::first)&&contacts[1]>=70);
    Delivery::build(Delivery::release,ratio,view,mesh);
    sameMesh(held,mesh);
    assert(portrait==76&&ice==20&&openings==42&&lavaFaces==47);
    printf("Checked %d shutter openings and %d clear lines to the basalt fist\n",openings,lavaFaces);
    printf("Checked %d visible faces and %d ice glove projections in pursuit\n",portrait,ice);
    printf("Checked landing, arm lengths and planted feet on ice (%d) and basalt (%d)\n",
           contacts[0],contacts[1]);
}
// The frost sleeve and the lava shell are both highly irregular. Check
// their actual raster triangles in world coordinates at each contact.
struct Face3 {
    V p[3],low,high;
    Face3(V a,V b,V c):p{a,b,c},low(simd_min(a,simd_min(b,c))),high(simd_max(a,simd_max(b,c))){}
    bool pierced(V a,V b)const{
        V u=p[1]-p[0],v=p[2]-p[0],n=cross(u,v);
        float h=dot(n,a-p[0]),k=dot(n,b-p[0]);
        if(h*k>0||fabsf(h-k)<1.e-12f)return false;
        V x=mix(a,b,h/(h-k));
        for(int j=0;j<3;j++)if(dot(cross(p[(j+1)%3]-p[j],x-p[j]),n)<0)return false;
        return true;
    }
    bool crosses(const Face3& other)const{
        for(int d=0;d<3;d++)
            if(high[d]<other.low[d]||other.high[d]<low[d])return false;
        for(int j=0;j<3;j++)if(pierced(other.p[j],other.p[(j+1)%3])||other.pierced(p[j],p[(j+1)%3]))return true;
        return false;
    }
};
static bool meets(const Flight& view,const Flight::Mesh& mesh,int kind,int incoming=19,int material=LAVA){
    std::vector<Face3> target,weapon;
    V lo={1e5f,1e5f,1e5f},hi=-lo;
    auto& s=view.actor;
    for(size_t i=0;i<mesh.size();i+=3){
        auto &p=mesh[i];
        auto pos=[&](const Rime::Corner& v)->V{
            if(v.drawing.y>=5&&v.drawing.y!=Glide::FEATHERS)return v.impulse.xyz;
            return s.eye+s.look*v.clip.w+(s.right*v.clip.x*view.aspect+s.up*v.clip.y)/s.view.eye.w;
        };
        if(p.drawing.y==kind)target.emplace_back(pos(p),pos(mesh[i+1]),pos(mesh[i+2]));
        if(p.drawing.y==incoming&&int(p.drawing.x)==material){
            weapon.emplace_back(pos(p),pos(mesh[i+1]),pos(mesh[i+2]));
            lo=simd_min(lo,weapon.back().low);
            hi=simd_max(hi,weapon.back().high);
        }
    }
    assert(!target.empty()&&!weapon.empty());
    for(auto &b:target){
        if(b.low.x>hi.x||b.high.x<lo.x||b.low.y>hi.y||b.high.y<lo.y||b.low.z>hi.z||b.high.z<lo.z)continue;
        for(auto &a:weapon)if(a.crosses(b))return true;
    }
    return false;
}
static void checkIntercept(){
    Flight view;
    Pieces mesh,sample;
    float clock=-1;
    for(int f=Intercept::first-1;f<=Intercept::stop;f++){
        Intercept::build(f,ratio,view,mesh);
        if(f<Intercept::first||f==Intercept::stop){assert(mesh.empty());continue;}
        assert(view.tick>clock);clock=view.tick;
        assert(view.actor.poses[1].active&&mesh.size()%3==0&&!mesh.empty());
        for(auto& v:mesh)checkVertex(v);
        auto& a=view.actor.poses[1];
        for(int j:{0,1}){
            assert(fabsf(len(a.shoulder[j]-a.elbow[j])-Scene::upperArm)<.0001f);
            assert(fabsf(len(a.elbow[j]-a.wrist[j])-Scene::forearm)<.0001f);
        }
        if(f>=Intercept::reverse&&f<=Intercept::block+1)
            assert(meets(view,mesh,4)==(f>=Intercept::block));
        if(f>=2990&&f<=Intercept::wall+1)
            assert(meets(view,mesh,18)==(f>=Intercept::wall));
        if(f==Intercept::wall)sample=mesh;
    }
    Intercept::build(Intercept::wall,ratio,view,mesh);
    sameMesh(sample,mesh);
    puts("Checked the aerial turn and first surface contacts on frames 2969 and 3003");
}
static void checkCounterturn(){
    Flight view;
    Pieces mesh,held;
    V rear=O,front=O;
    int supportedFrames=0,inside=0,rocks=0,shore=0;
    V stand[2]={O,O};
    float last=0;
    for(int f=Counterturn::first-1;f<=Counterturn::stop;f++){
        Counterturn::build(f,ratio,view,mesh);
        if(f<Counterturn::first||f==Counterturn::stop){assert(mesh.empty());continue;}
        auto &s=view.actor;
        auto &ice=s.poses[0];
        assert(!mesh.empty()&&mesh.size()%3==0&&view.tick>last);
        last=view.tick;
        assert(s.poses[1].active&&ice.active==(view.tick<1589.f||f>=Counterturn::release));
        for(auto &p:s.poses)if(p.active)for(int j=0;j<2;j++){
            assert(fabsf(len(p.elbow[j]-p.shoulder[j])-Scene::upperArm)<.0001f);
            assert(fabsf(len(p.wrist[j]-p.elbow[j])-Scene::forearm)<.0001f);
            assert(fabsf(len(p.knee[j]-p.leg[j])-Scene::femur)<.0001f);
            assert(fabsf(len(p.ankle[j]-p.knee[j])-Scene::tibia)<.0001f);
        }
        V centre=Counterturn::core(view.tick);
        auto q=view.screen(centre);
        assert(len(q.xyz-view.cues.centre.xyz)<.0001f);
        assert(q.w>Counterturn::radius);
        int who=1;
        V soles[2][2]={{10.f*Y,10.f*Y},{10.f*Y,10.f*Y}};
        for(auto &v:mesh){
            checkVertex(v);
            int kind=int(v.drawing.y);
            if(kind!=0&&kind!=19)continue;
            V p=kind==19?v.impulse.xyz:
                s.eye+s.look*v.clip.w+(s.right*(v.clip.x*ratio)+s.up*v.clip.y)/s.view.eye.w;
            if(f>=Counterturn::prison&&(who||kind==19))
                assert(len(p-centre)<Counterturn::radius);
            if(kind==19){who=0;continue;}
            if(int(v.drawing.x)!=HIDE)continue;
            auto &ankles=s.poses[who].ankle;
            int b=len(p-ankles[1])<len(p-ankles[0]);
            if(len(p-ankles[b])<.237f&&p.y<soles[who][b].y)soles[who][b]=p;
        }
        if(f>=Counterturn::prison)inside++;
        if(f>=Counterturn::release){
            // Centre minus radius is the moving tangent point. On contact
            // the tangent must belong to an actual basalt triangle.
            V tangent=centre-Y*Counterturn::radius;
            float gap=tangent.y-Descent::ground;
            int t0=Descent::impact,t1=Descent::second,t2=Descent::rest;
            bool hit=f==t0||f==t1||f>=t2;
            if(hit){
                assert(fabsf(gap)<.00001f&&supported(mesh,tangent,true,true,22));
                rocks++;
            }else assert(gap>.00001f);
            if(f<t2&&f!=t0&&f!=t1){
                V a=Counterturn::core(f-1),b=Counterturn::core(f+1);
                assert(fabsf((a.y-2*centre.y+b.y)*3600.f+Descent::g)<.007f);
            }
            if(f>=Descent::landing){
                for(int j=0;j<2;j++){
                    V p=soles[0][j];
                    if(f==Descent::landing)stand[j]=ice.ankle[j];
                    assert(len(stand[j]-ice.ankle[j])<.0001f);
                    assert(fabsf(p.y-Descent::ice)<.0001f&&supported(mesh,p,false,true,21));
                    shore++;
                }
            }
        }
        if(ice.active&&f<Counterturn::release){
            if(f==Counterturn::first)rear=ice.ankle[0];
            assert(len(ice.ankle[0]-rear)<.0001f);
            if(f==1558)front=ice.ankle[1];
            if(f>=1558)assert(len(ice.ankle[1]-front)<.0001f);
            for(int hot:{0,1})for(int foot:{0,1}){
                if(hot&&f>Counterturn::contact)continue;
                if(!hot&&foot==1&&f<1558)continue;
                if(view.project(s.poses[hot].ankle[foot]).w<.34f)continue;
                V p=soles[hot][foot];
                assert(fabsf(p.y)<.0001f&&supported(mesh,p,hot,true,20));
                supportedFrames++;
            }
            float d=len(Counterturn::belt(s)-ice.toe[1]);
            if(f<Counterturn::contact)assert(d>.021f);
            if(f==Counterturn::contact)assert(d<.0001f);
            if(f>Counterturn::contact)assert(d>.0005f);
        }
        if(f==1597)held=mesh;
    }
    assert(inside==Counterturn::stop-Counterturn::prison&&supportedFrames==130);
    assert(rocks==Counterturn::stop-Descent::rest+2&&shore==2*(Counterturn::stop-Descent::landing));
    Counterturn::build(1597,ratio,view,mesh);
    sameMesh(held,mesh);
    printf("Checked counter-kick at 1537, %d boot contacts and %d frames inside the shell\n",
           supportedFrames,inside);
    printf("Checked free fall and two rebounds on basalt (%d) and landing on ice (%d)\n",rocks,shore);
}
static void checkHatch(){
    auto &tiles=Hatch::tiles();
    assert(tiles.size()==275);
    struct Edge {V a,b;};
    std::vector<Edge> edges;
    int cells[Hatch::sites]{};
    float surface=0.f;
    for(auto &tile:tiles){
        cells[tile.cell]++;
        V prev=tile.rim.back();
        assert(tile.age(Hatch::split)==0&&tile.age(Hatch::split+5)>0);
        V mid=norm(tile.centre);
        for(V p:tile.rim){
            assert(fabsf(len(p)-Hatch::radius)<.00001f);
            V a=norm(prev),b=norm(p);
            // The solid angles of the spherical triangles must add to 4 pi.
            surface+=2.f*atan2f(fabsf(dot(mid,cross(a,b))),1+dot(a,b)+dot(b,mid)+dot(mid,a));
            edges.push_back({prev,p});
            for(float t:{.053f,.21f,.42f}){
                V current=tile.position(p,t),last=tile.position(prev,t);
                assert(fabsf(len(current-last)-len(prev-p))<.00001f);
                V original=tile.centre+turn(current-tile.centre-tile.offset(t),tile.spin,-tile.speed*t);
                assert(len(original-p)<.00001f);
            }
            prev=p;
        }
    }
    for(auto n:cells)assert(n>=7);
    assert(fabsf(surface-4.f*kPi)<.0001f);
    for(auto &e:edges){
        int adjacent=0;
        for(auto &other:edges)
            if(len(e.a-other.b)<.00001f&&len(e.b-other.a)<.00001f)adjacent++;
        assert(adjacent==1);
    }
    Flight view;
    Pieces mesh,sample;
    float last=0;
    int supports=0;
    for(int f=Hatch::first-1;f<=Hatch::stop;f++){
        Hatch::build(f,ratio,view,mesh);
        if(f<Hatch::first||f>=Hatch::stop){assert(mesh.empty());continue;}
        assert(view.tick>last);last=view.tick;
        assert(view.actor.poses[0].active==(f>=Hatch::guard));
        for(auto &v:mesh)checkVertex(v);
        if(f<Hatch::split)assert(mesh.size()==edges.size()*12);
        if(f>=1808&&f<Hatch::guard)assert(mesh.empty());
        if(f==1771)sample=mesh;
        if(f>=Hatch::guard){
            auto &s=view.actor;
            auto &a=s.poses[0];
            V soles[2]={Y*10,Y*10};
            for(auto &v:mesh){
                if(v.drawing.y!=0||v.drawing.x!=HIDE)continue;
                V p=s.eye+s.look*v.clip.w+(s.right*(v.clip.x*ratio)+s.up*v.clip.y)/s.view.eye.w;
                int j=len(p-a.ankle[1])<len(p-a.ankle[0]);
                if(p.y<soles[j].y)soles[j]=p;
            }
            for(auto p:soles){
                assert(fabsf(p.y)<.0001f&&supported(mesh,p,false,true));
                supports++;
            }
        }
    }
    Hatch::build(1771,ratio,view,mesh);sameMesh(sample,mesh);
    assert(supports==2*(Hatch::stop-Hatch::guard));
    printf("Checked %zu spherical ice tiles, %zu shared edges and %d sliding contacts\n",
           tiles.size(),edges.size()/2,supports);
}
// Keep a one-metre spatial index of every cliff and ice fragment on the
// ledge. A box overlap alone is not enough to flag a wing clipping the ice.
static void clearOfLedge(const Flight& v,const Pieces& mesh,int f){
    struct Bin {float top=-1000;std::vector<FaceBox> faces;};
    std::vector<Bin> bins(48*32);
    auto x=[](float a){return std::clamp(int(floorf(a))+15,0,47);};
    auto z=[](float a){return std::clamp(int(floorf(a))+21,0,31);};
    auto world=[&](size_t i){
        const auto& s=v.actor;
        Q a=mesh[i].clip;
        return s.eye+s.look*a.w+(s.right*(a.x*ratio)+s.up*a.y)/s.view.eye.w;
    };
    for(size_t i=0;i<mesh.size();i+=3){
        int k=mesh[i].drawing.y;
        if(k!=25&&k!=Gorge::wall)continue;
        FaceBox t(world(i),world(i+1),world(i+2));
        for(int a=x(t.lo.x);a<=x(t.hi.x);a++)for(int b=z(t.lo.z);b<=z(t.hi.z);b++){
            auto &bucket=bins[a*32+b];
            bucket.top=max(bucket.top,t.hi.y);
            bucket.faces.push_back(t);
        }
    }
    int quills=0;
    for(size_t i=0;i<mesh.size();i+=3){
        if(mesh[i].drawing.y!=Glide::FEATHERS)continue;
        quills++;
        for(int j=0;j<3;j++)assert(mesh[i+j].clip.w>.11f);
        FaceBox t(world(i),world(i+1),world(i+2));
        for(int a=x(t.lo.x);a<=x(t.hi.x);a++)for(int b=z(t.lo.z);b<=z(t.hi.z);b++){
            auto& bucket=bins[a*32+b];
            if(bucket.top<t.lo.y)continue;
            for(const auto& q:bucket.faces)if(t.hits(q)){
                fprintf(stderr,"Ice intersects a wing at %d (%.4f) near %.3f %.3f %.3f\n",f,v.tick,t.a.x,t.a.y,t.a.z);
                assert(false);
            }
        }
    }
    assert(quills>1000);
}
static void eyeInGorge(const Flight& v,const Pieces& mesh){
    auto p=Gorge::path(v.tick);
    assert(len(p.bill-v.tip)<.00001f);
    V z=turn(Scene::sideOf(p.axis,Y),p.axis,p.bank),y=cross(z,p.axis);
    V iris=p.bill+p.size*(-.727f*p.axis+.235f*y+.337f*z);
    Q eye=v.screen(iris);
    assert(eye.x>.44f&&eye.x<.81f&&eye.y>.13f&&eye.y<.76f);
    assert(v.cues.beak.x>eye.x);
    Sightline s(mesh,eye);
    assert(s.surface==Glide::FEATHERS);
    assert(s.pigment==PEN||s.pigment==EYE||s.pigment==LIGHT);
    assert(fabsf(s.depth-eye.w)<.046f);
}
static void checkUplift(){
    static_assert(Uplift::stop==Snap::first);
    auto arrive=Gorge::path(Gorge::shutter(Snap::first));
    assert(fabsf(arrive.size-Gorge::span)<.00001f&&fabsf(arrive.phase-tau-Gorge::beat)<.00001f);
    assert(fabsf(arrive.bank-Gorge::tilt)<.00001f);
    V turned={-arrive.axis.z,arrive.axis.y,arrive.axis.x};
    assert(len(turned-norm(V{Gorge::lateral,Gorge::vertical,1}))<.00001f);
    int clear=0,eyes=0;
    Q lens={.451f,.417f,.782f,.237f};
    Flight view;
    Pieces mesh,sample;
    int contacts=0;
    float previous=-1;
    V planted[2]={O,O};
    for(int f=Uplift::first-1;f<=Uplift::stop;f++){
        Uplift::build(f,ratio,view,mesh,lens);
        if(f<Uplift::first||f==Uplift::stop){assert(mesh.empty());continue;}
        auto &s=view.actor;
        assert(view.tick>previous);previous=view.tick;
        for(auto &v:mesh)checkVertex(v);
        if(f<Uplift::reverse){
            Q uv=view.cues.hand;
            float u=(uv.x-.5f)*lens.z*ratio,v=(uv.y-.5f)*lens.z;
            float x=lens.x+(cos(lens.w)*u-sin(lens.w)*v)*9.f/16.f;
            float y=lens.y+sin(lens.w)*u+cos(lens.w)*v;
            assert(fabsf(x-.649f)<.00001f&&fabsf(y-.334f)<.00001f);
            continue;
        }
        auto &pose=s.poses[0];
        assert(pose.active&&!s.poses[1].active);
        bool bird=false;
        V foot[2]={Y*10,Y*10};
        for(auto &v:mesh){
            if(v.drawing.y==Glide::FEATHERS)bird=true;
            if(v.drawing.y!=0||v.drawing.x!=HIDE)continue;
            V p=s.eye+s.look*v.clip.w+(s.right*(v.clip.x*ratio)+s.up*v.clip.y)/s.view.eye.w;
            int i=len(p-pose.ankle[1])<len(p-pose.ankle[0]);
            if(p.y<foot[i].y)foot[i]=p;
        }
        assert(bird==(f>=Uplift::birth));
        auto mark=view.cues.beak;
        if(bird)assert(mark.x>0&&mark.x<1&&mark.y>0&&mark.y<1&&mark.w>.42f);
        for(int i=0;i<2;i++){
            assert(fabsf(len(pose.elbow[i]-pose.shoulder[i])-Scene::upperArm)<.0001f);
            assert(fabsf(len(pose.wrist[i]-pose.elbow[i])-Scene::forearm)<.0001f);
            if(f==Uplift::reverse)planted[i]=pose.ankle[i];
            assert(len(pose.ankle[i]-planted[i])<.0001f);
            assert(fabsf(foot[i].y)<.0001f&&supported(mesh,foot[i],false,true,25));
            contacts++;
        }
        if(f==Uplift::wide)sample=mesh;
        if(bird){clearOfLedge(view,mesh,f);++clear;}
        if(f>=Gorge::first){eyeInGorge(view,mesh);++eyes;}
        if(f>Uplift::wide){
            Uplift::build(f,ratio,view,mesh,lens,true);
            assert(view.tick<previous&&view.tick>Uplift::exposure(f-1));
            clearOfLedge(view,mesh,f);++clear;
            if(f>=Gorge::first){eyeInGorge(view,mesh);++eyes;}
        }
    }
    assert(contacts==2*(Uplift::stop-Uplift::reverse));
    assert(clear==177&&eyes==104);
    printf("Checked %d flying poses clear of the terrain, %d iris projections and the cut to the jaw\n",clear,eyes);
    Uplift::build(Uplift::wide,ratio,view,mesh,lens);
    sameMesh(sample,mesh);
    printf("Checked the palm, beak projection and %d contacts on the launch platform\n",contacts);
}
static void checkGust(){
    Flight view;
    Pieces mesh,paused;
    float last=-1,meanY=0;
    int over=-1,uncover=-1,final=-1;
    for(int frame=Gust::first-1;frame<=Gust::stop;frame++){
        Gust::build(frame,ratio,view,mesh);
        if(frame<Gust::first||frame==Gust::stop){assert(mesh.empty());continue;}
        assert(view.tick>last);last=view.tick;
        float x=0,y=0;int count=0,atHead=0;
        for(auto &v:mesh){
            checkVertex(v);
            assert(v.drawing.y==Gust::FLAKES||v.drawing.y==Gust::VANES);
            if(v.drawing.y==Gust::FLAKES)continue;
            auto uv=view.screen(v.impulse.xyz);
            assert(uv.w>2.f);
            if(uv.x<0||uv.x>1||uv.y<0||uv.y>1)continue;
            x+=uv.x;y+=uv.y;
            if(uv.x>.68f&&uv.y<.39f)++atHead;
            ++count;
        }
        if(count){
            x/=count;y/=count;
            if(frame==3412)assert(x<.25f&&y<.4f);
            assert(y>meanY);meanY=y;final=frame;
        }
        if(atHead&&over<0)over=frame;
        if(!atHead&&over>=0&&uncover<0)uncover=frame;
        if(frame==3416)paused=mesh;
    }
    assert(over==3415&&uncover==3422&&final==3425);
    Gust::build(3416,ratio,view,mesh);sameMesh(mesh,paused);
    puts("The icy wing crosses the upper right at 3415 and clears the frame after 3425");
}

static void checkGlide(){
    Flight view;
    Pieces mesh,hold;
    V fixed[2]{};
    float previous=0;
    int hit=0,stills=0;
    for(int frame=3324;frame<Glide::first;frame++){
        view.build(frame,ratio,mesh);
        assert(!meets(view,mesh,0,2,PLUME));
        assert(!meets(view,mesh,3,2,PLUME));
    }
    for(int i=0;i<2;i++)fixed[i]=view.actor.poses[0].ankle[i];
    assert(len(view.tip-Glide::origin())<.00001f);
    assert(len(Glide::initial()-Glide::heading(0))<.00001f);
    assert(fabsf(Glide::flap(0)-3.52f)<.0001f);
    assert(fabsf(Glide::bank(0)+.028f)<.0001f);
    for(int frame=Glide::first-1;frame<=Glide::stop;frame++){
        Glide::build(frame,ratio,view,mesh);
        if(frame<Glide::first||frame==Glide::stop){assert(mesh.empty());continue;}
        bool pause=(frame>=3367&&frame<=3370)||(frame>=3377&&frame<=3380);
        if(pause){
            assert(view.tick==previous);
            sameMesh(mesh,hold);++stills;
        }else assert(view.tick>previous);
        previous=view.tick;
        if(frame==3366||frame==3376)hold=mesh;
        auto &s=view.actor;
        for(int i=0;i<2;i++)assert(len(s.poses[0].ankle[i]-fixed[i])<.0001f);
        assert(view.cues.beak.x>.21f&&view.cues.beak.x<.63f);
        assert(view.cues.beak.y>.29f&&view.cues.beak.y<.71f);
        int fin=0,quills=0;bool touch=false;
        for(auto &v:mesh){
            checkVertex(v);
            if(v.drawing.y==Glide::FIN){
                assert(len(v.impulse.xyz-s.eye)>.463f);
                ++fin;
            }
            if(v.drawing.y!=Glide::FEATHERS)continue;
            auto &a=v.clip;
            V p=s.eye+s.look*a.w+(s.right*a.x*ratio+s.up*a.y)/s.view.eye.w;
            if(v.drawing.x==PLUME){
                ++quills;
                if(len(p-Glide::contact())<.0001f)touch=true;
            }
        }
        assert(quills>16000);
        assert(!meets(view,mesh,0,Glide::FEATHERS,PLUME));
        assert(!meets(view,mesh,3,Glide::FEATHERS,PLUME));
        assert(!meets(view,mesh,Glide::NEEDLE,Glide::FEATHERS,PLUME));
        bool crossed=fin&&meets(view,mesh,Glide::FIN,Glide::FEATHERS,PLUME);
        assert(crossed==(frame==Glide::strike));
        if(crossed){
            assert(touch);
            ++hit;
            auto a=view.screen(Glide::contact());
            assert(a.x>.5f&&a.x<.92f&&a.y>.27f&&a.y<.78f);
        }
        if(frame>=3399){
            assert(fin>0);
            for(auto& v:mesh)if(v.drawing.y==Glide::FIN)assert(v.impulse.y<3.52f);
        }
    }
    assert(hit==1&&stills==8);
    puts("Checked wing clearance over the caster, 8 held exposures and one ice fracture at 3382");
}

static void checkLandfall(){
    Flight view;
    Pieces mesh;
    auto match=[](const Scene::Skeleton& a,const Scene::Skeleton& b,V offset){
        assert(a.active&&b.active);
        assert(len(a.hip-offset-b.hip)<.0002f&&len(a.head-offset-b.head)<.0002f);
        for(int i=0;i<2;i++){
            assert(len(a.palm[i]-offset-b.palm[i])<.0002f);
            assert(len(a.ankle[i]-offset-b.ankle[i])<.0002f);
            assert(len(a.knee[i]-offset-b.knee[i])<.0002f);
        }
    };
    TurnKick::build(637,ratio,view,mesh);
    Scene next;
    next.begin(637,60,1902,1080,false);
    next.t=view.actor.t;
    Landfall::hot(next,637);
    Landfall::cold(next,637);
    for(int i=0;i<2;i++)match(view.actor.poses[i],next.poses[i],Landfall::shift());
    float prev=-1;
    V fixed[2][2]{};
    int count[2]={0,0};
    for(int frame=Landfall::first-1;frame<=Landfall::stop;frame++){
        Landfall::build(frame,ratio,view,mesh);
        if(frame<Landfall::first||frame==Landfall::stop){assert(mesh.empty());continue;}
        float f=view.tick;
        assert(f>prev);prev=f;
        auto& s=view.actor;
        if(f<Landfall::back){
            float t=Landfall::time(f);
            float height=.23f+1.02f*t*(2.32f-4.905f*t);
            assert(fabsf(height-Landfall::position(f).y)<.00001f);
        }
        assert(s.eye.y>Landfall::height(s.eye.x,s.eye.z)+.11f);
        V sole[2][2]={{Y*10,Y*10},{Y*10,Y*10}};
        bool seam[2]{};
        for(auto &v:mesh){
            checkVertex(v);
            if(v.drawing.y==Landfall::LEDGE||v.drawing.y==Landfall::CHIPS)
                assert(len(v.impulse.xyz-s.eye)>.091f);
            if(v.drawing.y!=0||v.drawing.x!=HIDE)continue;
            V p=s.eye+s.look*v.clip.w+(s.right*(v.clip.x*ratio)+s.up*v.clip.y)/s.view.eye.w;
            int j=p.x>-3.79f;
            auto &body=s.poses[j];
            int i=len(p-body.ankle[1])<len(p-body.ankle[0]);
            if(len(p-body.ankle[i])<.28f&&p.y<sole[j][i].y)sole[j][i]=p;
            if(j&&len(p-Landfall::contact(i))<.0001f)seam[i]=true;
        }
        for(int j=0;j<2;j++)for(int i=0;i<2;i++){
            V foot=s.poses[j].ankle[i],p=sole[j][i];
            int hit=j?(i?Landfall::plant:Landfall::back):668;
            assert(p.y<3);
            if(frame<hit){
                assert(p.y>.0001f);
                continue;
            }
            if(frame==hit)fixed[j][i]=foot;
            assert(len(foot-fixed[j][i])<.0001f);
            assert(fabsf(p.y)<.0001f);
            assert(supported(mesh,p,j,true,j?Landfall::LEDGE:Landfall::SEA));
            if(j)assert(seam[i]);
            count[j]++;
        }
    }
    next.begin(712,60,1902,1080,false);
    Landfall::hot(next,712);
    Downpour::build(712,ratio,view,mesh);
    match(next.poses[1],view.actor.poses[1],O);
    assert(count[0]==88&&count[1]==105);
    printf("Checked both ends of the airborne cut, %d soles fixed on ice and %d on basalt\n",
           count[0],count[1]);
}

static void checkNarrows(){
    Flight view;
    Pieces mesh;
    V last[2]={O,O};
    bool planted[2]{};
    int count=0,headLeft=-1,lastVisible=-1,left=-1,right=-1;
    float prev=-1,depth=1e5f;
    for(int frame=Narrows::first-1;frame<=Narrows::stop;frame++){
        Narrows::build(frame,ratio,view,mesh);
        if(frame<Narrows::first||frame==Narrows::stop){assert(mesh.empty());continue;}
        float f=view.tick;
        assert(f>prev);prev=f;
        auto& s=view.actor;
        auto &pose=s.poses[0];
        bool contact=false;
        V sole[2]={Y*10,Y*10};
        assert(s.eye.y>Narrows::height(s.eye.x,s.eye.z,f)+.11f);
        for(auto &v:mesh){
            checkVertex(v);
            if(v.drawing.y==0){
                if(v.clip.x+v.clip.w>0.f&&v.clip.y<v.clip.w&&v.clip.y>-v.clip.w)
                    lastVisible=frame;
                if(v.drawing.x!=HIDE)continue;
                V q=s.eye+s.look*v.clip.w+(s.right*(v.clip.x*ratio)+s.up*v.clip.y)/s.view.eye.w;
                int j=len(q-pose.ankle[1])<len(q-pose.ankle[0]);
                if(q.y<sole[j].y)sole[j]=q;
                if(frame==4159&&len(q-Narrows::footprint())<.0001f)contact=true;
            }
            if(v.drawing.y==Narrows::GLACIER){
                V p=v.impulse.xyz;
                assert(fabsf(p.x-view.fist.x-v.impulse.w)<.0001f);
                assert(len(p-s.eye)>.093f);
            }
        }
        if(frame==4159){
            assert(contact&&fabsf(Narrows::front(f)-Narrows::footprint().x)<.0001f);
        }
        if(frame<=4114){
            assert(!meets(view,mesh,0,Narrows::COAL,LAVA));
        }
        if(pose.active){
            auto q=view.screen(pose.head);
            if(q.x<0&&headLeft<0)headLeft=frame;
            for(int i=0;i<2;i++){
                float phase=frac(Narrows::stride(f)+(i?0:.5f));
                bool fixed=phase<.34f;
                if(f>=4149&&f<4159)fixed=i?f<=4152:f<=4156;
                assert(sole[i].y>-.0001f);
                if(fixed){
                    assert(fabsf(sole[i].y)<.00011f);
                    assert(supported(mesh,sole[i],false,true,Narrows::BRINE));
                    if(planted[i]&&frame!=4149)assert(len(last[i]-pose.ankle[i])<.0001f);
                    ++count;
                }
                planted[i]=fixed;
                last[i]=pose.ankle[i];
            }
        }
        if(Narrows::bankH(43,1,f)>6.f&&left<0)left=frame;
        if(Narrows::bankH(43,-1,f)>6.f&&right<0)right=frame;
        if(frame>=4198&&frame<4226){
            float h=Narrows::bankH(s.eye.x,1,f);
            if(fabsf(s.eye.z)<.817f)assert(s.eye.y>h+.29f);
        }
        if(frame>=4259&&frame<=4306){
            assert(view.fist.x<=Narrows::farEye);
            assert(view.cues.centre.w>0&&depth>view.cues.centre.w);
            depth=view.cues.centre.w;
            for(int j:{-1,1}){
                V wall=Narrows::bank(view.fist.x,.36f,j,f);
                assert(fabsf(view.fist.z-wall.z)>Narrows::radius(f));
            }
        }
        if(frame>=4259&&frame<=4306)
            assert(!meets(view,mesh,Narrows::GLACIER,Narrows::COAL,LAVA));
        if(frame==4307)assert(view.project(view.fist).w<0);
    }
    printf("Checked %d planted boots, head exits at %d, last visible at %d, two crests at %d and %d\n",
           count,headLeft,lastVisible,left,right);
    assert(left>4198&&left<4212&&right>4240&&right<4266);
    assert(count>42&&headLeft==4168&&lastVisible==4168);
}

static void checkUphill(){
    Flight view;
    Pieces mesh;
    float prev=-1;
    int contacts=0,clear=0;
    V last[2]={O,O};
    bool planted[2]{};
    for(int frame=Uphill::first-1;frame<=Uphill::stop;frame++){
        Uphill::build(frame,ratio,view,mesh);
        if(frame<Uphill::first||frame==Uphill::stop){assert(mesh.empty());continue;}
        float f=view.tick;
        assert(f>prev);prev=f;
        auto& s=view.actor;
        const auto &pose=s.poses[0];
        assert(pose.active);
        if(frame>1346&&frame<=1363){
            assert(!meets(view,mesh,0,Uphill::NEEDLE,ICE));++clear;
        }
        if(frame>=1384&&frame<=1389){
            assert(meets(view,mesh,Uphill::NEEDLE,Uphill::CORE,LAVA)==(frame==1389));
        }
        if(frame==1389)assert(len(view.tip-view.fist)<.00001f);
        V sole[2]={Y*10,Y*10};
        bool finger=false,point=false;
        for(auto& v:mesh){
            checkVertex(v);
            if(v.drawing.y==Uphill::NEEDLE&&v.drawing.x==ICE&&len(v.impulse.xyz-view.tip)<.00001f)
                point=true;
            if(v.drawing.y==Uphill::RIDGE)v.impulse.xyz=Uphill::local(v.impulse.xyz);
            if(v.drawing.y!=0||frame>1356)continue;
            V q=s.eye+s.look*v.clip.w+(s.right*(v.clip.x*ratio)+s.up*v.clip.y)/s.view.eye.w;
            if((v.drawing.x==SKIN||v.drawing.x==ICE)&&len(q-view.tip)<.00001f)finger=true;
            if(v.drawing.x!=HIDE)continue;
            int i=len(q-pose.ankle[1])<len(q-pose.ankle[0]);
            V p=Uphill::local(q);
            if(p.y<sole[i].y)sole[i]=p;
        }
        if(frame==1346)assert(finger&&len(view.tip-pose.palm[1])<.19f);
        if(frame>=1346&&frame<=1389){
            assert(point);
            assert(view.cues.beak.x>.4f&&view.cues.beak.x<.8f);
            assert(view.cues.beak.y>.24f&&view.cues.beak.y<.73f);
        }
        if(frame>1356)continue;
        // Sole height is measured in the rotating reference frame.
        for(int i=0;i<2;i++){
            float phase=frac(Breakoff::stride(Uphill::braking(f))+(i?0:.5f));
            V p=Uphill::local(pose.ankle[i]);
            if(phase<.34f){
                assert(fabsf(sole[i].y)<.0001f);
                assert(supported(mesh,sole[i],false,true,Uphill::RIDGE));
                if(planted[i])assert(len(last[i]-p)<.0001f);
                contacts++;
            }
            planted[i]=phase<.34f;
            last[i]=p;
        }
    }
    for(int j=0;j<3;j++){
        assert(len(Uphill::tip(j,Uphill::release)-Uphill::muzzle())<.00001f);
        assert(len(Uphill::tip(j,Uphill::arrival(j))-Uphill::endpoint(j))<.00001f);
        for(int f=1347;f<1389;f++){
            V a=(Uphill::velocity(j,f+1)-Uphill::velocity(j,f-1))*30;
            assert(fabsf(a.y+9.81f)<.001f);
        }
    }
    assert(contacts>=10&&clear==17);
    printf("Checked %d planted boots and %d clear frames from fingertip release to the climb, impact at 1389\n",contacts,clear);
}

static void checkBreakoff(){
    Flight view;
    Pieces mesh;
    float prev=-1;
    int contacts=0;
    V last[2]={O,O};
    bool planted[2]{};
    for(int frame=Breakoff::first-1;frame<=Breakoff::stop;frame++){
        Breakoff::build(frame,ratio,view,mesh);
        if(frame<Breakoff::first||frame==Breakoff::stop){assert(mesh.empty());continue;}
        float f=view.tick;
        assert(f>prev);prev=f;
        auto& s=view.actor;
        const auto &pose=s.poses[0];
        assert(pose.active&&s.poses[1].active);
        V sole[2]={Y*10,Y*10};
        for(auto& v:mesh){
            checkVertex(v);
            if(v.drawing.y==Breakoff::FLOE){
                V q=v.impulse.xyz;
                v.impulse.xyz=Breakoff::local(q,f);
                assert(len(Breakoff::world(v.impulse.xyz,f)-q)<.0001f);
            }
            if(v.drawing.y!=0||v.drawing.x!=HIDE)continue;
            V q=s.eye+s.look*v.clip.w+(s.right*(v.clip.x*ratio)+s.up*v.clip.y)/s.view.eye.w;
            int i=len(q-pose.ankle[1])<len(q-pose.ankle[0]);
            V p=Breakoff::local(q,f);
            if(p.y<sole[i].y)sole[i]=p;
        }
        for(int i=0;i<2;i++){
            float phase=frac(Breakoff::stride(f)+(i?0:.5f));
            V p=Breakoff::local(pose.ankle[i],f);
            if(phase<.34f){
                assert(fabsf(sole[i].y)<.0001f);
                assert(supported(mesh,sole[i],false,true,Breakoff::FLOE));
                if(planted[i])assert(len(last[i]-p)<.0001f);
                contacts++;
            }
            planted[i]=phase<.34f;
            last[i]=p;
        }
        for(int j=0;j<256;j++){
            if(Breakoff::age(f,j)<0)continue;
            auto p=Breakoff::fragment(f,j);
            assert(p.z>5.1f&&finite3(p));
        }
        auto u=view.screen(pose.head);
        assert(u.x>.04f&&u.x<.947f&&u.y>.034f&&u.y<.927f);
        assert(fabsf(len(Breakoff::world(X*Breakoff::span,f)-Breakoff::hinge(f))-Breakoff::span)<.0001f);
    }
    assert(contacts>45);
    printf("Checked %d boot contacts on the tilting floe and 256 ejected fragments\n",contacts);
}

static void checkSubglacial(){
    Flight view;
    Pieces mesh;
    V last[2][2]{};
    bool planted[2][2]{};
    int samples=0,events=0;
    float prev=-1;
    for(int frame=Subglacial::first-1;frame<=Subglacial::stop;frame++){
        Subglacial::build(frame,ratio,view,mesh);
        if(frame<Subglacial::first||frame==Subglacial::stop){assert(mesh.empty());continue;}
        for(auto& v:mesh)checkVertex(v);
        auto& s=view.actor;
        float f=view.tick;
        assert(prev<f&&s.eye.y<0);prev=f;
        for(bool hot:{false,true}){
            const auto& p=s.poses[hot];
            assert(p.active);
            if(frame<=1212){
                auto uv=view.screen(p.head);
                assert(uv.x>.05f&&uv.x<.976f&&uv.y>.066f&&uv.y<.951f);
            }
            V low[2]={Y*10,Y*10};
            for(auto& v:mesh){
                if(v.drawing.y!=(hot?2:0)||v.drawing.x!=HIDE)continue;
                V q=s.eye+s.look*v.clip.w+(s.right*(v.clip.x*ratio)+s.up*v.clip.y)/s.view.eye.w;
                int i=len(q-p.ankle[1])<len(q-p.ankle[0]);
                if(q.y<low[i].y)low[i]=q;
            }
            for(int i=0;i<2;i++){
                float phase=frac(Subglacial::stride(hot,f)+(i?0:.5f));
                if(phase<.34f){
                    assert(fabsf(low[i].y)<.0001f);
                    if(planted[hot][i])assert(len(last[hot][i]-p.ankle[i])<.0001f);
                    samples++;
                }
                planted[hot][i]=phase<.34f;
                last[hot][i]=p.ankle[i];
            }
        }
        for(int j=0;j<2;j++){
            float dt=f-Subglacial::drop(j);
            if(dt< -8||dt>25)continue;
            auto target=Subglacial::spot(j);
            for(bool hot:{false,true}){
                V b=Subglacial::footpath(hot,f);
                assert(len(target-b)>Subglacial::radius(j,f)+.1f);
            }
            s.vertices.clear();
            Subglacial::mass(s,f,j);
            float lowest=10;
            for(const auto& v:s.vertices)lowest=min(lowest,v.p.y);
            assert(fabsf(lowest-Subglacial::nose(j,f).y)<.0001f);
            if(dt<0)assert(lowest>0);
            else if(j&&f>Subglacial::breach)assert(lowest<0);
            else assert(fabsf(lowest)<.0001f);
            if(dt==0)events++;
            s.vertices.clear();
        }
    }
    assert(events==2&&samples>120);
    printf("Checked %d planted samples from below, two fireballs and the rupture at f1215\n",samples);
}

static void checkWhitecap(){
    Flight view;
    Pieces mesh;
    float previous=-1;
    for(int frame=Whitecap::first-1;frame<=Whitecap::stop;frame++){
        Whitecap::build(frame,ratio,view,mesh);
        if(frame<Whitecap::first||frame==Whitecap::stop){assert(mesh.empty());continue;}
        assert(previous<view.tick);previous=view.tick;
        bool atFan=false,atLip=false;
        for(auto& v:mesh){
            checkVertex(v);
            if(len(v.impulse.xyz-view.tip)>.0001f)continue;
            if(v.drawing.y==Whitecap::ICE_FAN&&v.drawing.x==ICE)atFan=true;
            if(v.drawing.y==Whitecap::SURF&&v.drawing.x==WAVE)atLip=true;
        }
        if(view.tick>=1097)assert(atFan);
        float gap=view.tip.y-Whitecap::lip(0,view.tick);
        if(frame==Whitecap::breakout)assert(fabsf(gap)<.0001f&&atFan&&atLip);
        else assert(!atLip&&(frame<Whitecap::breakout?gap<0:gap>0));
    }
    printf("Checked both moving surfaces and the centre spike crossing the crest at f1112\n");
}

static void checkShorebreak(){
    Flight view;
    Pieces mesh;
    int contacts=0,impacts=0;
    float prev=-1;
    V planted[2]={O,O};
    for(int frame=Shorebreak::first-1;frame<=Shorebreak::stop;frame++){
        Shorebreak::build(frame,ratio,view,mesh);
        if(frame<Shorebreak::first||frame==Shorebreak::stop){assert(mesh.empty());continue;}
        float f=view.tick;
        assert(f>prev);prev=f;
        for(auto& v:mesh)checkVertex(v);
        auto &s=view.actor;
        auto &pose=s.poses[0];
        assert(pose.active);
        for(int i=0;i<2;i++){
            assert(fabsf(len(pose.shoulder[i]-pose.elbow[i])-Scene::upperArm)<.0001f);
            assert(fabsf(len(pose.elbow[i]-pose.wrist[i])-Scene::forearm)<.0001f);
            assert(fabsf(len(pose.leg[i]-pose.knee[i])-Scene::femur)<.0001f);
            assert(fabsf(len(pose.knee[i]-pose.ankle[i])-Scene::tibia)<.0001f);
        }
        if(frame<=953){
            V sole[2]={Y*10,Y*10};
            for(auto &v:mesh){
                if(v.drawing.y!=0||v.drawing.x!=HIDE)continue;
                V p=s.eye+s.look*v.clip.w+(s.right*(v.clip.x*ratio)+s.up*v.clip.y)/s.view.eye.w;
                int i=len(p-pose.ankle[1])<len(p-pose.ankle[0]);
                if(p.y<sole[i].y)sole[i]=p;
            }
            for(int i=0;i<2;i++){
                int land=i?942:949;
                if(frame>=land&&frame<land+5){
                    assert(fabsf(sole[i].y)<.0001f);
                    assert(supported(mesh,sole[i],false,true,Shorebreak::WATER));
                    if(frame==land)planted[i]=pose.ankle[i];
                    assert(len(planted[i]-pose.ankle[i])<.0001f);
                    contacts++;
                }else assert(sole[i].y>.0001f);
            }
        }
        for(int j=0;j<4;j++){
            int delta=frame-int(Downpour::impact(j));
            if(delta< -1||delta>1)continue;
            // Isolate overlapping impacts, then test the forward vertex
            // against the same, triangulated sea surface as the boots.
            s.vertices.clear();
            V nose=Shorebreak::comet(s,j,f);
            V first=Y*10;
            for(const auto& v:s.vertices)if(v.pigment.w==LAVA&&v.p.y<first.y)first=v.p;
            assert(len(first-nose)<.0001f);
            if(delta<0)assert(first.y>.0001f);
            else if(delta>0)assert(first.y<-.0001f);
            else{
                assert(len(first-Downpour::target(j))<.0001f);
                assert(supported(mesh,first,false,true,Shorebreak::WATER));
                impacts++;
            }
            s.vertices.clear();
        }
        if(frame>=1030){
            assert(s.eye.y<0&&pose.head.y<0&&pose.palm[1].y<0);
            auto uv=view.cues.hand;
            assert(uv.x>.06f&&uv.x<.93f&&uv.y>.12f&&uv.y<.99f&&uv.w>.15f);
        }
    }
    assert(impacts==4&&contacts==10);
    printf("Checked %d planted boot samples, %d impacts at sea level and the dive\n",contacts,impacts);
}

static void checkDownpour(){
    Flight view;
    Pieces mesh;
    int events=0;
    float previous=-1;
    for(int f=Downpour::first-1;f<=Downpour::stop;f++){
        Downpour::build(f,ratio,view,mesh);
        if(f<Downpour::first||f==Downpour::stop){assert(mesh.empty());continue;}
        assert(previous<view.tick);previous=view.tick;
        assert((f<Downpour::reverse)==(view.tick<Downpour::reverse));
        for(const auto& v:mesh)checkVertex(v);
        auto &s=view.actor;
        assert(finite3(view.tip)&&view.tip.y>0);
        if(f==Downpour::launch){
            assert(s.poses[1].active);
            assert(len(view.tip-s.poses[1].palm[1])<.0001f);
        }
        if(f>=Downpour::reverse){
            auto uv=view.cues.beak;
            assert(uv.x>.04f&&uv.x<.94f&&uv.y>.13f&&uv.y<.82f&&uv.w>.73f);
            assert(len(view.tip-Downpour::position(0,view.tick))<.0001f);
        }
    }
    for(int j=0;j<Downpour::count;j++){
        float f=Downpour::fire(j),e=Downpour::impact(j);
        V p=Downpour::muzzle(),v=Downpour::velocity(j,f);
        for(float k=f;k<e;k+=1){
            float t=(k-f)/60.f;
            V a=p+v*t-.5f*Y*Downpour::g*sq(t);
            assert(len(a-Downpour::position(j,k))<.0001f&&a.y>-.0001f);
        }
        assert(len(Downpour::position(j,e)-Downpour::target(j))<.0001f);
        assert(Downpour::target(j).y==0&&Downpour::velocity(j,e).y<0);
        events++;
    }
    printf("Checked the release at f727, the rotating lens and %d fireball arcs to sea level\n",events);
}

static void checkVault(){
    Flight view;
    Pieces mesh;
    V last[2]={O,O},peg=O;
    bool planted[2]={};
    int low=0,high=0;
    float before=-1;
    for(int f=Vault::first-1;f<=Vault::stop;f++){
        Vault::build(f,ratio,view,mesh);
        if(f<Vault::first||f==Vault::stop){assert(mesh.empty());continue;}
        assert(before<view.tick);before=view.tick;
        auto& s=view.actor;
        auto& pose=s.poses[1];
        bool upper=f>Vault::leap;
        auto local=[&](V p){
            if(!upper)return p-Vault::base();
            return turn(p-Vault::perch(),Z,-Vault::pitch(view.tick));
        };
        V point[2]={Y*100,Y*100};
        for(auto &v:mesh){
            checkVertex(v);
            if(v.drawing.y!=0||v.drawing.x!=HIDE)continue;
            V p=s.eye+s.look*v.clip.w+(s.right*(v.clip.x*ratio)+s.up*v.clip.y)/s.view.eye.w;
            int i=len(p-pose.ankle[1])<len(p-pose.ankle[0]);
            if(local(p).y<local(point[i]).y)point[i]=p;
        }
        if(f>=435&&f<=Vault::block)
            assert(meets(view,mesh,Plunge::NEEDLE)==(f==Vault::block));
        if(f>=484&&f<=Vault::off){
            bool contact=meets(view,mesh,Plunge::NEEDLE,Vault::STONE_FLOOR,BASALT);
            assert(contact==(f>=Vault::peg));
            if(f>=Vault::peg+3){
                V tip=local(Vault::head(view.tick));
                if(f==Vault::peg+3)peg=tip;
                assert(len(peg-tip)<.0001f);
            }
        }
        if(f<=Vault::start)assert(fabsf(min(local(point[0]).y,local(point[1]).y))<.0001f);
        for(int i=0;i<2;i++){
            float h=local(point[i]).y;
            if(!upper||f>=Vault::land)assert(h>-.0001f);
            bool down=fabsf(h)<.0001f;
            if(f>=Vault::land)assert(down==(f<=Vault::off));
            if(upper&&f<Vault::land)assert(!down);
            V a=local(pose.ankle[i]);
            if(down){
                if(planted[i])assert(len(a-last[i])<.0001f);
                assert(supported(mesh,point[i],true,true,Vault::STONE_FLOOR));
                (upper?high:low)++;
            }
            last[i]=a;planted[i]=down;
        }
    }
    assert(low==64&&high==24);
    printf("Checked parry at f445, lodged spear at f488, %d ground and %d moving ledge contacts\n",low,high);
}

// Intersect the exact triangles before projection. A feather behind the
// lens can still catch the mantle while the camera is overtaking the cast.
struct SurfaceTest {
    std::vector<FaceBox> faces;
    V lo,hi;
    void collect(Scene& scene){
        lo=999.f*Y+999.f*X+999.f*Z;hi=-lo;
        faces.clear();
        for(size_t i=0;i<scene.vertices.size();i+=3){
            auto* p=&scene.vertices[i];
            auto &a=faces.emplace_back(p[0].p,p[1].p,p[2].p);
            lo=simd_min(lo,a.lo);hi=simd_max(hi,a.hi);
        }
        scene.vertices.clear();
    }
    int contacts(const SurfaceTest& other)const{
        if(faces.empty()||other.faces.empty())return 0;
        FaceBox a(lo,hi,hi),b(other.lo,other.hi,other.hi);
        if(!a.overlaps(b))return 0;
        int cuts=0;
        for(const auto &p:faces){
            if(!p.overlaps(b))continue;
            for(const auto &q:other.faces)if(q.hits(p))cuts++;
        }
        return cuts;
    }
};
// After the reverse angle, test the actual bodies (also the backs of
// the glass rods after they leave the image). A clear trajectory for the
// tip alone does not guarantee clearance for the tumbling tail.
static void checkDeflection(){
    Scene s;
    SurfaceTest body,glove,shard,stone;
    int tests=0,parries=0;
    auto sample=[&](float t){
        s.begin(int(t),60,1902,1080,false);s.t=t/60;
        Vault::guard(s,t);
        body.collect(s);
        Vault::fist(s,t);
        glove.collect(s);
        Vault::fin(s,t);
        stone.collect(s);
        assert(!stone.contacts(body));
        for(int j=0;j<Plunge::count;j++){
            if(t<=Plunge::strike(j))Plunge::spear(s,j,t,O);
            else if(j==2)Vault::splinter(s,t);
            else if(j==4)Vault::lodged(s,t);
            else continue;
            shard.collect(s);
            assert(!shard.faces.empty());
            assert(!shard.contacts(body));
            bool hit=shard.contacts(glove)>0;
            assert(hit==(j==1&&t==Vault::block));
            parries+=hit;
            assert((shard.contacts(stone)>0)==(j==2&&t>=Vault::embed));
        }
        tests++;
    };
    for(float t=Vault::first;t<Vault::stop;t+=.25f)sample(t);
    for(int f=Vault::first;f<Vault::stop;f++){
        sample(Vault::clock(f));
        if(f>Vault::first){
            assert(Vault::early(f)>Vault::clock(f-1)&&Vault::early(f)<Vault::clock(f));
            sample(Vault::early(f));
        }
    }
    // Densely sample the fast fragment as it spins clear of the knee.
    for(int k=0;k<=150;k++)sample(Vault::peg+k*.02f);
    assert(parries==2);
    assert(len(Vault::chip(Vault::ricochet)-Plunge::end(2))<.0001f);
    assert(len(Vault::chip(Vault::embed)-Vault::stone())<.0001f);
    for(int f=Vault::embed+2;f<Vault::stop;f++){
        V contact=Vault::follow(Vault::stone(),f);
        assert(fabsf(len(Vault::chip(f)-contact)-.194f)<.0001f);
    }
    printf("Checked ricochet and rotating shard clearance at %d instants\n",tests);
}
static void checkGrip(){
    using F=Counterturn;
    Flight v,next;
    Pieces mesh,wide;
    SurfaceTest red,blue,fist;
    Scene ice,fire,lava;
    V soles[2][2]{};
    float prior=-1;
    int contacts=0,exposures=0;
    for(int f=Grip::first;f<=1527;f++){
        F::build(f,ratio,v,mesh,true);
        auto &s=v.actor;
        assert(!mesh.empty()&&v.tick>prior);
        prior=v.tick;
        auto& cold=s.poses[0];
        bool pressed=f>=Grip::touch&&f<1527;
        if(f<Grip::reverse){
            assert(len(v.screen(cold.head).xyz-v.cues.centre.xyz)<.00001f);
            assert(len(v.screen(s.poses[1].head).xyz-v.cues.wind.xyz)<.00001f);
        }
        if(f<=Grip::reverse){
            for(int j:{0,1})for(int k:{0,1}){
                auto& p=s.poses[j];
                if(f==Grip::first)soles[j][k]=p.ankle[k];
                assert(len(soles[j][k]-p.ankle[k])<.0001f);
                assert(fabsf(len(p.wrist[k]-p.elbow[k])-Scene::forearm)<.0001f);
                assert(fabsf(len(p.elbow[k]-p.shoulder[k])-Scene::upperArm)<.0001f);
            }
        }
        if(pressed)assert(len(cold.palm[1]-Grip::catchPoint(v.tick))<.0001f);
        bool second=false;
        for(auto& a:mesh){
            checkVertex(a);
            if(a.drawing.y==19){
                second=true;
                if(a.drawing.x==LAVA)lava.vertices.push_back({a.impulse.xyz,Y,{}});
            }else if(a.drawing.y==0){
                V p=s.eye+s.look*a.clip.w+(s.right*a.clip.x*ratio+s.up*a.clip.y)/s.view.eye.w;
                (second?ice:fire).vertices.push_back({p,Y,a.drawing});
            }
        }
        red.collect(fire);blue.collect(ice);fist.collect(lava);
        assert(!red.faces.empty()&&!blue.faces.empty()&&!fist.faces.empty());
        assert(!blue.contacts(red));
        int touch=fist.contacts(blue);
        assert((touch>0)==pressed);
        if(pressed){
            assert(touch<=20);
            int patches=0;
            for(const auto& p:blue.faces){
                if(p.lo.x>fist.hi.x||p.hi.x<fist.lo.x)continue;
                for(const auto& q:fist.faces)if(p.hits(q)){
                    assert(len((p.a+p.b+p.c)/3.f-cold.palm[1])<.108f);
                    ++patches;
                }
            }
            assert(patches==touch);
            contacts++;
        }
        if(f==Grip::reverse-1){
            // The close-up resolves to the same pose before the cut.
            F::build(f+1,ratio,next,wide);
            assert(len(next.actor.poses[0].palm[1]-cold.palm[1])<.004f);
        }
        exposures++;
    }
    assert(contacts==30&&exposures==40);
    printf("Checked catch and release from f1488 to f1527, %d palm contacts\n",contacts);
}
static void checkNearMiss(){
    Flight v; Pieces m; Scene cold,lava;
    SurfaceTest body,blade;
    int count=0;
    for(int f=Splinters::first;f<Splinters::stop;f++){
        Splinters::build(f,ratio,v,m);
        auto &s=v.actor;
        auto &hot=s.poses[1];
        assert(hot.active&&len(hot.palm[1]-v.tip)<.00001f);
        assert(len(v.screen(v.fist).xyz-v.cues.hand.xyz)<.00001f);
        if(!s.poses[0].active)continue;
        bool behind=false;
        for(auto& a:m){
            if(a.drawing.y==14&&int(a.drawing.x)==LAVA){
                behind=true;
                lava.vertices.push_back({a.impulse.xyz,Y,{}});
            }else if(a.drawing.y==0&&behind){
                V p=s.eye+s.look*a.clip.w+(s.right*a.clip.x*ratio+s.up*a.clip.y)/s.view.eye.w;
                cold.vertices.push_back({p,Y,{}});
            }
        }
        body.collect(cold);
        blade.collect(lava);
        assert(!body.faces.empty()&&!blade.faces.empty());
        assert(!blade.contacts(body));
        count++;
    }
    assert(count==Splinters::stop-Splinters::guardAt);
    printf("Checked wrist joint, guard and molten core clearance over %d exposures\n",count);
}
static void checkClearance(){
    Flight view;
    Scene& s=view.actor;
    view.aspect=1902.f/1080.f;
    SurfaceTest body,ice[Plunge::count];
    int tests=0;
    auto sample=[&](float t){
        s.begin(int(t),60,1902,1080,false);s.t=t/60.f;
        V palm=Plunge::stage(view,t,t<Plunge::exit);
        body.collect(s);
        for(int j=0;j<Plunge::count;j++){
            Plunge::spear(s,j,t,palm);
            ice[j].collect(s);
            if(t>=Plunge::cast)assert(!ice[j].faces.empty());
            assert(!ice[j].contacts(body));
            for(int k=0;k<j;k++)assert(!ice[j].contacts(ice[k]));
        }
        tests++;
    };
    // Also test times skipped by the held drawings and the shutter.
    for(float t=307;t<Plunge::stop;t+=t<349?.125f:.25f)sample(t);
    for(int f=307;f<Plunge::stop;f++)sample(Plunge::exposure(f));
    for(int j=0;j<Plunge::count;j++)sample(Plunge::release(j));
    // Both scenes must construct the same five crystals at the cut.
    // No lens culling here, including the parts already behind us.
    Scene a,b;
    for(float t:{428.f,429.f}){
        a.begin(int(t),60,1902,1080,false);
        b.begin(int(t),60,1902,1080,false);
        a.t=b.t=t/60;
        for(int j=0;j<Plunge::count;j++)Plunge::spear(a,j,t,O);
        Vault::needles(b,t);
        assert(a.vertices.size()==b.vertices.size());
        for(size_t i=0;i<a.vertices.size();i++){
            assert(len(a.vertices[i].p-b.vertices[i].p)<.00001f);
            assert(a.vertices[i].pigment.w==b.vertices[i].pigment.w);
        }
    }
    printf("Checked lance-to-lance and lancer clearance at %d instants\n",tests);
}
static void checkPlunge(){
    Flight view;
    Pieces mesh;
    float previous=-1;
    for(int f=Plunge::first-1;f<=Plunge::stop;f++){
        Plunge::build(f,ratio,view,mesh);
        if(f<Plunge::first||f==Plunge::stop){assert(mesh.empty());continue;}
        assert(view.tick>previous);previous=view.tick;
        auto& s=view.actor;
        assert(s.poses[0].active==(f<Plunge::exit));
        assert(s.poses[1].active);
        for(auto &v:mesh)checkVertex(v);
        auto aim=view.cues.centre;
        assert(aim.x>.52f&&aim.x<.89f&&aim.y>.13f&&aim.y<.56f&&aim.w>1.f);
        assert(fabsf(dot(s.look,s.right))+fabsf(dot(s.look,s.up))+fabsf(dot(s.up,s.right))<.0001f);
        if(f<Plunge::exit){
            Q target=view.screen(Plunge::reef()+Y*1.014f);
            assert(fabsf(target.x-aim.x)+fabsf(target.y-aim.y)<.0001f);
            assert(fabsf(aim.x-.822f+.027f*Plunge::advance(view.tick))<.0001f);
        }
    }
    int samples=0;
    for(int j=0;j<Plunge::count;j++){
        const float t=Plunge::release(j),b=Plunge::strike(j);
        V a=Plunge::tipAt(j,t);
        assert(len(a-Plunge::launch(j))<.0001f);
        assert(len(Plunge::tipAt(j,b)-Plunge::end(j))<.0001f);
        for(float f=t;f<=b;f+=1.f){
            float s=(f-t)/60.f;
            V p=a+Plunge::velocity(j,t)*s-.5f*Plunge::g*Y*sq(s);
            assert(len(Plunge::tipAt(j,f)-p)<.0001f);
            samples++;
        }
    }
    printf("Checked the tracking lens and %d samples on five ballistic trajectories\n",samples);
}

static void checkPursuit(){
    Flight view;
    Pieces mesh,proof;
    V last[2]={O,O},prev=O,older=O;
    bool planted[2]={};
    int steps=0,contacts=0;
    float before=0;
    for(int f=Pursuit::first-1;f<=Pursuit::stop;f++){
        Pursuit::build(f,ratio,view,mesh);
        if(f<Pursuit::first||f==Pursuit::stop){assert(mesh.empty());continue;}
        auto& s=view.actor;
        auto& pose=s.poses[1];
        assert(!mesh.empty()&&view.tick>before&&pose.active);
        assert(s.poses[0].active==(f>=Pursuit::reverse));
        before=view.tick;
        for(auto &v:mesh)checkVertex(v);
        for(auto &p:s.poses)if(p.active)for(int i=0;i<2;i++){
            assert(fabsf(len(p.shoulder[i]-p.elbow[i])-Scene::upperArm)<.0001f);
            assert(fabsf(len(p.elbow[i]-p.wrist[i])-Scene::forearm)<.0001f);
            assert(fabsf(len(p.leg[i]-p.knee[i])-Scene::femur)<.0001f);
            assert(fabsf(len(p.knee[i]-p.ankle[i])-Scene::tibia)<.0001f);
        }
        if(f<Pursuit::reverse){
            V foot[2]={Y*10,Y*10};
            for(auto &v:mesh){
                if(v.drawing.y!=0||v.drawing.x!=HIDE)continue;
                V p=s.eye+s.look*v.clip.w+(s.right*(v.clip.x*ratio)+s.up*v.clip.y)/s.view.eye.w;
                int i=len(p-pose.ankle[1])<len(p-pose.ankle[0]);
                if(p.y<foot[i].y)foot[i]=p;
            }
            for(int i=0;i<2;i++){
                float phase=frac(Pursuit::stride(view.tick)+(i?0:.5f));
                bool down=f>=Pursuit::land&&phase<.34f;
                if(down){
                    assert(fabsf(foot[i].y)<.0001f);
                    assert(supported(mesh,foot[i],true,true,Pursuit::GLACIER));
                    if(planted[i])assert(len(last[i]-pose.ankle[i])<.0001f);
                    else steps++;
                    contacts++;
                }else assert(foot[i].y>-.0001f);
                if(f<Pursuit::land)assert(foot[i].y>.0001f);
                if(i==1&&f==Pursuit::land)assert(down);
                planted[i]=down;
                last[i]=pose.ankle[i];
            }
        }else{
            assert(finite3(view.fist)&&view.fist.x>10&&view.fist.x<15);
            if(f>=Pursuit::launch&&f<=Pursuit::impact){
                assert(view.cues.beak.w>.15f);
                if(f>Pursuit::launch+1)
                    assert(len(view.tip-2*prev+older+Y*(9.81f/3600.f))<.00002f);
                older=prev;prev=view.tip;
            }
            if(f>=2861&&f<=Pursuit::impact+1)
                assert(meets(view,mesh,Pursuit::SPEAR)==(f>=Pursuit::impact));
            if(f==Pursuit::impact){
                assert(len(view.fist-Pursuit::strike())<.0001f);
                proof=mesh;
            }
        }
    }
    assert(contacts==47&&steps==6);
    Pursuit::build(Pursuit::impact,ratio,view,mesh);
    sameMesh(mesh,proof);
    printf("Checked %d planted boot samples in %d steps, the airborne arc and the spear contact at f%d\n",
           contacts,steps,Pursuit::impact);
}

static void checkBore(){
    Flight view;
    Pieces mesh,key;
    float prev=-1,lastDistance=100;
    int contacts=0;
    for(int f=Bore::first-1;f<=Bore::stop;f++){
        Bore::build(f,ratio,view,mesh);
        if(f<Bore::first||f==Bore::stop){assert(mesh.empty());continue;}
        float t=view.tick;
        assert(t>prev);prev=t;
        bool tube=false,fist=false;
        float maxZ=-1.e4f;
        for(const auto& v:mesh){
            checkVertex(v);
            tube|=v.drawing.y==Bore::WATER;
            if(v.drawing.y==Bore::BASALT_FIST&&int(v.drawing.x)==LAVA){
                fist=true;maxZ=max(maxZ,v.impulse.z);
            }
        }
        assert(!mesh.empty()&&tube==(f<Bore::reverse));
        if(tube){
            float d=Bore::distance(t);
            assert(d<=lastDistance+.0001f);lastDistance=d;
            for(int i=0;i<24;i++){
                float angle=tau*i/24;
                V a=Bore::skin(angle,d,t),b=Bore::skin(angle+tau,d,t);
                assert(len(a-b)<.00003f&&len(a-view.actor.eye)>.817f);
            }
        }
        if(f>=2639&&f<=2672)for(int k=0;k<23;k++){
            V p=Bore::icicle(k,t);
            float h=dot(view.actor.look,p-view.actor.eye);
            float radial=len(cross(p-view.actor.eye,view.actor.look));
            assert(h>0&&radial>.25f);
        }
        assert(fist==(f>=2627&&f<Bore::emerge));
        if(fist&&f>=Bore::reverse){
            assert(fabsf(maxZ-view.fist.z)<.00001f);
            if(f<Bore::impact)assert(maxZ<0);
            if(f==Bore::impact){assert(fabsf(maxZ)<.00001f);key=mesh;}
            if(f>Bore::impact&&f<2738)assert(maxZ>0);
            contacts++;
        }
        assert(view.actor.poses[1].active==(f>=Bore::emerge));
    }
    assert(contacts==Bore::emerge-Bore::reverse);
    Bore::build(Bore::impact,ratio,view,mesh);sameMesh(key,mesh);
    printf("Checked camera clearance through the wave, 23 icicles and fist impact at 2726\n");
}
static void checkBreakline(){
    Flight view;
    Pieces mesh,key;
    float time=-1;
    for(int arm:{0,1,2}){
        V prev=O;
        for(int i=0;i<25;i++){
            V root=Breakline::origin(arm,i);
            if(i)assert(dot(root-prev,Breakline::direction(arm))>.96f);
            assert(root.y<0&&fabsf(len(Breakline::direction(arm))-1)<.0001f);
            float launch=Breakline::delay(arm,i);
            assert(launch>2522&&launch<2537);
            V v=Y*11.7f+Breakline::direction(arm)*1.6f;
            V a=Breakline::drop(root,v,.2f),b=Breakline::drop(root,v,.3f),c=Breakline::drop(root,v,.4f);
            assert(len(c+a-2*b+Y*.0981f)<1.e-5f);
            assert(Breakline::fracture(arm,i,2521)==0&&Breakline::fracture(arm,i,2539)==1);
            prev=root;
        }
    }
    for(int f=Breakline::first-1;f<=Breakline::stop;f++){
        Breakline::build(f,ratio,view,mesh);
        if(f<Breakline::first||f==Breakline::stop){assert(mesh.empty());continue;}
        assert(view.tick>time);time=view.tick;
        bool ice=false,hot=false,jet=false;
        for(auto &v:mesh){
            checkVertex(v);
            ice|=v.drawing.y==Breakline::RIDGE;
            hot|=v.drawing.y==Breakline::CRATER;
            jet|=v.drawing.y==Breakline::FOAM_HEAD;
        }
        assert(ice&&hot&&jet==(view.tick>Breakline::delay(0,0)));
        assert(fabsf(view.cues.beak.x-.5f)<.024f&&fabsf(view.cues.beak.y-.5f)<.042f);
        if(f==2536)key=mesh;
    }
    Breakline::build(2536,ratio,view,mesh);
    sameMesh(key,mesh);
    printf("Checked both sides of the fault and 75 fountain trajectories\n");
}
static void checkSnap(){
    Flight view;
    Pieces mesh,sample;
    float previous=1.e5f,clock=-1;
    for(int f=Snap::first-1;f<=Snap::stop;f++){
        Snap::build(f,ratio,view,mesh);
        if(f<Snap::first||f==Snap::stop){assert(mesh.empty());continue;}
        assert(view.tick>clock);clock=view.tick;
        Q point=view.cues.beak;
        assert(point.y>.31f&&point.y<.99f&&point.x>.43f&&point.x<.57f);
        assert(point.w<previous&&point.w>.081f);
        previous=point.w;
        assert((point.w<view.cues.hand.w)==(f>=2062));
        int enamel=0,bill=0;
        float nearest=1.e4f;
        for(auto& v:mesh){
            checkVertex(v);
            if(v.drawing.y==26&&v.drawing.x==HIDE)enamel++;
            if(v.drawing.y==27&&v.drawing.x==ICE){
                bill++;
                nearest=min(nearest,len(v.impulse.xyz-view.tip));
            }
        }
        assert(bill>0&&enamel>0&&nearest<.00001f);
        for(int sign:{-1,1}){
            Snap::Joint start(sign,0),now(sign,view.cues.wind.y+(sign<0?.034f-.027f*view.cues.clock.w:0));
            for(int j=-8;j<=8;j++){
                assert(fabsf(len(start.root(j)-start.point(j))-len(now.root(j)-now.point(j)))<.00001f);
                assert(fabsf(len(start.point(j)-start.pivot)-len(now.point(j)-now.pivot))<.00001f);
            }
        }
        // First contact uses the tessellated feathers and teeth, not the
        // screen-space outline of the beak passing between the canines.
        assert(meets(view,mesh,2,26,HIDE)==(f>=2070));
        if(f==2070)sample=mesh;
    }
    Snap::build(2070,ratio,view,mesh);
    sameMesh(sample,mesh);
    printf("Checked 34 teeth, beak passage at 2062 and first feather impact at 2070\n");
}
static void checkSalvo(){
    Flight v;
    Pieces mesh,peek;
    using S=Salvo;
    for(int j=0;j<S::count;j++){
        int frame=S::aim[j].impact;
        V mark=S::marks().point[j],n=S::marks().normal[j];
        assert(dot(n,S::velocity(j))<0);
        assert(finite3(mark)&&len(mark)<S::radius*1.21f);
        assert(S::exposure(frame)==frame);
        assert(len(S::head(j,S::exposure(frame))-mark)<1.e-5f);
        for(int f:{frame-1,frame}){
            mesh.clear();
            float tick=S::exposure(f);
            v.actor.begin(f,60,1902,1080,false);
            v.aspect=ratio;
            S::lens(v,tick);
            S::core(v.actor);
            v.emit(mesh,S::FIST);
            S::shaft(v.actor,j,tick);
            v.emit(mesh,S::SPEAR);
            assert(meets(v,mesh,S::FIST,S::SPEAR,ICE)==(f==frame));
            if(f==frame){
                Q q=v.screen(mark);
                assert(q.x>0&&q.x<1&&q.y>0&&q.y<1);
            }
        }
    }
    float prev=0;
    int steam=0;
    for(int frame=S::first-1;frame<=S::stop;frame++){
        S::build(frame,ratio,v,mesh);
        if(frame<S::first||frame==S::stop){assert(mesh.empty());continue;}
        assert(v.tick>prev);prev=v.tick;
        bool plume=false,ash=false,body=false;
        for(auto& v:mesh){
            checkVertex(v);
            plume|=v.drawing.y==S::STEAM_HEAD;
            ash|=v.drawing.y==S::ICE_CHIPS;
            body|=v.drawing.y==S::FIST;
        }
        assert(body);
        assert(frame>=S::aim[0].impact||!ash);
        if(plume){assert(frame>=4000);steam++;}
        if(frame==4016)peek=mesh;
    }
    assert(steam>=23);
    S::build(4016,ratio,v,mesh);sameMesh(peek,mesh);
    printf("Checked %d spear impacts on the molten fist and %d frames of steam\n",S::count,steam);
}
static int seaCoverage(const Pieces& mesh,int id){
    bool covered[21]{};
    for(size_t k=0;k<mesh.size();k+=3){
        auto& point=mesh[k];
        if(point.drawing.y!=id||int(point.drawing.x)!=WAVE)continue;
        // Test the actual triangles across the last full line of the image.
        Q x=point.clip,y=mesh[k+1].clip,z=mesh[k+2].clip;
        if(min(x.w,min(y.w,z.w))<.081f)continue;
        Rime::P a=x.xy/x.w,b=y.xy/y.w,c=z.xy/z.w;
        constexpr float scan=-.999f;
        if(min(a.y,min(b.y,c.y))>scan||max(a.y,max(b.y,c.y))<scan)continue;
        float den=Rime::area(b-a,c-a);
        if(fabsf(den)<1.e-11f)continue;
        for(int j=0;j<=20;j++){
            Rime::P p={.0999f*(j-10),scan};
            float u=Rime::area(p-a,c-a)/den,v=Rime::area(b-a,p-a)/den;
            if(u>=0&&v>=0&&u+v<=1)covered[j]=true;
        }
    }
    for(bool sample:covered)assert(sample);
    return 21;
}
static void checkShatter(){
    Rime shell;Flight view;Pieces close;
    Q lens={.522f,.471f,.861f,.037f};
    auto world=[&](Q p){
        float x=.5f*p.x*ratio*lens.z,y=-.5f*p.y*lens.z;
        return V{cos(lens.w)*x-sin(lens.w)*y+(lens.x-.5f)*p.w*Rime::sx/Rime::sy,
                 sin(lens.w)*x+cos(lens.w)*y+(lens.y-.5f)*p.w,p.w};
    };
    for(int f=Shatter::enter;f<3848;f++){
        shell.build(f,lens,ratio);
        auto& mesh=shell.mesh;
        V tip=-X*17.f,hit=X*17.f;
        for(auto& q:mesh){
            if(q.drawing.w<0)continue;
            V p=world(q.clip);
            if(p.x>tip.x)tip=p;
        }
        size_t parts=mesh.size();
        Shatter::append(f,lens,ratio,view,shell);
        int material=-1;
        for(size_t k=parts;k<mesh.size();k++){
            auto &q=mesh[k];checkVertex(q);
            assert(q.drawing.y==Shatter::kind&&q.clip.w>0);
            V p=world(q.clip);
            if(p.x<hit.x){hit=p;material=int(q.drawing.x);}
        }
        assert(material==LAVA);
        if(f<=Rime::strike)assert(len(tip-shell.point)<3.e-6f);
        if(f==Rime::strike){
            assert(len(tip-hit)<3.e-6f);
            assert(fabsf(hit.x-.61f)<.035f);
            close=mesh;
        }else assert(tip.x<hit.x-1.e-5f);
    }
    shell.build(Rime::strike,lens,ratio);
    Shatter::append(Rime::strike,lens,ratio,view,shell);
    sameMesh(close,shell.mesh);
    printf("Checked beak contact at %d and separation over 46 adjacent frames\n",Rime::strike);
}
static void checkReentry(){
    using R=Reentry;
    Flight view;Pieces mesh,sample;
    float last=0;
    int exposed=0;
    for(int frame=R::preRoll;frame<R::stop;frame++){
        R::build(frame,ratio,view,mesh);
        float t=R::exposure(frame);
        auto p=R::pose(t);
        assert(view.tick>last);
        last=view.tick;
        auto tip=view.cues.beak;
        auto eye=view.cues.centre;
        assert(fabsf(tip.x-p.u)<1.e-5f&&fabsf(tip.y-p.v)<1.e-5f);
        assert((frame>=3710)==(tip.y<1.f));
        if(frame>=3706){
            assert(eye.x>.21f&&eye.x<.61f&&eye.y>.27f&&eye.y<.93f);
            assert(tip.x>eye.x);
        }
        if(frame==3741)assert(fabsf(tip.x-.65f)<.012f&&fabsf(tip.y-.5f)<.015f);
        for(int i=0;i<93;i++){
            auto before=R::scale(O,0,i);
            auto now=R::scale(p.centre,t,i);
            assert(fabsf(len(before.c-before.a)-len(now.c-now.a))<1.e-5f);
            assert(fabsf(len(before.c-before.b)-len(now.c-now.b))<1.e-5f);
            assert(fabsf(dot(now.c-now.a,now.width))<2.e-5f);
        }
        int loose=0,head=0;
        for(auto &v:mesh){
            checkVertex(v);
            if(v.drawing.y==Glide::FEATHERS)assert(v.clip.w>.717f);
            if(fabsf(v.clip.x)>v.clip.w||fabsf(v.clip.y)>v.clip.w)continue;
            loose+=v.drawing.y==R::SHELL;
            head+=v.drawing.y==Glide::FEATHERS;
        }
        assert(head>=30000);
        assert((loose>0)==(frame<3714));
        if(frame==3708)sample=mesh;
        if(frame<3710)continue;
        // No foreground object is allowed to mask the eye as the bird
        // appears under the falling shards. Test the projected triangles.
        Rime::P pt={eye.x*2.f-1.f,1.f-2.f*eye.y};
        for(size_t i=0;i<mesh.size();i+=3){
            if(mesh[i].drawing.y==Glide::FEATHERS)continue;
            Q a=mesh[i].clip,b=mesh[i+1].clip,c=mesh[i+2].clip;
            if(min(a.w,min(b.w,c.w))>eye.w||min(a.w,min(b.w,c.w))<.081f)continue;
            Rime::P x=a.xy/a.w,y=b.xy/b.w,z=c.xy/c.w;
            float den=Rime::area(y-x,z-x);
            if(fabsf(den)<1.e-10f)continue;
            float u=Rime::area(pt-x,z-x)/den,v=Rime::area(y-x,pt-x)/den;
            if(u<0||v<0||u+v>1)continue;
            assert((1-u-v)/a.w+u/b.w+v/c.w<=1.f/eye.w);
        }
        ++exposed;
    }
    R::build(3708,ratio,view,mesh);
    sameMesh(sample,mesh);
    printf("Checked 93 burning vanes, 49 moving projections and %d clear iris sightlines\n",exposed);
}
static void checkBowspray(){
    using B=Bowspray;
    Flight view;Pieces mesh,mid;
    // The prism may tumble past the lens. Its corners must never stretch.
    for(int i=0;i<47;i++){
        auto rock=B::spall(i);
        assert(rock.drag>0&&rock.radius>0);
        for(int j=0;j<6;j++){
            auto edge=[&](float t){return len(rock.point(t,j,1)-rock.point(t,j+1,-1));};
            for(float t:{.137f,.455f,.971f})assert(fabsf(edge(0.f)-edge(t))<8.e-6f);
        }
        const float h=.0167f;
        V here=rock.center(.43f);
        V v=(rock.center(.43f+h)-rock.center(.43f-h))/(2*h);
        V a=(rock.center(.43f+h)+rock.center(.43f-h)-here*2.f)/(h*h);
        assert(len(a+v*rock.drag+Y*9.81f)<.047f);
    }
    int water=0;
    float tick=0;
    for(int f=B::first;f<B::stop;f++){
        B::build(f,ratio,view,mesh);
        assert(view.tick>tick&&view.tick<=f);
        tick=view.tick;
        bool rock=false,reef=false,droplets=false;
        for(auto& v:mesh){
            checkVertex(v);
            rock|=v.drawing.y==B::SHARD;
            reef|=v.drawing.y==B::REEF;
            droplets|=v.drawing.y==B::DROPS;
        }
        if(f<=3888)assert(rock);
        assert(reef==(f>=3893));
        if(!reef)continue;
        water+=seaCoverage(mesh,B::WATER);
        assert(droplets);
        assert((view.cues.hand.y<.5f)==(f>=3933));
        assert((view.cues.beak.y<.5f)==(f>=3938));
        if(f==3938)mid=mesh;
    }
    B::build(3938,ratio,view,mesh);
    sameMesh(mid,mesh);
    printf("Checked 47 tumbling lava plates, two crest crossings and %d water samples\n",water);
}
static float lowPlume(const Flight& view,const Pieces& mesh){
    const auto &s=view.actor;
    float low=99;
    for(auto &p:mesh)if(p.drawing.y==Glide::FEATHERS&&p.drawing.x==PLUME){
        Q q=p.clip;
        V x=s.eye+s.look*q.w+(s.right*q.x*view.aspect+s.up*q.y)/s.view.eye.w;
        low=min(low,x.y);
    }
    return low;
}
static void checkSkydive(){
    Pieces mesh,hold;
    Flight view;
    float clock=0;
    const float onset=Skydive::first;
    int water=0,pauses=0;
    Q hand{},beak{};
    for(int frame=onset-1;frame<=Skydive::stop;frame++){
        Skydive::build(frame,ratio,view,mesh);
        if(frame<onset||frame==Skydive::stop){assert(mesh.empty());continue;}
        assert(view.tick>=clock);
        if(view.tick==clock)++pauses;
        clock=view.tick;
        hand=view.cues.hand;beak=view.cues.beak;
        assert(hand.x-beak.x>.271f);
        assert(frame>=3575||hand.y>beak.y+.11f);
        assert(lowPlume(view,mesh)>.323f);
        bool ice=false,cliff=false,hot=false;
        for(auto &k:mesh){
            checkVertex(k);
            ice|=k.drawing.y==91;
            cliff|=k.drawing.y==92;
            hot|=k.drawing.y==15;
        }
        assert(ice&&cliff&&hot);
        water+=seaCoverage(mesh,88);
        if(frame==3556)hold=mesh;
        if(frame==3560)sameMesh(hold,mesh);
    }
    assert(pauses>=12);
    Skimming::build(Skimming::first,ratio,view,mesh);
    auto p=Skydive::pose(Skimming::first);
    assert(len(view.tip-p.tip)<1.e-5f&&len(view.fist-p.jaws)<1.e-5f);
    assert(len(view.actor.eye-p.eye)<1.e-5f);
    assert(len(view.actor.look-norm(p.target-p.eye))<1.e-5f);
    assert(fabsf(view.cues.beak.x-beak.x)<.027f&&fabsf(view.cues.hand.y-hand.y)<.061f);
    printf("Checked both coasts, %d held exposures, %d sea samples and the low pass at 3582\n",pauses,water);
}
static void checkSkimming(){
    Flight view;
    Pieces mesh,mid;
    float clock=-1,previous=1;
    int water=0;
    for(int f=Skimming::first-1;f<=Skimming::stop;f++){
        Skimming::build(f,ratio,view,mesh);
        if(f<Skimming::first||f==Skimming::stop){assert(mesh.empty());continue;}
        auto& q=view.cues;
        assert(q.clock.x>clock);clock=q.clock.x;
        float gap=q.hand.x-q.beak.x;
        assert(gap>.012f&&gap<=previous+.021f);
        previous=gap;
        bool wolf=false,bird=false,spray=false;
        float bottom=lowPlume(view,mesh);
        assert(bottom>-.73f&&bottom<2.f);
        for(auto &p:mesh){
            checkVertex(p);
            wolf|=p.drawing.y==15;
            bird|=p.drawing.y==Glide::FEATHERS;
            spray|=p.drawing.y==16&&int(p.drawing.x)==FOAM;
        }
        water+=seaCoverage(mesh,16);
        assert(wolf&&bird&&spray);
        if(f<=Skimming::entry+2||f==3592){
            // Isolate the ocean mesh from the whitecaps and airborne water.
            for(auto &p:mesh)if(p.drawing.y==16&&p.drawing.x==WAVE)p.drawing.y=88;
            bool hit=f>=Skimming::entry;
            assert(meets(view,mesh,88,Glide::FEATHERS,PLUME)==hit);
            auto launches=Skimming::intersection(f);
            assert(launches.empty()!=hit);
            for(auto &q:launches)assert(q.point.y<.26f&&q.point.y>-.45f&&q.tick==clock);
        }
        if(f==3598)mid=mesh;
    }
    assert(previous<.071f);
    Skimming::build(3598,ratio,view,mesh);
    sameMesh(mid,mesh);
    printf("Checked entry at 3585, three spray releases, five wakes and %d water coverage samples\n",water);
}
static void checkShelf(){
    Shelf stage;
    Pieces mesh,sample;
    int checks=0;
    V planted[2][2]{};
    int contacts[2]{};
    float previous=-1;
    for(int f=3065;f<=3245;f++){
        stage.build(f,ratio,mesh);
        if(f==3065||f==3245){assert(mesh.empty());continue;}
        assert(!mesh.empty()&&mesh.size()%3==0&&stage.tick>previous);
        previous=stage.tick;
        V contact[2][2]={};
        for(auto &feet:contact)for(auto &p:feet)p=10.f*Y;
        bool spray=false;
        for(auto &v:mesh){
            checkVertex(v);
            int kind=int(v.drawing.w);
            if(kind==Shelf::SPRAY)spray=true;
            if(kind!=Shelf::CAST)continue;
            assert(v.clip.w>.23f&&v.clip.z>0&&v.clip.z<v.clip.w);
            int hot=int(v.drawing.y);
            if(int(v.drawing.x)!=HIDE)continue;
            float z=stage.distance-v.clip.w;
            float y=.5f*v.clip.y/stage.focal;
            V world={stage.track+.5f*v.clip.x*ratio/stage.focal,
                     z*stage.si+y*stage.co,z*stage.co-y*stage.si};
            int front=(world.x-stage.base[hot].x)*(hot?-1.f:1.f)>0;
            auto &lowest=contact[hot][front];
            // Coplanar tread vertices differ by a few ULPs after projection.
            // Keep the first of equal minima as the stable contact point.
            if(world.y<lowest.y-1.e-5f)lowest=world;
        }
        if(stage.tick>110.f)assert(spray);
        if(stage.tick<78.f)assert(!spray);
        for(int hot=0;hot<2;hot++){
            if(stage.tick<(hot?115.f:93.f))continue;
            for(int foot=0;foot<2;foot++){
                V p=contact[hot][foot];
                float level=hot?-1.171f-1.218f*stage.fall:0.f;
                assert(fabsf(p.y-level)<1.e-4f);
                assert(supported(mesh,p,hot));
                if(!contacts[hot])planted[hot][foot]=p;
                V slip=p-planted[hot][foot];
                assert(fabsf(slip.x)<1.e-4f&&fabsf(slip.z)<1.e-4f);
                ++checks;
            }
            ++contacts[hot];
        }
        for(auto p:{stage.cues.cold,stage.cues.hot,stage.cues.hotPalm,stage.cues.icePalm})
            assert(finite3(p.xyz)&&p.x>0&&p.x<1&&p.y>0&&p.y<1&&p.z>0);
        if(f==3212)sample=mesh;
    }
    stage.build(3212,ratio,mesh);
    sameMesh(sample,mesh);
    assert(checks>=284);
    printf("Checked both shore meshes for %d boot contacts across 179 frames\n",checks);
}

static void checkClasp(){
    using C=Clasp;
    Flight view;
    Pieces mesh,proof;
    float last=-1.f,reach=0.f;
    int checks=0;
    for(int frame=C::first-1;frame<=C::stop;frame++){
        C::build(frame,ratio,view,mesh);
        if(frame<C::first||frame==C::stop){assert(mesh.empty());continue;}
        float f=view.tick;
        assert(f>=last&&view.cues.clock.z>=reach);
        last=f;reach=view.cues.clock.z;
        bool ice=false,skin=false,sleeve=false;
        assert(!mesh.empty()&&mesh.size()%3==0);
        V tips[5];float gap[5];
        for(int k=0;k<5;k++){
            auto chain=[&](float tick){return k==4?C::thumb(tick):C::finger(tick,k);};
            auto a=chain(f),b=chain(C::touch);
            for(int j=0;j<3;j++){
                float length=len(a.joint[j+1]-a.joint[j]);
                assert(length>.014f&&fabsf(length-len(b.joint[j+1]-b.joint[j]))<.000002f);
            }
            tips[k]=a.joint[3]-a.radial*a.radius;
            gap[k]=1.f;
            if(frame<C::touch)continue;
            assert(len(tips[k]-(b.joint[3]-b.radial*b.radius))<.000001f);
            Q uv=view.screen(tips[k]);
            assert(uv.x>.02f&&uv.x<.98f&&uv.y>.02f&&uv.y<.98f);
            float angle=atan2f(tips[k].y,tips[k].z);
            assert(C::freedom(tips[k].x,angle)<.001f);
            assert(C::thickness(tips[k].x,angle,reach)<=0);
        }
        auto& s=view.actor;
        for(const auto& v:mesh){
            checkVertex(v);
            int kind=int(v.drawing.y);
            if(kind==C::RIND)ice=true;
            if(kind==C::SLEEVE)sleeve=true;
            if(kind!=C::SKIN_SIDE)continue;
            skin=true;
            // Recover the actual pad vertices after projection, not a
            // second set of targets sampled from the hand solver.
            Q q=v.clip;
            V p=s.eye+s.look*q.w+(s.right*(q.x*ratio)+s.up*q.y)/s.view.eye.w;
            float clearance=len(p-X*p.x)-C::fabricRadius(p.x,atan2f(p.y,p.z));
            assert(clearance>=(frame<C::touch?.001f:-.000001f));
            if(frame>=C::touch)for(int j=0;j<5;j++)gap[j]=min(gap[j],len(p-tips[j]));
        }
        if(frame>=C::touch)for(float g:gap){assert(g<.000002f);++checks;}
        assert(ice==(frame>=C::freeze)&&skin&&sleeve);
        if(frame==32)proof=mesh;
        if(frame==36)sameMesh(proof,mesh);
    }
    assert(checks==350);
    printf("Checked 350 palm contacts and constant phalanx lengths across 76 frames\n");
}

static void checkRupture(){
    using R=Rupture;
    Flight v;Pieces mesh,held;
    float previous=0;
    int grips=0,plants=0;
    float nearest=99.f;
    auto anchor=R::anchor();
    for(int frame=R::first-1;frame<=R::stop;frame++){
        R::build(frame,ratio,v,mesh);
        if(frame<R::first||frame==R::stop){assert(mesh.empty());continue;}
        float f=v.tick;auto& s=v.actor;
        assert(f>=previous&&!mesh.empty()&&mesh.size()%3==0);
        previous=f;
        if(frame==102)held=mesh;
        if(frame>102&&frame<=106)sameMesh(mesh,held);
        auto& ice=s.poses[0];auto& coal=s.poses[1];
        auto g=R::placement(coal);
        if(f<=132.69f){
            assert(len(g.o-anchor.o)<.000001f);
            assert(len(g.x-anchor.x)<.000001f);
        }
        if(frame<R::release){
            assert(len(ice.wrist[1]-g.wrist())<.000002f);
            for(int k=0;k<5;k++){
                auto finger=k==4?Clasp::thumb(100):Clasp::finger(100,k);
                V p=g.world(finger.joint[3]-finger.radial*finger.radius);
                V line=g.o+g.x*dot(p-g.o,g.x);
                assert(fabsf(len(p-line)-Clasp::sleeve)<.000001f);
            }
            grips++;
        }else assert(len(ice.wrist[1]-g.wrist())>.065f);
        bool fire=false,detached=false;
        V tread[2][2]={{Y*20.f,Y*20.f},{Y*20.f,Y*20.f}};
        for(const auto& pt:mesh){
            checkVertex(pt);int kind=int(pt.drawing.y);
            if(kind==R::CHIP)detached=true;
            if(kind==R::HEAT){
                fire=true;
                assert(pt.clip.w>.07f&&pt.clip.y<pt.clip.w);
                V p=pt.impulse.xyz;
                nearest=min(nearest,min(len(p-coal.head),len(p-ice.head)));
            }
            if((kind!=R::GUARD&&kind!=R::SMITH)||int(pt.drawing.x)!=HIDE)continue;
            int index=kind==R::SMITH;
            Q c=pt.clip;
            V world=s.eye+s.look*c.w+(s.right*c.x*ratio+s.up*c.y)/s.view.eye.w;
            for(int k=0;k<2;k++){
                V& low=tread[index][k];
                if(len(world-s.poses[index].ankle[k])<.229f&&world.y<low.y-.000005f)low=world;
            }
        }
        assert(fire==(frame>=R::breakAt));
        if(frame<140)assert(detached==(frame>=R::breakAt));
        for(int hot=0;hot<2;hot++)for(int k=0;k<2;k++){
            V foot=tread[hot][k];
            float y=hot?.019f:.015f;
            if(!hot&&frame>=R::release){assert(foot.y>y+.003f);continue;}
            assert(fabsf(foot.y-y)<.00001f);
            V centre=hot?V{4.621f,.019f,-.827f}:V{1.512f,.015f,-.148f};
            assert(fabsf(foot.x-centre.x)<(hot?1.9615f:1.141f));
            assert(fabsf(foot.z-centre.z)<(hot?1.68f:.8085f));
            plants++;
        }
        if(frame==132)held=mesh;
    }
    assert(grips==26&&plants==150&&nearest>.156f);
    R::build(132,ratio,v,mesh);sameMesh(held,mesh);
    // All detached fragments retain the dimensions they had on the sleeve.
    for(int i=0;i<R::rings;i++)for(int j=0;j<R::sectors;j++){
        auto part=R::shard(anchor,i,j);
        auto next=R::shard(anchor,i,(j+1)%R::sectors);
        assert(len(part.p[6]-next.p[5])<.000001f);
        float start=part.birth;
        for(float dt:{.0f,.13f,.31f}){
            V centre=O;
            for(int k=0;k<8;k++){
                V u=part.position(start+dt*60.f,k);
                V w=part.position(start+dt*60.f,7-k);
                assert(fabsf(len(u-w)-len(part.p[k]-part.p[7-k]))<.000003f);
                centre+=u*.125f;
            }
            V expected=part.centre+part.v*dt-Y*(4.905f*sq(dt));
            assert(len(centre-expected)<.000004f);
        }
    }
    printf("Checked %d grip poses, %d sole contacts and the rotating fracture grid\n",grips,plants);
}

// Recover world space independently from clip coordinates. The fist's
// action marker sits above the leading knuckle and cannot prove contact.
static void checkBulkhead(){
    using B=Bulkhead;
    Flight v;
    Pieces mesh;
    int presses=0,split=0;
    for(int f=Bastion::first;f<Bastion::stop;f++){
        Bastion::build(f,ratio,v,mesh);
        const auto& s=v.actor;
        auto world=[&](Q q){
            return s.eye+s.look*q.w+(s.right*(q.x*ratio)+s.up*q.y)/s.view.eye.w;
        };
        V leading={100,0,0};
        int intact=0,loose=0;
        for(size_t i=0;i<mesh.size();i+=3){
            auto& a=mesh[i];
            int tag=int(a.drawing.y);
            if(tag==5&&a.drawing.x==LAVA){
                for(size_t k=i;k<i+3;k++){
                    V p=world(mesh[k].clip);
                    if(p.x<leading.x)leading=p;
                }
            }
            if(tag!=B::WALL&&tag!=B::SHELL)continue;
            if(tag==B::WALL)intact++;else loose++;
            for(size_t j=0;j<3;j++){
                auto& p=mesh[i+j];
                auto& q=mesh[i+(j+1)%3];
                assert(p.drawing.y==tag);
                V u=world(p.clip),w=world(q.clip);
                if(tag==B::WALL)assert(len(u-p.impulse.xyz)<.00001f);
                assert(fabs(len(u-w)-len(p.impulse.xyz-q.impulse.xyz))<.000014f);
                assert((p.impulse.w>0)==(tag==B::SHELL));
            }
        }
        assert(intact+loose==B::sectors*(8+12*(B::rings-1)));
        assert(loose>=split);
        split=loose;
        if(f<B::release)assert(!split);
        else assert(split);
        if(f==200)assert(!intact);
        assert(leading.x<6);
        if(f>=B::impact&&f<B::release){
            assert(fabs(leading.x-B::centre.x)<.00001f);
            assert(B::lengthFromCore(leading)<.028f);
            presses++;
        }else assert(leading.x>B::centre.x+.029f);
    }
    assert(presses==15);
    for(int i=0;i<B::rings;i++)for(int j=0;j<B::sectors;j++){
        auto w=B::stone(i,j),adjacent=B::stone(i,(j+1)%B::sectors);
        assert(len(w.frame(176,2)-adjacent.frame(176,1))<.000001f);
        assert(len(w.frame(200,2)-adjacent.frame(200,1))>.001f);
        for(int k=0;k<8;k++){
            assert(w.p[k].x<=B::centre.x);
            for(int a=0;a<8;a++)
                assert(fabs(len(w.p[a]-w.p[k])-len(w.frame(200,a)-w.frame(200,k)))<.00001f);
        }
    }
    printf("Checked %d frames of knuckle contact and %d rigid wedges\n",presses,B::sectors*B::rings);
}
static void matchActor(const Scene::Skeleton& a,const Scene::Skeleton& b,bool reverse){
    auto check=[&](V v,V w){
        if(reverse)w=Plunge::toShelf(w);
        assert(len(v-w)<.000018f);
    };
    assert(a.active&&b.active);
    check(a.hip,b.hip);check(a.collar,b.collar);check(a.head,b.head);
    for(int k=0;k<2;k++){
        check(a.wrist[k],b.wrist[k]);check(a.palm[k],b.palm[k]);
        check(a.elbow[k],b.elbow[k]);check(a.shoulder[k],b.shoulder[k]);
        check(a.leg[k],b.leg[k]);check(a.knee[k],b.knee[k]);
        check(a.ankle[k],b.ankle[k]);check(a.toe[k],b.toe[k]);
    }
}
static void checkDefence(){
    Scene above,water;
    for(int f=428;f<=431;f++){
        above.begin(f,60,1902,1080,false);water.begin(f,60,1902,1080,false);
        Plunge::defender(above,f);
        Vault::guard(water,f);
        matchActor(above.poses[1],water.poses[1],false);
        assert(above.vertices.size()==water.vertices.size());
        for(size_t i=0;i<above.vertices.size();i++)
            assert(len(above.vertices[i].p-water.vertices[i].p)<.00002f);
    }
}
static void checkTakeoff(){
    using T=Takeoff;
    Flight v,before,reverse;
    Pieces mesh,last,future;
    Bastion::build(200,ratio,before,last);
    Plunge::build(292,ratio,reverse,future);
    const V a=T::root(221),b=T::root(292);
    const float duration=(292-T::departure())/60.f;
    const V velocity=(b-a)/duration+Y*(.5f*Plunge::g*duration);
    assert(len(a-Bastion::coldFoot(1))<.00001f);
    assert(len(b-Plunge::toShelf(Plunge::jump(292)))<.00001f);
    assert(len(Plunge::toShelf(Plunge::reef())-Bastion::hotFoot)<.000001f);
    float prior=-1;
    int anchored=0,launch=0,steps=0;
    for(int f=T::first-1;f<=T::stop;f++){
        T::build(f,ratio,v,mesh);
        if(f<T::first||f==T::stop){assert(mesh.empty());continue;}
        Scene& s=v.actor;
        assert(!mesh.empty()&&mesh.size()%3==0&&v.tick>prior);
        prior=v.tick;
        auto& ice=s.poses[0];auto& coal=s.poses[1];
        if(f==201)for(int k=0;k<2;k++)matchActor(s.poses[k],before.actor.poses[k],false);
        assert(ice.active&&coal.active);
        assert(fabsf(dot(s.look,s.right))+fabsf(dot(s.look,s.up))+fabsf(dot(s.up,s.right))<.00003f);
        assert(len(cross(s.right,s.up)+s.look)<.00001f);
        assert(v.cues.centre.x>.053f&&v.cues.centre.x<.39f&&v.cues.centre.y>.07f&&v.cues.centre.y<.87f);
        assert(!sweepClearance(v,mesh));
        V guardBoots[2][2]={{20*Y,20*Y},{20*Y,20*Y}};
        V tip=20*Y;
        for(auto& pt:mesh){
            checkVertex(pt);
            int kind=int(pt.drawing.y);
            if(kind!=T::LANCER&&kind!=T::FOUNDRY)continue;
            Q c=pt.clip;
            V p=s.eye+s.look*c.w+(s.right*(c.x*ratio)+s.up*c.y)/s.view.eye.w;
            assert(p.y>=.01495f);
            if(kind==T::LANCER){
                assert(c.w>.1f);
                if(pt.drawing.x==SKIN&&len(p-ice.palm[1])<.214f&&p.y<tip.y)tip=p;
            }
            if(pt.drawing.x!=HIDE)continue;
            int h=kind==T::FOUNDRY;
            for(int k=0;k<2;k++){
                V& foot=guardBoots[h][k];
                if(len(p-s.poses[h].ankle[k])<.229f&&p.y<foot.y)foot=p;
            }
        }
        if(f<T::handOff){
            assert(fabsf(tip.y-.015f)<.00002f&&supported(mesh,tip,false,true,T::PINNACLE));
            anchored++;
        }else assert(tip.y>.051f);
        float low=100;
        for(int k=0;k<2;k++){
            V cold=guardBoots[0][k],hot=guardBoots[1][k];
            if(f<=T::lastPlant){
                assert(fabsf(cold.y-.015f)<.00002f&&supported(mesh,cold,false,true,T::PINNACLE));
            }else assert(cold.y>.16f);
            if(hot.y<.01902f){
                assert(fabsf(hot.y-.019f)<.00002f&&supported(mesh,hot,true,true,6));
                steps++;
            }
            low=min(low,hot.y);
        }
        assert(low<.01902f);
        if(f>T::lastPlant){
            float time=(T::clock(v.tick)-T::departure())/60.f;
            V expected=a+velocity*time-.5f*Plunge::g*sq(time)*Y;
            assert(len(expected-T::root(v.tick))<.00003f);
            launch++;
        }
    }
    assert(anchored==16&&launch==70&&steps>135);
    // Force both cameras to the same instant at the cut. Compare all
    // joints including the wrist, the non-leading elbow, and both toes.
    auto& s=v.actor;
    s.begin(292,60,1902,1080,false);s.t=292/60.f;
    T::spring(s,292);T::follow(s,292);
    for(int k=0;k<2;k++)matchActor(s.poses[k],reverse.actor.poses[k],true);
    printf("Checked %d palm contacts, %d frames in free flight and %d stable boots across the lens change\n",
           anchored,launch,steps);
}
int main(){
    checkRupture();
    checkClasp();
    checkWing();
    checkBastion();
    checkBulkhead();
    checkTakeoff();
    checkDefence();
    checkDeflection();
    checkParry();
    checkTurnKick();
    checkRicochet();
    checkDelivery();
    checkSplinters();
    checkNearMiss();
    checkSkydive();
    checkSalvo();
    checkBowspray();
    checkReentry();
    checkShatter();
    checkSkimming();
    checkIntercept();
    checkGrip();
    checkCounterturn();
    checkHatch();
    checkUplift();
    checkSnap();
    checkBreakline();
    checkBore();
    checkPursuit();
    checkPlunge();
    checkClearance();
    checkVault();
    checkDownpour();
    checkShorebreak();
    checkWhitecap();
    checkSubglacial();
    checkBreakoff();
    checkUphill();
    checkNarrows();
    checkLandfall();
    checkGlide();
    checkGust();
    checkFlight();
    checkPinions();
    checkCrossing();
    checkEncase();
    checkOutrush();
    checkConfront();
    checkShelf();
    Scene s;
    const auto run=[&](int fps,const char* file, int w){
        auto shots=readShots(file);
        int checked=0;
        for(auto& shot:shots)for(int n=shot.frame;n<shot.end;n++){
            s.begin(n,fps,w,1080,false);
            s.paint(shot,n,fps);
            bool tail=shot.slug=="black";
            assert(s.vertices.empty()==tail);
            assert((s.view.lens.w<0)==tail);
            assert(s.vertices.size()%3==0);
            assert(finite3(s.eye)&&finite3(s.look));
            assert(fabsf(len(s.look)-1)<.0001f);
            assert(fabsf(len(s.right)-1)<.0001f);
            assert(fabsf(len(s.up)-1)<.0001f);
            assert(fabsf(dot(s.look,s.up))<.0001f);
            assert(fabsf(dot(s.look,s.right))<.0001f);
            for(auto &v:s.vertices){
                assert(finite3(v.p)&&finite3(v.n));
                assert(v.pigment.w>=CLOTH&&v.pigment.w<=MEMBRANE);
            }
            for(auto &p:s.poses)if(p.active){
                assert(finite3(p.hip)&&finite3(p.head)&&finite3(p.collar));
                for(int j=0;j<2;j++){
                    assert(finite3(p.palm[j])&&finite3(p.toe[j]));
                    assert(fabsf(len(p.leg[j]-p.knee[j])-Scene::femur)<.0001f);
                    assert(fabsf(len(p.knee[j]-p.ankle[j])-Scene::tibia)<.0001f);
                    assert(fabsf(len(p.shoulder[j]-p.elbow[j])-Scene::upperArm)<.0001f);
                    assert(fabsf(len(p.elbow[j]-p.wrist[j])-Scene::forearm)<.0001f);
                    if(&p==&s.poses[1]&&s.view.cage.w>0){
                        for(V v:{p.head,p.palm[j],p.toe[j],p.knee[j],p.elbow[j]})
                            assert(len(v-s.view.cage.xyz)<s.view.cage.w);
                    }
                }
            }
            if(fps==60){
                if(n==557)assert(len(s.poses[0].palm[1]-s.poses[1].palm[1])<.169f);
                if(n==622){
                    assert(len(s.poses[0].toe[1]-V{.601f,1.38f,.103f})<.035f);
                    assert(len(s.poses[0].toe[1]-s.poses[1].collar)<.14f);
                }
                if(s.view.cage.w!=0)assert(s.translucentStart<s.vertices.size());
            }
            int impact=fps==24?144:2486;
            if(n==impact||n==impact+(fps==24?1:2))
                assert(s.view.fx.y==(n==impact?1.f:-1.f));
            if(fps==24&&n>=113&&n<=144){
                auto pose=Scene::approach(n);
                V delta=pose.ring-pose.tip;
                if(n==144){
                    assert(fabsf(len(delta)-1.11f)<.0001f);
                    assert(len(pose.tip-pose.center)<.0001f);
                    assert(len(pose.ring-pose.d*1.11f-pose.center)<.0001f);
                    bool iceTip=false,hotRim=false;
                    for(const auto &v:s.vertices) if(len(v.p-pose.center)<.0001f){
                        if(v.pigment.w==ICE)iceTip=true;
                        if(v.pigment.w==LIGHT&&v.pigment.x>v.pigment.z)hotRim=true;
                    }
                    assert(iceTip&&hotRim);
                    V center=pose.center-s.eye;
                    assert(fabsf(dot(center,s.right))<.0001f&&fabsf(dot(center,s.up))<.0001f);
                }else assert(len(delta)>1.11f);
            }
            checked++;
        }
        printf("Geometry and camera checks passed for %d frames at %d fps\n",checked,fps);
    };
    run(60,"film/strait.csv",1902);
    run(24,"film/clash.csv",1920);
}
