#pragma once
#include "flight.hpp"

// Look back through the slab that the glove has just broken. Keep the
// hole stationary in world space while the camera flies through it. The
// ankle meets the collar on frame 622 before the two bodies separate.
struct TurnKick {
    static constexpr int first=568,stop=638,contact=622;
    static V centre(){return {.601f,1.38f,.103f};}
    static float timing(int frame){
        // Let the leg hold against the collar on the second exposure.
        if(frame<599)return float(frame);
        if(performancePass()){
            // Keep the wind-up readable through the change of camera side.
            // Centre the recoil on the existing foley, relax to the next cut.
            constexpr float clock[]={
             599.0f,599.71f,600.24f,600.67f,601.24f,602.03f,603.04f,604.15f,605.57f,607.01f,
             608.32f,609.62f,610.76f,611.84f,612.82f,613.88f,615.f,615.94f,616.93f,617.94f,
             619.06f,620.26f,621.25f,622.f,622.19f,622.38f,622.59f,622.85f,623.25f,623.8f,
             624.55f,625.53f,626.81f,628.41f,630.21f,632.12f,634.02f,635.72f,637.08f};
            return clock[std::clamp(frame-599,0,38)];
        }
        if(frame<610){
            // Wind up behind the lip before moving the camera to the
            // outer cheek of the hole. Use short exposures on the pass.
            static constexpr float draw[11]={599.58f,600.83f,601.07f,601.41f,
                601.53f,601.78f,602.244f,602.684f,603.253f,604.016f,605.113f};
            return draw[frame-599];
        }
        if(frame<622)return float(frame);
        if(frame<627)return 622.f+.36f*(frame-622);
        return 623.44f+1.24f*(frame-626);
    }
    static void build(int frame,float ratio,Flight &view,Flight::Mesh &mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        auto &s=view.actor;
        const float f=timing(frame);
        float rupture=ease(566,582,f),unlock=ease(576,588,f);
        float peel=ease(582,593,f);
        float scene=ease(591,614,f);
        float whirl=ease(601,613,f);
        float pivot=ease(607,619,f);
        float swing=ease(612,622,f);
        float kick=ease(615,622,f);
        float force=ease(622,625.7f,f);
        float give=ease(622.86f,636.617f,f);
        float flight=ramp(588,622,f);
        float breakTime=max(0.f,(f-622.f)/60.f);
        float lean=ease(621,625,f);
        V base=V{-.957f+.54f*scene,.284f*sin(flight*kPi),-.06f+.16f*kick};
        base+=V{-.43f,1.f,-1.733f}*give+Y*(.18f*force+.16f*sin(kPi*give));
        V heel=base+V{.083f,.16f,.19f};
        heel=mix(heel,base+V{.175f,.84f,.56f},ease(589,612,f));
        V target=centre();
        V facing=norm(X+Z*(.71f*sin(kPi*scene)-.13f+.417f*give));
        V slab={.047f,1.338f,.109f};
        V tip=slab+V{-.116f+.674f*peel,.054f-.286f*peel,.021f-.353f*peel};
        V handle=slab+V{.691f+.646f*peel,-.213f-.402f*peel,-.419f-.373f*peel};
        V elbow=V{.888f,0,0}+V{.861f,.121f,.697f}*give;
        elbow+=Y*(.109f*force+1.02f*(2.32f*breakTime-4.905f*sq(breakTime)));
        if(performancePass()){
            // A running step into frame right. At the first red exposure
            // only the forward knuckles can enter the camera frustum.
            float entry=1.f-ramp(614.1f,621.4f,f);
            elbow+=V{.811f,.119f,.137f}*(entry*entry);
        }
        V shock=target+V{.151f*force,.081f*force,.013f*force};
        // The point of view moves from the inner cuff to the upper body.
        // Behind the counter-kick it picks up the other shoulder.
        V initial=slab+V{1.463f+.342f*unlock,.162f-.089f*unlock,.021f+.074f*unlock};
        V aim=slab+V{-.063f,.013f+.076f*rupture,-.217f+.113f*rupture};
        aim+=V{0,.023f*sin(f*.623f),.037f*cos(f*.477f)}*(1.f-peel);
        V over=V{1.61f-.71f*whirl,1.43f+.211f*whirl,-.071f+.177f*whirl};
        V follow=base+V{.13f,1.328f,.038f};
        V behind=V{.106f,1.376f,.004f};
        V ice=base+V{.072f,1.411f,.057f};
        V orbit=norm(V{.05f+.823f*swing,.11f+.281f*pivot-.799f*swing,1});
        float profile=performancePass()?ease(612.3f,620.1f,f)*(1.f-ease(626.8f,636.8f,f)):0.f;
        // The elbow and fist once aligned with the lens. Cross behind
        // the shoulder into profile to retain *both* faces on impact.
        orbit=norm(mix(orbit,norm(V{-.091f,.052f,1}),profile));
        V fixed=orbit*(1.714f+.307f*kick-.188f*force+2.988f*give+.277f*profile);
        V hit=mix(ice,behind,ease(614,621,f));
        hit=mix(hit,target+V{-.067f,-.069f,.11f},lean);
        hit+=V{.113f,-.128f,.267f}*give;
        hit=mix(hit,V{.203f,.0f,0}+Y*(1.318f+.113f*force),profile*.831f);
        V focus=mix(aim,follow,peel);
        focus=mix(focus,hit,whirl);
        V eye=mix(initial,over,peel);
        eye=mix(eye,hit+fixed,whirl);
        float shiver=.037f*expf(-sq((f-622.83f)*.49f));
        if(performancePass())shiver*=.473f;
        V shake=randomVec(frame)*shiver;
        float roll=.083f-.328f*unlock+.233f*peel+.269f*whirl-.633f*kick+.142f*give;
        roll+=.164f*profile;
        s.begin(frame,60,1902,1080,false);
        s.t=f/60.f;
        s.camera(eye+shake,focus-shake*.33f,42.3f+3.6f*peel-2.93f*whirl+2.9f*give,roll);
        view.tick=f;view.aspect=ratio;
        // Explicit IK for both the boot and the raised forearm.
        Scene::Act body{.26f,0,.64f,.11f,.62f*scene+.38f*kick};
        body.kick*=1.f-.893f*give;
        if(f>=615){
            Scene::Act red{.43f,0,.16f,.11f,0};
            red.turn=-.39f+.41f*give;
            red.lean=-.36f*force-.414f*give;
            red.yield=.53f+.41f*give;
            red.lock=true;
            red.target=elbow+V{-.146f-.07f*force,.973f+.541f*swing+.274f*force,.23f};
            if(performancePass()){
                float thrust=ease(615,621.5f,f);
                float lag=ease(622.32f,625.7f,f);
                float loose=ease(626.4f,637,f);
                float snap=ease(622.04f,624.83f,f)*(1.f-loose);
                float recoil=ease(622.21f,627.3f,f)*(1.f-loose);
                V guard=mix(V{-.554f,1.16f,.49f},V{-.088f,1.02f,.538f},thrust);
                guard+=V{.423f,.134f,.087f}*lag;
                V followPalm=V{.414f,1.247f,.63f};
                red.target=elbow+mix(guard,followPalm,loose);
                red.otherGuard=elbow+mix(V{-.541f,1.46f,-.22f},V{-.469f,1.029f,-.38f},lag);
                red.secondWeight=1-loose;
                red.look=(.427f-.247f*lag)*(1.f-loose);
                red.pitch=-.148f*(1-loose)+.664f*snap;
                red.eyelids=.982f*ease(621.54f,622.81f,f)*(1.f-ease(624.08f,627.1f,f));
                red.jawOpen=ease(622.11f,623.87f,f)*(1.f-ease(627.13f,634.7f,f));
                red.headLag=V{.043f,.004f,-.019f}*snap;
                red.hairLag=V{-.047f,-.138f,.141f}*recoil;
                red.draft=V{.196f,.091f,-.636f}*(1-loose)+V{-.303f,.362f,.368f}*recoil;
                red.spread=.487f*recoil;
            }
            s.fighter(true,elbow,-X,red);
            // The padded collar gives way after the boot reaches its surface.
            V neck=s.poses[1].collar;
            V normal=norm(target-neck);
            V surface=neck+.13f*normal;
            float separate=performancePass()?ease(622.f,626.4f,f):ease(622.f,625.2f,f);
            shock=mix(surface,shock,separate);
            float pitch=.26f*body.kick;
            V sole=facing*cos(pitch)+Y*sin(pitch);
            V up=Y*cos(pitch)-facing*sin(pitch);
            V ankle=shock-sole*.192f+up*.042f;
            heel=mix(heel,ankle,kick);
            heel=mix(heel,base+V{.383f,.54f,.11f},give);
        }
        body.footLock=true;body.toe=heel;
        body.turn=-.18f-.92f*scene+.63f*kick+.746f*give;
        body.tilt=.36f*scene-.64f*kick+.33f*give;
        body.lean=.063f-.16f*kick-.121f*give;
        body.yield=.84f*scene-.271f*give;
        body.lock=true;
        body.target=base+V{.407f-.696f*whirl+.176f*kick,1.419f+.391f*scene-.513f*kick,.256f+.093f*scene};
        if(performancePass()){
            float coil=ease(586,602,f)*(1-ease(607,616,f));
            float rollOut=ease(599.f,618.f,f)*(1.f-ease(626.f,637.f,f));
            float weave=ease(595,612,f)*(1-ease(613,626,f));
            body.target+=V{.046f,-.149f,.121f}*coil;
            body.look=.218f*profile-.178f*weave;
            body.eyelids=.793f*ease(608,609.47f,f)*(1-ease(609.88f,611.83f,f));
            body.pitch=-.19f*weave+.173f*profile;
            body.jawOpen=.427f*ease(617,621.4f,f)*(1.f-ease(623.19f,628.3f,f));
            body.hairLag=V{-.043f,.033f,-.178f}*weave+V{-.096f,.122f,.183f}*rollOut;
            body.draft=V{-.164f,.207f,.661f}*coil+V{-.208f,.266f,-.341f}*rollOut;
            body.otherGuard=base+V{.28f,1.088f,-.568f}+V{-.11f,.087f,.021f}*weave;
            body.secondWeight=rollOut;
        }
        s.fighter(false,base,facing,body);
        V boot=s.poses[0].toe[1];
        V hand=s.poses[0].palm[1];
        view.emit(mesh,0);
        if(f<591){
            V dir=norm(tip-handle);
            float radius=.276f-.027f*peel;
            s.moltenFist(tip,dir,Z,radius,len(tip-handle)+.442f,.824f,94,false);
            V rim=tip-dir*radius*1.629f;
            for(int j=0;j<2;j++){
                V knot=rim-dir*radius*(.36f*j);
                float r=radius*(.799f-.032f*j);
                s.tube(knot,knot-dir*radius*.139f,r,r,rgb(0xffaa31),LIGHT,18);
            }
            V start=tip-dir*.111f;
            s.plume(start,start-dir*.53f,radius*.727f,311,6,.69f);
            view.emit(mesh,9);
        }
        if(f<609){
            float radius=.249f+.304f*rupture+.305f*ease(600,606,f)+.692f*ease(605,609,f);
            s.aperture(slab,X,Y,radius,4.13f,.179f,0.f,61);
            view.emit(mesh,8);
            if(f>=580){
                float loose=ease(580,608,f);
                for(int i=0;i<49;i++){
                    int seed=i*17+482;
                    float angle=tau*rnd(seed);
                    V axis=Y*cos(angle)+Z*sin(angle);
                    V pos=slab+axis*(.537f+loose*(.047f+.313f*sn(seed+3)));
                    pos+=X*(.047f+.714f*loose*rnd(seed+1))-Y*sq(loose)*.124f;
                    V longAxis=turn(axis,X,sn(seed+4)*loose*3.121f);
                    float r=(.011f+.026f*rnd(seed+2))*ease(580,583,f);
                    s.gem(pos,V{r,r*.471f,r*1.58f},rgb(0x77cafa),ICE,5,3,X,cross(longAxis,X),longAxis,.11f);
                }
                view.emit(mesh,4);
            }
        }
        if(f>=589){
            float heat=ease(590,612,f);
            for(int j=0;j<76;j++){
                int seed=611+j*91;
                float b=rnd(seed);
                float age=max(0.f,breakTime-.003f*rnd(seed+71));
                V center=hand;
                float r=(.024f+.069f*b)*heat;
                if(j>=35){
                    center=mix(s.poses[0].ankle[1],boot,.114f+.886f*rnd(seed+3));
                    r*=ease(604,616,f)*.619f;
                }
                if(r<.001f)continue;
                float a=tau*rnd(seed+4);
                V normal=turn(norm(V{sn(seed+33),cos(a),sin(a)}),Z,21.f*age*sn(seed+65));
                center+=normal*.079f;
                V longAxis=norm(normal+Y*.417f-X*.291f);
                V tangent=Scene::sideOf(longAxis,Z);
                if(j>=35)center+=normal*(1.931f+5.838f*b)*age-Y*(4.905f*sq(age));
                s.gem(center,V{.611f*r,.553f*r,1.37f*r},rgb(0xb3efff),ICE,5,4,tangent,cross(longAxis,tangent),longAxis,.15f);
            }
            view.emit(mesh,4);
        }
        if(f>=622){
            for(int i=0;i<53;i++){
                int seed=471+i*659;
                V dir=norm(V{.22f+sn(seed),sn(seed+1),.682f*sn(seed+2)});
                float length=.041f+.09f*rnd(seed+5);
                V pos=shock+dir*(.084f+breakTime*(2.873f+5.361f*rnd(seed+7)));
                pos-=Y*(4.905f*sq(breakTime));
                float r=length*(1.f-.71f*give);
                V side=Scene::sideOf(dir,Y);
                s.gem(pos,V{.46f*r,.42f*r,1.71f*r},rgb(0xff9628),LAVA,6,4,side,cross(dir,side),dir,.173f);
            }
            view.emit(mesh,9);
        }
        view.cues={view.screen(hand),view.screen(boot),view.screen(f<611?slab:shock),
            {f,peel,kick,give},{s.look.x,s.look.y,roll,s.view.eye.w}};
    }
};
