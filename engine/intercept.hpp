#pragma once
#include "splinters.hpp"
#include "delivery.hpp"

// The dive, the counter and the impact share the two character rigs.
// After the cut the position of the cliff and the point of interception
// are fixed in world space. The camera travels the length of the molten
// forearm before pulling back to reveal the striker following the blow.
struct Intercept {
    static constexpr int first=2904,reverse=2945,block=2969,wall=3003,stop=3066;
    static constexpr float cliff=-3.89f;
    static V target(){return {cliff,1.469f,.183f};}
    static V shield(){return {.121f,1.141f,.211f};}
    static float exposure(int f){
        if(performancePass()){
            auto wind=[&](float a,float b,float k){return k*sq(sin(kPi*ramp(a,b,f)));};
            // Compact acceleration arcs with exact pins at both thresholds.
            return f+wind(2904,2933,1.865f)+wind(2933,2945,-1.916f)
                    +wind(2945,2964,-1.626f)+wind(2964,2969,-.74f)
                    +wind(2969,2981,-2.143f)+wind(2981,3003,-1.242f)
                    +wind(3003,3016,-1.83f)+wind(3016,3037,.647f)+wind(3037,3065,-1.821f);
        }
        if(f<2924)return float(f);
        if(f<2929)return 2924.942f+.814f*(f-2924);
        if(f<2937)return float(f);
        if(f<2941)return 2936.1f+.23f*(f-2937);
        if(f<2943)return 2940.12f+1.229f*(f-2941);
        if(f<2945)return 2941.614f+.377f*(f-2943);
        if(f<2953)return float(f);
        if(f<2959)return 2953.f+.376f*(f-2953);
        if(f<2964)return 2956.613f+1.339f*(f-2959);
        if(f<2968)return 2964.f+.106f*(f-2964);
        if(f<=block)return float(f);
        if(f<2984){
            static constexpr float rush[]={2969.27f,2970.08f,2970.77f,2972.38f,2974.f,
                2975.28f,2976.44f,2976.913f,2977.89f,2978.72f,2979.04f,2979.94f,
                2980.47f,2981.97f};
            return rush[f-block-1];
        }
        if(f<2988)return 2983.43f+.332f*(f-2984);
        if(f<2993)return f==2988?2987.19f:2989.31f+.116f*(f-2989);
        if(f<2998)return f==2993?2993.f:2994.42f+.137f*(f-2994);
        if(f<3003){
            static constexpr float compress[]={2996.753f,2997.832f,2998.261f,3000.13f,3001.612f};
            return compress[f-2998];
        }
        if(f<3037)return float(f);
        if(f<3041)return 3036.45f+.457f*(f-3037);
        if(f<3047)return 3039.117f+1.348f*(f-3041);
        if(f<3051)return 3046.47f+.417f*(f-3047);
        if(f<3057)return 3049.017f+1.162f*(f-3051);
        if(f<3061)return 3055.103f+.437f*(f-3057);
        return 3057.632f+1.842f*(f-3061);
    }
    static void flames(Scene& s,V nose,V aim,float radius,float span,float energy,int jets){
        const V across=Scene::sideOf(aim,Y);
        const V up=cross(across,aim);
        s.moltenFist(nose,aim,up,radius,max(.042f,span-radius*.921f),energy,373,false);
        for(int i=0;i<jets;i++){
            int seed=2903+91*i;
            float angle=tau*rnd(seed)+s.t*1.611f;
            float r=(.726f+.237f*rnd(seed+3))*radius;
            V dir=across*cos(angle)+up*sin(angle);
            V p=nose+dir*r-aim*(radius*(.72f+.554f*rnd(seed+7))+span*.491f*rnd(seed+8));
            V tail=-aim*(radius*(1.057f+.631f*rnd(seed+4))+.119f*span)
                  +Y*(radius*(.473f+.617f*rnd(seed+12)))+dir*radius*.32f;
            s.flameTongue(p,tail,cross(aim,dir),dir,radius*(.099f+.172f*rnd(seed+5)),angle,i,energy);
        }
        for(int i=0;i<51;i++){
            int seed=i*79+12;
            V n=turn(across,aim,tau*rnd(seed));
            float k=frac(s.t*(1.47f+.917f*rnd(seed+8))+rnd(seed+12));
            V p=nose+n*radius*(1.173f+.517f*k)-aim*(k*(span+radius*2.393f));
            V a=(-aim+.14f*n)*radius;
            s.brush(p,p+a*.23f,p+a*(.216f+.349f*rnd(seed+1)),radius*.008f*sin(kPi*k),rgb(0xffc821),LIGHT,5,1.f);
        }
    }
    static void dive(float f,Flight &view,Flight::Mesh &mesh){
        auto& s=view.actor;
        float t=(f-first)/60.f;
        float roll=ease(2904,2933,f);
        float sail=ease(2911,2927,f);
        float close=ease(2927,2937,f);
        float drive=ease(2936,2945,f);
        float charge=ease(2922,2936,f);
        float distance=2.684f+4.661f*sail-5.19f*close-.037f*drive;
        V axis=norm(-X+Z*.371f);
        V centre=V{2.36f,1.131f,.339f}+axis*(t*5.446f)+Y*(3.06f*t-4.905f*t*t+.327f*close);
        V aim=centre+V{-.396f-.769f*sail+1.168f*close,-.136f+.436f*close+.091f*drive,.218f};
        V sight=norm(V{-.462f+.528f*roll,1.191f-.614f*close,.62f-.297f*sail+.59f*close});
        float jolt=.04f*expf(-sq((f-2932.f)*.611f));
        s.camera(aim+sight*distance+randomVec(int(f)+73)*jolt,aim,44.31f+2.73f*sail-.616f*close,
                 .316f-.813f*roll+.321f*close);
        Scene::Act attack;
        attack.crouch=.189f+.566f*sin(kPi*roll);
        attack.turn=.393f-1.084f*roll;
        attack.tilt=.231f-.26f*close;attack.lean=.214f;
        attack.run=.717f-.238f*roll;
        attack.stride=.471f+.276f*roll;
        attack.punch=.42f-.207f*charge;
        attack.energy=.87f+.118f*charge;
        attack.lock=true;
        attack.target=centre+axis*(.193f-.77f*roll)+V{0,.41f+.309f*charge,.421f};
        if(performancePass()){
            float tuck=sin(kPi*roll);
            float loose=ease(2922,2936,f);
            float sightline=ease(2919,2934,f);
            attack.turn+=.418f*tuck-.167f*drive;
            attack.crouch+=.154f*tuck;
            attack.lean+=.143f*tuck-.246f*loose+.096f*drive;
            attack.run-=.261f*tuck;
            attack.tilt+=.16f*tuck-.123f*loose;
            attack.look=.258f*sightline-.194f*tuck-.054f*drive;
            attack.pitch=-.131f*tuck+.123f*sightline;
            attack.headLag=V{-.032f*tuck+.021f*drive,-.032f*tuck,.036f*loose};
            attack.hairLag=V{.077f*loose,.103f*tuck-.132f*charge,.249f*tuck};
            attack.eyelids=.973f*expf(-sq((f-2915.47f)/1.991f));
            attack.jawOpen=.12f+.365f*charge+.254f*drive;
            attack.target+=V{-.171f*tuck,.196f*tuck-.103f*drive,.08f*loose};
            attack.secondWeight=.897f;
            attack.otherGuard=centre+V{-.219f-.343f*loose+.19f*tuck,.27f+.283f*tuck+.179f*loose,-.366f+.173f*tuck};
        }
        s.fighter(true,centre-.824f*Y,axis,attack);
        V pivot=s.poses[1].hip;
        V spinAxis=norm(V{.351f,.177f,.961f});
        float angle=.259f+tau*roll-.471f*close;
        auto spin=[&](V p){return pivot+turn(p-pivot,spinAxis,angle);};
        for(auto &v:s.vertices){v.p=spin(v.p);v.n=turn(v.n,spinAxis,angle);}
        s.transformPose(true,spin);
        V hand=s.poses[1].palm[1];
        V line=norm(-X+Y*(.817f-.677f*charge)+Z*.284f);
        float radius=.279f+.156f*charge;
        V nose=hand+line*radius*.74f;
        view.emit(mesh,0);
        flames(s,nose,line,radius,.812f+.553f*charge,1.f,24);
        view.emit(mesh,19);
        // A sharp drop to the sea on one side of the icy runway.
        V up=norm(Y+X*.097f-Z*.039f),across=norm(cross(up,Z)),along=cross(across,up);
        s.floe({-.661f,-.32f,-2.531f},across,along,up,16.74f,8.28f,3.98f,707,false,.034f);
        for(int i=0;i<35;i++){
            int id=i*71+3;
            V base={-5.418f+i*.393f,-3.95f,1.426f+.321f*sn(id)};
            s.crag(base,Y*(3.163f+.271f*sn(id+5))+.421f*Z,X,Z,.534f,.519f,false,id);
        }
        view.emit(mesh,17);
        view.cues={view.screen(nose),view.screen(hand),view.screen(centre),
                   {f,roll,charge,close},{s.look.x,s.look.y,s.view.eye.w,drive}};
    }
    // Project the cooled shell of the ice gauntlet along the guard's
    // outstretched arm. Once the blow lands it separates from the wrist.
    static void armour(Scene &s,float f,V hand,V elbow){
        float build=ease(2945,2962,f);
        float peel=ease(block,2975,f);
        V centre=shield();
        float t=max(0.f,(f-block)/60.f);
        if(f<block){
            float r=.042f+.103f*build;
            s.oval(hand,V{.92f,1.064f,1.f}*r,rgb(0xb2edff),ICE,X,Y,Z,16,9);
            s.loom(elbow,hand,Y,{{-.241f,r*.834f,r*.761f},{.04f,r*.87f,r*.81f},
                   {.267f,r*.993f,r*.89f},{.911f,r*.691f,r*.717f},{1,r*.77f,r*.73f}},
                   rgb(0x71c8f7),ICE,12,.119f);
        }
        for(int i=0;i<142;i++){
            int seed=391+i*73;
            float a=tau*rnd(seed);
            V radial=Y*cos(a)+Z*sin(a);
            float distance=.073f+.085f*rnd(seed+1);
            float u=rnd(seed+4);
            V anchor=centre+radial*distance+X*(.076f-.771f*u);
            if(f<block)anchor=mix(mix(hand,elbow,u)+radial*(distance*.533f),anchor,build);
            float elapsed=max(0.f,t-.019f*u);
            V velocity=radial*(1.514f+4.236f*rnd(seed+3))
                           +V{-1.031f-4.614f*rnd(seed+5),1.274f,.241f*sn(seed+7)};
            velocity.z*=.529f;
            V p=anchor+velocity*elapsed-Y*(4.905f*sq(elapsed));
            float r=(.019f+.067f*sq(rnd(seed+11)))*(.317f+.683f*build)*(1.f-ease(2981,2995,f));
            V axis=turn(norm(radial-X*(.311f+.871f*rnd(seed+2))),norm(randomVec(51*i)),elapsed*sn(seed+24)*12.8f);
            V across=Scene::sideOf(axis,Y);
            V top=cross(axis,across);
            float near=sat((len(s.eye-p)-.276f)*1.847f);
            r*=near;
            if(r<.0001f)continue;
            s.gem(p,V{.863f,1.116f+.583f*u,.729f}*r,rgb(0x7ce4ff),SHELF,5,4,across,axis,top,.113f);
            if(i%4==1)s.crystal(p-axis*r,p+axis*r*(2.83f-1.47f*peel),r*.783f,a+elapsed*11.84f,seed);
        }
    }
    // The cliff has an unbroken plane under its flakes. Crack lines on
    // the inner face stay stationary as the side camera moves past them.
    static void face(Scene& s,float f){
        V goal=target();
        const V line=Z*6.1f,span=Y*4.83f;
        s.quad(goal-span-line,goal+span-line,goal+span+line,goal-span+line,rgb(0x72c7ef),SURFACE);
        if(f<=wall)return;
        float time=(f-wall)/60.f;
        for(const auto &fragment:Splinters::floe()){
            V mid=fragment.mid-Splinters::centre();
            float radius=simd_length(mid.xy);
            float age=time-.416f*radius-.042f*fragment.delay;
            if(age<=0)continue;
            V side=norm(Y*mid.y+Z*mid.x);
            V velocity=side*(1.171f+.316f*fragment.spin)+X*(.639f+.47f*fragment.velocity.z);
            auto at=[&](V v,float depth){
                V a=v-fragment.mid;
                V p=Y*a.y+Z*a.x-X*(.12f*a.z+depth);
                return goal+Y*mid.y+Z*mid.x+turn(p,fragment.axis,fragment.spin*age)+velocity*age-Y*(4.905f*sq(age));
            };
            V prev=fragment.rim.back();
            for(auto p:fragment.rim){
                V a=at(prev,0),b=at(p,0);
                s.tri(a,b,at(fragment.mid,-.031f),rgb(0xc3f4ff),ICE);
                s.quad(b,a,at(prev,.127f),at(p,.127f),rgb(0x579ad1),SHELF);
                prev=p;
            }
        }
    }
    static void counter(int frame,float f,Flight& view,Flight::Mesh& mesh){
        Scene &s=view.actor;
        float approach=ease(2945,2964,f);
        float roll=ease(2959,2964,f);
        float blow=ease(2967,2976,f);
        float recoil=ease(block,2976,f);
        float pass=ease(2972,3000,f);
        float wallRush=ease(2995,wall,f);
        float shock=ease(wall,3013,f);
        float reveal=ease(3010,3027,f);
        float grind=ease(3022,3064,f);
        float travel=ramp(block,wall,f);
        float chase=.498f*travel+.502f*smooth(travel);
        V iceBase={-1.379f+.368f*approach-.593f*recoil,-.893f*recoil,-.139f-1.52f*recoil};
        V forge={1.283f-.326f*approach-1.32f*pass-1.259f*reveal-.102f*grind,
                 -.021f-.084f*blow-.037f*shock+.537f*reveal,.047f-.123f*reveal};
        V pull=forge+V{.116f+.076f*roll,1.61f+.171f*roll,.162f};
        V extend=forge+V{-.873f,1.255f-.271f*reveal,.301f-.169f*reveal};
        V hand=mix(pull,extend,blow);
        V stop=shield()+X*.063f;
        V nose=mix(pull+V{-.291f-.093f*roll,.067f,-.113f},stop,ease(2967,block,f));
        if(frame>=block)nose=mix(stop,target(),chase);
        float follow=ease(2972,2989,f);
        float cameraPan=ease(2967,2976,f);
        float fold=ease(2999,3008,f);
        V sight=V{0,1.256f+.097f*roll,0};
        V centre=mix(sight,nose+V{.376f+.24f*follow-.559f*wallRush,.101f,.041f},cameraPan);
        centre=mix(centre,target()+V{.061f+1.069f*reveal+.042f*grind,.091f+.169f*reveal+grind*.031f,.017f},fold);
        float distance=1.876f-.031f*approach-.162f*cameraPan-.236f*follow+.418f*shock+.146f*reveal;
        V offset=norm(V{.024f+.093f*roll-.149f*follow+.488f*wallRush-.327f*reveal,
                        -.021f+.067f*follow+.128f*shock,1.f});
        float shake=.029f*expf(-sq((f-2969.f)/1.136f))+.031f*expf(-sq((f-3006.f)/3.42f))
                      +.027f*shock*(1.f-.531f*grind);
        V nudge=randomVec(frame*43)*shake;
        float angle=.014f-.034f*approach+.083f*cameraPan-.176f*follow+.167f*fold-.113f*reveal;
        s.camera(centre+offset*distance+nudge,centre-nudge*.36f,45.31f+.829f*approach+6.91f*reveal,angle);
        V frost=shield(),elbow=shield()-X*.41f;
        if(frame<2984){
            Scene::Act cold;
            cold.turn=-.344f+.837f*approach;
            cold.lean=.209f-.417f*recoil;
            cold.punch=.281f+.664f*approach;
            cold.crouch=.048f+.68f*recoil;
            cold.stance=.254f;cold.energy=.736f;
            cold.lock=true;
            cold.target=mix(iceBase+V{.547f,.824f,.196f},shield(),approach)-Y*recoil*.64f-Z*recoil*1.361f;
            if(performancePass()){
                float coil=expf(-sq((f-2953.f)/4.922f));
                float catchUp=expf(-sq((f-2963.f)/3.219f));
                float hurt=expf(-sq((f-block-2.19f)/2.731f));
                cold.pitch=.234f*approach+.206f*hurt-.073f*coil;
                cold.look=.24f*coil+.117f*approach-.31f*recoil;
                cold.turn-=.337f*coil+.23f*hurt;
                cold.crouch+=.216f*coil-.044f*catchUp;
                cold.lean+=.041f*catchUp-.071f*coil-.111f*hurt;
                cold.tilt=.064f*coil-.107f*approach+.374f*recoil;
                cold.headLag=V{-.034f*catchUp+.031f*hurt,-.019f*coil+.021f*hurt,-.031f*hurt};
                cold.hairLag=V{-.134f*catchUp+.177f*hurt,.197f*recoil-.046f*coil,.114f*hurt};
                cold.eyelids=sat(1.239f*hurt);
                cold.jawOpen=.164f*catchUp+.482f*hurt;
                cold.target+=V{-.18f*coil,.135f*coil,.096f*coil};
                cold.secondWeight=.874f;
                cold.otherGuard=iceBase+V{.29f+.123f*coil-.564f*approach+.211f*recoil,
                            1.369f-.313f*coil-.317f*approach+.463f*recoil,-.337f-.19f*approach};
            }
            s.fighter(false,iceBase,norm(X+Z*.165f),cold);
            frost=s.poses[0].palm[1];elbow=s.poses[0].elbow[1];
        }
        Scene::Act hot;
        hot.punch=.176f+.766f*blow;
        hot.turn=-.796f+.31f*roll+1.257f*blow-.972f*reveal;
        hot.run=.163f+.343f*pass-.432f*reveal;
        hot.stride=.47f+.25f*pass+.114f*shock;
        hot.lean=-.079f+.115f*blow+.032f*grind-.252f*reveal;
        hot.crouch=.126f+.111f*approach+.117f*shock;
        hot.lock=true;hot.target=hand;
        hot.stance=.281f;hot.energy=.96f;
        hot.tilt=.145f-.347f*roll+.417f*recoil-.266f*reveal;
        if(performancePass()){
            float coil=expf(-sq((f-2962.7f)/5.132f));
            float through=expf(-sq((f-2973.f)/4.636f));
            float pressure=sin((f-wall)*.263f)*shock;
            float check=expf(-sq((f-3023.f)/5.421f));
            float jerk=expf(-sq((f-3042.f)/6.329f));
            hot.pitch=-.098f*approach+.116f*coil+.16f*through-.087f*reveal+.032f*pressure;
            hot.look=.247f*coil-.116f*through+.081f*pressure;
            hot.crouch+=.111f*coil-.087f*through+.089f*jerk;
            hot.lean-=.064f*coil-.141f*through+.071f*check-.094f*jerk;
            hot.turn+=.327f*through-.23f*coil+.191f*jerk;
            hot.headLag=V{.019f*coil+.046f*through+.029f*pressure,-.021f*through+.018f*check,.017f*coil};
            hot.hairLag=V{.179f*through+.111f*check-.079f*jerk,.073f*coil-.13f*through+.099f*pressure,.081f*pressure};
            hot.eyelids=.666f*through+.924f*check+.319f*jerk;
            hot.jawOpen=sat(.186f*coil+.373f*through+.066f*pressure+.354f*check+.123f*reveal);
            hot.secondWeight=.947f;
            hot.otherGuard=forge+V{-.272f-.212f*coil+.804f*blow-.756f*reveal-.154f*jerk,
                             1.32f-.171f*coil+.189f*roll-.593f*blow+.544f*reveal-.118f*jerk,
                             -.267f-.096f*through+.091f*reveal};
        }
        s.fighter(true,forge,norm(-X+Z*(.163f+.396f*reveal)),hot);
        V grip=s.poses[1].palm[1];
        V brow=s.poses[1].head;
        view.emit(mesh,0);
        if(f<2996){
            armour(s,f,frost,elbow);
            view.emit(mesh,4);
        }
        V line=norm(mix(norm(V{-.91f,.16f,.13f}),norm(nose-grip),blow));
        float radius=.061f+.231f*approach+.115f*blow+.083f*pass-.137f*shock;
        flames(s,nose,line,radius,max(.601f,len(nose-grip)),.96f,19);
        view.emit(mesh,19);
        if(f>=2988.f){
            face(s,f);
            view.emit(mesh,18);
        }
        view.cues={view.screen(nose),view.screen(brow),view.screen(target()),
                   {f,approach,blow,pass},{shock,reveal,grind,wallRush}};
    }
    static void build(int frame,float ratio,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=exposure(frame);
        auto &s=view.actor;
        s.begin(frame,60,1902,1080,false);
        view.aspect=ratio;
        s.t=f/60.f;view.tick=f;
        if(frame<reverse)dive(f,view,mesh);
        else counter(frame,f,view,mesh);
    }
};
