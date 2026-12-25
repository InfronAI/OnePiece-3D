#pragma once
#include "flight.hpp"

// After the fists meet, pull the camera over the two halves of the reef.
// One steep ice fin shows the direction of the blast. The three pressure
// fronts reach holes in the shelf at different times. Droplets are free
// particles once released, even as the next fountain starts underneath.
struct Breakline {
    static constexpr int first=2501,stop=2585;
    enum Material {RIDGE=28,CRATER,FOAM_HEAD,SMOKE};
    static float exposure(int frame){
        if(frame<2512)return frame;
        static constexpr float timing[][2]={
            {2512,2512},{2516,2516.71f},{2520,2520.97f},{2522,2521.66f},
            {2524,2524.06f},{2525,2525.74f},{2526,2526.17f},{2528,2528.57f},
            {2532,2532.63f},{2533,2532.94f},{2535,2535.16f},{2542,2542.53f},
            {2543,2542.81f},{2545,2545.22f},{2552,2552.8f},{2553,2553.04f},
            {2555,2555.28f},{2562,2562.57f},{2563,2562.85f},{2565,2565.28f},
            {2572,2572.76f},{2573,2572.97f},{2575,2575.88f},{2582,2582.28f},
            {2583,2583.46f},{2584,2584.93f}};
        for(size_t i=1;i<sizeof(timing)/sizeof(timing[0]);i++){
            auto a=timing[i-1],b=timing[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return float(frame);
    }
    static float seam(float z){
        return 2.817f-.137f*z+.0117f*sq(z)+1.133f*sin(.617f*z)+1.328f*sin(1.71f*z);
    }
    static float bank(float z){
        return -13.84f-.091f*z+.0117f*z*z+1.124f*sin(.57f*z)+1.173f*cos(1.816f*z);
    }
    static void coast(Scene& s,bool fire){
        constexpr int rows=88,across=44;
        V old[across+1]{};
        for(int i=0;i<=rows;i++){
            float z=29.1f-i*1.105f;
            V left=O,back=O;
            for(int j=0;j<=across;j++){
                int k=2971*i+89*j;
                float u=j/float(across);
                float q=z+sn(k)*.419f*sin(kPi*u);
                float a=mix(seam(q),seam(q*.231f+7.69f),ease(10,13,q));
                float wet=mix(bank(q),-12.142f+.018f*q*q,ease(9.f,18.f,q));
                float x=fire?a+u*76.91f:mix(wet,a,u);
                x+=(fire?.71f:.132f)*sn(k+71)*sin(u*kPi);
                float d=fire?ease(0,18,x-a):ease(0,4,x-bank(q));
                float roughness=fire?.424f:.12f;
                float y=.051f+.18f*d+(fire?.147f+.173f*d:.012f)+roughness*d*sn(k+81);
                if(fire&&j==0)y=-.16f;
                if(!fire&&j==0)y=-.24f;
                if(q<-45.f)y-=ease(45.f,59.f,-q)*3.f;
                if(!fire&&q>9.f)y-=ease(9.f,21.f,q+sin(x*.821f)*1.7f+sn(k)*.94f)*.969f;
                V p={x,y,q};
                if(i&&j)s.quad(left,back,old[j],p,rgb(white),fire?BASALT:SURFACE);
                if(i)back=old[j];
                old[j]=left=p;
            }
        }
        if(!fire){
            for(int j=0;j<28;j++){
                int seed=227+j*71;
                float u=j/27.f;
                V a={-.87f-u*17.81f,-1.38f,2.1f-.762f*u+.341f*sn(seed)};
                float h=1.783f+u*3.971f+.171f*sn(seed+23);
                s.crag(a,V{-.416f-.759f*u,h,-.37f},X,Z,.711f,.747f,false,seed);
            }
        }
        if(!fire){
            for(int j=0;j<47;j++){
                int k=261*j+511;
                V p={-3.917f+6.183f*sn(k),-.63f,14.317f+3.17f*sn(k+1)};
                float w=.378f+.451f*rnd(k+7);
                s.crag(p,Y*(.674f+.157f*rnd(k+2)),X,Z,w,w*.939f,false,k);
            }
        }
        for(int j=0;j<96;j++){
            int seed=443+j*181;
            float z=21.3f-74.f*rnd(seed);
            float d=fire?1.58f+33.17f*rnd(seed+1):.09f+2.313f*sn(seed+1);
            V a={(fire?seam(z):bank(z))+d,-.382f,z};
            float size=fire?1.33f+.761f*rnd(seed+2):.379f+.439f*rnd(seed+3);
            float h=fire?1.437f+1.313f*rnd(seed+3):.431f+.611f*rnd(seed+2);
            s.crag(a,Y*h-X*.37f*size,X,Z,size,size*1.277f,fire,seed);
        }
    }
    static V direction(int arm){
        return norm(arm==0?V{-.109f,0,1}:arm==1?V{.136f,0,-1}:V{-1,0,.273f});
    }
    static float delay(int arm,float metres){
        return 2522.7f+(arm==2?.317f:.0f)+metres*(arm==1?.276f:arm==2?.418f:.291f);
    }
    static V origin(int arm,float d){
        V a=direction(arm);
        return a*d+cross(a,Y)*(.346f*sin(.41f*d))-.174f*Y;
    }
    static V drop(V p,V v,float t){return p+v*t-Y*(4.905f*sq(t));}
    static void fountains(Scene &s,float f){
        for(int arm=0;arm<3;arm++){
            V line=direction(arm),side=cross(line,Y);
            for(int i=0;i<(arm==0?26:arm==1?47:34);i++){
                int seed=419+arm*941+i*51;
                float d=1.16f*i+.129f*sn(seed)*min(i,1);
                V root=origin(arm,d);
                float age=(f-delay(arm,d))/60.f;
                if(age<=0.f)continue;
                float charge=ease(0,.124f,age);
                float speed=(arm==0?5.976f:10.34f)+3.43f*rnd(seed+3);
                float u=min(.711f,age+.119f*charge);
                float h=(.529f*charge+speed*u-4.905f*sq(u))*(.63f+.37f*ease(0,7,d));
                float breadth=(.179f+.372f*charge+(arm==0?.794f:1.639f)*ease(.012f,.53f,age))*(.849f+.408f*rnd(seed+8));
                V sweep=(side*(.361f*sn(seed+11))+line*(.211f+.671f*rnd(seed+9)))*h;
                V back[13]{};
                for(int j=0;j<=8;j++){
                    float v=j/8.f;
                    V mid=root+Y*h*v+sweep*sq(v);
                    float radius=breadth*(.837f+.917f*v)*(1.-.913f*ease(.72f,1,v));
                    V last=O,old=O;
                    for(int a=0;a<=12;a++){
                        float angle=(a%12)*tau/12+.541f*v;
                        int noise=seed+31*j+(a%12)*277;
                        V radial=side*cos(angle)+line*sin(angle);
                        V p=mid+radial*(radius*(1.f+.413f*sn(noise)))+Y*(.116f*h*v*sn(noise+21));
                        if(j&&a)s.quad(last,old,back[a],p,rgb(white),FOAM);
                        if(j)old=back[a];
                        last=back[a]=p;
                    }
                }
                for(int j=0;j<17;j++){
                    int k=seed+913*j;
                    float t=age-rnd(k+53)*.453f;
                    if(t<0)continue;
                    V velocity=Y*speed*(.914f+.357f*rnd(k+13))+side*sn(k+9)*5.76f+line*2.43f;
                    V p=drop(root,velocity,t);
                    V up=norm(velocity-Y*9.81f*t);
                    if(p.y>0)s.crystal(p,p+up*(.073f+.316f*rnd(k)),.076f+.157f*rnd(k+1),j,k);
                }
            }
        }
    }
    // A narrow band of ice under compression rises before the spray.
    // The edge of each shard is rigid. Its outer hinge follows the seabed.
    static float fracture(int arm,float d,float f){
        return ease(2523.f,2525.81f,f-.103f*d-.49f*arm);
    }
    static void heave(Scene &s,float f){
        if(f<=2523.f)return;
        for(int arm=0;arm<3;arm++){
            V line=direction(arm),side=cross(line,Y);
            for(int j=0;j<(arm==0?29:arm==1?52:16);j++){
                int seed=1473+167*arm+71*j;
                float d=j*.837f;
                float pressure=fracture(arm,d,f);
                if(pressure<=.0001f)continue;
                float axis=arm==0?.233f:.624f;
                float h=axis+.944f*rnd(seed+9);
                float retreat=ease(2529,2556,f-d*.39f);
                V root=origin(arm,d);
                for(int sign:{-1,1}){
                    V offset=side*float(sign);
                    float bend=(.47f+.37f*rnd(seed+2))*pressure;
                    V origin=root+offset*(.218f+.321f*retreat)-Y*(1.29f-.847f*pressure);
                    V edge=origin+(Y*cos(bend)+offset*sin(bend))*h*(1.47f-.267f*retreat);
                    s.crag(origin,edge-origin,line,offset,.53f,.329f+.157f*rnd(seed),false,seed);
                }
            }
        }
    }
    static void smoke(Scene& s,float f){
        for(int i=0;i<4;i++){
            V root={22.71f+5.497f*i+sn(i+71),.73f,-41.68f+4.627f*i+sn(i+9)};
            for(int j=0;j<31;j++){
                int seed=481*i+296*j;
                float t=.591f*j;
                float a=.718f*t-.011f*(f-first)+2.61f*i;
                float rule=.51f+.021f*t;
                V p=root+V{(.327f+.081f*i)*t+rule*sin(a),t,.257f*t+sin(a*.72f)};
                float r=.318f+.021f*t+.147f*sn(seed);
                s.oval(p,V{r,1.297f*r,.918f*r},rgb(white),ASH,X,Y,Z,8,4);
                V drift=V{sn(seed+3),sn(seed+9),sn(seed+31)}*(.181f+.067f*t);
                s.oval(p+drift,V{r,.813f*r,r}*.69f,rgb(white),ASH,X,Y,Z,7,4);
            }
        }
    }
    static void build(int frame,float ratio,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        auto& s=view.actor;
        float f=exposure(frame);
        view.aspect=ratio;view.tick=f;
        s.begin(frame,60,1902,1080,false);s.t=f/60;
        float zoom=ease(2504.5f,2513.4f,f);
        float widen=ease(2502,2522,f);
        float lift=ease(2502,2515,f);
        float distance=4.197f+28.813f*zoom+7.417f*widen+2.429f*ease(2515,2583,f);
        float angle=.143f+.161f*lift-.011f*ease(2524,2583,f);
        float focal=58.71f+1.21f*lift;
        V aim=V{.09f,.433f+.1f*widen,0};
        V eye=aim+distance*V{0,sin(angle),cos(angle)};
        float shake=ease(2523,2527,f)*(1-ease(2531,2544,f));
        V offset={.146f*sin((f-first)*4.1f),.286f*cos((f-first)*2.317f),0};
        eye+=offset*shake;aim+=offset*shake;
        s.camera(eye,aim,focal);
        coast(s,false);heave(s,f);view.emit(mesh,RIDGE);
        coast(s,true);view.emit(mesh,CRATER);
        smoke(s,f);view.emit(mesh,SMOKE);
        fountains(s,f);view.emit(mesh,FOAM_HEAD);
        view.cues={view.screen(origin(1,47)),view.screen(V{0,.516f,0}),view.screen(V{-15,2.37f,1.67f}),
                   {f,float(frame),angle,zoom},vec(eye,s.view.eye.w)};
    }
};
