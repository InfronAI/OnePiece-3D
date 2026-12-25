#pragma once
#include "shorebreak.hpp"

// A trough seen head on. The camera retreats as the lower fan of ice
// rises through the curtain. A second, longer set of points breaks out
// of the curling lip, carrying its foam forward.
struct Whitecap {
    enum Material {SURF=54,FOAM_BANK,ICE_FAN};
    static constexpr int first=1068,breakout=1112,stop=1131;
    static float clock(int frame){
        static constexpr float keys[][2]={
            {1068,1068},{1071,1071.28f},{1072,1073.187f},{1076,1075.713f},
            {1077,1076.867f},{1081,1081.684f},{1082,1083.453f},
            {1086,1086.211f},{1087,1087.4f},{1088,1088.61f},
            {1092,1093.471f},{1096,1094.391f},{1097,1095.283f},
            {1098,1098.566f},{1100,1099.157f},{1101,1100.284f},{1102,1103.231f},
            {1106,1103.986f},{1108,1106.947f},{1110,1108.849f},{1111,1109.667f},
            {1112,1112},{1116,1112.513f},{1118,1114.749f},{1121,1117.34f},
            {1125,1117.96f},{1127,1118.53f},{1130,1119.06f}};
        for(size_t i=1;i<sizeof(keys)/sizeof(*keys);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return float(frame);
    }
    static float lip(float x,float f){
        float t=(f-first)/60.f;
        float centre=expf(-.068f*sq(x+.812f));
        return 3.844f+.829f*centre+.177f*sin(.913f*x+t*2.73f)
               +.139f*cos(2.317f*x-2.481f*t)+.111f*sin(5.217f*x+4.31f*t);
    }
    static float face(float x,float y,float f){
        float t=(f-first)/60.f;
        float k=sat(y/lip(x,f));
        return -1.677f+1.169f*t+.821f*sq(k)+.749f*sq(sq(k))
               +.151f*sin(x*2.19f-.417f*y-5.41f*t)+.083f*cos(4.87f*x+1.36f*y+4.13f*t);
    }
    static V wave(float x,float k,float f){
        float y=k*lip(x,f);
        return V{x,y,face(x,y,f)};
    }
    static void front(Scene& s,float f){
        V prior[209]{};
        for(int i=0;i<=22;i++){
            V last=O,side=O;
            for(int j=0;j<=208;j++){
                V p=wave((j-104)*.097f,(i-3)/19.f,f);
                if(i&&j)s.quad(side,prior[j],p,last,rgb(white),WAVE);
                side=prior[j];
                last=prior[j]=p;
            }
        }
    }
    static V tip(float x,float f){
        float phase=.196f*sin(.739f*x)+.12f*sin(3.139f*x)+.057f*cos(7.821f*x);
        float h=-.061f+2.271f*ramp(1068,1088,f)+.411f*ease(1083,1096,f)+
                1.564f*ease(1092,1105,f)+.102f*ease(1104,1114,f);
        float y=h*(1.f-.337f*ease(.217f,7.11f,fabsf(x)))+phase;
        return V{x,y,.493f+.201f*phase+.37f*ramp(1068,1111,f)};
    }
    static V crown(int j,float f){
        float x=j*.253f;
        int k=3941+157*j;
        float surge=ease(1101,1116,f);
        float dx=j?x*.327f+.326f*sn(k):0.f;
        float foam=lip(x,f);
        float strength=1.887f+1.191f*rnd(k+3);
        float delay=.153f*rnd(k+7)*surge;
        float h=mix(foam-1.79f,(foam+strength),max(0.f,surge-delay));
        if(j==0){
            h=foam+(f<breakout?-.174f*(breakout-f):.239f*(f-breakout));
            return V{0,h,face(0,foam,f)};
        }
        return V{x+dx*surge,h,.657f+.374f*sn(k+1)};
    }
    static void fans(Scene& s,float f){
        for(int band=0;band<4;band++){
            for(int j=-63;j<=63;j++){
                int seed=14373*(band+1)+j*59;
                float x=(j+.321f*sn(seed))*.142f;
                V head=tip(x,f);
                float high=ease(1067,1097,f);
                head.y+=.281f*sn(seed+1)+.091f*sn(seed+6)-.267f*band*high;
                head.z+=.111f*sn(seed+2)+.246f*band;
                float h=head.y+1.111f;
                float spread=.113f*x+.221f*sn(seed+5);
                V base=head-V{spread*h,h,.143f*sn(seed+3)*h};
                float w=.241f+.224f*rnd(seed+4);
                s.crystal(base,head,w,2.71f*rnd(seed+7),seed);
            }
        }
        if(f>=1097){
            for(int j=-34;j<=34;j++){
                int seed=3941+j*157;
                V head=crown(j,f);
                float len=2.713f+.831f*sn(seed+1);
                V foot=head-Y*len-X*(.107f*head.x+.174f*sn(seed+2))*len;
                foot.z-=.317f;
                s.crystal(foot,head,.337f+.316f*rnd(seed+4),tau*rnd(seed+5),seed);
            }
        }
    }
    // Every flake detaches from a point on one of two moving fronts.
    // The lower bank rides the newly frozen tips, the upper falls over them.
    static V spray(float x,float f,int band){
        V p=band?tip(x,f):wave(x,1.f,f);
        float erupt=ease(1088,1104,f)*(1-ease(1104,1114,f));
        float sweep=ease(1093,1114,f);
        if(band)return p+Y*(.183f*erupt-.263f)+Z*(.314f+.617f*sweep);
        return p+Z*(.197f+.993f*sweep)-Y*(.061f+.053f*sweep);
    }
    static void froth(Scene& s,float f){
        for(int band=0;band<2;band++){
            float density=band?1-ease(1100,1113,f):1.f;
            if(band)density*=.023f+.83f*ease(1086,1094,f);
            if(density<.01f)continue;
            for(int j=0;j<1614;j++){
                int k=76421*band+2371+j*137;
                float x=(j-807)*.01f;
                float t=frac(.031f*(f-first)+rnd(k));
                float scale=(band?.227f:.343f+.089f*ease(1101,1114,f))*density;
                V p=spray(x,f,band);
                float span=scale*(.173f+.811f*rnd(k+2));
                V side=norm(V{1.f,.517f*sn(k+4),.361f*sn(k+6)});
                V up=norm(cross(Z,side));
                V out=cross(side,up);
                p+=Y*(.183f*sn(k+1)+scale*(.517f*t-1.307f*sq(t)))+Z*(.147f*sn(k+5)+.341f*t);
                if(band)p.z-=.28f*(1.f-ease(1084,1090,f));
                float w=span*(.764f+.243f*sin(kPi*t));
                // Offset, taper and overlap the lobes. Smaller scallops break up
                // the silhouette while the base stays attached to the lip.
                if(w>.004f){
                    s.oval(p,V{w*1.17f,w*.91f,w*.78f},rgb(white),FOAM,side,up,out,7,4);
                    if(j%2){
                        V q=p+(side*.67f+up*(.83f*sn(k+13))+out*.41f)*w;
                        s.oval(q,V{w*.73f,w*.57f,w*.61f},rgb(white),STEAM,side,up,out,5,3);
                    }
                }
                if(j%2==0){
                    float dt=.419f*t;
                    V v=V{.716f*sn(k+7),2.413f+2.514f*rnd(k+9),.446f+.744f*rnd(k+8)};
                    V drop=spray(x,f-60.f*dt,band)+v*dt-Y*(4.905f*dt*dt);
                    float r=(.007f+.04f*rnd(k+12))*density*sin(kPi*t);
                    if(r>.003f)s.oval(drop,V{r*.926f,r*1.113f,r},rgb(white),FOAM,side,up,out,4,3);
                }
            }
        }
    }
    static void build(int frame,float ratio,Flight &view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        auto& s=view.actor;
        float f=clock(frame);
        view.tick=f;view.aspect=ratio;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        float retreat=ease(1072,1098,f);
        float far=ease(1098,1121,f);
        float pull=ramp(1068,1090,f);
        V eye={-.431f+.944f*retreat-.217f*far,1.497f+.947f*retreat,4.017f+3.597f*retreat+2.549f*far};
        V focus={-.26f+.613f*retreat,1.51f+1.674f*pull+.46f*far,0};
        s.camera(eye,focus,42.41f+.771f*retreat,-.031f+.049f*retreat);
        front(s,f);view.emit(mesh,SURF);
        fans(s,f);view.emit(mesh,ICE_FAN);
        froth(s,f);view.emit(mesh,FOAM_BANK);
        view.tip=crown(0,f);
        view.cues={view.screen(tip(0,f)),view.screen(wave(0,1,f)),view.screen(view.tip),
                   {f,retreat,far,0},vec(s.eye,s.view.eye.w)};
    }
};
