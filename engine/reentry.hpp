#pragma once
#include "glide.hpp"

// The lens follows the intact side of the falcon. An incandescent fan
// of loose vanes keeps its momentum as the bird rolls clear underneath.
struct Reentry {
    static constexpr int preRoll=3693,first=3696,stop=3742;
    enum Material {CLIFF=103,SHELL,FLAKE,TRAIL};
    static float exposure(int frame){
        static constexpr float keys[][2]={
            {3693,-4.74f},{3694,-3.611f},{3695,-1.513f},{3696,0},{3700,1.434f},
            {3701,5.341f},{3704,6.586f},{3705,7.39f},{3706,10.65f},
            {3710,12.671f},{3711,14.431f},{3716,21.784f},{3720,23.823f},
            {3721,25.147f},{3726,29.637f},{3730,31.421f},
            {3731,32.817f},{3735,37.881f},{3736,39.871f},{3740,44},{3741,45.897f}};
        for(size_t i=1;i<sizeof(keys)/sizeof(keys[0]);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return 45.897f;
    }
    struct Pose {
        V tip,line,eye,centre;
        float u,v,lens,roll,phase,bank,fold;
    };
    static Pose pose(float t){
        float dive=ease(-4.f,9.f,t),pull=ease(3,24,t),rise=ease(11,27,t),pass=ease(19,36,t);
        float aim=ease(33,44,t),drop=ease(6,15,t);
        float seconds=t/60.f;
        V tip={-3.17f+12.361f*seconds,5.341f-1.081f*dive+.769f*rise,.192f+.831f*pass};
        V line=norm(V{1.f,-.618f+.713f*rise-.061f*aim,.331f+.224f*pull-.734f*pass});
        float swing=ease(11,24,t)-ease(24,40,t);
        float pitch=ease(34,39,t)-ease(39,45,t);
        float u=.456f+.139f*rise+.116f*pass-.059f*aim+.028f*pitch;
        u+=.099f*(ease(1.441f,4.8f,t)-ease(7.394f,11.43f,t));
        float v=1.347f-.411f*drop-.369f*rise-.081f*pass+.021f*aim-.026f*pitch;
        float roll=-.221f+.196f*dive+.191f*rise-.297f*pass+.197f*aim-.102f*pitch;
        roll+=.359f*(ease(1.441f,4.8f,t)-ease(7.394f,11.43f,t));
        float bank=-.846f+.593f*rise+.368f*pass-.191f*aim-.19f*swing;
        float phase=1.814f-.536f*dive+.796f*pull+1.031f*pass-1.719f*aim-.99f*swing;
        float fold=.219f+.237f*dive-.392f*rise+.141f*aim;
        float range=1.f+1.26f*ease(20.f,35.f,t);
        float distance=(4.617f+1.181f*pull-1.517f*pass+.139f*aim)*range;
        V eye=tip+norm(V{.341f-.297f*rise-.114f*pass,.317f-.056f*pull-.211f*pass,1.f})*distance;
        // The fan was released from the near shoulder. It starts above
        // the dive, keeps its original upward velocity and falls under g.
        V centre=V{-3.161f,8.039f,1.953f}+V{15.971f,7.716f,.912f}*seconds-Y*(4.905f*sq(seconds));
        float lens=2.f*atanf(tanf((41.2f-4.23f*pass+.731f*aim)*kPi/360.f)/range)*180.f/kPi;
        return {tip,line,eye,centre,u,v,lens,roll,phase,bank,fold};
    }
    struct Vane {V a,b,c,width;float r;};
    static Vane scale(V origin,float t,int i){
        int k=827*i+3;
        int row=i/31;
        float p=(i%31+.27f*sn(k))/30.f;
        float a=tau*(p*.483f+.474f+.033f*row);
        float d=1.f+.147f*sn(k+1);
        V axis=norm(V{cos(a),sin(a),.28f*sn(k+7)});
        V out=norm(cross(axis,Z));
        float dt=(t-.437f*row)/60.f;
        float speed=2.92f+.773f*sn(k+8);
        V kick=V{sn(k+23)*.791f,1.574f+1.013f*rnd(k+1),sn(k+43)*.748f};
        V root=origin+V{(p-.5f)*1.911f,-.101f*row,.31f*row}+
               axis*(.213f+.063f*row)+kick*dt;
        V spin=norm(V{.271f*sn(k+17),.343f*sn(k+11),1.f});
        V dir=turn(axis,spin,dt*(speed-.921f*row));
        float len=(3.197f-.287f*row)*d;
        V end=root+dir*len;
        V side=turn(out,spin,dt*(speed-.921f*row));
        return {root,mix(root,end,.61f)+side*.419f*d,end,side,(.29f+.071f*sn(k+3))*d};
    }
    static void cinders(Scene &s,V centre,float t){
        for(int j=0;j<93;j++){
            auto q=scale(centre,t,j);
            V normal=norm(cross(q.c-q.a,q.width));
            if(normal.z<0)normal=-normal;
            s.feather(q.a,q.b,q.c,q.width,normal,q.r,rgb(0xff6d24),121+j,true);
            if(j%3!=0)s.crystal(q.a+normal*.167f,q.c+normal*.291f,q.r*.531f,.61f*sn(j),j);
        }
    }
    static void sparks(Scene &s,float time){
        for(int i=0;i<134;i++){
            int k=i*373+241;
            float start=-.122f+.217f*rnd(k);
            float age=time-start;
            if(age<0.f)continue;
            float launch=start*60.f;
            Vane e=scale(pose(launch).centre,launch,i%93);
            V root=Scene::bez(e.a,e.b,e.c,rnd(k+37));
            V speed=V{4.331f+3.741f*sn(k+11),.591f+7.79f*sn(k+3),1.737f*sn(k+31)};
            V p=root+speed*age-Y*(4.905f*sq(age));
            V axis=turn(norm(speed),norm(randomVec(k+317)),age*sn(k+16)*7.18f);
            float w=(.009f+.091f*sq(rnd(k+8)))*(1-ease(.179f,.439f,age));
            if(w<.006f)continue;
            s.crystal(p,p+axis*w*(1.71f+3.13f*rnd(k+9)),w,time*3.14f,k);
        }
    }
    static void bank(Scene &s){
        for(int i=0;i<67;i++){
            int k=i*521+301;
            float x=.793f*i-22.f;
            float h=2.873f+.51f*sin(.417f*x)+.179f*sn(k)+.197f*expf(-sq((x-5.f)*.71f));
            V foot={x,-4.171f,-7.471f+.716f*sin(.837f*x)+.481f*sn(k+17)};
            V side=norm(V{1,0,-.271f+.153f*sn(k+7)});
            s.crag(foot,Y*(h-foot.y)-X*.863f,side,norm(cross(side,Y)),
                   .791f+.211f*rnd(k+41),.956f+.571f*rnd(k+27),false,k);
            for(int j=0;j<3;j++){
                V a=foot+Y*(h-foot.y-1.641f)-X*.89f+randomVec(k+j)*.337f;
                V b=a+V{-.691f*sn(k+j+19),1.041f+.883f*rnd(k+j+18),.541f};
                s.crystal(a,b,.324f+.227f*rnd(k+j+17),3.1f*sn(k+j+9),k+j);
            }
        }
    }
    static constexpr float size=1.407f;
    static void build(int frame,float ratio,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<preRoll||frame>=stop)return;
        float t=exposure(frame);
        Pose p=pose(t);
        view.tick=3696.f+t;view.aspect=ratio;view.tip=p.tip;
        Scene &s=view.actor;s.begin(frame,60,1902,1080,false);s.t=view.tick/60.f;
        Plunge::frameAt(view,p.eye,p.tip,p.u,p.v,p.lens,p.roll);
        Glide::feathers(view,mesh,p.tip,p.line,size,p.phase,p.bank,p.fold);
        bank(s);view.emit(mesh,CLIFF);
        s.tracer(p.tip-p.line*2.551f,p.tip-p.line*9.147f,.591f,false,2.71f,28);
        view.emit(mesh,TRAIL);
        if(t<28.61f){
            cinders(s,p.centre,t);
            view.emit(mesh,SHELL);
            // Keep the fracture veins fixed in the falling vanes.
            for(auto &v:mesh)if(v.drawing.y==SHELL)v.impulse.xyz-=p.centre;
        }
        sparks(s,t/60.f);view.emit(mesh,FLAKE);
        V side=turn(Scene::sideOf(p.line,Y),p.line,p.bank),up=norm(cross(side,p.line));
        V eye=p.tip+size*(-.759f*p.line+.241f*up+.333f*side);
        view.cues={view.screen(p.centre),view.screen(p.tip),view.screen(eye),
                   {view.tick,float(frame),t,0},{p.roll,p.eye.y,s.view.eye.w,p.eye.x}};
    }
};
