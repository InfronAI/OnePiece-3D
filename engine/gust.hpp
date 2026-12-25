#pragma once
#include "flight.hpp"

// A low view from the far bank catches the trailing edge of a wing.
// The broad vanes arrive first. The shorter feathers clear the lens
// later, shedding ice chips along the tangent of the stroke.
struct Gust {
    enum Material {VANES=86,FLAKES};
    static constexpr int first=3412,stop=3428;
    static float stroke(int frame){
        static constexpr float times[]={0,.731f,1.321f,2.073f,3.759f,
            4.493f,5.173f,6.151f,6.803f,7.849f,8.787f,9.421f,10.113f,11.13f,12.73f,15};
        return times[frame-first];
    }
    static V curve(float t,float u){
        float sweep=ease(-2,9,t),turn=ease(3,11,t),fall=ease(7,16,t);
        V root={-2.617f+.537f*sweep,-1.913f+.363f*sweep+.981f*turn-1.111f*fall,.433f*turn};
        V elbow={-1.331f+2.317f*sweep+.814f*turn,.793f-1.013f*sweep-1.316f*turn-1.391f*fall,.631f+.314f*turn};
        V tip={.39f+2.47f*sweep,1.914f-.423f*sweep-1.203f*turn-2.337f*fall,-.14f-.217f*turn};
        return Scene::bez(root,elbow,tip,u);
    }
    static void build(int frame,float ratio,Flight& v,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float t=stroke(frame);
        Scene &s=v.actor;
        s.begin(frame,60,1902,1080,false);s.t=(first+t)/60.f;
        s.camera({0,0,3.96f},O,28.349f);
        v.aspect=ratio;v.tick=t;
        float opening=ease(-1,6,t);
        float clear=ease(7,13,t);
        float blade=.48f+.131f*opening-.193f*clear;
        V previous=O,rim=O;
        for(int i=0;i<=63;i++){
            int k=i*127+193;
            float x=i/63.f;
            V a=curve(t,x);
            V line=norm(curve(t,x+.007f)-curve(t,x-.007f));
            V lift=norm(cross(Z,line));
            V back=a-lift*(blade*(.701f+.103f*sn(k)));
            V end=a+lift*(blade*(.569f+.091f*sn(k+2)));
            if(i)s.quad(previous,rim,end,back,rgb(white),ICE);
            previous=back;rim=end;
            for(int layer=0;layer<3;layer++){
                float jitter=.271f*rnd(k+7*layer);
                V p=mix(back,end,layer*.213f)+Z*(.041f+.076f*layer);
                V d=norm(line*(1.473f-.371f*layer)+lift*(.497f+.71f*jitter+.041f*layer));
                V tip=p+d*(1.059f+.481f*sn(k+layer+1)+.119f*layer)*(.61f+.417f*opening-.61f*clear);
                V across=norm(cross(Z,d));
                V b=mix(p,tip,.56f)+across*(-.117f+.117f*jitter)+Z*(.093f+.201f*jitter);
                s.feather(p,b,tip,across,Z,.161f-.024f*layer,rgb(blue),k+layer);
                if(layer==2&&i%3==0)s.crystal(p,tip+lift*(.291f*jitter),.093f,t*.139f,k);
            }
        }
        v.emit(mesh,VANES);
        for(int i=0;i<172;i++){
            int k=i*811+97;
            float birth=-3.f+rnd(k+5)*15.71f;
            float age=(t-birth)/60;
            if(age<0)continue;
            float u=.051f+.827f*rnd(k+2);
            V origin=curve(birth,u);
            V d=norm(curve(birth,u+.01f)-curve(birth,u-.01f));
            V vel=d*(2.471f+7.13f*rnd(k+3))+randomVec(k+4)*4.67f-Y*(4.831f);
            V p=origin+vel*age-Y*(4.905f*sq(age));
            float w=(.009f+.041f*sq(rnd(k+9)))*(1-ease(.083f,.19f,age))*(1-ease(12,15,t));
            s.crystal(p,p+norm(vel)*w*(1.71f+2.391f*rnd(k+7)),w,t*.241f,k);
        }
        v.emit(mesh,FLAKES);
        v.cues={v.screen(curve(t,.27f)),v.screen(curve(t,.51f)),v.screen(curve(t,.73f)),
                 Q{t,float(frame),opening,clear},Q{0,0,0,0}};
    }
};
