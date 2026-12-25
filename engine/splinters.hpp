#pragma once
#include "flight.hpp"

// The reverse angle of the spear shot. A sheet of ice breaks away
// along shared edges. Spin each piece about its own centre, with the first
// impulse at the inner edge. The fist and the guard pass on opposite sides
// of the cloud of falling fragments, in the same depth buffer.
struct Splinters {
    static constexpr int first=1418,breakAt=1417,guardAt=1437,stop=1488;
    static constexpr int fragments=138;
    static V centre(){return {-.301f,1.459f,.323f};}
    static float exposure(int frame){
        if(frame<1422)return float(frame);
        if(frame<=1426)return 1423.013f+.531f*(frame-1422);
        if(frame<1432)return 1425.137f+1.249f*(frame-1426);
        if(frame<1437)return 1432.541f+.173f*(frame-1432);
        if(frame<1441)return 1434.611f+.293f*(frame-1437)+1.658f*min(1,frame-1437)+.223f*min(2,frame-1437);
        static constexpr int poses[]={1441,1447,1451,1457,1461,1467,1471,1477,1481,1487};
        for(int i=int(sizeof(poses)/sizeof(int))-1;i>=0;i--){
            if(frame<poses[i])continue;
            int k=frame-poses[i];
            float hold=poses[i]==1441?-2.267f:poses[i]==1447?-1.587f:poses[i]==1461?-1.037f:poses[i]==1467?-2.798f:
                       poses[i]==1471?-1.467f:poses[i]==1477?-2.471f:0.f;
            float release=poses[i]<=1441?.759f:poses[i]<=1451?1.133f:poses[i]<1467?.991f:
                          poses[i]<=1477?.679f:2.227f;
            return poses[i]+hold+(k==0?.0f:release+.043f*(k-1));
        }
        return float(frame);
    }
    // Use the same half-space clipper as the falcon wing. Placing the
    // nuclei in a spiral gives fine cracks around the point of contact
    // and larger blocks toward the rim, with no rectangular grid.
    struct Piece {
        std::vector<V> rim;
        V mid,axis,velocity;
        float thickness,delay,spin;
        Piece(const Rime::Loop& polygon,int seed){
            mid=O;
            for(auto q:polygon){
                float relief=.041f*sin(q.x*9.6f+.7f)*cos(q.y*13.f+.51f)+.018f*sin((q.x+q.y)*19.39f);
                rim.push_back(centre()+V{q.x*1.41f,q.y,relief});
                mid+=rim.back();
            }
            mid/=float(rim.size());
            axis=norm(randomVec(seed+4));
            float radius=len(mid-centre());
            V away=norm(mid-centre());
            float burst=1.f/(.633f+radius);
            velocity=away*(1.558f+2.393f*rnd(seed+21))*burst
                   +Z*(.261f+1.173f*rnd(seed+2))*burst
                   +Y*(.42f+1.28f*rnd(seed+25));
            // Push through the leading edge, leaving the follow-through
            // readable behind it. The extra impulse is imparted once,
            // before free flight, so the cracked faces still fall as solids.
            float pressure=ease(.131f,.617f,away.x)*ease(1.916f,.917f,radius);
            velocity+=X*(pressure*(2.733f+1.081f*rnd(seed+23)))+Y*(pressure*.911f);
            thickness=.033f+.086f*rnd(seed+1);
            delay=2.01f*radius+.713f*rnd(seed+8);
            spin=(2.23f+4.582f*rnd(seed+9))*(seed%2?1.f:-1.f);
        }
        V at(V p,float f)const{
            float age=max(0.f,(f-breakAt-delay)/60.f);
            return mid+turn(p-mid,axis,age*spin)+velocity*age-Y*(4.905f*sq(age));
        }
        void draw(Scene &s,float f)const{
            V colour=rgb(0xe1f8ff);
            V peak=at(mid+Z*(.321f*thickness),f);
            V base=at(mid-Z*thickness,f);
            V front=at(rim.back(),f),rear=at(mix(rim.back(),mid,.198f)-Z*thickness,f);
            for(V next:rim){
                V a=at(next,f),b=at(mix(next,mid,.198f)-Z*thickness,f);
                s.tri(front,a,peak,colour,SURFACE);
                s.quad(front,rear,b,a,colour,SHELF);
                s.tri(rear,base,b,colour,ICE);
                front=a;rear=b;
            }
        }
    };
    static const std::vector<Piece>& floe(){
        static const auto pieces=[]{
            using P=Rime::P;
            Rime::Loop nuclei;
            for(int i=0;i<fragments;i++){
                float angle=2.3999632f*i+.124f*sn(311*i);
                float r=1.561f*powf((i+.5f)/fragments,.689f);
                nuclei.push_back(P{r*cos(angle)+.046f*sn(791*i),r*sin(angle)+.061f*sn(591*i)});
            }
            std::vector<Piece> pieces;
            for(P p:nuclei){
                Rime::Loop rim={P{-1.64f,-1.64f},P{1.64f,-1.64f},P{1.64f,1.64f},P{-1.64f,1.64f}};
                for(P q:nuclei)if(Rime::sqr(q-p)>.000001f)
                    rim=Rime::clip(rim,.5f*(q+p),q-p);
                if(rim.size()<3)throw std::runtime_error("Degenerate ice fragment");
                pieces.emplace_back(rim,427+73*int(pieces.size()));
            }
            return pieces;
        }();
        return pieces;
    }
    // The wrist is the rear socket of the lava stream. Articulate the
    // sleeve first, then seat the physical fist against the inside rim.
    static V smith(Scene& s,V fist,V aim,float f,float radius,float length){
        float drive=ease(1422,1440,f);
        float follow=ease(1441,1467,f);
        float lift=ease(1467,1487,f);
        V axis=norm(aim);
        Scene::Act a;
        a.crouch=.191f+.221f*drive-.139f*follow;
        a.lean=.147f+.197f*drive-.239f*follow;
        a.punch=.751f+.163f*drive-.187f*lift;
        a.energy=.893f;
        a.turn=.113f-.647f*drive+.31f*follow;
        a.tilt=.063f+.153f*follow;
        a.look=-.27f+.343f*lift;
        a.lock=true;
        V fwd=norm(-X+Z*(.749f+.107f*drive+.317f*follow));
        a.target=fwd*(1.117f+.173f*drive)+Z*.143f+Y*(1.063f-.157f*follow+.021f*lift);
        a.draft=-axis*1.047f+Y*(.627f+.417f*cos(.371f*f));
        V hand=s.fighter(true,O,fwd,a);
        V axisUp=cross(Scene::sideOf(axis,Y),axis);
        V seat=fist-axis*(1.1f*radius+length)+axisUp*(radius*.04f);
        float bank=.254f+.279f*drive-.387f*follow-.071f*lift;
        auto move=[&](V p){return seat+turn(p-hand,Z,bank);};
        for(auto& v:s.vertices){v.p=move(v.p);v.n=turn(v.n,Z,bank);}
        s.transformPose(true,move);
        return seat;
    }
    static void build(int frame,float ratio,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        auto &s=view.actor;
        float f=exposure(frame);
        view.aspect=ratio;view.tick=f;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        float coil=ease(1407,1418,f),burst=ease(1417,1424,f);
        float surge=ease(1423,1440,f),follow=ease(1439,1471,f);
        float recoil=ease(1441,1459,f),dodge=ease(1453,1485,f);
        float clear=ease(1471,1494,f);
        float shudder=.061f*expf(-sq((f-1421.f)*.539f));
        V camera=V{-.039f*burst+.109f*follow,1.441f+.078f*surge,2.738f-.338f*burst+.287f*surge};
        s.camera(camera+shudder*randomVec(frame+31),V{.016f-.073f*surge,1.423f,0},
                 43.1f-.31f*coil+4.573f*burst-4.93f*surge,.032f-.094f*burst+.147f*follow);
        // Stage the screen-space path on the live camera rays. The two
        // depths are independent, so the fist can go behind the shoulder.
        auto ray=[&](float u,float v,float depth){
            return s.eye+depth*(s.look+(s.right*(2.f*u-1.f)*ratio+s.up*(1.f-2.f*v))/s.view.eye.w);
        };
        for(auto &piece:floe())piece.draw(s,f);
        float time=max(0.f,(f-breakAt)/60.f);
        for(int j=0;j<93;j++){
            int seed=57*j+4;
            float a=tau*rnd(seed);
            V radial=X*cos(a)+Y*sin(a);
            float t=max(0.f,time-.093f*rnd(seed+3));
            float radius=.008f+.033f*rnd(seed+1);
            V v=radial*(2.61f+3.137f*rnd(seed+4))+Z*(.341f+3.15f*rnd(seed+12));
            V p=centre()+radial*(.313f+.346f*rnd(seed+16))+v*t-Y*(t*t*4.905f);
            V edge=turn(radial,norm(randomVec(seed+29)),t*sn(seed+8)*9.42f);
            s.crystal(p-edge*radius,p+edge*(radius*2.391f),radius,a+t*13.714f,seed);
        }
        view.emit(mesh,13);
        V fist=centre();
        if(f>1417.f){
            float grow=ease(1417,1431,f);
            float come=ease(1426,1441,f);
            V force=norm(V{-1.113f,.171f+.156f*come+.064f*dodge,1.227f-.887f*come-.097f*follow});
            float depth=2.412f-.579f*burst-.109f*surge+.119f*clear;
            fist=ray(.413f-.021f*burst-.154f*surge-.207f*follow-.089f*clear,
                     .496f-.219f*grow+.103f*follow,depth);
            float r=.051f+.217f*ease(1419,1423,f)+.057f*grow+.088f*surge+.025f*follow;
            float length=1.221f-.353f*come+.226f*follow-.183f*dodge;
            view.tip=smith(s,fist,force,f,r,length);view.emit(mesh,0);
            view.fist=fist;
            s.moltenFist(fist,force,Y,r,length,1.f,73,false);
            for(int j=0;j<23;j++){
                float angle=j*tau/23.f+.014f*(f-1420.f);
                V radial=turn(norm(cross(force,Y)),force,angle);
                int seed=79*j+33;
                V root=fist+radial*r*(.65f+.204f*rnd(seed))-force*r*(.409f+1.041f*rnd(seed+8));
                V tail=(-force*(.991f+.764f*rnd(seed+2))+Y*.554f+radial*.327f)*r;
                s.flameTongue(root,tail,cross(radial,force),radial,r*(.076f+.28f*rnd(seed+4)),angle,j,.93f);
            }
            view.emit(mesh,14);
        }
        V head=O;
        if(frame>=guardAt){
            float enter=ease(1434,1442,f);
            Scene::Act a;
            a.lean=.087f+.276f*recoil-.124f*dodge;
            a.crouch=.303f+.571f*recoil;
            a.punch=.272f+.291f*dodge;
            a.turn=.171f+.13f*dodge;
            a.tilt=.114f+.339f*recoil-.532f*dodge;
            a.look=.114f-.338f*dodge;
            a.energy=.254f+.27f*dodge;
            a.stance=.296f;
            s.t=(1437.f+.574f*(f-1437.f))/60.f;
            a.draft=V{-.86f,-.524f,.423f}*ease(1459,1477,f);
            s.fighter(false,O,norm(V{1.01f-.041f*dodge,0,-.361f+.131f*dodge}),a);
            head=ray(.137f+.16f*enter+.13f*recoil+.249f*dodge,
                     1.006f-.333f*enter+.063f*recoil-.037f*dodge+.113f*clear,
                     1.187f-.073f*enter-.126f*recoil);
            V shift=head-s.poses[0].head;
            for(auto &v:s.vertices)v.p+=shift;
            s.transformPose(false,[=](V p){return p+shift;});
            view.emit(mesh,0);
        }
        view.cues={view.screen(fist),view.screen(head),view.screen(centre()),
                   {f,coil,burst,surge},{follow,recoil,dodge,clear}};
    }
};
