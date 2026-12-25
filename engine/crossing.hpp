#pragma once
#include "glide.hpp"
#include "ricochet.hpp"

// A single stage carries the reverse cut, the held collision, the
// break-up and the jump. The figures never disappear behind the flash.
struct Crossing {
    enum Part {HOUND=132,PIER,ROCK,SURF,BLUE,RED,FIRE,ROLLER,SPUME};
    static constexpr int first=2092,locked=2107,crack=2134,stop=Ricochet::first;
    static constexpr float headroom=3.533f;
    static V contact(){return {-.287f,headroom,.031f};}
    static V perch(bool hot){return hot?V{11.519f,0,-.041f}:V{-11.741f,0,.013f};}
    static int release(bool hot){return hot?2177:2174;}
    // The held drawing has a live current and a gentle follow-through.
    // Release energy in two stages as the ice body sheds its outer shell.
    static float shutter(int frame){
        constexpr float keys[][2]={
            {2092,2092},{2096,2096},{2097,2097.188f},{2098,2098.016f},{2099,2099.053f},
            {2102,2102.74f},{2104,2103.879f},{2106,2104.793f},{2111,2106.281f},
            {2122,2108.816f},{2126,2109.017f},{2132,2110.08f},{2133,2111.103f},
            {2134,2113.17f},{2135,2115.616f},{2136,2116.793f},{2137,2119.832f},
            {2138,2122.847f},{2139,2126.883f},{2141,2130.839f},{2142,2135.33f},
            {2143,2135.82f},{2146,2139.479f},{2150,2144.984f},{2152,2146.741f},
            {2154,2147.573f},{2158,2149.217f},{2159,2150.096f},{2162,2151.471f},
            {2166,2151.753f},{2168,2153.114f},{2172,2153.179f},
            {2178,2154.379f},{2182,2158.652f},{2191,2161.296f}};
        for(size_t i=1;i<sizeof(keys)/sizeof(keys[0]);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return float(frame);
    }
    static float width(float f){
        constexpr float track[][2]={
            {2092,6.614f},{2093,7.47f},{2094,8.117f},{2095,9.132f},{2096,10.661f},
            {2097,13.984f},{2098,17.623f},{2099,21.816f},{2100,25.567f},{2101,28.948f},
            {2102,31.314f},{2103,31.973f},{2105,32.61f},{2111,32.983f},
            {2116,33.296f},{2126,32.714f},{2156,33.214f},{2160,33.f},{2170,32.792f}};
        for(size_t i=1;i<sizeof(track)/sizeof(track[0]);i++){
            auto a=track[i-1],b=track[i];
            if(f<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],f));
        }
        return 32.792f;
    }
    static void track(Flight& v,float f){
        float spread=ease(2093,2102.51f,f);
        float whip=ease(2096,2099.5f,f)-ease(2099.5f,2106,f);
        float bang=ease(2111,2119,f)-ease(2119,2134,f);
        float d=width(f)*.991f+19.73f*(1.f-ease(4,33,width(f)));
        V aim=contact()+V{.296f-.221f*spread+.157f*whip,.052f-.592f*spread+.047f*whip+.141f*bang,0};
        V axis=norm(V{-.112f+.279f*spread,.01f-.066f*spread+.043f*whip,1});
        float angle=360.f/kPi*atanf(.5f*width(f)/(d*v.aspect));
        v.actor.camera(aim+d*axis,aim,angle,-.019f+.032f*spread-.037f*whip-.012f*bang);
    }
    static V destination(bool hot){
        float u=ease(2190,2205,stop);
        return hot?V{1.637f-.71f*u,.061f,-.041f}:V{-1.671f+.72f*u,.046f,.013f};
    }
    static float flightTime(float f,bool hot){
        return max(0.f,f-release(hot))/30.f;
    }
    static V center(float f,bool hot){
        V start=perch(hot),target=destination(hot);
        float duration=flightTime(stop,hot);
        float time=flightTime(f,hot);
        // The jump is photographed at half speed. The velocity along X
        // is constant until the two figures pass under the falling block.
        return mix(start,target,time/duration)+Y*(4.905f*time*(duration-time));
    }
    static V fighter(Scene& s,float frame,bool hot){
        V root=center(frame,hot);
        float leave=release(hot);
        float push=ease(leave-5,leave,frame);
        float launch=ease(leave,leave+6,frame);
        float recovery=ease(leave+3,stop,frame);
        float surge=ease(crack,2142,frame);
        float duck=ease(2161,leave-4,frame);
        float bend=.377f-.147f*surge+.422f*duck-.44f*push;
        float sign=hot?-1.f:1.f;
        float u=ease(2190,2205,stop);
        Scene::Act a;
        a.punch=mix(.958f-.497f*surge,hot?.174f:.136f,duck);
        a.run=(hot?.512f-.413f*u:.467f-.361f*u)*launch;
        a.energy=mix(.857f-.386f*surge,hot?.591f:.612f,launch);
        a.turn=mix(-.397f+.761f*surge-.627f*duck,hot?-.326f:.344f-.86f*u,launch);
        a.crouch=mix(bend,hot?.121f:.047f,launch);
        a.lean=mix(-.186f+.221f*duck-.137f*push,hot?.213f*u:.176f*u,launch);
        a.stride=(hot?.641f+.174f*u:.317f+.066f*u)+.281f*(1.f-recovery);
        a.tilt=hot?0.f:-.113f*u;
        a.yield=hot?0.f:.059f;
        a.lock=true;
        a.target=root+V{sign*(1.143f-.523f*surge),1.487f-.383f*surge-.346f*duck,.235f};
        a.target=mix(a.target,root+(hot?V{-.181f,.942f,.351f}:V{.59f,.988f+.269f*u,.208f}),launch);
        a.brace=a.footLock=frame<=leave;
        a.support=root+V{-.32f*sign,Counterturn::soleLevel,-.178f};
        a.toe=root+V{.358f*sign,Counterturn::soleLevel,.181f};
        a.pitch=.171f*(1.f-launch);
        a.draft=V{-.843f*sign,.317f,.099f}*(1.f-recovery);
        return s.fighter(hot,root,norm(X*sign+Z*(hot?.27f:.237f)),a);
    }
    static void cast(Flight& v,Flight::Mesh& mesh,float frame){
        auto& s=v.actor;
        for(bool hot:{false,true}){
            // The two small figures keep their own hand and shoulder
            // silhouettes even when the camera is very far from the cap.
            V hand=fighter(s,frame,hot);
            Q light=v.screen(mix(hand,s.poses[hot].collar,.763f));
            if(hot)v.cues.centre=light;
            else v.cues.hand=light;
            size_t first=mesh.size();
            v.emit(mesh,0);
            for(size_t i=first;i<mesh.size();i++){
                Q& id=mesh[i].drawing;
                id.y=hot?1.f:0.f;id.z=1;id.w=4;
            }
        }
    }
    static V wave(float x,float z,float f){
        float t=(f-2100)/60.f;
        float u=z-2.713f*t+.556f*sin(.616f*x+1.247f*t);
        float m=sin(1.347f*u+.21f*x);
        float front=expf(-1.62f*sq(u-3.186f+.11f*x));
        float swell=.193f*m+.153f*cos(2.513f*u-.693f*x)+.113f*sin(4.331f*u+.217f*x);
        float near=expf(-1.173f*sq(u-16.437f-.407f*x));
        float back=expf(-1.75f*sq(u-10.14f+.264f*x));
        float lift=(.724f+.164f*sin(1.321f*x))*front;
        lift+=(1.157f+.293f*cos(1.47f*x))*near+(.678f+.171f*cos(x))*back;
        return {x,-1.447f+swell+lift,z+.447f*front+.483f*near};
    }
    struct Roller {
        V root;
        float angle,amplitude,width;
        int seed;
        V at(float along,float u,float t)const{
            float x=along*width;
            float time=t+.18f*sin(x*1.63f-.47f*t);
            float span=1.f-sq(along);
            float swell=amplitude*span*(.91f+.117f*sin(1.873f*x-3.816f*time)+.06f*cos(4.721f*x+t));
            float wall=ease(0,.74f,u);
            float curl=ease(.66f,1.f,u);
            V tangent={cos(angle),0,sin(angle)};
            V forward={-tangent.z,0,tangent.x};
            float slope=.916f*swell*wall+.76f*swell*sin(kPi*wall)*.16f;
            float lip=swell*(.113f+.11f*sin(4.13f*x+time))*(curl-.71f*sq(curl));
            float arc=swell*(.293f*curl-.176f*wall)+.817f*sin(x*.61f-.83f*time);
            V foot=root+x*tangent+(2.137f*time+2.71f*(1.f-wall)+arc)*forward;
            return foot+Y*(-2.037f+slope+lip-.47f*curl*curl);
        }
        void draw(Scene& s,float t)const{
            constexpr int across=84,steps=16;
            V row[across+1]{};
            for(int j=0;j<=steps;j++){
                V last=O,above=O;
                for(int i=0;i<=across;i++){
                    float x=i*2.f/across-1.f;
                    V p=at(x,j/float(steps),t);
                    if(i&&j){
                        int k=seed+i*157;
                        int material=j>=11+(int)(2.71f*sn(k))?FOAM:WAVE;
                        s.quad(above,last,p,row[i],rgb(white),material);
                    }
                    if(j==12&&i>6&&i<across-6){
                        int k=seed+i*11;
                        float scallop=.074f+.289f*rnd(k+3);
                        V plume=-X*(.063f+.498f*rnd(k+4))*sin(angle)+Z*scallop;
                        V a=p+Y*.013f,b=a+plume*.316f+Y*(.218f+.167f*sn(k)),c=a+plume-Y*.113f;
                        if(i%3!=0)s.brush(a,b,c,.011f+.036f*rnd(k+9),rgb(white),FOAM,6,.77f);
                        for(int drop=0;drop<4;drop++){
                            int key=k+147*drop;
                            float age=frac(rnd(key)+1.44f*t);
                            V speed=plume*(.849f+1.977f*rnd(key+43))+X*sn(key+134)*.547f;
                            float radius=(.011f+.06f*sq(rnd(key+137)))*sin(age*kPi);
                            V center=p+speed*age+Y*(2.313f*age*(1-age)-.073f);
                            if(radius>.004f)s.gem(center,V{1,.73f,1.19f}*radius,rgb(white),FOAM,5,2);
                        }
                    }
                    above=row[i];row[i]=last=p;
                }
            }
        }
    };
    static void rollers(Flight& v,Flight::Mesh& mesh,float f){
        float t=(f-2109.f)/60.f;
        const Roller waves[]={
            {{-6.731f,0,3.171f},.163f,2.536f,6.49f,37},
            {{3.977f,0,6.831f},-.683f,2.067f,6.47f,141},
            {{-2.981f,0,10.661f},.254f,1.861f,9.54f,267},
            {{4.631f,0,13.331f},-.137f,2.043f,5.41f,313},
            {{-.627f,0,18.551f},-.133f,1.921f,6.88f,411}};
        for(auto& wave:waves)wave.draw(v.actor,t);
        v.emit(mesh,ROLLER);
    }
    static void banks(Flight& v,Flight::Mesh& mesh,float f){
        auto& s=v.actor;
        for(bool hot:{false,true}){
            V cap=perch(hot);
            float sign=hot?1.f:-1.f;
            s.floe(cap,X,Z,Y,3.28f,2.438f,2.53f,hot?57:93,hot,0);
            // A pitched apron of cracked ice or lava leads from the
            // level boot supports to the water between them.
            V slope=norm(-sign*X-Y*(hot?.212f:.369f));
            V up=norm(Y-X*sign*(hot?.212f:.369f));
            V origin=cap-slope*.117f;
            s.floe(origin+2.841f*slope-.991f*Y+.79f*Z,slope,Z,up,9.327f,4.113f,1.89f,hot?81:713,hot,.087f);
            for(int j=0;j<31;j++){
                int seed=37*j+(hot?179:68);
                V base=cap-sign*X*(.81f+5.49f*rnd(seed))+(1.41f+1.43f*rnd(seed+1))*Z-2.431f*Y;
                float rise=2.117f-.161f*fabsf(base.x-cap.x)+.496f*sn(seed+3);
                V lean=slope*(.741f+1.217f*rnd(seed+4))+Y*rise;
                s.crag(base,lean,X,Z,.626f+.359f*rnd(seed+5),.676f,hot,seed);
            }
            for(int j=0;j<43;j++){
                int k=213+91*j+(hot?33:0);
                V a=cap+V{sign*(.964f+7.716f*rnd(k)),-1.872f,4.117f*sn(k+2)};
                float h=1.378f+2.547f*rnd(k+1)+.411f*max(0.f,fabsf(a.x)-13.f);
                if(fabsf(a.x)<13.77f)h*=.351f;
                s.crag(a,V{sign*(.136f+.514f*rnd(k+5))*h,h,.35f*sn(k)},X,Z,.634f+1.021f*rnd(k+4),.927f,hot,k);
            }
            for(int j=0;j<23;j++){
                int k=j*471+87+(hot?281:0);
                V a={sign*(14.631f+12.297f*rnd(k)), -4.53f,-8.31f-7.61f*rnd(k+3)};
                float h=6.891f+11.835f*rnd(k+4);
                s.crag(a,V{sign*h*(hot?.39f:.581f),h,1.017f*sn(k)},X,Z,2.611f,2.313f,hot,k);
            }
            v.emit(mesh,hot?ROCK:PIER);
        }
        V prev[143]{};
        for(int i=0;i<=104;i++){
            float z=-23.13f+i*.501f;
            V last=O,above=O;
            for(int j=0;j<=142;j++){
                V p=wave((j-71)*.411f,z,f);
                if(i&&j)s.quad(above,last,p,prev[j],rgb(0x7098e3),SURFACE);
                above=prev[j];prev[j]=last=p;
            }
        }
        v.emit(mesh,SURF);
        rollers(v,mesh,f);
    }
    struct Piece {
        V center,axis,velocity,travel;
        float turnBy,age;
        int seed;
        Piece(V p,bool hot,float f){
            // Keep every triangle of one cell in the same rigid frame.
            float side=hot?1.116f:.816f;
            V unit=p/side;
            int x=int(floorf(unit.x)),y=int(floorf(unit.y)),z=int(floorf(unit.z));
            seed=337*(x+63)+1193*(y+57)+5381*(z+57)+(hot?91:0);
            center=(V{float(x),float(y),float(z)}+.5f)*side;
            V outward=center-contact();
            float delay=1.29f*rnd(seed)+.32f*len(outward);
            float dt=max(0.f,f-2111.17f-delay);
            age=dt/47.f;
            axis=norm(randomVec(seed+31));
            turnBy=age*(3.617f+4.173f*sn(seed+37));
            velocity=V{(hot?3.61f:-3.61f)+sn(seed+3)*8.717f,
                       (hot?7.87f:4.51f)+sn(seed+4)*9.26f,sn(seed+7)*6.316f};
            travel=velocity*age-Y*(7.137f*age*age);
        }
        V at(V p)const{return center+travel+turn(p-center,axis,turnBy);}
        bool alive(bool hot)const{
            if(age<.077f)return true;
            return age<(hot?.127f:.23f)+(hot?.413f:.693f)*rnd(seed+53);
        }
    };
    static void scatter(Scene& s,float f,bool hot){
        auto &v=s.vertices;
        size_t write=0;
        for(size_t i=0;i<v.size();i+=3){
            Piece b((v[i].p+v[i+1].p+v[i+2].p)/3.f,hot,f);
            if(!b.alive(hot))continue;
            for(int k=0;k<3;k++){
                auto a=v[i+k];
                a.p=b.at(a.p);
                a.n=turn(a.n,b.axis,b.turnBy);
                v[write++]=a;
            }
        }
        v.resize(write);
    }
    static V heading(bool hot){
        return hot?norm(V{-1,-.047f,.018f}):norm(V{1,-.146f,.027f});
    }
    // Support of a triangle in the +X direction at a fixed point in
    // the transverse plane. Clip the two projected triangles against
    // each other before comparing depths. This also catches contacts
    // at an edge crossing, where neither face contains a corner.
    struct Patch {
        using P=Rime::P;
        V a,b,c,lo,hi;
        int material;
        Patch(const Vertex *v):a(v[0].p),b(v[1].p),c(v[2].p),
            lo(simd_min(a,simd_min(b,c))),hi(simd_max(a,simd_max(b,c))),
            material(int(v->pigment.w)){}
        static float side(V u,V v,V p){return Rime::area(v.yz-u.yz,p.yz-u.yz);}
        void fit(const Patch& red,float &gap,V &anchor,int &ink)const{
            if(hi.x-red.lo.x<=gap||red.hi.y<lo.y||red.lo.y>hi.y||red.hi.z<lo.z||red.lo.z>hi.z)return;
            V tri[]={red.a,red.b,red.c,red.a};
            float det=side(red.a,red.b,red.c);
            if(fabsf(det)<1.e-9f)return;
            V clip[2][10]={{a,b,c}};
            int count=3;
            for(int j=0;j<3;j++){
                V *src=clip[j&1],*dst=clip[(j+1)&1];
                int n=0;
                V start=src[count-1];
                float x=side(tri[j],tri[j+1],start);
                for(int k=0;k<count;k++){
                    V end=src[k];
                    float y=side(tri[j],tri[j+1],end);
                    if((x*det>=0)!=(y*det>=0))dst[n++]=mix(start,end,x/(x-y));
                    if(y*det>=0)dst[n++]=end;
                    start=end;x=y;
                }
                count=n;if(!n)return;
            }
            for(int i=0;i<count;i++){
                V p=clip[1][i];
                float u=side(red.a,p,red.c)/det,v=side(red.a,red.b,p)/det;
                float distance=p.x-(red.a.x+(red.b.x-red.a.x)*u+(red.c.x-red.a.x)*v);
                if(distance>gap){gap=distance;anchor=p;ink=red.material;}
            }
        }
    };
    struct Bite {
        std::vector<Patch> bill;
        V touch=O;
        float shift=-1.7f;
        int material=-1;
        void beak(const Scene& s){
            for(size_t i=0;i<s.vertices.size();i+=3){
                Patch t(s.vertices.data()+i);
                if(t.hi.x>contact().x-2.64f&&t.material==PLUME)bill.push_back(t);
            }
            std::sort(bill.begin(),bill.end(),[](const auto& a,const auto& b){return a.hi.x>b.hi.x;});
        }
        void close(Scene& s){
            for(size_t i=0;i<s.vertices.size();i+=3){
                Patch red(s.vertices.data()+i);
                if(red.lo.x>contact().x-shift)continue;
                if(red.material!=HIDE&&red.material!=CHAR&&red.material!=LAVA)continue;
                for(const auto& q:bill){
                    if(q.hi.x-red.lo.x<=shift)break;
                    q.fit(red,shift,touch,material);
                }
            }
            for(auto& v:s.vertices)v.p.x+=shift;
        }
    };
    static V muzzle(){return contact()+V{-1.43f,.226f,.013f};}
    static V meet(){return contact();}
    static void spirits(Flight& v,Flight::Mesh& mesh,float f){
        auto &s=v.actor;
        float hold=min(f,2111.103f);
        s.t=hold/60.f;
        float commit=ease(2091,2104,hold);
        float pressure=ease(2105,2111.17f,hold);
        v.tip=meet();
        Bite bite;
        if(f<2160.f){
            // The two heads are locked. Wing and lower jaw keep flexing
            // until the earliest cells separate at the point of contact.
            s.falcon(v.tip,heading(false),2.031f,1.994f-.214f*commit+.056f*pressure,
                     .037f+.206f*commit-.083f*pressure,1,.052f,false,true,0,.824f);
            if(f<2146.f)bite.beak(s);
            if(f>2111.17f)scatter(s,f,false);
            size_t start=mesh.size();
            v.emit(mesh,2);
            for(size_t i=start;i<mesh.size();i++){
                auto &a=mesh[i];
                Q c=a.clip;
                V world=s.eye+s.look*c.w+(s.right*(c.x*v.aspect)+s.up*c.y)/s.view.eye.w;
                a.drawing.y=BLUE;
                a.impulse=vec(world,a.impulse.x);
            }
        }
        if(f<2146.f){
            s.jaws(muzzle(),heading(true),1.494f,.351f-.053f*commit-.008f*pressure,.047f,HIDE);
            bite.close(s);
            v.fist=bite.touch;
            if(f>2111.17f)scatter(s,f,true);
            v.emit(mesh,HOUND);
        }
        s.t=f/60.f;
    }
    static void jets(Flight& v,Flight::Mesh& mesh,float f){
        if(f>=2148.f)return;
        Scene& s=v.actor;
        for(bool hot:{false,true}){
            auto& a=s.poses[hot];
            V fist=a.palm[1],axis=heading(hot);
            V end=contact()+V{hot?5.97f:-5.27f,hot?-.361f:.073f,-.269f};
            float release=ease(2111,2148,f);
            V up={0,hot?.386f:-.621f,.471f};
            V control=mix(fist,end,.373f)+up;
            for(int strand=0;strand<26;strand++){
                int k=strand*91+329;
                float phase=tau*rnd(k);
                float turn=phase+.146f*(f-2100);
                float size=(.043f+.109f*rnd(k+7))*(1.f-release);
                if(size<.007f)continue;
                V last=fist;float r0=0;
                for(int j=0;j<=13;j++){
                    float q=j/13.f;
                    float start=.441f*release+.559f*rnd(k+3)*release;
                    float u=mix(start,1.f,q);
                    V radius=cos(turn+u*2.97f)*Y+sin(turn+u*2.97f)*Z;
                    V p=Scene::bez(fist,control,end,u)+radius*(.103f+.849f*u)*rnd(k+2);
                    float r1=size*(.246f+1.617f*q);
                    if(j&&(!hot||q<.1f||rnd(k+.741f*j)>.31f*release))
                        s.tube(last,p,r0,r1,rgb(white),hot?FLAME:ICE,6,.723f);
                    if(j%4==1){
                        if(hot)s.flameTongue(p,norm(axis+.47f*radius)*r1*8.169f,Z,Y,r1*1.571f,turn,j,.93f);
                        else s.crystal(p,p+norm(axis+.341f*radius)*r1*6.73f,r1*1.321f,phase,k+j);
                    }
                    last=p;r0=r1;
                }
            }
            v.emit(mesh,hot?HOUND:SPUME);
        }
    }
    static void spray(Flight &v,Flight::Mesh &mesh,float f){
        Scene& s=v.actor;
        for(bool hot:{false,true}){
            for(int j=0;j<207;j++){
                int k=263*j+197+(hot?231:0);
                float start=2111.17f+5.117f*rnd(k+32);
                if(f<start)continue;
                float t=(f-start)/47.f;
                float a=tau*rnd(k+7),b=sq(rnd(k+13));
                V p=contact()+(hot?X:-X)*(.361f+7.854f*rnd(k));
                p+=Y*(1.093f+sin(a)*1.726f)+Z*(cos(a)*2.036f);
                V velocity={(hot?4.173f:-3.72f)+sn(k+1)*4.956f,
                    (hot?4.26f:3.256f)+sn(k+3)*7.193f,3.841f*sn(k+11)};
                // Throw the few larger splinters on each launch line out
                // the back of the column. Do this at emission so their
                // ballistic paths remain smooth as the fighters pass.
                if(hot?(j==65||j==199||j==206):(j==10||j==23||j==82||j==192))velocity.z=-6.7f;
                float w=(.041f+.272f*b)*ease(0,.084f,t);
                p+=velocity*t-Y*(6.837f*t*t);
                if(w<.006f||p.y<-.741f)continue;
                V direction=norm(velocity-Y*13.674f*t);
                if(hot){
                    V aim=norm(direction*.031f+Y+.413f*randomVec(k+7));
                    s.flameTongue(p,aim*w*(2.31f+2.46f*rnd(k+6)),X,Z,w*.81f,a,j,.827f);
                    if(j%3==1){
                        V axis=norm(velocity-8.46f*t*Y);
                        s.gem(p,V{.796f,.611f,1.341f}*w,rgb(0xbf1209),CHAR,7,3,
                              norm(cross(axis,Z)),Z,axis,.373f);
                    }
                }else{
                    V n=turn(norm(randomVec(k+2)),X,t*8.737f);
                    V r=Scene::sideOf(n,Y),up=cross(n,r);
                    s.gem(p,V{.941f,.671f,1.743f}*w,rgb(white),ICE,6,3,r,up,n,.172f);
                }
            }
            v.emit(mesh,hot?FIRE:SPUME);
        }
    }
    static V block(float f){
        if(performancePass())return KeelIce::incoming(f);
        float enter=ease(2190,2205,float(stop));
        float age=(stop-f)*(.00521f+.039f*ease(0,15,stop-f));
        // The large floe that passes between the actors in the next cut.
        return V{.004f-.79f*age,2.447f-.924f*enter+8.87f*age-4.905f*age*age,.127f-.957f*age};
    }
    static void build(int frame,float aspect,Flight& v,Flight::Mesh& mesh){
        mesh.clear();if(frame<first||frame>=stop)return;
        Scene& s=v.actor;
        float f=shutter(frame);
        s.begin(frame,60,1902,1080,false);
        v.aspect=aspect;v.tick=f;
        track(v,f);
        cast(v,mesh,frame);
        banks(v,mesh,f);
        spirits(v,mesh,f);
        jets(v,mesh,f);
        spray(v,mesh,f);
        if(frame>=2148&&performancePass()){
            KeelIce::draw(v,mesh,float(frame),true);
        }else if(frame>=2148){
            float u=ease(2190,2205,float(stop));
            Ricochet::floes(s,block(frame),.559f+.047f*u,.12f,(frame-stop)*.023f,671);
            v.emit(mesh,10);
        }
        v.cues.beak=v.screen(meet());
        v.cues.clock={f,float(frame),ease(2092,2105,f),ease(2111,2125,f)};
        v.cues.wind={ease(2135,2169,f),ease(2170,2191,frame),width(f),s.view.eye.w};
    }
};
