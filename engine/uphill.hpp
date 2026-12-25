#pragma once
#include "breakoff.hpp"

// Keep the runner on the raised floe across the change of scale. The
// camera crosses over the three shafts before the far counterpunch.
struct Uphill {
    enum Material {RIDGE=65,NEEDLE,CORE,FLAKES};
    static constexpr int first=1330,release=1346,impact=1389,stop=1418;
    static float clock(int frame){
        static constexpr float keys[][2]={
            {1330,1330},{1332,1332.573f},{1336,1335.461f},{1342,1342.41f},
            {1346,1346},{1349,1350.231f},{1352,1353.227f},{1356,1354.947f},{1357,1357.27f},
            {1362,1363.113f},{1366,1365.21f},{1368,1368.33f},{1372,1374.039f},
            {1376,1377.141f},{1382,1385.677f},{1386,1387.456f},{1387,1388.178f},
            {1389,1389},{1392,1392.73f},{1396,1394.231f},{1397,1396.218f},
            {1398,1397.113f},{1400,1397.223f},{1402,1399.749f},{1406,1400.237f},{1407,1401.453f},
            {1408,1402.131f},{1409,1402.253f},{1410,1402.417f},{1411,1403.247f},
            {1412,1404.647f},{1416,1404.656f},{1417,1405.331f}};
        for(size_t i=1;i<sizeof(keys)/sizeof(*keys);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return float(frame);
    }
    static constexpr float locked=1329.f;
    static V world(V p){return Breakoff::world(p,locked);}
    static V local(V p){return Breakoff::local(p,locked);}
    static V angle(V d){return turn(d,Z,Breakoff::angle(locked));}
    static float braking(float f){
        return min(f,1346.f)+1.937f*ease(1346,1354,f);
    }
    static V guard(Scene &s,float f){
        float draw=ease(1330,1336,f);
        float drop=ease(1336,1346,f);
        float lean=ease(1330,1343,f);
        float recover=ease(1346,1357,f);
        V root=Breakoff::base(braking(f));
        Scene::Act a;
        a.stride=Breakoff::stride(braking(f));
        a.run=1.f;
        a.punch=.032f+.271f*drop;
        a.crouch=.097f+.227f*lean-.161f*recover;
        a.energy=.497f+.398f*draw-.693f*recover;
        a.lean=.265f-.217f*draw+.291f*drop-.313f*recover;
        a.turn=-.331f+.071f*draw-.013f*drop;
        a.tilt=-.119f*draw-.171f*drop;
        a.look=.261f-.181f*drop;
        a.pitch=-.553f+.311f*drop;
        a.yield=.61f-.419f*drop;
        a.spread=.361f+.627f*drop;
        a.lock=true;
        V hand=V{.517f,1.519f,.352f}+V{-.041f,.089f,.106f}*draw;
        hand=mix(hand,V{1.286f,.721f,.319f},drop);
        hand.x+=.297f*sin(kPi*drop);
        a.target=root+hand-V{.131f,.019f,.117f}*recover-X*(.219f*ease(1346,1352,f));
        s.fighter(false,root,X,a);
        Breakoff::mount(s,locked,true);
        // Follow the outermost fingertip on the articulated hand.
        V palm=s.poses[0].palm[1],finger=palm;
        V d=angle(X);
        for(const auto& v:s.vertices)
            if((v.pigment.w==SKIN||v.pigment.w==ICE)&&len(v.p-palm)<.19f&&dot(v.p-finger,d)>0)
                finger=v.p;
        return finger;
    }
    static V muzzle(){
        static const V palm=[](){
            Scene s;
            s.begin(release,60,1902,1080,false);
            return guard(s,release);
        }();
        return palm;
    }
    static V anvil(){return world(V{Breakoff::span-.071f,.753f,.613f});}
    static float arrival(int j){return impact+(j?1.417f:0.f);}
    static V endpoint(int j){
        if(!j)return anvil();
        return anvil()+angle(V{.123f,j==1?.071f:-.073f,j==1?.396f:-.391f});
    }
    static V tip(int j,float f){
        float span=arrival(j)-release;
        float u=ramp(release,arrival(j),f);
        V p=Plunge::arc(muzzle(),endpoint(j),span,u);
        if(j)p+=Z*((j==1?.231f:-.231f)*4.f*u*(1.f-u));
        return p;
    }
    static V velocity(int j,float f){
        float end=arrival(j);
        float dt=(end-release)/60.f;
        float u=ramp(release,end,f);
        V slope=(endpoint(j)-muzzle())/dt+Y*(9.81f*dt*(.5f-u));
        if(j)slope+=Z*((j==1?.231f:-.231f)*4.f*(1.f-2.f*u)/dt);
        return slope;
    }
    static V fist(float f){
        V offset=V{2.734f,.633f,-.093f}*(1.f-ease(1367,impact,f));
        offset+=V{-.487f,.036f,.164f}*ease(1394,1406,f);
        return anvil()+angle(offset);
    }
    static void assailant(Scene &s,float f){
        Scene::Act a;
        V p=local(fist(f));
        float punch=ease(1378,1389,f);
        float drive=ease(1390,1406,f);
        V root=p+V{1.381f+.17f*drive,-1.237f,-.173f};
        a.punch=.547f+.295f*punch;
        a.lean=.113f+.247f*punch;
        a.energy=.617f+.271f*punch;
        a.turn=.316f-.716f*punch;
        a.crouch=.211f;
        a.tilt=.143f;
        a.run=.276f;
        a.stride=1.119f+f*.0061f;
        a.lock=true;
        a.target=p+V{.271f,.071f,0};
        s.fighter(true,root,norm(-X-.071f*Y+.137f*Z),a);
        Breakoff::mount(s,locked);
        s.transformPose(true,[](V q){return world(q);});
    }
    static void lava(Scene &s,float f){
        V p=fist(f);
        V d=angle(-X);
        float grow=ease(1378,1392,f);
        float drive=ease(1393,1406,f);
        float w=.079f+.16f*grow+.071f*drive;
        s.moltenFist(p,d,Y,w,.387f+.299f*drive,.97f,148,false);
        V lead=p-d*10.f;
        for(const auto& v:s.vertices)
            if(v.pigment.w==LAVA&&dot(v.p-lead,d)>0)lead=v.p;
        for(auto& v:s.vertices)v.p+=p-lead;
        for(int i=0;i<26;i++){
            float a=tau*i/26.f+f*.016f;
            V ray=turn(Z,d,a);
            V rim=p+ray*w*.66f-d*(.521f*w);
            V wind=(-d*(.911f+.574f*rnd(i*79))+ray*.73f)*w;
            s.flameTongue(rim,wind,cross(d,ray),ray,w*.264f,f*.17f+i,i,.919f);
        }
    }
    static void plate(Scene &s,float f){
        // Same top grid and trailing edge as the long shot. The running
        // lane stays flat even when seen at grazing incidence.
        V prev[89]{};
        for(int i=0;i<=32;i++){
            V near=O,side=O;
            for(int j=0;j<=88;j++){
                V p=Breakoff::top(j/88.f,i/32.f);
                if(i&&j)s.quad(side,near,p,prev[j],rgb(white),SURFACE);
                if(i&&j==88)Breakoff::lip(s,p,prev[j]);
                if(j&&i==32)Breakoff::lip(s,near,p);
                side=prev[j];prev[j]=near=p;
            }
        }
        for(int j=0;j<143;j++){
            int n=913+j*119;
            V p=Breakoff::top(.463f+.536f*rnd(n),.171f*rnd(n+1))-.176f*Y;
            V d={.371f*sn(n+3),.41f+.597f*rnd(n+2),.44f*sn(n+4)};
            s.crystal(p,p+d,.217f+.341f*rnd(n+5),.317f*j,n);
        }
        V shadow=Breakoff::base(braking(f))+V{-.067f,.011f,.139f};
        s.oval(shadow,V{.614f,.009f,.211f},rgb(ink),PEN,X,Y,Z,12,4);
        for(int j=0;j<3;j++){
            if(f<release||f>arrival(j)+3)continue;
            V p=local(tip(j,f));
            float w=ease(1346,1357,f)*(1.f-ease(1387,1392,f));
            if(w<.04f)continue;
            V centre={p.x-.849f*w,.01f,p.z+.217f};
            s.oval(centre,V{.766f*w,.006f,.041f*w},rgb(navy),ASH,X,Y,Z,13,4);
        }
        Breakoff::mount(s,locked);
    }
    static void shafts(Scene& s,float f,V hand){
        if(f<release){
            float k=ease(1329,1336,f)*(.3f+.7f*(1.f-ease(1340,1346,f)));
            for(int j=0;j<23;j++){
                float a=j*2.4f;
                float r=(.081f+.173f*rnd(53*j))*k;
                V q=hand+angle(Y*cos(a)+X*sin(a)+.39f*sn(13*j)*Z)*r;
                s.crystal(hand,q,.033f*k,a,181+j);
            }
            return;
        }
        for(int j=0;j<3;j++){
            float dt=f-arrival(j);
            V p=tip(j,f),d=norm(velocity(j,f));
            float w=(.124f+.644f*ease(1346,1356,f))*(j?.796f:1.f);
            w*=.94f+.23f*ease(1359,1372,f);
            w=min(w,max(.014f,len(p-muzzle())*.214f));
            w*=1.f-ease(0,4.17f,dt);
            if(w<.011f)continue;
            Plunge::shaft(s,p,d,w,j);
            // The leading point belongs to the actual mesh. It meets the
            // extreme vertex of the incoming basalt fist.
            V v=p-d*min(.136f,w*1.39f);
            s.tri(p,v+Z*min(.013f,.129f*w),v-Z*min(.013f,.129f*w),rgb(white),ICE);
            V wing=norm(cross(d,Z));
            for(int i=0;i<7;i++){
                float z=2.39f*i+.141f*f;
                V a=turn(wing,d,z);
                V root=p-d*(w*(1.327f+.413f*rnd(i*3+1)))+a*(w*.143f);
                V end=root-d*w*(.61f+1.141f*rnd(i*71+j*137))+a*.119f;
                s.tube(root,end,.019f*w,0,rgb(white),FOAM,4);
            }
        }
    }
    static void chips(Scene &s,float f,V hand){
        for(int j=0;j<89;j++){
            int n=367+j*313;
            float t=(f-impact-2.41f*rnd(n))/60.f;
            V root=fist(f);
            float force=1.f;
            if(f<1382){
                t=(f-release-1.37f*sn(n))/60.f;
                root=muzzle();
                force=.619f;
            }
            if(t<0||t>.347f)continue;
            float a=tau*rnd(n+2);
            V ray=angle(Y*cos(a)+Z*sin(a));
            V p=root+ray*(t*(3.471f+6.13f*rnd(n+3))*force)+angle(X)*(t*sn(n+4)*3.137f)
                -Y*(4.905f*t*t);
            float w=.011f+.036f*rnd(n+5);
            V d=norm(ray+.623f*randomVec(n+7));
            s.crystal(p,p+d*w*3.11f,w,.133f*j+2.63f*t,n);
        }
        if(f>=release)return;
        for(int j=0;j<25;j++){
            int k=1971+j*317;
            float u=frac(rnd(k)+.074f*f);
            V p=hand+randomVec(k+3)*.21f-angle(X)*(.81f*u);
            s.tube(p,p+angle(X)*.094f,.012f*(1-u),0,rgb(white),LIGHT,4);
        }
    }
    static void camera(Flight& view,float f,V hand){
        auto& s=view.actor;
        auto &p=s.poses[0];
        float draw=ease(1333,1342,f);
        float send=ease(1343,1353,f);
        float over=ease(1343,1358,f);
        float around=ease(1364,1381,f);
        float punch=ease(1376,1388,f);
        float crash=ease(1395,1405,f);
        float roll=ease(1337,1346,f);
        V shot=mix(p.hip,p.head,.681f);
        V focus=mix(shot,hand,.087f+.41f*roll);
        focus=mix(focus,tip(0,f),send);
        focus=mix(focus,fist(f),punch*.13f+crash*.374f);
        V eye=V{1.376f,.13f,2.057f}+V{-.179f,.019f,.216f}*draw;
        eye=mix(eye,V{.173f,1.713f,.843f},over);
        eye+=V{-.471f,.47f,-.027f}*around;
        eye+=V{.233f,-.417f,1.436f}*punch;
        eye+=V{.171f,-.174f,-.247f}*crash;
        float x=.307f+.021f*draw+.047f*roll+.338f*send-.037f*around-.067f*punch-.087f*crash;
        float y=.491f+.042f*draw+.029f*roll-.087f*send+.037f*around-.063f*punch+.051f*crash;
        float bank=.689f-.119f*roll-.531f*over+.187f*around-.106f*punch;
        float fov=42.11f+2.817f*send-3.113f*around+.491f*punch;
        // Use the projection of the slope as the horizontal reference.
        // A world-up lens flips when it crosses the ridge normal.
        V axis=angle(X);
        V look=norm(-angle(eye));
        V right=norm(cross(look,Y));
        V level=norm(axis-look*dot(axis,look));
        float zero=atan2f(dot(cross(right,level),look),dot(right,level));
        Plunge::frameAt(view,focus+angle(eye),focus,x,y,fov,bank+zero);
    }
    static void build(int frame,float ratio,Flight &view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        auto& s=view.actor;
        float f=clock(frame);
        view.tick=f;view.aspect=ratio;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        V hand=guard(s,f);
        camera(view,f,hand);
        view.emit(mesh,0);
        if(f>=1357){
            assailant(s,f);view.emit(mesh,0);
            lava(s,f);view.emit(mesh,CORE);
        }
        plate(s,f);view.emit(mesh,RIDGE);
        shafts(s,f,hand);view.emit(mesh,NEEDLE);
        chips(s,f,hand);view.emit(mesh,FLAKES);
        view.tip=tip(0,f);view.fist=fist(f);
        view.cues={view.screen(hand),view.screen(view.tip),view.screen(view.fist),
                   {f,ease(1341,1356,f),ease(1386,1394,f),ease(1391,1406,f)},vec(s.eye,s.view.eye.w)};
    }
};
