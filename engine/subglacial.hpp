#pragma once
#include "whitecap.hpp"

// View through the ice. All screen rays meet y=0 at the geometric
// surface under the runners. Both impacts arrive on that same plane.
struct Subglacial {
    enum Material {HEAT=57,STEP,SHARDS};
    static constexpr int first=1131,distant=1160,nearby=1200,breach=1215,stop=1240;
    static float clock(int frame){
        static constexpr float keys[][2]={
            {1131,1131},{1132,1132},{1136,1135.427f},{1137,1136.48f},
            {1142,1142.781f},{1146,1145.43f},{1152,1152.78f},{1156,1155.43f},
            {1158,1157.634f},{1160,1160},{1162,1162.813f},{1166,1165.776f},
            {1172,1172.61f},{1176,1175.691f},{1182,1182.284f},{1186,1185.64f},
            {1192,1192.31f},{1196,1195.63f},{1199,1199.357f},{1200,1200},
            {1202,1202.62f},{1206,1205.54f},{1212,1212.16f},{1215,1215},
            {1219,1218.267f},{1222,1222.411f},{1226,1225.747f},
            {1228,1228.31f},{1233,1233.913f},{1236,1235.291f},{1239,1239}};
        for(size_t i=1;i<sizeof(keys)/sizeof(*keys);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return float(frame);
    }
    static V spot(int j){
        return j?V{-1.036f,0,1.759f}:V{2.247f,0,-6.037f};
    }
    static V origin(bool hot){
        return hot?V{8.841f,0,-10.947f}:V{-4.39f,0,-5.167f};
    }
    static V flight(bool hot){
        return hot?norm(-X+.148f*Z):norm(X+.931f*Z);
    }
    static float stride(bool hot,float f){
        return 1.f+(hot?.36f:0)+(f-first)*(hot?.09716f:.05757f);
    }
    static V footpath(bool hot,float f){
        return origin(hot)+flight(hot)*(2.28f*(stride(hot,f)-stride(hot,first)))+
               Y*(Counterturn::soleLevel-.102f);
    }
    static void runners(Flight& view,Flight::Mesh& mesh,float f){
        auto& s=view.actor;
        for(bool hot:{false,true}){
            Scene::Act act;
            act.run=1.f;
            act.punch=.034f;
            act.crouch=.112f;
            act.stride=stride(hot,f);
            act.energy=.391f+.229f*ease(1161,1194,f);
            act.lean=.107f*sin(f*.093f);
            act.turn=.069f*sin(f*.071f)+.181f*ease(1164,1187,f);
            act.tilt=.137f*cos(f*.141f);
            act.look=(hot?-.41f:.39f)*ease(1140,1162,f);
            V base=footpath(hot,f),dir=flight(hot);
            s.fighter(hot,base,dir,act);
            view.emit(mesh,hot?2:0);
            const auto& pose=s.poses[hot];
            for(int foot=0;foot<2;foot++){
                V p=pose.ankle[foot];
                V side=Scene::sideOf(dir,Y);
                float r=.067f+.139f*(1.f-ease(.121f,.397f,p.y));
                V root=V{p.x,.003f,p.z}+dir*.041f;
                s.oval(root,V{r,.002f,r*.52f},rgb(white),HIDE,dir,Y,side,10,4);
                float phase=frac(act.stride+(foot?0:.5f));
                if(phase<.37f){
                    for(int j=0;j<13;j++){
                        int n=10931+j*73+foot*971;
                        V ray=norm(side*sn(n)+dir*sn(n+1));
                        V a=root+ray*(r*.39f);
                        float l=.13f+.281f*rnd(n+2);
                        V b=root+ray*(r+l*ease(0,.371f,phase));
                        s.tube(a,b,.013f,0,rgb(white),FROST,4);
                    }
                }
            }
            view.emit(mesh,STEP);
        }
    }
    static float drop(int j){return j?nearby:distant;}
    static V nose(int j,float f){
        float elapsed=(drop(j)-f)/60.f;
        V v=j?V{1.847f,52.47f,1.679f}:V{4.474f,29.81f,2.267f};
        if(elapsed>=0)return spot(j)+v*elapsed-Y*(4.905f*sq(elapsed));
        if(j)return spot(j)-Y*(2.723f*ease(breach,1228,f));
        return spot(j);
    }
    static float radius(int j,float f){
        float age=f-drop(j);
        return j?1.131f+1.691f*ease(-3,9,age)+1.649f*ease(7,19,age):
                 1.347f+1.341f*ease(-4,9,age)-1.321f*ease(12,34,age);
    }
    static void mass(Scene& s,float f,int j){
        float dt=f-drop(j);
        if(dt< -11.f||dt>49.f)return;
        V p=nose(j,f);
        float r=radius(j,f);
        float cap=mix(.933f,.169f,ease(-4,6,dt));
        V centre=p+Y*(r*cap);
        s.loftRock(centre,X,Z,Y*cap,r);
        for(int i=0;i<26;i++){
            float a=tau*i/26.f;
            V ray=X*cos(a)+Z*sin(a);
            int n=i*171+37*j;
            V q=centre+ray*r*(.713f+.157f*rnd(n))+Y*(.074f*r*sn(n+1));
            float w=(.149f+.157f*rnd(n+2))*r;
            s.oval(q,V{w,w*cap,w*.832f},rgb(red),EMBER,ray,Y,cross(ray,Y),8,5);
        }
        // Set the elliptical front by the actual extremum, after sculpting.
        float y=100.f;
        for(const auto& v:s.vertices)y=min(y,v.p.y);
        for(auto& v:s.vertices)v.p.y+=p.y-y;
    }
    static void burst(Scene& s,float f){
        if(f<breach)return;
        for(int j=0;j<258;j++){
            int k=5437+j*337;
            float dt=(f-breach-5.34f*rnd(k+7))/60.f;
            if(dt<=0.f)continue;
            float phi=tau*rnd(k);
            V ray=X*cos(phi)+Z*sin(phi);
            V a=spot(1)+ray*(.116f+1.449f*rnd(k+2));
            V v=ray*(3.173f+9.47f*rnd(k+1))-Y*(.531f+10.81f*rnd(k+3));
            V p=a+dt*v-Y*(4.905f*dt*dt);
            V dir=turn(norm(v),ray,(1.7f+6.411f*rnd(k+8))*dt);
            float w=.031f+.124f*rnd(k+4);
            if(j%4)s.crystal(p-dir*w,p+dir*w*(2.341f+2.191f*rnd(k+5)),w,.13f*j,k);
            else s.loftRock(p,X,Y,Z,w);
        }
    }
    static void build(int frame,float ratio,Flight &view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=clock(frame);
        auto& s=view.actor;
        view.tick=f;view.aspect=ratio;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        float sink=ease(1142,1162,f);
        float slide=ease(1154,1185,f);
        float pan=ease(1170,1197,f);
        float left=ease(1190,1212,f);
        float zoom=ease(1199,1219,f);
        float impulse=ease(1215,1223,f);
        V eye={.173f+.298f*sink-.817f*pan-1.437f*left,
               -3.896f-.433f*sink+.921f*zoom,
               -.197f+1.273f*ease(1133,1154,f)+3.191f*slide+1.946f*pan+1.873f*left};
        eye+=V{.197f*cos(f*.114f),.14f*sin(f*.16f),.23f*cos(f*.195f)};
        eye+=V{.073f*sin(f*1.919f),.071f*cos(f*1.42f),.107f*sin(f*.926f)}*impulse;
        float pitch=.637f+.047f*slide-.143f*pan+.15f*left-.09f*zoom;
        V aim=Y*sin(pitch)-Z*cos(pitch);
        s.camera(eye,eye+aim,60.81f-.717f*sink-5.317f*zoom);
        runners(view,mesh,f);
        for(int j=0;j<2;j++){
            mass(s,f,j);view.emit(mesh,HEAT);
        }
        burst(s,f);view.emit(mesh,SHARDS);
        view.cues={view.screen(nose(0,f)),view.screen(nose(1,f)),view.screen(spot(1)),
                   {f,pitch,radius(0,f),radius(1,f)},vec(s.eye,s.view.eye.w)};
    }
};
