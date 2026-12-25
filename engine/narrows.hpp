#pragma once
#include "uphill.hpp"

// The lens follows the runner, changes sides at the footfall, then gets
// ahead of the breaking wave and turns to look back down the channel.
struct Narrows {
    enum Material {BRINE=69,SHOAL,BANK,FOAM_LINE,TORRENT,COAL,GLACIER,STEAM_BANK};
    static constexpr int preRoll=4097,first=4100,profile=4149,strike=4159,strait=4198,stop=4314;
    static constexpr float axis=-4.46f,span=4.46f,farEye=64.731f;
    static float clock(int frame){
        static constexpr float keys[][2]={
            {4097,4096.212f},{4098,4097.373f},{4099,4098.47f},{4100,4100},{4103,4104.9f},{4105,4107.013f},{4108,4109.91f},{4110,4113.21f},
            {4112,4115.219f},{4113,4115.691f},{4115,4117.84f},{4118,4119.27f},
            {4120,4122.17f},{4123,4123.283f},{4125,4125.414f},{4128,4126.67f},
            {4130,4129.47f},{4133,4130.197f},{4135,4132.611f},{4138,4133.39f},
            {4140,4136.437f},{4143,4137.119f},{4145,4139.183f},{4148,4143.761f},
            {4149,4149},{4150,4150.94f},{4152,4152.141f},{4156,4155.34f},
            {4159,4159},{4162,4162.171f},{4166,4164.53f},{4169,4168.49f},
            {4172,4172.552f},{4176,4174.71f},{4182,4183.13f},{4185,4184.614f},
            {4192,4193.351f},{4195,4195.614f},{4198,4198},{4202,4201.754f},
            {4205,4203.773f},{4209,4208.881f},{4212,4211.941f},{4216,4213.56f},{4222,4223.99f},
            {4226,4226.814f},{4228,4229.431f},{4232,4232.17f},{4238,4234.417f},
            {4246,4240.614f},{4248,4245.314f},{4251,4251.44f},{4256,4254.87f},
            {4259,4258.14f},{4263,4259.761f},{4265,4263.919f},{4269,4268.21f},
            {4273,4271.777f},{4278,4274.63f},{4280,4279.119f},{4283,4281.11f},
            {4285,4284.39f},{4288,4285.694f},{4290,4288.771f},{4293,4291.14f},
            {4295,4295.19f},{4298,4296.37f},{4299,4298.981f},{4300,4300.32f},{4304,4302.514f},
            {4306,4305.766f},{4307,4307},{4313,4313}};
        for(size_t i=1;i<sizeof(keys)/sizeof(*keys);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return float(frame);
    }
    static float stride(float f){return 5.f+(f-strike)/16.25f;}
    static V run(float f){
        float x=2.28f*(stride(f)-stride(first));
        if(f>=profile&&f<strike){
            float ref=2.28f*(stride(strike)-stride(first));
            x=ref-1.173f+.111f*ramp(profile,strike,f)+1.062f*ease(4153,4159,f);
        }
        return V{x,Counterturn::soleLevel-.102f,.0f};
    }
    static V step(int i){
        if(i==-1)return step(0)-X*.989f-Z*.228f;
        return run(strike+8.125f*i)+V{.38f,.102f-Counterturn::soleLevel,i%2?-.114f:.114f};
    }
    static V footprint(){
        static const V p=[](){
            Scene s;
            s.begin(strike,60,1902,1080,false);
            guard(s,strike);
            V heel=step(0),tip=heel-X;
            for(auto& v:s.vertices)
                if(v.pigment.w==HIDE&&fabsf(v.p.y)<.00001f&&len(v.p-heel)<.25f&&v.p.x>tip.x)
                    tip=v.p;
            return tip;
        }();
        return p;
    }
    static float front(float f){
        // The advancing lip is attached to the first planted boot.
        return footprint().x+.887f*max(f-strike,0.f);
    }
    static void guard(Scene& s,float f){
        float reach=ease(4134,4148,f);
        float push=ease(4151,4159,f);
        float follow=ease(4159,4166,f);
        float sprint=ease(4148,4149,f);
        V root=run(f);
        Scene::Act a;
        a.stride=stride(f);
        a.draft=-X*(2.69f+.639f*sprint)+Z*(.37f-.446f*sprint);
        a.run=1;
        a.punch=.044f+.227f*push;
        a.crouch=.117f+.493f*sprint-.061f*follow;
        if(f>=profile&&f<strike){
            float air=ramp(4152,4159,f),lift=ramp(4156,4159,f);
            V heel=step(0)+Y*Counterturn::soleLevel;
            a.footLock=true;
            a.toeFlex=ease(4153,4159,f);
            a.toe=heel-X*(2.133f*(1-smooth(air)))+Y*(.261f*sin(air*kPi));
            a.brace=true;
            float phase=.16f/.66f;
            V trail=heel+V{-1.14f+2.28f*smooth(phase),
                    sin(phase*kPi)*(.36f+.13f*cos(phase*kPi)),-.228f};
            a.support=mix(step(-1)+Y*Counterturn::soleLevel,trail,smooth(lift));
        }
        a.energy=.17f+.319f*reach+.424f*push;
        a.lean=.201f+.098f*sprint-.136f*push;
        a.turn=.186f*sin(.45f*f)-.167f*reach-.534f*sprint;
        a.tilt=.194f*cos(.45f*f)-.107f*reach;
        a.look=-.233f+.247f*reach+.173f*sprint;
        a.pitch=-.131f-.114f*sprint+.09f*follow;
        a.yield=.631f*sprint-.337f*follow;
        a.spread=.13f+.69f*push;
        a.lock=f>=profile;
        a.target=root+V{.219f+.9f*push,.573f-.287f*push+.426f*follow,.371f-.13f*push};
        s.fighter(false,root,X,a);
    }
    static float height(float x,float z,float f){
        float t=(f-first)/60.f;
        float band=.035f*sin(3.411f*z+.651f*x+2.461f*t)
             +.027f*cos(1.41f*z-2.71f*x-4.39f*t)+.013f*sin(5.247f*z+x+2.13f*t);
        float seam=ease(.38f,1.39f,fabsf(z));
        float sea=ease(11.f,16.f,x);
        float r=.061f*sin(1.137f*x+.31f*z+.751f*t)+.063f*cos(.671f*z-.419f*x-1.219f*t);
        return mix(band*seam,band+r,sea);
    }
    static void water(Scene& s,float f){
        // The flat lane gives way to chop beyond the runner's last step.
        constexpr int nx=162,nz=86;
        V row[nz+1]{};
        float start=f<profile?-12.f:1.f;
        float end=f<profile?15.f:73.f;
        for(int j=0;j<=nx;j++){
            V last=O,side=O;
            float x=mix(start,end,float(j)/nx);
            for(int i=0;i<=nz;i++){
                float z=(i-43)*(f<profile?.19f:.337f);
                V p={x,height(x,z,f),z};
                if(j&&i)s.quad(side,row[i],p,last,rgb(blue),SURFACE);
                side=row[i];last=row[i]=p;
            }
        }
        if(f>=profile&&f<4219){
            // Long, low swells break up the horizon behind the profile.
            for(int i=0;i<27;i++){
                int k=2731+i*137;
                V centre={-7.f+2.74f*i,-.141f,-10.f+.619f*sn(k)};
                float high=(.163f+.967f*sq(rnd(k+5)))*(1-ease(4199,4218,f));
                float width=1.63f+1.23f*rnd(k+1);
                V prev[19]{};
                for(int u=0;u<=6;u++){
                    V last=O,side=O;
                    for(int j=0;j<=18;j++){
                        float x=(j-9)/9.f,z=(u-3)/3.f;
                        float h=(1.f-abs(x))*(1.f-z*z);
                        V p=centre+V{width*x+.3f*h,(high+.19f)*h*(.91f+.143f*sn(k+u*51+j)),1.6f*z};
                        if(j&&u)s.quad(side,prev[j],p,last,rgb(white),SURFACE);
                        side=prev[j];last=prev[j]=p;
                    }
                }
            }
        }
        if(f>=4170)return;
        for(int i=-8;i<=1;i++){
            float dt=(f-(i==-1?float(profile):strike+8.125f*i))/60.f;
            if(dt<0||dt>.64f)continue;
            V root=i?step(i):footprint();
            for(int j=0;j<33;j++){
                int k=4173+(i+8)*163+j*281;
                float a=tau*rnd(k);
                V d=V{cos(a)-.67f,0,.734f*sin(a)};
                float y=dt*(1.1f+1.847f*rnd(k+2)-4.905f*dt);
                if(y<=.003f)continue;
                V p=root+d*(.064f+dt*(1.31f+1.44f*rnd(k+1)))+Y*y;
                float w=.007f+.017f*rnd(k+3);
                s.tube(p,p-(d+Y*(1.78f-8.71f*dt))*w*2.11f,w,0,rgb(white),FOAM,5);
            }
            V a=O;
            for(int j=0;j<=31;j++){
                float phi=tau*j/31.f;
                V p=root+V{cos(phi),.0f,.64f*sin(phi)}*(.127f+2.117f*dt);
                p.y=height(p.x,p.z,f)+.017f;
                if(j)s.tube(a,p,.019f*(1.03f-dt),.023f*(1-dt),rgb(white),FOAM,4);
                a=p;
            }
        }
        auto p=run(f)+V{.03f,.009f,.02f};
        s.oval(p,V{.763f,.013f,.137f},rgb(navy),PEN,X,Y,Z,16,5);
    }
    static void bergs(Scene& s,float f){
        if(f>=profile)return;
        // Frozen outcroppings peel away on both sides of the lane.
        for(int side:{-1,1})for(int i=0;i<88;i++){
            int k=7913+side*1559+i*139;
            float x=-18.f+.322f*i;
            float lean=1-ease(5.47f,10.1f,x);
            float rear=1.f-ease(-4.31f,-.371f,x);
            float z=(2.681f+2.293f*rnd(k+1)+.583f*cos(x)+2.64f*rear)*side;
            V p={x,-1.184f,z};
            float h=(1.069f+2.79f*rnd(k+5))*lean;
            V v={1.166f*sn(k),1.187f+h,side*(.13f+.337f*rnd(k+2))*h};
            s.crystal(p,p+v,.819f+.681f*rnd(k+4),2.43f*rnd(k+6),k);
            if(i%2==0){
                p.z+=side*3.19f;
                s.crystal(p,p+v*1.64f,2.46f,1.71f*rnd(k+8),k);
            }
        }
        // A late eruption of broken ice screens the source while the
        // lens draws close to the runner. Both silhouettes remain solid.
        float fan=ease(4115,4139,f);
        if(fan>.005f)for(int j=0;j<53;j++){
            int k=4173+j*173;
            float z=(j-26)*.217f;
            V p={-.081f+.487f*sn(k),-.57f,z};
            V d={-.981f+1.319f*sn(k+1),2.739f+2.117f*rnd(k+2),z*.417f};
            s.crystal(p,p+d*fan,.357f+.457f*rnd(k+5),1.74f*rnd(k+6),k);
        }
        for(int j=0;j<255;j++){
            int k=j*337+4813;
            float t=(f-4092-12.81f*rnd(k))/60.f;
            if(t<0||t>1.1f)continue;
            int side=j%2?1:-1;
            V root={-1.41f+2.842f*sn(k+1),.171f+.511f*rnd(k+4),side*(.906f+1.187f*rnd(k+7))};
            V d={2.31f+5.391f*rnd(k+3),4.91f+8.416f*rnd(k+2),side*(1.71f+3.57f*rnd(k+8))};
            V c=root+d*t-Y*(4.905f*t*t);
            if(c.y<-.361f)continue;
            float w=.043f+.277f*sq(rnd(k+5));
            V normal=turn(Y,norm(X+Z*sn(k+1)),f*.113f+j);
            V out=norm(cross(normal,X));
            V right=cross(out,normal);
            s.gem(c,V{w*.674f,w*1.28f,w},rgb(white),ICE,6,4,normal,right,out,.35f);
        }
    }
    static float swell(float f){
        return (.383f+.598f*ease(4163,4182,f)+1.247f*ease(4174,4199,f)+
                1.33f*ease(4197,4209,f))*ease(4158,4166,f)*(1-ease(4215,4223,f));
    }
    static V breaker(float along,float w,float f){
        float h=swell(f);
        float a=(f-strike)*.18f;
        float crest=1.f-ease(.083f,.997f,fabsf(w));
        float z=mix(footprint().z,0.f,ease(4159,4174,f))+w*(.148f+1.041f*h);
        float shoulder=(.627f+.247f*crest+.173f*sin(4.13f*w+along*.743f-.974f*a));
        float x=front(f)-along*(.723f+h);
        float u=along+.316f*sq(w)+.073f*sin(6.37f*w+a);
        float slope=ease(0.f,.97f,u)*(1-ease(1.114f,5.71f,u));
        float plume=.473f*ease(-.1f,.306f,u)*(1.f-ease(.301f,.791f,u))+
                    .63f*ease(.978f,1.418f,u)*(1.f-ease(1.413f,2.931f,u));
        float jag=.81f+.109f*sin(.17f*x+9.33f*w+a)+.13f*cos(5.79f*x+13.37f*w-a);
        float y=height(x,z,f)+h*crest*(.877f*slope+.647f*plume)*jag*shoulder-.039f;
        return V{x-.674f*max(y,0.f),y,z};
    }
    static void wake(Scene& s,float f){
        if(f<=strike||f>=4223)return;
        constexpr int nv=42;
        V row[nv+1]{};
        for(int j=0;j<=127;j++){
            V last=O,side=O;
            for(int i=0;i<=nv;i++){
                float v=(i-21)/21.f;
                V p=breaker((j-5)*.047f,v,f);
                if(j&&i)s.quad(side,row[i],p,last,rgb(blue),WAVE);
                side=row[i];last=row[i]=p;
            }
        }
        float h=swell(f);
        for(int j=0;j<731;j++){
            int k=4433+j*137;
            float w=.814f*sn(k+1),u=2.81f*sq(rnd(k));
            V a=breaker(.19f+u,w,f);
            float k0=frac(.0397f*f+rnd(k+7));
            V air=V{-.932f-.473f*rnd(k+4),.384f+.93f*rnd(k+2),.764f*sn(k+3)};
            V dir=norm(air);
            V across=norm(cross(air,Z)),out=cross(dir,across);
            float r=h*(.018f+.073f*rnd(k+5))*(1-.497f*abs(w));
            V p=a+h*(air*k0*.817f-Y*sq(k0)*.806f);
            if(p.y<.036f||r<.003f)continue;
            if(j%5==0){
                s.gem(p,V{r*1.53f,r,r*1.14f},rgb(white),FOAM,6,4,dir,across,out,.26f);
            }else{
                s.tube(p,p+dir*r*(1.93f+2.39f*rnd(k+8)),r*.628f,r*.057f,rgb(white),FOAM,5);
            }
        }
    }
    static float bankAge(float x,int side,float f){
        // Water hardens from the back of the channel towards the lens.
        if(side==1){
            float d=x-43.f;
            float front=4196.94f+.243f*d+.526f*sqrtf(d*d+11.f);
            return f-front;
        }
        return f-4236.819f-.271f*x;
    }
    static float bankH(float x,int side,float f){
        float dt=bankAge(x,side,f);
        float rise=ease(-7.91f,5.273f,dt),glass=ease(-.141f,9.17f,dt);
        float chop=.179f*cos(2.177f*x+side)+.217f*cos(.757f*x-1.1f*side);
        float w=.763f*sin(.417f*x+side)+.541f*cos(2.113f*x)+.337f*sin(6.877f*x);
        return -.49f+(4.71f+chop)*rise+(5.417f+w)*glass;
    }
    static V bank(float x,float v,int side,float f){
        float dt=bankAge(x,side,f);
        float h=bankH(x,side,f);
        float y=mix(-.79f,h,v);
        float iced=ease(-.141f,8.941f,dt);
        float curl=1.214f*sq(v)*sq(sq(v))*(1-iced);
        float ridge=.137f*sin(2.233f*x+.273f*y)+.151f*cos(4.527f*x-.103f*y)+.077f*cos(9.17f*x+.46f*y);
        ridge+=.176f*sin(1.267f*x-.371f*y+2.f*side)+.211f*cos(1.417f*x+.267f*y);
        float z=axis+side*(span+.047f*y+ridge-curl);
        return V{x,y,z};
    }
    static void walls(Scene& s,float f){
        if(f<4180.f)return;
        for(int side:{1,-1}){
            if(bankAge(side==1?43.f:-12.f,side,f)<-7.91f)continue;
            constexpr int ny=14;
            V row[ny+1]{};
            for(int i=0;i<=360;i++){
                float x=-11.f+i*.222f;
                V last=O,above=O;
                for(int j=0;j<=ny;j++){
                    V p=bank(x,float(j)/ny,side,f);
                    if(i&&j)s.quad(above,row[j],p,last,rgb(blue),SHELF);
                    if(i&&j==ny){
                        V back={.0f,-.34f,side*1.141f};
                        s.quad(row[j],p,p+back,row[j]+back,rgb(white),FROST);
                    }
                    above=row[j];last=row[j]=p;
                }
            }
            for(int j=0;j<353;j++){
                int n=7253+side*521+j*97;
                float x=-10.f+(j+.229f*sn(n))*.221f;
                float age=bankAge(x,side,f);
                if(age<-6.81f)continue;
                V p=bank(x,1,side,f);
                float frozen=ease(.18f,8.914f,age);
                if(frozen>.014f){
                    V d=V{.571f*sn(n+1),.619f+.63f*rnd(n+2),side*(.334f+.31f*rnd(n+3))};
                    float width=.374f+.416f*rnd(n+4);
                    V base=bank(x,0,side,f)+Z*side*width*.347f;
                    V tip=base+Y*(p.y+.117f)+d*frozen;
                    s.crystal(base,tip,width,2.39f*rnd(n+7),n);
                    if(j%3==0&&frozen>.071f){
                        V toe=bank(x,.194f,side,f)+Z*side*.097f;
                        V spur=toe+V{.87f*sn(n+2),frozen*(2.611f+4.815f*rnd(n+9)),-side*.33f};
                        s.crystal(toe,spur,width*.861f,1.73f*rnd(n+6),n+3);
                    }
                }
                if(frozen>.97f||p.y<.093f)continue;
                for(int i=0;i<8;i++){
                    int k=n+i*313;
                    float u=frac(.0347f*f+rnd(k+5)),g=1-frozen;
                    V v=V{.473f*sn(k),1.117f+rnd(k+1),-side*(.617f+.79f*rnd(k+2))};
                    V q=p+g*(u*v-Y*(1.83f*u*u));
                    float w=(.079f+.309f*rnd(k+4))*g;
                    s.gem(q,V{w*1.16f,w*.821f,w},rgb(white),FOAM,6,4,X,Y,Z,.313f);
                }
            }
        }
    }
    static void basalt(Scene& s,float f){
        if(f<4192||f>4279)return;
        constexpr int ny=14;
        V row[ny+1]{};
        for(int i=0;i<=188;i++){
            float x=-10.f+.432f*i;
            V last=O,other=O;
            float h=8.83f+1.729f*sin(.261f*x)+1.153f*cos(.519f*x)+.381f*sin(7.331f*x);
            for(int j=0;j<=ny;j++){
                float v=j/float(ny);
                float y=-.551f+h*v*ease(4202.f+.113f*x,4214.f+.113f*x,f);
                float z=axis-span-1.173f-.479f*y+.332f*sin(2.131f*x+.577f*y)+.281f*sn(i*327+31*j);
                V p={x,y,z};
                if(i&&j)s.quad(other,row[j],p,last,rgb(ink),BASALT);
                other=row[j];last=row[j]=p;
            }
        }
        for(int j=0;j<143;j++){
            int k=3827+j*97;
            float x=-7.331f+j*.511f;
            float h=(1.419f+5.394f*rnd(k))*ease(4202.f+.113f*x,4214.f+.113f*x,f);
            if(h<.011f)continue;
            V p={x,-1.391f,axis-span-2.71f};
            V end=p+V{.583f*sn(k+3),h,-.39f*h};
            s.crystal(p,end,.917f+.857f*rnd(k+1),2.79f*rnd(k+2),k);
        }
    }
    static V nose(float f){
        // A glancing strike on the first shelf, then a straight run
        // between the newly frozen banks. The fire reaches the lens last.
        if(f<profile){
            float clear=ease(first,4115,f);
            float yaw=ease(4114,4149,f);
            return V{-1.221f-3.79f*clear+4.47f*yaw,2.071f+.663f*clear-.947f*yaw,.417f-3.61f*yaw};
        }
        float s=ease(4208,4277,f);
        static constexpr float keys[][2]={
            {4149,1.9f},{4208,11.7f},{4232,16.3f},{4259,21.4f},{4276,33.57f},
            {4285,41.171f},{4291,50.6f},{4296,56.1f},{4302,61.06f},{4306,farEye},{4314,72.1f}};
        float x=keys[0][1];
        for(size_t i=1;i<sizeof(keys)/sizeof(*keys);i++){
            auto a=keys[i-1],b=keys[i];
            if(f<=b[0]){x=mix(a[1],b[1],ramp(a[0],b[0],f));break;}
        }
        return V{x,3.337f+.191f*s-.813f*ease(4287,4306,f),axis+.277f*(1-s)};
    }
    static float radius(float f){
        if(f<profile)return 4.417f-2.317f*ease(4101,4116,f)-.536f*ease(4115,4149,f);
        return 3.128f+.163f*ease(4263,4290,f);
    }
    static void heat(Scene& s,float f){
        V p=nose(f);
        float w=radius(f);
        V d=f<profile?norm(X-Y*.517f+Z*.071f):X;
        V b=turn(Y,d,f<profile?.617f-.871f*ease(first,4124,f):-.187f+.361f*ease(4256,4306,f));
        s.moltenFist(p,d,b,w,1.97f*w,.974f,631,true);
        for(int i=0;i<41;i++){
            float a=tau*i/41.f;
            int n=1471+i*157;
            V ray=turn(Z,d,a);
            V q=p+ray*w*(.54f+.29f*rnd(n))-d*w*(.29f+.327f*rnd(n+4));
            V v=ray*.319f-d*(1.21f+.927f*rnd(n+2));
            s.flameTongue(q,v*w,cross(ray,d),ray,(.109f+.137f*rnd(n+1))*w,.137f*f+i,n,.931f);
        }
    }
    static void ablate(Scene& s,float f){
        // The core's thumb projects farther than the knuckles. A narrow
        // band of the exposed ridges melts before the whole fist arrives.
        if(f<4221)return;
        V p=nose(f);
        float clearance=radius(f)*1.247f+.119f;
        for(auto& v:s.vertices){
            float forward=v.p.x-p.x;
            float heat=ease(4221,4237,f)*(1-ease(.374f,5.816f,forward));
            if(heat<.0001f)continue;
            float d=v.p.z-p.z;
            float depth=clearance-fabsf(d);
            float recession=.5f*(depth+sqrtf(depth*depth+.021f));
            v.p.z+=(d>0?1.f:-1.f)*recession*heat;
        }
    }
    // Bow spray and vapour are emitted from the water under the leading
    // knuckles. Each droplet has its own launch time and ballistic arc.
    static void vapour(Scene& s,float f){
        if(f<4249||f>=4307)return;
        float advance=ease(4271,4295,f);
        float base=(.137f+.863f*advance)*ease(4249,4257,f);
        for(int j=0;j<811;j++){
            int seed=7137+j*157;
            int side=j%2?1:-1;
            float life=.263f+.113f*rnd(seed+5);
            float u=frac(f/(life*60.f)+rnd(seed));
            float t=u*life;
            V ember=nose(f-t*60.f);
            float z=side*(.317f+2.14f*rnd(seed+2));
            float x=ember.x+.41f+.583f*sn(seed+6);
            V p={x,height(x,z+axis,f-t*60.f),z+axis};
            float speed=13.f+42.13f*ease(4265,4292,f);
            V flow={speed+6.731f*sn(seed+3),
                    (2.13f+8.31f*rnd(seed+4))*base,
                    side*(2.49f+3.17f*rnd(seed+7))*base};
            p+=flow*t-Y*(4.905f*t*t);
            if(abs(p.z-axis)>span-.231f||p.y<-.111f||p.x>farEye-.71f)continue;
            float w0=(.073f+.37f*sq(rnd(seed+1)))*base;
            float w=w0*(.67f+.411f*sin(kPi*u))*(1.f-ease(.613f,.993f,u));
            if(w<.007f)continue;
            V sideward=norm(V{.251f,1.f+sn(seed+9)*.411f,side*.78f});
            V depth=norm(cross(X,sideward)),across=cross(sideward,depth);
            if(j%7==0){
                s.tube(p,p+sideward*w*2.73f,w*.411f,0,rgb(white),FOAM,5);
            }else{
                s.gem(p,V{w*1.613f,w*.763f,w*1.01f},rgb(white),STEAM,7,4,sideward,depth,across,.197f);
            }
        }
    }
    static void camera(Flight& view,float f){
        if(f<profile){
            float rush=ease(4130,4149,f);
            float shift=ease(4101,4121,f);
            float back=ease(4123,4138,f);
            V lead=run(f);
            V focus=lead+V{.217f,.691f,.0f};
            float dolly=6.531f-1.07f*shift-1.117f*back-2.13f*rush;
            V eye=focus+V{dolly,.371f+.36f*shift-.491f*back-.413f*rush,
                .257f-1.317f*shift+1.479f*back+.094f*rush};
            float x=.361f-.111f*shift+.124f*back+.103f*rush;
            float y=.631f+.029f*shift+.076f*back-.033f*rush;
            Plunge::frameAt(view,eye,focus,x,y,46.f-.7f*rush,.038f-.131f*shift+.149f*back-.031f*rush);
            return;
        }
        float pass=ease(4161,4174,f);
        float swell=ease(4165,4187,f);
        float half=ease(4189,4206,f);
        float turn=ease(4196,4216,f);
        float lock=ease(4211,4225,f);
        float near=ease(4255,4268,f);
        auto& s=view.actor;
        V follow=run(f)+V{.177f,.616f,.111f};
        V lip={front(f)-1.336f-1.763f*swell,.27f+.473f*swell,.17f};
        V focus=mix(follow,lip,pass);
        V eye=focus+V{.311f*pass+2.411f*half,.143f+.387f*swell,2.459f+2.156f*swell+.834f*half};
        float x=.351f+.206f*pass-.019f*swell;
        float y=.569f+.039f*pass+.089f*swell;
        Plunge::frameAt(view,eye,focus,x,y,41.731f+.83f*pass,-.051f+.034f*pass-.067f*half);
        if(f<4196)return;
        float rush=ease(4286,4303,f);
        float creep=ease(4220,4249,f);
        float swellLag=.381f*sin(.097f*(f-4226))*(1-near);
        V rest={farEye-1.3f*(1.f-creep)+swellLag,3.417f-.556f*lock-.419f*near+.273f*rush,
                axis+.913f*(1.f-lock)+(.113f+.213f*creep)*(1-near)};
        V look=norm(V{-1.f,.191f+.024f*creep-.006f*near-.203f*rush,
                  .119f*(1.f-lock)+.023f*(1-near)});
        V eye2=mix(eye,rest,turn)+X*(3.416f*4.f*turn*(1-turn));
        V lens=norm(mix(s.look,look,turn));
        s.camera(eye2,eye2+lens,42.561f+3.711f*turn-3.111f*lock+4.33f*near,
                 -.017f-.067f*half+.103f*turn-.019f*lock);
    }
    static void build(int frame,float ratio,Flight& view,Flight::Mesh& mesh,bool incoming=false){
        mesh.clear();
        if(frame<(incoming?preRoll:first)||frame>=stop)return;
        float f=clock(frame);
        view.tick=f;view.aspect=ratio;
        auto& s=view.actor;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        camera(view,f);
        bool runner=f<4172;
        if(runner){guard(s,f);view.emit(mesh,0);}
        water(s,f);view.emit(mesh,BRINE);
        if(f<profile){bergs(s,f);view.emit(mesh,SHOAL);}
        if(f>=strike&&f<4223){wake(s,f);view.emit(mesh,TORRENT);}
        if(f>=4180){
            size_t start=mesh.size();
            walls(s,f);ablate(s,f);view.emit(mesh,GLACIER);
            // Signed length along the strait from each wall vertex to
            // the current leading knuckle. Positive lies ahead of the fist.
            float head=nose(f).x;
            for(size_t i=start;i<mesh.size();i++)mesh[i].impulse.w=mesh[i].impulse.x-head;
        }
        if(f>=4192){basalt(s,f);view.emit(mesh,BANK);}
        if(f<profile||f>=4193){heat(s,f);view.emit(mesh,COAL);}
        if(f>=4249){vapour(s,f);view.emit(mesh,STEAM_BANK);}
        view.tip=breaker(.947f,0,f);view.fist=nose(f);
        Q fire=view.project(view.fist);
        Q lava=fire.w>.067f?view.screen(view.fist):Q{-5,-5,0,0};
        view.cues={runner?view.screen(s.poses[0].head):Q{-5,-5,0,0},
            view.project(view.tip).w>.067f?view.screen(view.tip):Q{-5,-5,0,0},lava,
            Q{f,radius(f)*lava.z,ease(4196,4216,f),ease(4281,4309,f)},
            vec(s.eye,s.view.eye.w)};
    }
};
