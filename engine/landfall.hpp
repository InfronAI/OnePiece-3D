#pragma once
#include <array>
#include "turnkick.hpp"
#include "downpour.hpp"
#include "intercept.hpp"

// The first boot catches a high ledge on the far bank. The other
// swings past, strikes five frames later and starts a second fracture.
struct Landfall {
    enum Material {LEDGE=77,SEA,CHIPS,VEINS,COILS};
    static constexpr int first=638,back=657,plant=662,stop=712;
    static float clock(int frame){
        if(performancePass()){
            // Plant, catch, recover. Three anticipation beats meet the
            // same numbered impacts and the next shot with a C1 join.
            float f=float(frame);
            auto arc=[&](float a,float b,float k){
                if(f>a&&f<b)f+=k*sq(sin(kPi*(f-a)/(b-a)));
            };
            arc(637,657,1.85f);
            arc(657,662,.23f);
            arc(662,668,.39f);
            arc(668,684,-1.81f);
            arc(684,704,-2.15f);
            return f;
        }
        static constexpr float keys[][2]={
            {637,637},{638,638},{642,644.761f},{645,647.881f},{648,648.634f},
            {650,651.71f},{654,652.081f},{655,653.67f},{656,655.51f},
            {657,657},{659,659.68f},{662,662},{665,665.417f},{666,665.93f},
            {668,668.231f},{672,672.644f},{674,673.31f},{676,675.111f},
            {677,677.517f},{678,679.041f},{680,679.143f},{682,681.117f},{686,681.583f},
            {687,682.119f},{689,686.21f},{691,686.731f},{694,687.159f},
            {698,689.88f},{700,691.203f},{702,691.48f},{703,692.913f},{704,693.37f},
            {708,694.443f},{709,695.611f},{710,701.731f},{711,711},{712,712}};
        for(size_t i=1;i<sizeof(keys)/sizeof(*keys);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return float(frame);
    }
    static float start(){ return (TurnKick::timing(first-1)-622.f)/60.f; }
    static float landing(){
        return (2.32f+sqrtf(sq(2.32f)+19.62f*(.121f+.109f)/1.02f))/9.81f;
    }
    static float time(float f){return mix(start(),landing(),ramp(637,back,f));}
    static V speed(){return {7.311f,0,1.167f};}
    static V shift(){
        // Rebase the scene on the firing position used by the next shot.
        return V{1.749f,0,.697f}+speed()*(landing()-start());
    }
    static V position(float f){
        if(f>=back)return X*(.061f*sin(kPi*ramp(back,667,f)));
        float t=time(f);
        return speed()*(t-landing())+Y*(.23f+1.02f*(2.32f*t-4.905f*t*t));
    }
    static V target(int i){
        return i?V{-.34f,Counterturn::soleLevel,.214f}:V{.321f,Counterturn::soleLevel,-.169f};
    }
    static V ankle(int i,float f){
        float air=ramp(637,back,f),balance=ease(637,back,f);
        float step=i?ease(637,plant,f):balance;
        float a=i?1.f:-1.f;
        float t=TurnKick::timing(637)/60.f;
        float br=.11f+.022f*sin(t*10.4f+2.8f);
        float stride=.3f+.21f*.43f+.067f*br;
        V pose={-(stride*a+.044f*.43f),.102f,.19f*a};
        V kick=V{-.144f*a,i?.213f:.174f,.071f*a}*sin(kPi*air);
        V aim=position(f)+mix(pose,target(i),step)+kick;
        if(i){
            aim+=V{-.147f,.231f,.047f}*ease(647,656,f)*(1-ramp(657,plant,f));
            if(f>=plant)return target(i);
        }else if(f>=back)return target(i);
        return aim;
    }
    static constexpr int catchFrame=664;
    struct BracePoint {V palm,touch;};
    static BracePoint knuckles(){
        static const auto mark=[](){
            Scene s;s.begin(0,60,1902,1080,false);
            V face=norm(-X+Z*.351f),across=-Scene::sideOf(face,Y);
            V thumb=-Scene::sideOf(norm(across+Y*.37f),-Y);
            V dorsal=-norm(cross(-Y,thumb));
            s.hand(O,-Y,thumb,dorsal,Scene::Dye(true),1,1.18f,0);
            V low=Y*2;
            for(const auto& p:s.vertices)if(p.p.y<low.y)low=p.p;
            V palm=V{-.714f,-low.y,.523f};
            return BracePoint{palm,palm+low};
        }();
        return mark;
    }
    static void hot(Scene& s,float f){
        float spin=ease(637,655,f);
        float land=ease(653,663,f);
        float arrest=ease(657,669,f);
        float wrap=ease(671,682,f);
        float push=ease(683,706,f);
        float resume=ease(695,712,f);
        float absorb=sin(kPi*ramp(657,673,f));
        V root=position(f),face=norm(-X+Z*(.351f*spin));
        Scene::Act a;
        a.punch=mix(.43f-.287f*land+.071f*absorb,.097f,resume);
        a.energy=mix(.16f+.24f*arrest+.441f*push,.734f,resume);
        a.turn=mix(.02f-.311f*spin+.483f*arrest-.331f*wrap,.17f,resume);
        a.crouch=mix(.11f+.209f*spin+.411f*absorb+.239f*wrap,.137f,resume);
        a.lean=mix(-.774f+.491f*spin+.58f*land+.34f*absorb-.368f*push,-.233f,resume);
        a.tilt=mix(-.295f*sin(kPi*spin)+.139f*land,.219f,resume);
        a.look=.163f*sin(kPi*spin);
        a.yield=.94f*(1.f-resume);
        a.footLock=a.brace=a.lock=true;
        a.toe=ankle(1,f);a.support=ankle(0,f);
        V guard=mix(V{-.216f,1.788f,.23f},V{-.467f,1.461f,.539f},spin);
        guard=mix(guard,V{-.713f,.443f,.371f},land);
        if(performancePass())guard=mix(V{.414f,1.247f,.63f},guard,ease(637,655,f));
        a.target=root+mix(guard,V{.154f,1.041f,.376f},push);
        V pull=V{-.59f,.327f,-.263f}*sin(kPi*ramp(638,655,f));
        V thrown=V{.017f,-.581f,1.823f}*sin(kPi*ramp(665,694,f));
        thrown+=V{.097f,.083f,.023f}*ease(665,678,f)*(1-ease(684,692,f));
        a.draft=pull+thrown;
        if(performancePass()){
            float flight=sin(kPi*ramp(637,657,f));
            float brace=ease(650,657,f)*(1-ease(657,662,f));
            float hit=ease(657,662,f)*(1-ease(663,669,f));
            float low=ease(659.2f,665.2f,f)*(1-ease(668,680,f));
            float spring=ease(668,679,f)*(1-ease(680,695,f));
            float arm=ease(657,664.f,f)*(1.f-ease(669.f,682,f));
            a.turn+=.139f*flight-.31f*low+.09f*spring;
            a.crouch+=-.097f*brace+.059f*hit+.084f*low;
            a.sink=.053f*hit+.106f*low+.026f*spring;
            a.pitch=.26f*flight-.39f*hit-.27f*low+.31f*spring;
            a.look+=.26f*flight+.29f*hit-.07f*spring;
            a.tilt+=.073f*hit-.079f*low;
            a.lean+=-.108f*brace+.094f*low-.066f*spring;
            a.headLag=V{-.016f,-.031f,.014f}*low;
            a.eyelids=.91f*ease(655,658,f)*(1-ease(659,664,f));
            a.jawOpen=.623f*flight+.814f*hit;
            a.hairLag=V{-.073f,.157f,-.112f}*flight+V{.149f,-.054f,.038f}*hit
                      +V{.181f,.086f,.014f}*spring;
            a.draft+=V{.549f,.411f,-.073f}*hit+V{.69f,.074f,.105f}*low;
            a.otherGuard=root+mix(V{.053f,1.21f,-.5f},V{.439f,1.255f,-.34f},low);
            a.secondWeight=ease(638,654,f)*(1-ease(678,699,f));
            a.target=mix(a.target,V{-.811f,.116f,.417f},arm);
            a.propWeight=ease(659.f,clock(catchFrame),f)*(1-ease(668,675,f));
            a.handProp=knuckles().palm;
        }
        s.fighter(true,root,face,a);
    }
    static V coldBase(float f){
        float u=ramp(637,668,f);
        return V{-.847f-1.427f*u,1.18f*(1-u*u),-1.633f-.312f*u}-shift();
    }
    static void cold(Scene& s,float f){
        V root=coldBase(f);
        float draw=ease(637,655,f),land=ease(653,668,f);
        Scene::Act a;
        a.punch=.26f+.21f*draw;
        a.energy=.64f-.19f*land;
        a.crouch=.11f+.351f*land;
        a.kick=.107f*(1.f-draw);
        a.turn=.276f-.311f*draw;
        a.tilt=.05f-.117f*land;
        a.lean=-.218f+.43f*draw;
        a.yield=.569f-.43f*land;
        a.footLock=a.lock=true;
        a.toe=root+mix(V{.383f,.54f,.11f},V{.337f,Counterturn::soleLevel,.19f},draw);
        a.brace=true;
        V dir=norm(X+Z*.287f);
        float br=a.crouch+.022f*sin(s.t*10.4f);
        V stance=dir*(-.30f-.166f*a.punch-.067f*br)-Scene::sideOf(dir,Y)*.19f+Y*.102f;
        a.support=root+mix(stance,V{-.337f,Counterturn::soleLevel,-.19f},ease(647,668,f));
        a.target=root+mix(V{-.113f,1.297f,.349f},V{.621f,1.153f,.359f},draw);
        if(performancePass()){
            float landIce=ease(664,669.7f,f)*(1.f-ease(670,682,f));
            float fly=sin(kPi*ramp(637,668,f));
            a.sink=.134f*landIce;a.tilt-=.177f*landIce;
            a.lean+=.25f*landIce;a.pitch-=.27f*landIce;
            a.draft=V{-.537f,.394f,-.242f}*landIce+V{-.244f,.13f,.217f}*fly;
            a.hairLag=V{-.093f,.127f,-.091f}*landIce;
            a.target+=V{-.084f,-.188f,.14f}*landIce;
        }
        s.fighter(false,root,norm(X+Z*.287f),a);
    }
    static V contact(int j){
        static const auto points=[](){
            std::array<V,2> pts{};
            for(int k=0;k<2;k++){
                Scene a;
                int frame=k?plant:back;
                a.begin(frame,60,1902,1080,false);
                hot(a,frame);
                V q=target(k);q.y=11;
                for(auto& v:a.vertices)
                    if(v.pigment.w==HIDE&&len(v.p-target(k))<.27f&&v.p.y<q.y)q=v.p;
                pts[k]=q;
            }
            return pts;
        }();
        return points[j];
    }
    static float height(float x,float z){
        float r=max(fabsf(x)*.873f,fabsf(z));
        float relief=.089f*sin(x*8.71f+z*3.1f)+.133f*cos(3.17f*z+x*2.41f)
            +.044f*sin(11.11f*z-.873f*x);
        float lip=max(ease(.703f,1.411f,z),ease(.823f,1.414f,-x));
        float h=ease(.551f,1.794f,r)*relief-.68f*lip;
        if(performancePass())h*=ease(.144f,.311f,len(V{x+.714f,0,z-.523f}));
        return h;
    }
    static void rock(Scene& s,float f){
        V row[67]{};
        for(int j=0;j<=69;j++){
            V last=O,side=O;
            for(int i=0;i<=66;i++){
                float x=-2.719f+j*.101f,z=(i-33)*.099f;
                V p={x,height(x,z),z};
                if(i&&j)s.quad(side,row[i],p,last,rgb(ink),BASALT);
                if(!j&&i)s.quad(last,p,p-Y*.771f,last-Y*.771f,rgb(ink),STONE);
                if(!i&&j)s.quad(row[i],p,p-Y*.917f,row[i]-Y*.917f,rgb(ink),STONE);
                side=row[i];last=row[i]=p;
            }
        }
        for(int i=0;i<187;i++){
            int k=1693+i*71;
            V q={-2.457f+4.71f*rnd(k),0,3.17f*sn(k+1)};
            if(fabsf(q.z)<.673f&&q.x>-.797f&&q.x<1.27f)continue;
            if(q.z>.664f&&fabsf(q.x)<1.134f)continue;
            float r=.023f+.141f*sq(rnd(k+4));
            q.y=height(q.x,q.z)-r*.13f;
            s.gem(q,V{1.321f,.921f,.911f}*r,rgb(navy),STONE,7,4,X,Y,Z,.319f);
        }
        for(int j=0;j<2;j++){
            V p=ankle(j,f);
            float size=1.f-ease(.147f,.937f,p.y);
            if(size<.017f)continue;
            V q={p.x-.071f,.009f,p.z};
            s.oval(q,V{.324f,.007f,.141f}*size,rgb(ink),PEN,X,Y,Z,14,4);
        }
    }
    static void coast(Scene& s,float f){
        V p=coldBase(668);
        s.floe(p-X*2.f+Z*1.f,X,Z,Y,7.13f,13.81f,1.413f,513,false,0);
        for(int j=0;j<41;j++){
            int k=913+j*41;
            V q=p+V{-1.11f+13.81f*sn(k),-.622f,-14.11f-5.33f*rnd(k+2)};
            s.crag(q,V{.731f*sn(k+1),.67f+1.061f*rnd(k+3),.417f},X,Z,1.661f,1.931f,false,k);
        }
        V lo=V{-31.f,-.311f,-31.f};
        s.quad(lo,lo+Z*63.f,lo+Z*63.f+X*63.f,lo+X*63.f,rgb(blue),WAVE);
    }
    static void fracture(Scene &s,float f){
        if(performancePass()&&f>=clock(catchFrame)){
            V p=knuckles().touch;
            float u=ease(clock(catchFrame)-.15f,670.f,f);
            for(int i=0;i<11;i++){
                int seed=4491+137*i;
                V dir=turn(X,Y,i*2.401f);
                float full=.072f+.198f*rnd(seed);
                V end=p+Y*.0035f;
                for(int j=1;j<=8;j++){
                    float step=j*.125f;
                    V d=p+dir*(step*full*u)+cross(dir,Y)*(.017f*sn(seed+j)*step*u);
                    d.y=height(d.x,d.z)+.0035f;
                    float w=(.0057f-.0043f*step)*(.91f-.69f*ease(670,683,f));
                    if(len(d-end)>.00005f)s.tube(end,d,w,.83f*w,rgb(0xffba38),LAVA,5);
                    end=d;
                }
            }
        }
        for(int j=0;j<2;j++){
            float age=f-(j?plant:back);
            if(age<=0)continue;
            V root=contact(j);
            float radius=1.041f*ease(0,7,age)+.83f*ease(9,27,age);
            float heat=.187f+.521f*ease(1,9,age)+.097f*ease(681,701,f);
            for(int i=0;i<17;i++){
                int k=8371+j*1777+i*317;
                V d=turn(X,Y,i*2.399f+.7f*j);
                float span=radius*(.217f+.73f*rnd(k));
                V end=root+Y*.007f;
                for(int n=1;n<=12;n++){
                    float u=n/12.f;
                    float t=n*.093f;
                    V p=root+span*(d*u+cross(Y,d)*(.077f*sn(k+n)*t));
                    p.y=height(p.x,p.z)+.008f;
                    float w=.022f*heat*(1.3f-.86f*u)*(.241f+.77f*rnd(k+37));
                    s.tube(end,p,w,.81f*w,rgb(white),LAVA,5);
                    end=p;
                }
            }
        }
    }
    static void rubble(Scene &s,float f){
        if(performancePass()&&f>=clock(catchFrame)){
            V root=knuckles().touch;
            for(int i=0;i<36;i++){
                int seed=24013+97*i;
                float t=(f-clock(catchFrame)-1.38f*rnd(seed))/60.f;
                if(t<0)continue;
                V dir=turn(-X,Y,(i*2.393f));
                V v=dir*(.633f+1.089f*rnd(seed+1))+Y*(.271f+1.21f*rnd(seed+2));
                float d=.0043f+.0097f*rnd(seed+3);
                V p=root+dir*.066f+v*t+Y*(d-4.905f*t*t);
                if(p.y<=height(p.x,p.z))continue;
                V up=turn(Y,dir,i+t*34.f);
                s.gem(p,V{d*1.4f,d,d*.73f},rgb(ink),i%4==0?EMBER:STONE,6,4,dir,up,cross(dir,up),.14f);
            }
        }
        for(int j=0;j<2;j++)for(int i=0;i<162;i++){
            int k=j*7919+71*i+271;
            float t=(f-(j?plant:back)-4.753f*rnd(k))/60.f;
            if(t<0)continue;
            float a=2.391f*i;
            V d={cos(a),0,sin(a)};
            V root=contact(j);
            V speed=d*(.413f+2.427f*rnd(k+3))+Y*(.863f+1.771f*rnd(k+5));
            V p=root+d*.097f+speed*t-Y*(4.905f*t*t);
            if(p.y<height(p.x,p.z))continue;
            float r=.007f+.037f*sq(rnd(k+4));
            V up=turn(Y,d,12.41f*t+i);
            s.gem(p,V{.761f,1.071f,1.31f}*r,rgb(ink),i%7?STONE:EMBER,6,4,d,up,cross(d,up),.327f);
        }
    }
    // A thickening sheath runs up the boot and over the knee. Ordered
    // rings let the highlights travel without jumping on held drawings.
    static void sheath(Scene& s,V foot,V knee,V thigh,float heat,float time,int index){
        if(heat<.047f)return;
        auto spine=[&](float u){
            float k=.6f,j=u/k;
            V p=mix(foot,knee,j),q=mix(knee,thigh,(u-k)/(1.f-k));
            return mix(p,q,ease(k-.07f,k+.07f,u));
        };
        const int rows=38,n=32;
        V previous[n+1]{};
        float speed=1.417f*index+.242f*(time-680);
        for(int j=0;j<=rows;j++){
            V p=O,q=O;
            float v=j/float(rows);
            for(int i=0;i<=n;i++){
                float a=2.f*kPi*i/n;
                float tongue=.089f*sin(3.f*a-1.31f*speed)+.047f*sin(7.f*a+speed);
                float h=(.973f+.217f*index+tongue)*heat;
                float u=mix(-.061f,h,v);
                V at=spine(u);
                V axis=norm(spine(u+.003f)-spine(u-.003f));
                V side=Scene::sideOf(axis,X);
                V ray=turn(side,axis,a);
                float stream=a-5.47f*u+speed;
                float r=(.104f+.037f*heat+.037f*ease(.12f,.743f,u));
                r+=.021f*sin(3.f*stream)+.013f*cos(6.f*stream+5.f*u)
                    +.019f*sin(21.f*u-2.f*speed+a)+.01f*sin(9.f*a+speed);
                V now=at+ray*r*(1.f-ease(.731f,1.f,v)*.857f);
                now.y=max(now.y,.011f);
                if(j&&i)s.quad(p,q,previous[i],now,rgb(white),LAVA);
                q=previous[i];
                p=previous[i]=now;
            }
        }
    }
    static void mantleFire(Scene &s,float f){
        auto& body=s.poses[1];
        for(int i=0;i<2;i++){
            float fever=ease(677+4*i,694+3*i,f);
            if(fever<=.004f)continue;
            V foot=body.ankle[i],knee=body.knee[i],thigh=body.leg[i];
            sheath(s,foot,knee,thigh,fever,f,i);
            for(int j=0;j<14;j++){
                int k=741+j*137+i*977;
                float t=j/13.f*.85f;
                V centre=mix(foot,knee,t);
                float a=j*2.4f+.21f*f+2.11f*t;
                V ray=V{cos(a),0,sin(a)};
                V origin=centre+ray*(.067f+fever*.061f);
                V end=mix(knee,thigh,.41f+.57f*rnd(k));
                V d=(end-centre+ray*.113f)*fever;
                s.flameTongue(origin,d,cross(Y,ray),ray,fever*(.021f+.043f*rnd(k+3)),.073f*f+j,k,.87f);
            }
            if(fever>.117f){
                V a=norm(knee-foot),d=Scene::sideOf(a,X);
                for(int k=0;k<4;k++){
                    V q=foot;
                    for(int j=0;j<=21;j++){
                        float u=j/21.f;
                        V at=mix(foot,knee,u);
                        V ray=turn(d,a,u*4.717f+.31f*f+k*1.571f);
                        V p=at+ray*(.121f+fever*(.039f+.037f*sin(u*5.441f+.51f*k)));
                        float r=fever*(.003f+.0087f*sq(cos(7.21f*u+k)));
                        if(j)s.tube(q,p,r,r*.83f,rgb(white),LIGHT,5);
                        q=p;
                    }
                }
            }
        }
        float wind=ease(697,712,f);
        if(wind>.017f){
            V p=body.palm[1],d=norm(p-body.elbow[1]);
            Intercept::flames(s,p+d*.16f,d,.121f*wind,.511f*wind,.961f,11);
        }
    }
    static void camera(Flight& view,float f){
        auto &s=view.actor;
        float release=ease(637,645,f);
        float stride=ease(644,655,f);
        float plant=ease(652,661,f);
        float behind=ease(660,675,f);
        float close=ease(673,684,f);
        float rise=ease(685,707,f);
        V base=position(f);
        V hit=TurnKick::centre()+V{.046f,-.197f,.377f}-shift();
        V opening=hit+norm(V{.873f,-.408f,1})*4.821f;
        V at=base+V{-.341f,.917f-.072f*stride-.344f*plant-.091f*behind-.071f*close+.071f*rise,.017f};
        V eye=at+V{-.03f-.44f*stride+1.19f*plant-.027f*behind-.021f*close,
                     -.763f+.184f*stride+.261f*plant+.039f*behind+.009f*close,
                     3.687f-.431f*stride-1.099f*plant-.513f*behind-.227f*close+.06f*rise};
        if(performancePass()){
            float compression=ease(651,664,f)*(1.f-ease(670,686,f));
            float regain=ease(671,680,f)*(1-ease(689,709,f));
            // Move around the rear boot so the catching arm and the
            // compressed knee do not project to the same line.
            eye+=V{-.902f,.221f,.311f}*compression+V{-.47f,.106f,.217f}*regain;
            at+=V{-.183f,.067f,.021f}*compression;
        }
        float yaw=.021f*sin(.831f*f)*plant*(1.f-behind);
        float shake=.041f*expf(-sq((f-662.f)*.473f));
        V pulse=shake*randomVec(int(f)+931);
        float a=.603f+.037f*stride-.086f*plant-.101f*behind-.033f*close;
        float b=.491f-.036f*stride+.089f*plant-.059f*behind+.039f*close-.049f*rise;
        float roll=-.234f+.153f*release+.067f*stride-.039f*behind+.071f*close-.073f*rise+yaw;
        eye=mix(opening,eye,release)+pulse;
        eye.y=max(eye.y,.231f-.106f*release+.029f*plant);
        Plunge::frameAt(view,eye,mix(hit,at,release),
                mix(.5f,a,release),mix(.5f,b,release),45.87f+.13f*release+.371f*behind+4.61f*close,roll);
        if(f>=691) s.view.eye.w*=1.f+.079f*rise;
    }
    static void build(int frame,float ratio,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=clock(frame);
        auto& s=view.actor;
        view.tick=f;view.aspect=ratio;
        s.begin(frame,60,1902,1080,false);s.t=(f+.08f*(1.f-ease(637,642,f)))/60.f;
        camera(view,f);
        hot(s,f);cold(s,f);view.emit(mesh,0);
        rock(s,f);view.emit(mesh,LEDGE);
        coast(s,f);view.emit(mesh,SEA);
        fracture(s,f);view.emit(mesh,VEINS);
        rubble(s,f);view.emit(mesh,CHIPS);
        mantleFire(s,f);view.emit(mesh,COILS);
        view.fist=s.poses[1].palm[1];view.tip=s.poses[1].ankle[1];
        view.cues={view.screen(contact(0)),view.screen(contact(1)),view.screen(s.poses[1].knee[1]),
            Q{f,ease(638,656,f),ease(657,668,f),ease(676,697,f)},vec(s.eye,s.view.eye.w)};
    }
};
