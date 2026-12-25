#pragma once
#include "encase.hpp"

// Release the frozen punch to camera right. The first exposure shares the
// articulated guard's fist and moving cuff. From the side we see the ice
// shooting forward beyond the cuff with a long, rolling shell of spray.
struct Outrush {
    enum Part {WAKE=147,SALT};
    static constexpr int first=2352,release=2357,clear=2360,stop=2372;
    static Encase::Key tracking(int f){
        constexpr Encase::Key keys[]={
            {2352,-.041f,.551f,.164f,.874f,.23f,-.221f},
            {2353,-.018f,.536f,.158f,.914f,.211f,-.192f},
            {2354,.008f,.524f,.155f,.943f,.221f,-.173f},
            {2355,.049f,.524f,.153f,.992f,.194f,-.163f},
            {2356,.087f,.512f,.144f,1.024f,.171f,-.149f},
            {2357,.211f,.518f,.137f,1.094f,.144f,-.117f},
            {2358,.297f,.506f,.128f,1.16f,.165f,-.093f},
            {2359,.383f,.507f,.127f,1.218f,.118f,-.069f},
            {2360,.499f,.481f,.119f,1.314f,.096f,-.02f},
            {2361,.713f,.474f,.115f,1.387f,.079f,-.023f},
            {2362,1.033f,.486f,.116f,1.471f,.047f,-.014f},
            {2363,1.091f,.493f,.117f,1.49f,.044f,-.011f}};
        static_assert(sizeof(keys)/sizeof(*keys)==2364-first);
        if(f<2364)return keys[f-first];
        // Match the ice's ground speed briefly, then let it outrun
        // the camera. The projected position stays strictly increasing.
        constexpr float x[]={1.149f,1.201f,1.356f,1.606f,1.842f,2.072f,2.397f,2.716f};
        float step=f-2363;
        return {float(f),x[f-2364],.493f+.0023f*step,.118f,
                1.49f+.009f*sin(step*.7f),.045f-.033f*step,-.011f+.016f*step/9.f};
    }
    static Q focus(int frame){
        // Position of the near eye, size of the clean crop and shutter.
        static constexpr Q glance[]={
            {.76f,.338f,.632f,.161f},{.772f,.341f,.639f,.813f},
            {.781f,.343f,.641f,.277f},{.789f,.348f,.65f,.71f},
            {.807f,.353f,.66f,.237f},{.864f,.353f,.652f,.954f},
            {.917f,.351f,.643f,.189f},{.979f,.368f,.633f,.986f}};
        if(frame<clear)return glance[frame-first];
        static constexpr float exposure[]={.243f,.946f,.394f,.744f,.831f,.866f,.521f,.139f,.953f,.248f,.897f,.68f};
        return {1,1,1,exposure[frame-clear]};
    }
    static V spine(float d,float f){
        float power=ease(.094f,.378f,d);
        float sweep=ease(2358,2364,f);
        return V{.0121f*sin(27.f*d+.6f)*power,
                 -.0056f*cos(16.f*d+.81f)*power+(.013f-.011f*sweep)*d,-d};
    }
    static float width(float d,float f){
        float root=.0394f+.0171f*ease(.031f,.154f,d);
        float rim=.00147f*sin(41.f*d+.71f)+.00158f*cos(57.f*d+2.11f);
        return root+rim-.0014f*ease(2356,2361,f);
    }
    static V ice(float d,float a,float f){
        V t=norm(spine(d-.0001f,f)-spine(d+.0001f,f));
        V x=norm(cross(Y,t)),y=cross(t,x);
        float phase=a-d*.87f;
        V n=x*cos(phase)+y*sin(phase);
        float ridge=.00171f*sin(7.f*a+5.71f*d)+.00146f*cos(11.f*a+14.19f*d);
        return spine(d,f)+n*(width(d,f)+ridge);
    }
    static void column(Scene& s,float f){
        // A ruled surface behind the fist. Each strip belongs to a
        // particular streamline, so the long reflections follow the roll.
        constexpr int strips=37,sections=107;
        Scene::Point old[strips+1]{};
        for(int i=0;i<=sections;i++){
            float d=.034f+1.423f*i/sections;
            Scene::Point prev={},last={};
            for(int j=0;j<=strips;j++){
                float a=tau*(j%strips)/strips;
                V p=ice(d,a,f);
                V t=ice(d-.00091f,a,f)-ice(d+.00091f,a,f);
                V v=ice(d,a+.013f,f)-ice(d,a-.013f,f);
                Scene::Point q={p,norm(cross(norm(v),norm(t)))},low=old[j];
                if(i&&j)s.patch(last,q,low,prev,rgb(white),GLASS);
                old[j]=q;prev=low;last=q;
            }
        }
        for(int j=0;j<41;j++){
            int k=j*37+3;
            float a=tau*rnd(k+7);
            float d=.073f+1.073f*rnd(k);
            float length=.079f+.227f*rnd(k+4);
            float w=.002f+.0074f*rnd(k+6);
            V p=ice(d,a,f),b=ice(d+.43f*length,a,f),end=ice(d+length,a,f);
            V n=norm(b-spine(d+.43f*length,f)),across=norm(cross(n,Z));
            s.blade(p,b+n*w*.527f,end,across,n,w,rgb(white),FROST,12,.247f);
        }
    }
    static void spray(Scene& s,float f){
        for(int j=0;j<157;j++){
            int k=613+j*17;
            float a=tau*rnd(k+6);
            float d=.033f+1.37f*rnd(k+3);
            float t=max(0.f,f-2355)/60.f;
            V outward=norm(V{cos(a),sin(a),.117f});
            V velocity=outward*(.031f+.103f*rnd(k+11))-Z*(.091f+.362f*rnd(k+4));
            V p=ice(d,a,f)+velocity*t-Y*(.114f*t*t)+outward*(.0141f*rnd(k));
            V dir=norm(velocity);
            V side=Scene::sideOf(dir,Y),up=cross(side,dir);
            float r=.00034f+.00178f*sq(rnd(k+6));
            s.gem(p,V{1,.764f,1.23f+3.452f*rnd(k+9)}*r,rgb(white),GLASS,5,3,side,up,dir,.214f);
        }
    }
    static void build(int frame,float ratio,Flight& v,Flight::Mesh& mesh){
        mesh.clear();if(frame<first||frame>=stop)return;
        v.aspect=ratio;
        auto k=tracking(frame);
        Encase::Arm a(k,ratio);
        auto& s=v.actor;
        s.begin(frame,60,1902,1080,false);
        s.camera(Z*.659f,O,360.f/kPi*atanf(.5f*k.span/.659f));
        v.tick=frame;
        auto attach=[&](int kind){
            for(auto& p:s.vertices){
                p.p=a.place(p.p);
                p.n=norm(a.vec3(p.n/V{1.123f,1,1}));
            }
            size_t start=mesh.size();
            v.emit(mesh,kind);
            for(size_t i=start;i<mesh.size();i++){
                auto& p=mesh[i];
                p.impulse=vec(a.unplace(p.impulse.xyz),frame);
            }
        };
        if(frame<=2364){
            Encase::glaze(s,frame);
            attach(Encase::GLAZE);
        }
        column(s,frame);attach(WAKE);
        spray(s,frame);attach(SALT);
        v.fist=a.hand;
        v.tip=a.place(Encase::knuckle(2).p[1]);
        v.cues.clock={float(frame),ease(first,release,frame),ease(release,2362,frame),k.span};
        v.cues.hand=v.screen(v.fist);v.cues.beak=v.screen(v.tip);
        v.cues.centre=v.screen(a.joint);
        v.cues.wind=focus(frame);
    }
};
