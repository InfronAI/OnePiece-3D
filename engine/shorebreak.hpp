#pragma once
#include "downpour.hpp"

// The splash and the dive share a shoreline and a lens path through the
// breakers. The first four volcanic projectiles arrive from Downpour.
struct Shorebreak {
    enum Material {WATER=49,SALT,CINDER,BUBBLE,SEAM};
    static constexpr int first=940,plunge=1018,stop=1068;
    static float clock(int frame){
        if(frame>=943&&frame<949){
            const float foot[]={942.717f,943.381f,944.337f,945.32f,946.953f,948.087f};
            return foot[frame-943];
        }
        if(frame==952)return 952.176f;
        if(frame==954)return 953.931f;
        if(frame>=958&&frame<=961)return 957.44f+(frame-958)*1.089f;
        if(frame<962)return float(frame);
        static constexpr float key[][2]={
            {962,962.671f},{964,963.64f},{966,964.883f},{967,966.749f},{972,973.19f},{976,975.73f},
            {978,978},{982,982.331f},{983,982.773f},{985,985},{986,985.716f},{992,992.47f},{993,993},
            {996,995.19f},{997,997.64f},{1000,999.81f},{1002,1003.36f},
            {1006,1004.17f},{1007,1007.11f},{1008,1008.43f},{1011,1010.35f},
            {1012,1013.47f},{1016,1014.15f},{1017,1015.63f},{1018,1018},
            {1021,1020.52f},{1022,1022.48f},{1026,1026.217f},{1027,1027.681f},
            {1030,1030},{1032,1032.71f},{1036,1033.69f},{1037,1037.22f},
            {1042,1042.47f},{1046,1043.54f},{1047,1046.77f},{1051,1050.61f},
            {1052,1052.47f},{1056,1055.47f},{1057,1057.58f},{1062,1063.47f},
            {1066,1065.62f},{1067,1067}};
        for(size_t i=1;i<sizeof(key)/sizeof(*key);i++){
            auto a=key[i-1],b=key[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return float(frame);
    }
    static V origin(){return Downpour::bay();}
    static V away(){return norm(-X+.046f*Z);}
    static float stride(float f){return 1.f+(f-942.f)/14.f;}
    static V run(float f){
        return origin()+V{.54f,Counterturn::soleLevel-.102f,-.78f}+away()*(2.28f*(stride(f)-1.f));
    }
    static float loft(float f){
        float u=ramp(953,968,f),v=ramp(974,987,f);
        return .651f*4*u*(1-u)+.493f*4*v*(1-v);
    }
    static V course(float f){
        if(f<=953)return run(f);
        float pivot=ease(957,974,f);
        float dodge=ease(968,986,f);
        V base=run(953);
        float x=-.142f*(min(f,960.f)-953.f)+.793f*pivot+2.946f*dodge;
        x-=1.727f*ease(985,1002,f)+.319f*ease(1002,1019,f);
        return base+V{x,loft(f),-.361f*pivot+.426f*dodge+.34f*ease(984,1007,f)};
    }
    static void guard(Scene &s,float f){
        float swivel=ease(961,976,f),recover=ease(981,998,f);
        float hurt=ease(954,960,f)*(1-ease(960,970,f));
        float crouch=ease(984,997,f);
        float dive=ease(1006,1031,f);
        float angle=.046f+2.819f*swivel-1.547f*recover+1.326f*dive;
        V d=norm(-X*cos(angle)+Z*sin(angle));
        V base=course(f);
        Scene::Act a;
        a.run=1.f-ease(980,995,f);
        a.stride=stride(f)-.198f*hurt-.216f*ease(962,971,f);
        a.punch=.073f+.362f*recover-.246f*dive;
        a.yield=.261f*hurt+.537f*ease(976,982,f)*(1-crouch);
        a.turn=.247f*hurt-.317f*crouch+.397f*dive;
        a.lean=-.661f*hurt+.633f*crouch-.281f*dive;
        a.look=-.623f*hurt+.327f*crouch;
        a.tilt=.367f*hurt-.233f*crouch;
        a.energy=.24f+.637f*ease(1041,1056,f);
        a.crouch=.136f+.831f*crouch;
        a.spread=.972f*crouch;
        if(f>=995){
            a.footLock=a.brace=a.lock=true;
            float fold=ease(1015,1033,f);
            a.toe=base+V{-.559f,.102f+.487f*fold,.319f};
            a.support=base+V{.496f,.102f+.243f*fold,-.149f};
            a.target=base+V{-.491f,-.254f,.657f}+V{.821f,.464f,.023f}*dive+
                     V{.356f,-.253f,.037f}*ease(1040,1053,f);
        }
        s.fighter(false,base,d,a);
        if(f>1006){
            // Rotate the whole skeleton and coat about the hips on entry.
            V pivot=s.poses[0].hip;
            float bank=-.843f*dive+-.181f*ease(1042,1058,f);
            V shift=V{.394f,-2.219f,.387f}*ease(1013,1032,f)+
                    V{.691f,-.437f,.643f}*ease(1032,1068,f);
            auto warp=[&](V p){return pivot+shift+turn(p-pivot,Z,bank);};
            for(auto& v:s.vertices){
                v.p=warp(v.p);v.n=turn(v.n,Z,bank);
            }
            s.transformPose(false,warp);
        }
    }
    static void camera(Flight& view,float f){
        Scene& s=view.actor;
        auto &p=s.poses[0];
        float wide=ease(943,956,f);
        float after=ease(957,972,f),swing=ease(971,983,f);
        float crash=ease(983,995,f),steep=ease(994,1013,f);
        float dip=ease(1018,1031,f);
        V shoe=run(942)+away()*.428f+Y*.136f-Z*.114f;
        V eye=shoe+V{.257f,.097f,1.243f};
        eye=mix(eye,origin()+V{.251f,.511f,4.147f},wide);
        eye+=V{-2.711f,.167f,.271f}*after+V{2.137f,.067f,.113f}*swing;
        eye+=V{-.846f,.197f,.307f}*crash+V{.389f,-.117f,-1.393f}*steep;
        float focus=ease(943,952,f);
        V aim=mix(shoe,origin()+V{.029f,.487f,-.68f},focus);
        aim+=V{-.224f,.571f,.681f}*ease(949,957,f);
        aim+=V{-.279f,-.035f,.018f}*after+V{.976f,-.028f,0}*swing;
        aim+=V{-.893f,.117f,0}*crash+V{.141f,-.009f,0}*steep;
        float roll=.042f*sn(81)*(1.f-wide)+.047f*sin(f*.391f)*wide;
        float dist=.117f*expf(-.27f*fabsf(f-956))+.096f*expf(-.21f*fabsf(f-979));
        eye+=V{sin(f*2.113f),cos(f*1.967f),sin(f*.583f)}*dist;
        float push=ease(1041,1056,f);
        V palm=p.palm[1],focusPoint=mix(p.hip,p.head,.319f);
        V tank=mix(focusPoint,palm,.121f+.087f*push);
        V below=tank+V{1.127f,-.086f,1.617f}+V{-.847f,.157f,-.137f}*push;
        eye=mix(eye,below,dip);
        aim=mix(aim,tank+V{.137f-.147f*push,-.143f-.134f*push,0},dip);
        float jolt=ease(1055.78f,1058.28f,f);
        float twist=.113f*ease(1042,1050,f)-.082f*ease(1059,1063,f);
        eye+=V{.06f,.073f,-.026f}*jolt;
        s.camera(eye,aim,40.63f+4.017f*wide+4.61f*dip+1.071f*jolt,
                 roll+.133f*dip+twist-.136f*jolt);
    }
    static V sea(float x,float z,float f){
        float a=(f-first)/60.f;
        float wind=.057f*sin(6.57f*z-4.236f*a-.837f*x)+.036f*sin(x*3.137f-z*4.527f-7.614f*a);
        float height=wind*ease(1.627f,2.44f,fabsf(z));
        height+=.042f*wind*sin(x*8.213f+z*4.136f-9.f*a);
        if(fabsf(z)<1.58f)height=0;
        // A lower train of broken swells passes the camera just before
        // it submerges. The lane of the first two strides stays level.
        float crest=2.017f+(f-1017.f)*.174f+.217f*cos(2.269f*x);
        float swell=expf(-1.812f*sq(z-crest));
        height+=(.516f+.119f*sin(x*3.61f+z)+wind)*swell*ease(1001,1015,f);
        return origin()+V{x,height,z};
    }
    static void ocean(Scene &s,float f){
        constexpr int across=104;
        V prior[across+1]{};
        for(int i=0;i<=64;i++){
            float z=-6.f+.183f*i;
            V last=O,above=O;
            for(int j=0;j<=across;j++){
                V p=sea(.18f*(j-across/2),z,f);
                if(i&&j)s.quad(above,last,p,prior[j],rgb(white),SURFACE);
                if(i)above=prior[j];
                last=prior[j]=p;
            }
        }
    }
    static V breaker(float x,float k,float f){
        float a=(f-940.f)/60.f;
        float grow=ease(974,1014,f);
        float height=.49f+3.724f*grow;
        float chop=.131f*sin(6.17f*x-3.71f*a)+.091f*cos(11.71f*x+7.4f*a)+.047f*sin(19.21f*x+4.35f*a);
        float h=height*(1.f-.397f*ease(-5.f,3.137f,x))+.146f*sin(x*2.117f+a);
        float y=h*(k-.079f)+chop*k;
        float z=-5.1f+1.754f*grow+.672f*sq(k)+1.21f*sq(sq(k))-.329f*sin(x+.617f*a);
        z+=.124f*sin(3.7f*k+2.147f*x-5.271f*a)+chop*.372f;
        return origin()+V{x,y,z};
    }
    static void breakers(Scene &s,float f){
        constexpr int count=166;
        V prior[count+1]{};
        for(int i=0;i<=20;i++){
            V last=O,before=O;
            for(int j=0;j<=count;j++){
                float x=(j-count/2)*.113f;
                V p=breaker(x,i/20.f,f);
                if(i&&j)s.quad(before,prior[j],p,last,rgb(white),i>=19?FOAM:WAVE);
                before=prior[j];
                prior[j]=last=p;
            }
        }
        float high=ease(980,1012,f);
        for(int j=0;j<315;j++){
            int n=7673+j*123;
            float x=(j-157)*.047f;
            V crest=breaker(x,.917f+.081f*rnd(n),f);
            V lift=Y*(.131f+.33f*rnd(n+1))+Z*(.147f+.234f*rnd(n+2))+X*.108f*sn(n+3);
            float r=.067f+.147f*rnd(n+7);
            float time=frac(f*.074f+rnd(n+12));
            float size=r*(.27f+high*.72f);
            V p=crest+lift*time-Y*(sq(time)*.47f);
            V toward=norm(lift-Y*.617f*time);
            V edge=norm(cross(toward,X));
            V side=cross(edge,toward);
            s.oval(p,V{size,.713f*size,1.3f*size},rgb(white),FOAM,side,edge,toward,6,3);
            s.tube(p-side*.111f,p+toward*(1.92f*size),size*.745f,.003f,rgb(white),FOAM,6);
            if(j%2){
                V q=crest+1.822f*lift*time-.58f*Y*sq(time);
                float w=.041f*(.326f+sin(kPi*time));
                s.oval(q,V{w,w,w},rgb(white),FOAM,X,Y,Z,4,3);
            }
        }
    }
    static V comet(Scene &s,int j,float f){
        float impact=Downpour::impact(j);
        V p=Downpour::position(j,f);
        float age=f-impact;
        if(age< -9.3f||age>14.f)return p;
        float collapse=j==0?ease(4,16,age):ease(4,13,age);
        float radius=Downpour::radius(j,f)*(j==0?1.f:.813f)*(1.f-.896f*collapse);
        V dir=norm(Downpour::velocity(j,f));
        float depth=max(0.f,-p.y);
        p+=Y*(.544f-.517f*collapse)*depth;
        size_t begin=s.vertices.size();
        s.moltenFist(p,dir,Z,radius,1.849f-1.571f*collapse,1.f,951+31*j,false);
        V tip=Y*1.e6f;
        for(size_t i=begin;i<s.vertices.size();i++)
            if(s.vertices[i].pigment.w==LAVA&&s.vertices[i].p.y<tip.y)tip=s.vertices[i].p;
        // Align the foremost basalt vertex, including its horizontal
        // offset. All spray and reflected light refer to this same point.
        for(size_t i=begin;i<s.vertices.size();i++)s.vertices[i].p+=p-tip;
        V side=Scene::sideOf(dir,X),up=cross(dir,side);
        for(int i=0;i<28;i++){
            int n=607*i+31*j;
            float phi=i*tau/28.f+.137f*sin(f*.112f+i);
            V ray=side*cos(phi)+up*sin(phi);
            V rim=p+(p-tip)-dir*(1.094f*radius)+ray*(radius*(.643f+.227f*rnd(n+3)));
            V wind=(-dir*(2.913f+2.837f*rnd(n))+.347f*ray)*(1-.874f*collapse);
            s.flameTongue(rim,wind,cross(dir,ray),ray,.367f*radius,f*.094f+i,n,.97f);
        }
        return p;
    }
    static void jet(Scene& s,V at,float age,int id,bool boiling){
        float t=age/60.f;
        if(t<0||age>(boiling?19.f:13.f))return;
        float force=boiling?1.f:.391f;
        for(int i=0;i<(boiling?116:54);i++){
            int seed=931*id+i*17;
            float phi=tau*rnd(seed);
            V ray=X*cos(phi)+Z*sin(phi);
            float d=t-.071f*rnd(seed+3);
            if(d<0)continue;
            V v=(Y*(1.47f+4.716f*rnd(seed+1))+ray*(3.31f+4.111f*rnd(seed+4)))*force;
            V p=at+ray*(boiling?.681f:.037f)+d*v-Y*(10.715f*d*d);
            V slope=norm(v-Y*21.43f*d);
            float w=(.009f+.057f*rnd(seed+2))*force*(1-ease(.136f,.31f,d));
            if(w<.002f||p.y<.009f)continue;
            s.tube(p-slope*(w*2.51f),p+slope*w,w*.27f,w*.634f,rgb(white),FOAM,5);
            if(i%3==2)
                s.tube(p+slope*w,p+slope*4.11f*w,w*.837f,0,rgb(white),FOAM,5);
            if(i%2==0&&boiling){
                V start=at+ray*(.38f+2.147f*d);
                V c=p-Y*min(.283f,p.y*.4f);
                s.brush(start,mix(start,c,.673f)-Y*.149f,c,w*.519f,rgb(white),STEAM,5,.271f);
            }
        }
    }
    static void depth(Scene& s,float f,V centre){
        for(int j=0;j<178;j++){
            int seed=4971+j*197;
            float t=frac((f-1018.f)*(.019f+.013f*rnd(seed))+rnd(seed+1));
            float w=(.007f+.016f*rnd(seed+2))*(.47f+.717f*sin(kPi*t));
            V p=centre+V{sn(seed+3)*1.817f+.067f*sin(t*11+j),t*2.717f-1.137f,sn(seed+4)*.91f};
            s.oval(p,V{w,w*1.077f,w},rgb(white),GLASS,X,Y,Z,8,5);
        }
    }
    static void freeze(Scene& s,float f,V p){
        if(f<1042)return;
        V along=norm(X+.231f*Y-.187f*Z);
        float reach=ease(1042,1061,f);
        for(int i=0;i<111;i++){
            int k=9721+i*59;
            float x=sn(k)*2.133f;
            if(x<0)x*=.426f;
            float a=ease(fabsf(x)*.34f,.367f+fabsf(x)*.34f,reach);
            if(a<.019f)continue;
            V q=p+along*x+V{.041f*sn(k+1),.046f*sn(k+2),.137f*sn(k+3)};
            float w=(.037f+.066f*rnd(k+4))*a;
            V n=norm(Y*.54f+Z*sn(k+6)*.721f+along*(x<0?-.93f:1.12f));
            s.crystal(q-Y*w,q+n*w*(1.39f+1.68f*rnd(k+7)),w*.71f,.13f*i,k);
        }
    }
    static void build(int frame,float ratio,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=clock(frame);
        auto& s=view.actor;
        view.tick=f;view.aspect=ratio;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        guard(s,f);
        camera(view,f);
        view.emit(mesh,0);
        V centre=s.poses[0].hip,hand=s.poses[0].palm[1];
        V mark=hand;
        int focus=f<968?0:f<983?1:f<989?2:3;
        if(f<1028){
            ocean(s,f);breakers(s,f);view.emit(mesh,WATER);
            if(f<1008){
                for(int j=0;j<4;j++){
                    V p=comet(s,j,f);
                    if(focus==j)hand=p;
                }
                mark=Downpour::target(focus);
                view.emit(mesh,CINDER);
                for(int j=0;j<4;j++)
                    jet(s,Downpour::target(j),f-Downpour::impact(j),91+j,true);
                for(int j=0;j<2;j++){
                    V p=run(942+7*j)+away()*.441f+Z*(j?.114f:-.114f);
                    jet(s,p,f-942-7*j,37+j,false);
                }
                jet(s,course(990),f-990,112,false);
                view.emit(mesh,SALT);
            }
        }
        if(f>=1018){
            depth(s,f,centre);view.emit(mesh,BUBBLE);
            freeze(s,f,hand);view.emit(mesh,SEAM);
        }
        view.cues={view.screen(hand),view.screen(mark),view.screen(centre),
                   {f,float(focus),f-Downpour::impact(focus),f<1018?0.f:1.f},vec(s.eye,s.view.eye.w)};
    }
};
