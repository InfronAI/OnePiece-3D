#pragma once
#include "glide.hpp"
#include "skimming.hpp"

// Move in from the wide view of both shores. The sea, five permanent
// wakes and the two paths continue across the edit into Skimming.
struct Skydive {
    static constexpr int first=3515,stop=3582;
    static float exposure(int frame){
        static constexpr float keys[][2]={
            {3515,3515.21f},{3516,3516.f},{3518,3518.18f},{3521,3520.42f},
            {3524,3524.36f},{3526,3527.12f},{3531,3530.21f},{3534,3534.73f},
            {3536,3535.12f},{3540,3535.12f},{3541,3535.79f},{3542,3540.61f},
            {3543,3542.38f},{3544,3545.77f},{3546,3546.13f},{3550,3546.13f},
            {3551,3549.92f},{3552,3551.19f},{3554,3551.19f},{3555,3554.66f},
            {3556,3556.31f},{3560,3556.31f},{3561,3559.42f},{3562,3561.61f},
            {3564,3561.61f},{3565,3564.31f},{3566,3566.14f},{3570,3566.43f},
            {3571,3568.48f},{3572,3571.47f},{3574,3571.62f},{3575,3573.41f},
            {3576,3576.67f},{3577,3576.91f},{3580,3578.46f},{3581,3579.78f},{3582,3582}};
        for(size_t j=1;j<sizeof(keys)/sizeof(keys[0]);j++){
            auto a=keys[j-1],b=keys[j];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return stop;
    }
    struct Pose {
        V eye,target,tip,jaws,line,attack;
        float fov,bank,flap,roll,fold,open,tilt;
    };
    static Pose pose(float f){
        float u=ramp(3515,3582,f),r=1-u;
        float dive=ease(3561.3f,3582,f),down=ease(3572,3582,f);
        float up=1.f-ease(3515,3574,f);
        float glide=1.f-ease(3559,3582,f);
        float roll=-.816f+.942f*glide+.084f*up-.326f*(dive-down);
        float flap=1.824f-1.041f*(1-dive)+.177f*sin(u*7.83f)*glide+.197f*glide;
        float shake=expf(-sq((f-3584.8f)*.58f));
        V jig=randomVec(int(f)+22)*(.063f*shake);
        float burst=expf(-sq((f-3596.7f)*.067f));
        V eye={.71f-.78f*glide,1.163f+.351f*up+.467f*r,10.934f+12.59f*r};
        V aim={.541f-.391f*glide,1.478f+3.311f*r+1.317f*(1.f-down)+.371f*burst+.463f*dive*(1-down),0};
        V bird={-1.031f-6.48f*r-1.41f*(1.f-down),1.071f+6.819f*r+1.672f*(1.f-down)+1.759f*(1-dive)-1.061f*sin(u*kPi)*(1.f-down),.129f-3.711f*r};
        V dog={3.127f+4.73f*r+.41f*(1.f-down),1.441f+.433f*up+.513f*glide,-.323f-2.417f*r};
        V heading=norm(V{1.f,-.584f-.237f*glide,.207f+1.097f*glide+.387f*up});
        V attack=norm(V{-1,.041f+.081f*up,.341f-.355f*glide});
        return {eye+jig,aim,bird,dog,heading,attack,38.61f+2.47f*burst-.39f*up,
            .037f+.014f*up-.087f*glide,flap,roll,.062f+.166f*(dive-down),
            .619f-.291f*glide,-.214f+.41f*up};
    }
    // Two passing breakers in front of the five permanent wakes.
    // Each droplet leaves the moving lip with its own release velocity.
    static Skimming::Swell front(float t,int side){
        float k=side<0?-1:1;
        float age=t+(side<0?.324f:.589f);
        float amp=(side<0?2.751f:1.937f)*expf(-sq(age*(side<0?5.61f:5.71f)));
        return {{k*(5.647f+age*4.81f),0,5.11f+age*6.12f},amp,k,4.315f,t,side<0?816:328};
    }
    static void spray(Scene& s,float t,int side){
        auto lip=front(t,side);
        lip.crest(s);
        for(int i=0;i<619;i++){
            int k=i*79+lip.seed;
            float life=.191f+.153f*rnd(k);
            float age=life*frac(t/life+rnd(k+2));
            auto birth=front(t-age,side);
            float r=.081f*sq(rnd(k+47))*birth.amp*sin(kPi*age/life);
            if(r<.009f)continue;
            float u=sn(k+93);
            V a=birth.curl(u,.697f+.283f*rnd(k+37),int(27.5f*(1+u)));
            V speed={side*(.791f+2.31f*rnd(k+4)),1.713f+4.17f*rnd(k+71),3.39f*sn(k+18)};
            V b=Skimming::Swell::flight(a,speed,age);
            V dir=norm(speed-Y*(9.81f*age)),axis=norm(cross(dir,Z));
            s.gem(b,V{.83f,1.391f,.593f}*r,rgb(0x97cefa),STEAM,4,3,axis,dir,cross(axis,dir),.281f);
        }
    }
    static void build(int frame,float ratio,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=exposure(frame),t=(f-stop)/60.f;
        Pose p=pose(f);
        Scene& s=view.actor;
        view.tick=f;view.aspect=ratio;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        s.camera(p.eye,p.target,p.fov,p.bank);
        view.tip=p.tip;
        Glide::feathers(view,mesh,p.tip,p.line,1.069f,p.flap,p.roll,p.fold,f);
        s.jaws(p.jaws,p.attack,.721f,p.open,p.tilt);
        V tail=p.jaws-p.attack*2.174f;
        float reach=1.f-ease(3556,3580,f);
        if(reach>.009f){
            V end=tail-p.attack*(7.361f*reach)-Y*(.871f*reach);
            s.loom(tail,end,Y,{{0,.411f,.31f},{.27f,.415f,.327f},{.75f,.294f,.24f},{1,.06f,.053f}},
                   rgb(0xdb3121),LAVA,17,.157f,.31f);
            s.plume(tail,end,.621f*reach,118,18,.49f);
        }
        view.emit(mesh,15);
        Skimming::headlands(view,mesh);
        Skimming::surface(s,t,p.eye.z-10.934f);
        view.emit(mesh,88);
        for(int i=0;i<5;i++){
            auto wave=Skimming::wave(i,t);
            wave.crest(s);wave.spray(s,i);
        }
        view.emit(mesh,89);
        for(int side:{-1,1})spray(s,t,side);
        view.emit(mesh,90);
        view.cues={view.screen(p.jaws),view.screen(p.tip),view.screen({0,0,0}),
                   {f,float(frame),p.bank,ramp(first,stop,f)},
                   {s.look.x,s.look.y,s.view.eye.w,s.eye.z}};
    }
};
