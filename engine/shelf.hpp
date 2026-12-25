#pragma once
#include "crossing.hpp"

// The tilted shelf, both guards, the submerged channel and the lava bank
// share one perspective transform. Coordinates are in metres with +Y up.
// Timing here is local to the 179-frame shot. Pose keys and the animated
// water surface use separate clocks, as in the rest of the production.
struct Shelf {
    using Stream=std::vector<Rime::Corner>;
    static constexpr int first=3066,stop=3245;
    enum Face{CAST=5,ICE_TOP,WALL,ROCK,SPRAY};
    float time=0,tick=0,progress=0,surge=0,split=0,arrival=0,fall=0;
    float aspect=1.761111f,distance=8.4f,focal=1.218f,si=.76f,co=.65f,track=0;
    V eye=O;
    Scene actors;
    V base[2]={},fist[2]={};
    struct Cues {
        Q cold,hot,icePalm,hotPalm,view,camera;
    } cues{};
    static_assert(sizeof(Cues)==96);
    Q project(V v)const{
        float depth=distance-v.y*si-v.z*co;
        return Q{2*(v.x-track)*focal/aspect,2*(v.y*co-v.z*si)*focal,depth-.23f,depth};
    }
    V locate(float x,float y,float altitude)const{
        float u=(y-.5f)/focal;
        float depth=(distance*si-altitude)/(si+co*u);
        return V{track+(x-.5f)*aspect*depth/focal,altitude,
                 distance*co-depth*(co-si*u)};
    }
    void camera(int frame,float ratio){
        time=frame-first;
        // Two phases leading into each held drawing. Slight drift keeps the
        // water and the crack tips alive through a four-frame exposure.
        float offset=fmodf(time,10.f);
        float change=(offset>=5?2.37f:0.f)+(offset>=6?2.63f:0.f)+(offset>=9?2.31f:0.f);
        tick=time-offset+.125f*offset+.875f*change;
        progress=tick/178.f;
        surge=ease(99,149,tick);
        split=ease(6,119,tick);
        arrival=ease(12,93,tick);
        fall=ease(76,151,tick);
        aspect=ratio;
        focal=1.019f+.153f*arrival-.063f*fall;
        distance=9.17f-2.44f*arrival-1.66f*fall;
        float angle=.781f-.132f*progress-.082f*surge;
        si=sin(angle);co=cos(angle);
        track=-.37f*split-.49f*surge;
        eye={track,distance*si,distance*co};
    }
    void surface(Stream& out,V a,V b,V c,Face type,float k,float gain=1){
        V n=norm(cross(b-a,c-a));
        if(dot(n,eye-a)<0)n=-n;
        Q mat={k,gain,0,float(type)};
        auto add=[&](V p){out.push_back({project(p),mat,vec(n,k),vec(p,tick)});};
        add(a);add(b);add(c);
    }
    void quad(Stream& out,V a,V b,V c,V d,Face type,float k,float gain=1){
        surface(out,a,b,c,type,k,gain);
        surface(out,a,c,d,type,k,gain);
    }
    // A staggered fault runs along the thick central rib. A travelling
    // wave breaks the rib into pieces which rotate and fall into the sea.
    float fault(float z) const {
        return .476f-.471f*z+.16f*sin(1.838f*z)+.073f*sin(5.19f*z+.42f);
    }
    void rib(Stream& out){
        for(int j=-13;j<7;j++){
            int seed=2209+j*613;
            float z=.974f*j+.161f*sn(seed);
            float next=.974f*(j+1)+.161f*sn(seed+613);
            float mid=(z+next)*.5f;
            float start=17.f-4.21f*mid+6.f*sn(seed+9);
            float release=ease(start,start+54.f,tick);
            float life=max(.0f,tick-64.f+2.98f*mid-9.f*sn(seed+7))*.0147f;
            float w=.462f+.086f*sn(seed+22)+.86f*(1.f-ease(21.f,98.f,tick));
            V hinge=V{fault(mid),.151f,mid};
            V axis=norm(V{.56f*sn(seed+1),.17f*sn(seed+2),1});
            float omega=sn(seed+33)*1.094f;
            V speed={.66f*sn(seed+23),.546f+.09f*sn(seed+3),.457f*sn(seed+4)};
            V shift=life*speed-Y*(4.905f*life*life)+V{.082f*sn(seed),-.082f,.04f*sn(seed+7)}*release;
            float rad=omega*(.191f*release+life);
            auto point=[&](float d,float part){
                float crest=.812f*(1.f-arrival)*(.802f+.373f*part)+.368f*release*sn(seed+3);
                V raw={fault(d)+w*(2*part-1),crest+.081f*sn(seed+16)*release,d};
                return hinge+turn(raw-hinge,axis,rad)+shift;
            };
            V a=point(z,0),b=point(z,1),c=point(next,1),d=point(next,0);
            V down=turn(-Y*(1.72f+.337f*rnd(seed+2)),axis,rad);
            float k=rnd(seed+41);
            quad(out,a,b,c,d,ICE_TOP,k);
            quad(out,b,b+down,c+down,c,WALL,k);
            quad(out,a,d,d+down,a+down,WALL,k);
            quad(out,c,c+down,d+down,d,WALL,k);
        }
    }
    void banks(Stream& out){
        // Shared nodes avoid gaps between the top and side faces.
        for(int side:{-1,1}){
            constexpr int slices=48;
            V previous[6]{};
            bool hot=side>0;
            for(int row=0;row<slices;row++){
                int s=row*119+side*17;
                float z=-18.6f+row*.557f+.093f*sn(s);
                float raw=fault(z);
                float gap=.59f+split*(hot?1.04f:.76f)+surge*.49f+.734f*(1.f-ease(21.f,98.f,tick));
                float leading=raw+side*gap+.105f*sn(s+1);
                float left=max(-3.83f,.286f-.397f*z-.49f*split-1.18f*surge);
                float right=2.53f-.176f*z-.454f*surge;
                float near=mix(leading,hot?right:left,ease(43,149,tick));
                if(hot)near+=surge*.176f*sn(s+36);
                else near+=surge*.18f*sn(s+7);

                // The shelf around each landing mark has a level tread.
                float support=hot?ease(78.f,107.f,tick):ease(43.f,74.f,tick);
                near=hot?mix(near,min(near,2.53f),support):mix(near,max(near,-1.57f),support);
                float height=hot?-1.171f-1.218f*fall:0.f;
                float top=hot?height:mix(.59f*(1.f-arrival),height,split);
                float width=hot?17.3f:3.64f+9.1f*split;
                float shore=hot?1.f:ease(7.f,96.f,tick);
                V current[6]{};
                current[1]={near,mix(top+.146f*sn(s+2),height,support),z};
                current[0]=current[1]+V{-.12f*side,-3.71f,0};
                for(int j=2;j<6;j++){
                    float u=float(j-1)*.25f;
                    float x=near+side*width*u+.307f*sn(s+14*j);
                    float h=height+.054f*sn(s+j);
                    if(hot)h+=.143f*sn(s+22)*u+.68f*u;
                    else h+=.166f*u-.41f*(1.-shore);
                    if(j<=2)h=mix(h,height,support);
                    current[j]={x,h,z+.122f*sn(s+14*j+3)};
                }
                if(row)for(int j=0;j<5;j++)
                    quad(out,previous[j],previous[j+1],current[j+1],current[j],
                         hot?ROCK:(j==0?WALL:ICE_TOP),rnd(s+j*3),hot?fall:shore);
                std::copy(current,current+6,previous);
            }
        }
    }
    void fragments(Stream& out){
        for(int i=0;i<83;++i){
            int s=2281+83*i;
            float age=(tick-13.f-rnd(s+12)*97.f)/68.f;
            if(age<0||age>1.16f)continue;
            float z=-4.54f+6.81f*rnd(s+7);
            V start={fault(z)+sn(s+13)*.43f,.1f,z};
            V pos=start+V{sn(s+1)*1.12f,rnd(s+2)*2.08f,sn(s+3)*.7f}*age-Y*4.905f*sq(age);
            float radius=.071f+.288f*sq(rnd(s+4));
            V pitch=norm(randomVec(s+5));
            V right=turn(norm(cross(pitch,Z)),pitch,age*(3+8*rnd(s+6)));
            V up=norm(cross(right,pitch));
            V a=pos+right*radius,b=pos-right*.771f*radius+up*.527f*radius;
            V c=pos-right*.612f*radius-up*.612f*radius,d=pos+pitch*radius*.91f;
            float k=rnd(s+8);
            surface(out,a,b,c,WALL,k);surface(out,d,a,c,WALL,k);
            surface(out,a,d,b,ICE_TOP,k);surface(out,c,b,d,ICE_TOP,k);
        }
    }
    // A succession of blue-white plumes follows the collapsing rib. The
    // base of every stream sits below the waterline. Droplets detach from
    // its crest, then accelerate downwards under the same gravity as ice.
    void geyser(Stream& out){
        float clock=.23f*time+.77f*tick;
        if(clock<79.f)return;
        auto nozzle=[&](int burst){
            float u=burst/3.f;
            return V{.75f-.67f*u,-2.71f,-3.69f+2.83f*u};
        };
        for(int burst=0;burst<4;burst++){
            float age=(clock-79.f-14.3f*burst)/60.f;
            if(age<=0)continue;
            int s=631*burst+7151;
            float speed=5.71f+1.61f*burst;
            float lift=min(age,.692f);
            float height=speed*lift-4.905f*sq(lift);
            float spread=ease(.008f,.482f,age);
            constexpr int N=24;
            V last[N+1];
            for(int row=0;row<=16;row++){
                float t=row/16.f;
                float radius=(.294f+.427f*t+.232f*sq(sin(t*kPi)))*spread;
                radius*=1.f-.91f*ease(.672f,1.f,t);
                V centre=nozzle(burst)+V{.391f,.0f,-.17f}*sq(t)*spread+Y*height*t;
                V previous=O,back=O;
                for(int i=0;i<=N;i++){
                    float angle=tau*float(i%N)/N;
                    float nudge=sin(angle*7.f+.661f*burst+.2f*t);
                    float spin=angle-.43f*lift+.12f*nudge;
                    float r=radius*(.856f+.149f*nudge+.252f*sn(s+47*row+(i%N)));
                    V here=centre+V{cos(spin),.15f+.392f*sn(s+41*row+(i%N)),sin(spin)}*r;
                    if(row>0&&i)quad(out,previous,back,last[i],here,SPRAY,t,spread);
                    if(row>0)back=last[i];
                    last[i]=here;previous=here;
                }
            }
            for(int i=0;i<134;i++){
                int a=s+i*31;
                float life=age-rnd(a+1)*1.32f;
                if(life<0.f)continue;
                float az=tau*rnd(a+2);
                float root=.061f+.452f*rnd(a+3);
                V lateral={cos(az),0,sin(az)};
                V velocity=Y*speed*(.542f+.571f*rnd(a+4))+lateral*(.17f+2.46f*sq(rnd(a+5)))+X*.472f;
                V p=nozzle(burst)+lateral*root+velocity*life-Y*4.905f*sq(life);
                if(p.y< -2.583f)continue;
                float r=.011f+.084f*sq(rnd(a+7));
                V up=norm(velocity-Y*9.81f*life);
                V right=norm(cross(up,Z))*r;
                V side=norm(cross(right,up))*r;
                V bottom=p-up*r*(1.26f+1.13f*rnd(a+8)),top=p+up*r*1.17f;
                V ring[]={p+right,p+.89f*side,p-right,p-.813f*side};
                for(int j=0;j<4;j++){
                    V b=ring[j],c=ring[(j+1)%4];
                    surface(out,top,b,c,SPRAY,.63f+.3f*rnd(a+9),r);
                    surface(out,bottom,c,b,SPRAY,.49f+.28f*rnd(a+9),r);
                }
            }
        }
    }
    void figure(Stream& out,int frame,bool fire){
        float side=fire?-1.f:1.f;
        float u=arrival;
        float j=ease(52,91,tick);
        float brace=expf(-sq((tick-96.f)*.037f));
        float punch=ease(103.f,148.f,tick);
        float down=ease(8.f,115.f,tick);
        float w=sin(kPi*down);
        float from=fire?.735f:.302f;
        float through=fire?.867f:.194f;
        float hold=fire?.836f:.232f;
        float x=mix(from,through,ease(0.f,37.f,tick));
        x=mix(x,hold,ease(43.f,86.f,tick));
        x+=fire?.042f*surge:-.068f*surge;
        float y=fire?.271f+.316f*down+.031f*fall:.261f+.457f*u-.022f*surge;
        float terrain=fire?-1.171f-1.218f*fall:0.f;
        float altitude=terrain+(fire?1.91f:1.32f)*(1.f-(fire?down:u));
        float stand=ease(fire?74.f:55.f,fire?115.f:93.f,tick);
        V root=locate(x,y,altitude);
        V planted=fire?V{3.452f,altitude,-1.75f}:V{-2.498f,altitude,1.264f};
        root=mix(root,planted,stand);
        Scene::Act act;
        act.run=(.118f+.571f*w)*(1.f-stand);
        act.stance=fire?.331f:.393f;
        act.stride=.25f+.23f*down+.49f*fire;
        act.punch=fire?.42f-.27f*fall:.31f+.61f*punch;
        act.crouch=fire?.197f+.47f*fall:.194f+.54f*brace+.23f*surge;
        act.energy=fire?.78f:.38f+.55f*punch;
        act.turn=side*(.33f-.812f*down+.397f*punch);
        act.lean=fire?.21f*fall-.163f:.118f*brace+.293f*punch;
        act.tilt=.14f*side*sin(9.f*progress);
        act.look=fire?.176f:0.f;
        act.lock=true;
        act.target=V{side*(.72f+.381f*punch),1.17f+.42f*w-.434f*brace-(fire?.174f:.388f)*punch,.16f*side};
        V heading=norm(V{side,0,(fire?-.064f:.265f)+.24f*(1.f-u)});
        actors.begin(frame,60,1902,1080,false);
        actors.t=(first+tick)/60.f;
        actors.camera(eye-root,Y*.81f,46);
        V palm=actors.fighter(fire,O,heading,act);
        V hip=actors.poses[fire].hip;
        float tilt=(fire?-.249f+.361f*down:-.28f*(1.-j)+.131f*brace-.026f)*(1.f-stand);
        float twist=fire?-.16f*(1.f-down):.226f*(1.-u);
        auto rotated=[=](V p){return turn(turn(p,Y,twist),Z,tilt);};
        auto at=[=,&root](V p){return root+rotated(p-hip)+hip;};
        // A planted boot touches the tread at the lowest sole vertex.
        float bottom=10.f;
        for(auto &v:actors.vertices)if(int(v.pigment.w)==HIDE)
            bottom=min(bottom,at(v.p).y);
        root.y+=(terrain-bottom)*stand;
        base[fire]=root;
        fist[fire]=at(palm);
        for(auto &v:actors.vertices){
            V pos=at(v.p);
            Q attr={v.pigment.w,fire?1.f:0.f,0.f,float(CAST)};
            out.push_back({project(pos),attr,vec(rotated(v.n),0),v.pigment});
        }
    }
    Q screen(V p)const{
        Q c=project(p);return Q{.5f+.5f*c.x/c.w,.5f-.5f*c.y/c.w,focal/c.w,p.y};
    }
    void build(int frame,float ratio,Stream& out){
        out.clear();
        if(frame<first||frame>=stop)return;
        camera(frame,ratio);
        banks(out);rib(out);fragments(out);geyser(out);
        figure(out,frame,false);figure(out,frame,true);
        cues={screen(base[0]),screen(base[1]),screen(fist[0]),screen(fist[1]),
              Q{tick,progress,distance,track},Q{focal,si,co,aspect}};
    }
};
