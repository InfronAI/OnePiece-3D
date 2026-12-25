#pragma once
#include "flight.hpp"

// Ride with the fist. It travels at constant speed along its axis, so
// the incoming lances are ordinary ballistic arcs in this moving frame.
struct Salvo {
    static constexpr int first=3971,stop=4032;
    static constexpr float radius=4.243f;
    enum Material {FIST=93, SPEAR, ICE_CHIPS, STEAM_HEAD, EMBERS};
    struct Dart {int impact;float x,y,lift,dx,weight;};
    static constexpr Dart aim[]={
        {3987,-1.437f,1.337f,-.341f,1.15f,.194f},
        {3988,-2.104f,-1.346f,.341f,1.27f,.158f},
        {3991,-.86f,.319f,-.23f,1.83f,.123f},
        {3991,.68f,1.703f,-.761f,1.14f,.108f},
        {3992,-2.971f,.023f,-.27f,1.37f,.083f},
        {3993,-1.361f,-1.623f,.209f,1.34f,.081f},
        {3994,-2.743f,1.483f,-.19f,1.67f,.101f},
        {3995,.826f,-.627f,.046f,1.614f,.164f},
        {3996,-2.196f,.839f,-.26f,1.39f,.094f},
        {3997,-1.153f,.241f,-.621f,1.61f,.123f},
        {3998,-3.099f,-.714f,.173f,1.53f,.143f},
        {4000,2.143f,1.512f,-.86f,.911f,.117f},
        {4001,-2.816f,.731f,-.531f,1.13f,.104f},
        {4002,-1.819f,.11f,-.097f,1.42f,.116f},
        {4003,.862f,1.63f,-.393f,1.48f,.104f},
        {4004,-2.111f,-1.036f,.379f,1.48f,.186f},
        {4009,-.631f,-.647f,.173f,1.16f,.104f},
        {4009,-2.711f,.627f,-.732f,1.37f,.119f},
        {4010,-2.913f,-.412f,.081f,1.31f,.093f},
        {4014,-.827f,.69f,-.264f,1.473f,.147f},
        {4014,-2.239f,.413f,-.719f,1.36f,.083f}
    };
    static constexpr int count=sizeof(aim)/sizeof(*aim);
    static float exposure(int frame){
        static constexpr float keys[][2]={
           {3971,3971},{3972,3972.26f},{3976,3975.83f},{3978,3978.09f},
           {3982,3982.13f},{3986,3986},{3992,3992},{3998,3998},{4004,4004},
           {4005,4004.9f},{4008,4006.873f},{4009,4009},{4010,4010},{4011,4010.899f},{4013,4012.17f},{4014,4014},{4015,4016.18f},
           {4018,4016.53f},{4019,4019.79f},{4020,4020.49f},{4023,4020.77f},
           {4024,4023.22f},{4025,4024.84f},{4028,4024.98f},{4029,4026.27f},
           {4030,4028.88f},{4031,4031}};
        for(size_t i=1;i<sizeof(keys)/sizeof(*keys);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return stop-1;
    }
    static V velocity(int j){
        auto d=aim[j];
        return norm(V{d.dx,d.lift,-1})*(42.17f+6.17f*sn(179*j+11));
    }
    static void core(Scene& s){
        s.moltenFist(O,Z,Y,radius,radius*2.161f,.93f,631,false);
    }
    // Trace each shaft against the actual finger and thumb triangles.
    // Picking the first intersection protects the gaps between fingers.
    struct Contacts{
        V point[count],normal[count];
        Contacts(){
            Scene s;
            s.begin(first,60,1902,1080,false);
            core(s);
            for(int j=0;j<count;j++){
                V d=norm(velocity(j)),a=V{aim[j].x,aim[j].y,0}-d*14.f;
                float nearest=1.e4f;
                for(size_t i=0;i<s.vertices.size();i+=3){
                    auto& v=s.vertices[i];
                    if(v.pigment.w!=LAVA)continue;
                    V p=v.p,u=s.vertices[i+1].p-p,w=s.vertices[i+2].p-p;
                    V n=cross(u,w);
                    float den=dot(n,d);
                    if(fabsf(den)<1.e-8f)continue;
                    float t=dot(p-a,n)/den;
                    if(t<0||t>=nearest)continue;
                    V x=a+d*t-p;
                    float r=dot(n,cross(x,w)),q=dot(n,cross(u,x));
                    if(r<0||q<0||r+q>dot(n,n))continue;
                    nearest=t;
                    point[j]=a+d*t;
                    normal[j]=norm(n)*(den<0?1.f:-1.f);
                }
                if(nearest>20)throw std::runtime_error("Salvo missed the fist");
            }
        }
    };
    static const Contacts& marks(){
        static const Contacts result;
        return result;
    }
    static V head(int j,float f){
        float delta=f-aim[j].impact;
        // The first two shafts hang in the air for several exposures.
        if(j<2&&delta<0)delta=delta*.197f-2.193f*max(0.f,3982.f-f);
        float t=delta/60.f;
        return marks().point[j]+velocity(j)*t-Y*(4.905f*t*t);
    }
    static void lens(Flight& v,float f){
        float truck=f-2.317f*ease(4002,4007,f)+2.317f*ease(4014,4019,f);
        float drive=ease(3971,4016,truck),slide=ease(4013,4033,truck);
        float roll=.184f-.319f*drive+.257f*slide;
        float shock=0;
        for(int j=0;j<count;j++){
            float delta=f-aim[j].impact;
            if(delta>=0)shock+=expf(-delta*1.14f)*aim[j].weight;
        }
        float kick=.201f*expf(-sq((f-4019.7f)*.891f))+.041f*expf(-sq((f-4024.7f)*1.21f));
        float step=sin(truck*1.731f);
        V jig=V{step,sin(f*1.319f),.163f*sin(f*1.814f)}*(.292f*shock+kick)*(1.f-.697f*ease(4001,4004,f)*(1-ease(4013,4016,f)));
        V eye={3.369f-.931f*drive-1.98f*slide,-1.184f+.676f*drive+.531f*slide,
               9.147f-4.741f*drive-.646f*slide};
        V goal={.317f-.416f*drive+.241f*slide,-.08f+.376f*drive+.103f*slide,0};
        float wave=sin(.357f*(truck-first));
        v.actor.camera(eye+jig,goal+V{-.066f,.071f,.017f}*wave,37.341f+.316f*step,roll-.037f*wave);
        v.cues.wind={drive,slide,shock,roll};
    }
    static void shaft(Scene& s,int j,float f){
        auto mark=aim[j];
        float left=mark.impact-f;
        if(left<0||left>13.7f)return;
        float r=mark.weight*.751f;
        V dir=norm(velocity(j)+Y*(9.81f*left/60.f)),p=head(j,f);
        V across=norm(cross(dir,Y)),up=cross(across,dir);
        V a=p-dir*(2.357f+.87f*rnd(j+31));
        s.crystal(a,p+dir*(left==0?.0047f:0),r,.017f*f,j+49);
        for(int i=0;i<4;i++){
            V offset=turn(across,dir,.417f*f+kPi*.5f*i);
            V root=mix(p,a,.63f);
            s.crystal(root+offset*r*.53f,root+offset*r*1.31f-dir*.847f,r*.37f,.46f*f,j+i);
        }
        V tail=a-dir*3.416f;
        s.loom(tail,a+dir*.271f,up,{{0,.005f,.004f},{.72f,.057f,.041f},{1,.073f,.063f}},
               rgb(white),ICE,7);
        for(int i=0;i<6;i++){
            V offset=turn(across,dir,tau*i/6.f)*r;
            s.slash(p-dir*.47f+offset*.713f,tail+offset*1.317f,.007f+.009f*rnd(j*42+i),rgb(white),LIGHT);
        }
    }
    static void burst(Scene& s,int j,float f){
        float t=(f-aim[j].impact)/60.f;
        if(t<0||t>.38f)return;
        V x=marks().point[j],n=marks().normal[j];
        V lateral=Scene::sideOf(n,Y),tangent=cross(n,lateral);
        int slices=41+int(aim[j].weight*151);
        for(int i=0;i<slices;i++){
            int k=j*1801+i*317;
            float life=.109f+.211f*rnd(k+11);
            if(t>life)continue;
            V d=turn(lateral,n,6.283f*rnd(k+3));
            V thrust=n*(1.93f+6.21f*rnd(k+5))+d*(1.17f+7.931f*rnd(k+33));
            float width=(.019f+.071f*sq(rnd(k+47)))*(1.f-sq(t/life));
            V p=x+n*.089f+d*.061f+thrust*t-Y*4.905f*sq(t);
            V dir=norm(turn(thrust,tangent,t*(7.014f+11.73f*sn(k+88))));
            s.crystal(p-dir*width,p+dir*width*(2.7f+2.06f*sn(k)),width,t*4.98f,k);
        }
    }
    static void steam(Scene& s,int j,float f){
        // Initially the energy is spent shattering the ice. The broad
        // envelope of vapour grows after the cold cores have vaporised.
        float birth=max(float(aim[j].impact),4002.85f+.351f*j+2.57f*sn(j*17+719));
        float age=(f-birth)/60.f;
        if(age<0)return;
        float growth=ease(.041f,.247f,age);
        float rise=ease(.066f,.537f,age);
        auto& h=marks();
        V n=norm(h.normal[j]+Z*1.21f);
        float r=(.39f+.42f*rnd(j*711))*(.233f*ease(0,.112f,age)+.891f*growth);
        r*=1.f-.397f*ease(4017,4030,f);
        if(r<.008f)return;
        V drift={1.117f+1.901f*sn(j+2),.851f+1.311f*rnd(j*317),.419f};
        V center=h.point[j]+n*(r*.679f+.21f*growth)+drift*rise;
        for(int i=0;i<33;i++){
            int k=i*97+1311*j;
            float v=float(i)/33.f,a=2.399f*i+.471f*fabsf(age);
            float c=2*v-1;
            V delta={cos(a)*sqrtf(1-c*c),c,sin(a)*sqrtf(1-c*c)};
            V p=center+delta*r*(.161f+.857f*rnd(k+5));
            float size=r*(.136f+.301f*rnd(k+11));
            s.oval(p,V{.917f,1.11f,.961f}*size,rgb(0xffdea1),STEAM,X,Y,Z,9,6);
        }
    }
    static void build(int frame,float ratio,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=exposure(frame);
        view.aspect=ratio;view.tick=f;
        Scene& s=view.actor;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        lens(view,f);
        core(s);
        for(int i=0;i<61;i++){
            int k=1171*i;
            V side=turn(Y,Z,2.399f*i);
            V root=side*radius*(.731f+.13f*rnd(k))-Z*(3.391f+1.327f*rnd(k+1));
            V end=-Z*(7.314f+5.33f*rnd(k+4))+side*(.649f+1.27f*rnd(k+11));
            s.flameTongue(root,end,cross(side,Z),side,.263f+.229f*rnd(k+13),i*.83f,k,.891f);
        }
        view.emit(mesh,FIST);
        for(int j=0;j<count;j++)shaft(s,j,f);
        view.emit(mesh,SPEAR);
        for(int j=0;j<count;j++)burst(s,j,f);
        view.emit(mesh,ICE_CHIPS);
        for(int j=0;j<count;j++)steam(s,j,f);
        view.emit(mesh,STEAM_HEAD);
        V hot=O,active=O;float total=0;
        for(int j=0;j<count;j++){
            float t=f-aim[j].impact;
            if(t<0)continue;
            hot=marks().point[j];
            float weight=expf(-sq(t*.61f));
            active+=weight*hot;total+=weight;
            if(t>13)continue;
            for(int i=0;i<27;i++){
                int k=97*j+i*213;
                V d=norm(randomVec(k)+marks().normal[j]+Z*.387f);
                V p=hot+d*t*(.051f+.137f*rnd(k+12))-Y*(.00163f*sq(t));
                float w=.004f+.037f*sq(rnd(k+53));
                s.slash(p,p+d*(.077f+.283f*rnd(k+88)),w,rgb(white),LIGHT);
            }
        }
        view.emit(mesh,EMBERS);
        view.cues.centre=view.screen(O);
        view.cues.hand=view.screen(hot);
        view.cues.beak=view.screen(total>.001f?active/total:hot);
        view.cues.clock={f,float(frame),min(1.f,total),ease(4004,4019,f)};
    }
};
