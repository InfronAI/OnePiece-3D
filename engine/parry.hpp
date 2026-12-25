#pragma once
#include "flight.hpp"

// Hold the anticipation drawings, then bring the solid glove forward
// through the frost before the two-tone impact exposure.
struct Parry {
    using Mesh=Flight::Mesh;
    static constexpr int first=520,stop=558,contact=549;
    static float stepAt(int f){
        if(f<528)return f-first;
        if(f<532)return 8.f+.031f*(f-528);
        if(f<535)return 12.f+.76f*(f-532);
        if(f<541)return 15.f+.038f*(f-535);
        if(f<547)return f==541?20.f:22.f+.009f*(f-542);
        if(f<553)return f-first;
        return 32.f+.018f*(f-552)+(f==557?1.128f:0.f);
    }
    // Smooth approach to the block followed by a rapid recoil of the
    // two wrists together. The front toe of the glove is the contact point.
    static V tip(float t){
        if(t<15.f)return {1.142f-.094f*ease(3,11,t),.257f+.014f*t,0};
        if(t<22.f)return {1.048f-.153f*ease(15,22,t),.386f-.102f*ease(15,22,t),0};
        if(t<27.f)return {.895f-.068f*ease(22,27,t),.284f+.147f*ease(22,27,t),0};
        if(t<29.f)return {.827f-.176f*(t-27.f),.431f+.089f*(t-27.f),0};
        return {.444f-.141f*ease(29,32,t),.575f+.041f*ease(29,32,t),0};
    }
    static void build(int frame,float aspect,Flight &view,Mesh &mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        const float age=stepAt(frame);
        const float approach=ease(0,7,age);
        const float brace=ease(8,15,age),grow=ease(10,22,age);
        const float push=ease(28.73f,32.207f,age),swing=ease(21,29,age);
        const float hit=max(0.f,(age-29.f)/74.f);
        const float recoil=.085f*push;
        const V nose=tip(age);
        const float coldX=.289f+.03f*brace+.056f*ease(17,22,age)+.027f*swing-recoil;
        const float coldY=.421f+.094f*brace+.083f*push;
        const float w=3.2f;
        view.aspect=aspect;view.tick=age+301.f;
        auto &s=view.actor;
        s.begin(frame,60,1902,1080,false);
        s.t=age/60.f;
        s.camera(Z*5.1f,O,2*atanf(w/(2.f*5.1f))*180.f/kPi);
        // Express both anchors in metres at the plane of the forearm.
        auto world=[&](float u,float v,float z){
            float k=w*(1.f-z/5.1f);
            return V{(u-.5f)*k*aspect,(.5f-v)*k,z};
        };
        V axis=norm(V{-.99f,-.246f+.087f*push,.193f});
        V point=world(nose.x,nose.y,.249f);
        V target=world(coldX,coldY,0.f);
        // Before release the projections of the two solids meet at the
        // face of the shield. The knuckles then displace the fragments.
        float size=.281f+.235f*swing+.087f*push;
        view.cues={view.screen(target),view.screen(point),{},
            {age,grow,push,swing},{coldX,coldY,approach,recoil}};
        if(age>=7.f){
            s.moltenFist(point,axis,Z,size,2.61f,.87f,107);
            // The oncoming wind shears flame tips towards the wrist.
            for(auto &v:s.vertices){
                if(int(v.pigment.w+.5f)!=FLAME)continue;
                V local=v.p-point;
                float offset=dot(local,axis);
                float high=(local-axis*offset).y;
                v.p.y-=max(0.f,high-.653f*size)*.56f*swing;
            }
            for(int i=0;i<11;i++){
                int a=221+i*38;
                float u=.03f+.93f*rnd(a);
                float angle=tau*rnd(a+1)+age*.067f;
                V core=point-axis*(size*(.72f+3.311f*u));
                V p=core+V{0,cos(angle),sin(angle)}*size*(.707f+.19f*rnd(a+5));
                float r=size*(.14f+.199f*rnd(a+7));
                s.loftRock(p,X,Y,Z,r);
            }
            view.emit(mesh,7);
        }
        if(grow>.0001f){
            // Solid splinters retain their shape through the impact. Outer
            // splinters leave first. Torque changes their glint as they turn.
            for(int j=0;j<98;j++){
                int seed=471+j*192;
                float a=tau*rnd(seed);
                float dist=sqrtf(rnd(seed+1));
                float root=ease(.48f*dist,.48f*dist+.52f,grow);
                if(root<.001f)continue;
                V h={cos(a),sin(a),sn(seed+3)};
                float length=(.166f+.11f*rnd(seed+4))*root;
                V attach=V{h.x*.293f,h.y*.678f,h.z*.173f}*dist;
                V dir=norm(X*.37f+Y*.46f+h*.73f+Z*.41f);
                float seconds=max(0.f,hit-.011f*(1.f-dist));
                V velocity=norm(V{h.x*.53f-.12f,h.y+.07f,h.z+.36f})*(2.53f+10.71f*rnd(seed+10));
                V body=target+attach*root+velocity*seconds-Y*4.905f*sq(seconds);
                float yaw=sn(seed+18)*31.18f*seconds;
                V pole=turn(dir,Z,yaw);
                V width=Scene::sideOf(pole,Y);
                V normal=cross(pole,width);
                float r=length*(.24f+.17f*rnd(seed+21));
                s.gem(body,V{r,r*.841f,length},rgb(0x86e7ff),ICE,6,4,width,normal,pole,.143f);
            }
            view.emit(mesh,4);
        }
        if(mesh.empty()){
            // Keep the MSAA pass valid before the glove enters the frame.
            s.gem(world(-.32f,.27f,0),V{.11f,.11f,.09f},rgb(0x62aaff),ICE,5,4);
            view.emit(mesh,4);
        }
    }
};
