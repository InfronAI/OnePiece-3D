#pragma once
#include "flight.hpp"
#include "bulkhead.hpp"

// The shock is carried by a stone glove driven by the actor's leading
// wrist. Pull it back through an arc after impact. The wall receives a
// separate impulse and keeps shedding fragments after the hand leaves.
struct Bastion {
    static constexpr int first=150,stop=201;
    static float exposure(float f){
        if(f<12)return f;
        if(f<27)return 12.f+5.69f*(.71f*ease(15,18,f)+.29f*ease(16,20,f))+3.781f*ease(20,22,f)+.039f*(f-12.f);
        if(f<32)return 23.763f+1.129f*(f-27.f);
        if(f<37)return 30.771f+.436f*(f-32.f);
        if(f<42)return 34.741f+1.28f*(f-37.f);
        return 42.63f+5.93f*ease(46,48,f)+.021f*(f-42.f);
    }
    static void terrain(Flight& scene,Flight::Mesh& mesh,V hot,V cold,float t,float hit,float ledge){
        Scene& s=scene.actor;
        for(int i=0;i<29;i++){
            int seed=779+41*i;
            int row=i%3;
            float u=float(i/3)*.69f-2.84f;
            float size=.625f+.427f*rnd(seed+4);
            float x=-1.984f-1.353f*row-.33f*sq(max(0.f,u-.21f));
            if(u>.29f)x-=1.166f*ease(.29f,1.081f,u);
            float height=2.511f+1.37f*row+.831f*rnd(seed+3);
            float start=.427f*row-1.3f+.139f*i;
            float form=.849f+.164f*ease(start,start+4.f,t);
            V root={x,-.161f,u+.293f*sn(seed+1)};
            V push={-.62f-.881f*row-.318f*hit+.28f*sn(seed+7),height*form,.571f*sn(seed+5)};
            s.crag(root,push,X,Z,size,size*1.31f,false,seed);
        }
        s.floe(V{-1.64f,-.048f,-.571f},X,Z,Y,7.01f,3.86f,.47f,51,false,.043f);
        // This rear slab and the flat apron in front rise independently.
        s.floe(cold+Y*.000206f,X,Z,Y,1.69f,1.44f,.276f+.663f*ledge,53,false,0.f);
        for(int j=0;j<9;j++){
            int k=127*j+380;
            float angle=tau*j/9;
            V p=cold+V{.672f*cos(angle),-.334f,.512f*sin(angle)};
            V delta=V{-.234f,.317f+4.071f*ledge,.055f};
            s.crag(p-delta,delta,X,Z,.366f,.416f,false,k);
        }
        scene.emit(mesh,3);
        // A fixed pad and a ragged perimeter share the same basalt seam.
        s.floe(V{4.621f,.019f,-.827f},X,Z,Y,3.923f,3.36f,1.18f,835,true,0.f);
        for(int i=0;i<16;i++){
            int k=91*i+771;
            float angle=.374f*i;
            V p=hot+V{1.221f*cos(angle),-.693f,1.121f*sin(angle)};
            float h=.533f+.273f*rnd(k+9);
            s.crag(p,Y*h-X*.118f,X,Z,.441f,.437f,true,k);
        }
        scene.emit(mesh,6);
    }
    static constexpr V hotFoot={3.67f,.019f,-.38f};
    static constexpr V entry={.316f,2.793f,.163f};
    static float dollyAt(float age){return ease(-.92f,3.831f,age);}
    static V wallFoot(float dolly,float carry=0,float ledge=0){
        return {-.934f+.724f*(1.f-dolly)-1.398f*carry,.015f+3.526f*ledge,.702f+.821f*carry};
    }
    // Shoulder of the exposure: a second ridge appears behind the hot
    // seam. Its crest is carried through the change to a low-angle lens.
    static void crown(Scene& s,float lift,float swell=0){
        for(int i=0;i<24;i++){
            int k=173*i+841;
            float u=(i%12)/11.f;
            float move=ease(.163f*rnd(k),.769f+.231f*rnd(k+1),lift);
            float h=3.221f+.761f*sn(k+3)+.712f*sin(u*.82f*kPi);
            float height=(h+move*(1.57f+.92f*sn(k+4)))*(1.f-.41f*u*u);
            if(i>=12)height+=1.174f+.611f*move+swell*(2.42f+1.912f*rnd(k+5));
            float w=.481f+.541f*rnd(k+7);
            float z=-1.957f-1.183f*(i>=12)-.53f*rnd(k+6);
            V foot={-4.2f+4.45f*u,-.521f,z};
            V vector=V{-1.53f-.487f*sn(k+8),height,.263f*sn(k+9)};
            s.crag(foot,vector,X,Z,w,w*.843f,false,k);
        }
        for(int i=0;i<11;i++){
            int k=157*i+917;
            float v=i/10.f;
            float rise=ease(.043f*rnd(k),.921f+.08f*rnd(k+1),lift);
            float base=1.36f+rise*3.723f+.286f*sn(k+2);
            float h=.5f+.263f*rnd(k+3);
            V foot={-3.2f+1.934f*v,-.134f,1.073f+.292f*sin(6.27f*v)};
            V direction=V{-.413f+.23f*sn(k+4),base-.63f*v+.43f*sn(k+3),.143f*sn(k+6)};
            s.crag(foot,direction,X,Z,h*.617f,h*.77f,false,k);
        }
    }
    static V coldFoot(float dolly){
        return {.659f+.096f*(1.f-dolly),.015f,1.263f-.073f*(1.f-dolly)};
    }
    static V heading(){return norm(X+Z*.228f);}
    static V pressWrist(V cold){
        V forward=heading();
        return cold+forward*.872f+norm(cross(forward,Y))*.367f+Y*.091f;
    }
    static void lockBoots(Scene::Act& a,V base,V face,bool fire){
        V u=norm(cross(face,Y))*(fire?-1.f:1.f);
        V gap=face*a.stance+u*.19f;
        a.footLock=a.brace=true;
        a.toe=base+Y*.101794f+gap;
        a.support=base+Y*.101794f-gap;
    }
    static void deck(Scene& s){
        s.floe(V{.981f,.015f,1.139f},X,Z,Y,2.546f,1.96f,.41f,361,false,0.f);
    }
    // Roll the forward hand onto the heel of its palm. The thumb opens
    // away from the index finger, then the hand flattens under load.
    static void press(Scene& s,V ground,float contact,float open=0){
        auto& p=s.poses[0];
        V wrist=p.wrist[1];
        V d=norm(wrist-p.elbow[1]);
        V forward=heading();
        V finger=norm(mix(d,forward-Y*.188f,contact));
        V thumb=norm(cross(Y,forward));
        V normal=norm(cross(forward,thumb));
        V start=wrist+.063f*finger;
        size_t k=s.vertices.size();
        s.hand(start,finger,thumb,normal,Scene::Dye(false),.323f*(1.f-contact)+.029f,1.08f,.366f+.121f*open);
        float bottom=100.f;
        for(size_t j=k;j<s.vertices.size();j++)bottom=min(bottom,s.vertices[j].p.y);
        float fit=(ground.y-bottom)*contact;
        for(size_t j=k;j<s.vertices.size();j++)s.vertices[j].p+=Y*fit;
        p.palm[1]=start+Y*fit;
    }
    static Scene::Act brace(float t,float hit,float lift,float ledge,float reach){
        Scene::Act ice;
        float dive=ease(1.3f,9.6f,t);
        ice.run=.274f*ease(4.f,.0f,t);
        ice.stride=.41f+t*.038f;
        ice.stance=.372f;
        ice.crouch=.433f+.567f*dive;
        ice.sink=.107f*dive;
        ice.turn=-.339f*reach+.471f*ledge;
        ice.tilt=-.224f+.238f*dive-.12f*lift;
        ice.punch=.22f+.119f*dive;
        ice.spread=.711f*dive;
        ice.energy=.48f;
        ice.lean=.974f*dive+.113f*hit-.113f*lift;
        ice.pitch=.137f*reach;
        ice.draft=V{-1.942f+.317f*lift,.131f+.284f*hit,.044f+.273f*sin(.241f*t)}*ease(2.f,8.f,t);
        if(t>=4){
            lockBoots(ice,coldFoot(1),heading(),false);
            ice.customHand=ice.lock=true;
            float lead=ease(3.1f,9.6f,t);
            ice.wristTarget=pressWrist(coldFoot(1))+V{-.153f,.787f,.024f}*(1.f-lead);
            ice.target=ice.wristTarget+V{.057f,-.029f,0};
        }
        return ice;
    }
    static Scene::Act drive(V hot,float reach,float recoil){
        Scene::Act act;
        act.stance=.412f;
        act.punch=.838f+.154f*reach-.456f*recoil;
        act.crouch=.412f+.134f*reach-.367f*recoil;
        act.energy=.94f;
        act.turn=.547f*recoil-.382f;
        act.tilt=.21f-.339f*recoil;
        act.lock=true;
        act.target=hot+V{-1.31f+.591f*recoil,1.546f+.128f*reach+.39f*recoil,.31f};
        return act;
    }
    static void strike(Scene& s,V nose,V palm,float radius,float t){
        V d=norm(nose-palm);
        float length=max(.236f,len(nose-palm)-1.069f*radius);
        s.moltenFist(nose,d,Z,radius,length,.83f,72);
        for(int i=0;i<16;i++){
            int seed=417+i*113;
            float u=.089f+.79f*rnd(seed);
            float r=radius*(.117f+.246f*rnd(seed+3));
            float turn=t*.241f+tau*rnd(seed+7);
            V pos=mix(nose,palm,u)+V{0,cos(turn),sin(turn)}*radius*(.581f+.15f*rnd(seed+6));
            s.loftRock(pos,X,Y,Z,r);
        }
    }
    // The head is carried by the operator during each pressure pulse,
    // then settles over the next two exposures.
    static V kick(float age){
        static constexpr float angles[][3]={
            {0,0,0},{1,.034f,.018f},{2,-.177f,-.292f},{3,-.137f,-.248f},
            {4,-.091f,-.083f},{5,.039f,.039f},{6,.074f,.137f},{7,-.106f,-.061f},
            {8,.006f,.003f},{9,.019f,.047f},{10,.033f,-.044f},{11,.066f,.012f},
            {12,0,0},{16,0,0},{17,.007f,.003f},{18,.007f,.006f},{20,.009f,.01f},
            {21,-.008f,-.008f},{22,-.008f,-.011f},{26,-.008f,-.011f},
            {27,.024f,.041f},{28,-.204f,-.231f},{29,-.093f,-.086f},
            {30,.021f,-.019f},{31,.068f,.171f},{32,.203f,-.207f},{33,.185f,-.158f},
            {34,.127f,-.146f},{35,.072f,-.083f},{36,.048f,-.035f},{37,.063f,.097f},
            {38,-.059f,-.171f},{39,-.026f,-.113f},{40,.017f,-.068f},
            {41,.087f,.049f},{42,-.024f,-.073f},{46,-.024f,-.073f},
            {47,.039f,.017f},{48,0,0}};
        for(size_t j=1;j<sizeof(angles)/sizeof(*angles);j++){
            auto a=angles[j-1],b=angles[j];
            if(age<=b[0])return mix(V{a[1],a[2],0},V{b[1],b[2],0},ramp(a[0],b[0],age));
        }
        return O;
    }
    static void build(int frame,float aspect,Flight& scene,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        Scene &s=scene.actor;
        float age=frame-first;
        float t=exposure(age);
        float dolly=dollyAt(age);
        float reach=ease(3,12,t);
        float hit=ease(9,20,t);
        float recoil=ease(23,34,t);
        float lift=ease(34,47,t);
        float jolt=.369f*expf(-sq((age-10.f)*.371f));
        float pull=expf(-sq((age-31.f)*.537f));
        scene.tick=age+121.f;
        scene.aspect=aspect;
        V aim={.613f-1.137f*dolly+.12f*sin(t*.36f)*jolt,
               1.871f+.743f*dolly+.127f*lift+.138f*cos(t*1.21f)*jolt,0};
        aim+=kick(age);
        V eye={1.784f-1.97f*dolly+.414f*reach,1.023f+.16f*lift,6.6f+2.31f*dolly-.431f*pull};
        s.begin(frame,60,1902,1080,false);
        s.t=(first+t)/60.f;
        s.camera(eye,aim,43.f-.97f*dolly+.414f*hit,.051f-.074f*dolly+.051f*pull);
        const V hot=hotFoot;
        const float ledge=ease(22.f,41.713f,t);
        const float carry=ease(16.f,34.f,t);
        const V cold=coldFoot(dolly);
        Scene::Act ice=brace(t,hit,lift,ledge,reach);
        s.fighter(false,cold,heading(),ice);
        if(ice.customHand)press(s,cold,ease(7.29f,9.77f,t));
        scene.emit(mesh,0);
        for(auto& e:mesh)e.drawing.w=15;
        Scene::Act act=drive(hot,reach,recoil);
        lockBoots(act,hot,norm(-X+Z*.284f),true);
        V palm=s.fighter(true,hot,norm(-X+Z*.284f),act);
        scene.emit(mesh,0);
        V scar={-1.463f,2.227f,-.171f};
        V nose=mix(entry,scar,reach);
        nose+=V{2.603f*recoil+.436f*lift,.913f*recoil+1.62f*lift,.109f*recoil};
        float radius=.727f+.182f*dolly+.038f*hit+.057f*recoil;
        strike(s,nose,palm,radius,t);
        Bulkhead::seat(s,age,nose.x-scar.x);
        size_t glove=mesh.size();
        scene.emit(mesh,5);
        for(size_t i=glove;i<mesh.size();i++)mesh[i].drawing.w=14;
        Bulkhead::put(scene,mesh,frame);
        size_t bed=mesh.size();
        terrain(scene,mesh,hot,wallFoot(dolly,carry,ledge),t,hit,ledge);
        deck(s);
        crown(s,ledge);
        Bulkhead::buttress(s,ledge,ease(175.f,182.f,frame));
        scene.emit(mesh,3);
        for(size_t i=bed;i<mesh.size();i++)if(mesh[i].drawing.y==3)mesh[i].drawing.w=13;
        for(int i=0;i<101;i++){
            int seed=293+i*41;
            float time=(t-8.181f-rnd(seed)*24.f)/60.f;
            if(time<0)continue;
            V v=V{1.623f+2.872f*sn(seed+2),1.656f+4.879f*sn(seed+1),3.874f*rnd(seed+4)};
            V p=scar+randomVec(seed)*.614f+v*time-Y*(4.905f*sq(time));
            float r=.016f+.111f*sq(rnd(seed+3));
            V axis=turn(norm(v),norm(randomVec(seed+6)),time*7.21f);
            s.crystal(p,p+axis*r*2.86f,r,time*13.2f,seed);
        }
        scene.emit(mesh,4);
        scene.cues={scene.screen(palm),scene.screen(nose),scene.screen(scar),
                    Q{t,hit,recoil,lift},Q{age,radius,jolt,pull}};
    }
};
