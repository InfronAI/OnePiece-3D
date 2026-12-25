#pragma once
#include "bastion.hpp"
#include "clasp.hpp"

// The same hand is seen from across the strait. Its local cylinder is
// installed between the elbow and wrist of the fire guard. The fracture
// leaves the grasp and travels down this cylinder in the opposite direction.
struct Rupture {
    static constexpr int first=101,breakAt=120,release=127,stop=150;
    enum Kind { GLAZE=114, CHIP, PEAK, HEAT, BRASH, SMITH, GUARD };
    static float exposure(int frame){
        constexpr float keys[][2]={
            {101,102},{106,102},{107,102.64f},{108,105.748f},{114,111.58f},{115,113.913f},
            {117,115.663f},{119,117.619f},{120,120.087f},{121,121.597f},{122,122.007f},
            {124,122.699f},{126,124.839f},{127,126.561f},{128,127.616f},{130,128.293f},
            {131,128.839f},{132,129.838f},{133,130.146f},{136,131.511f},{138,133.053f},
            {140,134.631f},{142,136.917f},{144,138.321f},{146,140.063f},{147,142.861f},
            {148,145.948f},{149,148.827f},{150,150.f}};
        for(size_t i=1;i<sizeof(keys)/sizeof(keys[0]);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return 150;
    }
    struct Grip {
        V o,x,y,z;
        V vector(V v)const{return x*v.x+y*v.y+z*v.z;}
        V world(V p)const{return o+vector(p);}
        V relative(V p)const{V d=p-o;return {dot(d,x),dot(d,y),dot(d,z)};}
        V wrist()const{return world({-.032f,-.104f,.126f});}
    };
    static Grip placement(const Scene::Skeleton& fire){
        V a=fire.elbow[1],b=fire.wrist[1];
        V x=norm(a-b),y=norm(cross(Z,x));
        return {mix(b,a,.427f),x,y,cross(x,y)};
    }
    static void place(Scene& s,size_t from,const Grip& g){
        for(size_t i=from;i<s.vertices.size();i++){
            auto& v=s.vertices[i];
            v.p=g.world(v.p);v.n=g.vector(v.n);
        }
    }
    // A deeper lower panel between the split tails catches a slower
    // updraft. Integrate cloth tangents along the weft to keep the free
    // edge from stretching as the wave travels away from the collar.
    static void cape(Scene& s,bool fire,float f){
        const auto& p=s.poses[fire];
        float sign=fire?1.f:-1.f;
        Scene::Dye dye(fire);
        V attachment=p.collar+X*(sign*.094f)-Y*.023f-Z*.053f;
        V out=X*sign;
        constexpr int U=28,N=18;
        V prev[N+1]{};
        float size=(fire?1.125f:1.021f)*(.97f-.377f*ease(140.f,150.f,f));
        float drift=ease(106.f,121.7f,f);
        float blast=ease(120.21f,128.f,f);
        float phase=(f-102.f)*.186f+fire*2.731f;
        for(int i=0;i<=U;i++){
            float u=i/float(U);
            V l=O,r=O;
            for(int k=0;k<=N;k++){
                float v=k/float(N);
                float ripple=.223f*sin(phase*.661f-u*6.37f+v*.931f);
                float wave=.41f*sin(phase*.747f-3.39f*u-1.704f*v);
                float sag=(.49f+.278f*drift+.157f*blast)*v+.017f-.147f*drift-.147f*blast;
                float pitch=-sag+ripple*cos(v*.733f+u*2.f)+wave*u;
                float spread=.216f*cos(phase*.9f-3.72f*u+v*2.88f)+.233f*sin(13.83f*v+phase*.321f-3.831f*u);
                float edge=1.f-.19f*sq(v)+.032f*sin(16.39f*v)+.079f*sq(sin(kPi*v));
                V last=prev[k];
                V start=attachment-Y*(.281f*v)+Z*(.184f*v-.149f);
                V d=norm(out+Y*pitch+Z*spread);
                V point=i?last+d*(size*edge/U):start;
                V shade=fire?dye.cloth:dye.cloth*.921f;
                V wind=mix(shade*.91f,shade*1.113f,smooth(.45f+1.7f*spread));
                if(k==2||k==16)wind=dye.inner;
                if(i==27||k==1||k==17)wind=dye.trim;
                if(i&&k)s.quad(l,r,last,point,wind,FABRIC);
                r=last;l=point;prev[k]=point;
            }
        }
    }
    static void plant(Scene::Act& a,V foot,V direction,bool hot){
        V side=norm(cross(direction,Y))*(hot?-1.f:1.f);
        V stride=direction*a.stance+side*.19f;
        a.footLock=a.brace=true;
        // Bottom of the curved 14-sided tread, in the sole's local frame.
        constexpr float rise=.101794f;
        a.toe=foot+stride+Y*rise;
        a.support=foot-stride+Y*rise;
    }
    static Grip smith(Flight& v,Flight::Mesh& mesh,float f){
        auto& s=v.actor;
        float blast=ease(117.f,126.f,f);
        float pull=ease(133.f,145.f,f);
        float motion=ease(102.f,117.f,f);
        V hot=Bastion::hotFoot;
        Scene::Act act=Bastion::drive(hot,0,0);
        act.customSleeve=f<133.3f;
        float level=1.f-pull;
        act.crouch-=.163f*level;
        act.lean-=.12f*level;
        act.target+=V{-.029f,-.291f,.014f}*level;
        act.tilt-=.161f*level;
        act.energy=mix(.329f,.94f,ease(117.8f,133.11f,f));
        act.draft=V{.921f,.471f+.417f*sin(f*.489f),-.241f}*(.113f+.727f*motion+.939f*blast)*(1.f-pull);
        // The hot wrist holds the ice still while the wind moves the mantle.
        s.t=mix(102.f,f,pull)/60.f;
        plant(act,hot,norm(-X+Z*.284f),true);
        s.fighter(true,hot,norm(-X+Z*.284f),act);
        cape(s,true,f);
        Grip g=placement(s.poses[1]);
        if(act.customSleeve){
            size_t k=s.vertices.size();
            Clasp::fabric(s,-.153f,.212f);
            for(size_t j=k;j<s.vertices.size();j++){
                V pigment=mix(rgb(0x4680a7),rgb(0xe4f5ff),.36f+.29f*s.vertices[j].n.y);
                s.vertices[j].pigment=vec(pigment,ICE);
            }
            s.loom(-X*.16f,-X*.144f,Z,{{0,.089f,.086f},{.61f,.101f,.097f},{1,.098f,.108f}},
                   rgb(0xd99331),IRON,32);
            place(s,k,g);
        }
        Clasp::pigment(v,mesh,SMITH);
        return g;
    }
    static Grip anchor(){
        static const Grip fixed=[](){
            Flight tmp;
            Flight::Mesh mesh;
            tmp.actor.begin(102,60,1902,1080,false);
            return smith(tmp,mesh,102.f);
        }();
        return fixed;
    }
    static Grip stage(Flight& v,Flight::Mesh& mesh,float f){
        Grip g=smith(v,mesh,f);
        auto& s=v.actor;
        float motion=ease(102.f,117.f,f);
        float blast=ease(117.f,126.f,f);
        float pull=ease(126.f,145.f,f);
        float dt=max(0.f,f-126.f)/60.f;
        float move=sat(dt/.4f);
        float flight=4.905f*dt*max(0.f,.4f-dt);
        V cold=mix(V{1.898f,.015f,-.154f},Bastion::coldFoot(Bastion::dollyAt(0)),move)+Y*flight;
        s.t=f/60.f;
        auto ice=Bastion::brace(0,0,0,0,0);
        float regroup=ease(135.f,150.f,f);
        ice.run*=regroup;
        ice.stride=mix(-.129f,ice.stride,regroup);
        ice.crouch=mix(.336f+.051f*motion+.105f*blast+.216f*ease(126.f,137.f,f),ice.crouch,regroup);
        ice.turn=.097f*(1.f-pull);
        ice.lean=(.006f-.45f*ease(126.f,132.f,f)+.179f*ease(132.f,141.f,f))*(1.f-regroup);
        ice.tilt=mix(-.064f,ice.tilt,regroup);
        ice.punch=mix(.917f-.641f*pull,ice.punch,regroup);
        ice.yield=.327f*pull*(1.f-regroup);
        ice.energy=mix(.326f,ice.energy,pull);
        ice.pitch=(-.143f+.095f*blast+.317f*pull)*(1.f-regroup);
        ice.draft=V{-.873f,.107f-.293f*cos(.317f*f),.29f}*(.173f+.59f*motion+1.8f*blast)*(1.f-regroup);
        ice.customHand=f<exposure(release);
        ice.wristTarget=g.wrist();
        ice.spread=ease(139.f,128.f,f);
        if(!ice.customHand&&f<134.71f){
            ice.lock=true;
            float t=ease(126.f,134.73f,f);
            V hand=cold+V{.719f,1.034f,.513f};
            V target=g.wrist()+V{-.061f,-.047f,.053f};
            ice.target=mix(target,hand,t)+V{-.083f,-.126f,.241f}*sin(kPi*t);
        }
        if(ice.customHand)plant(ice,cold,norm(X+Z*.228f),false);
        s.fighter(false,cold,norm(X+Z*.228f),ice);
        cape(s,false,f);
        if(ice.customHand){
            auto& pose=s.poses[0];
            size_t k=s.vertices.size();
            Clasp::palm(s,100);
            place(s,k,g);
            pose.palm[1]=g.world(V{-.016f,-.033f,.121f});
        }
        Clasp::pigment(v,mesh,GUARD);
        return g;
    }
    static void lens(Flight& v,int frame,float f,float ratio){
        Scene& s=v.actor;
        s.begin(frame,60,1902,1080,false);
        v.tick=f;v.aspect=ratio;
        float shift=ease(127.7f,142.7f,f);
        float back=pow(ramp(127.f,150.f,f),1.873f);
        float pan=.293f*ease(127.41f,150.f,f)+.707f*pow(ramp(126.f,150.f,f),1.697f);
        float jolt=.0021f*expf(-sq((f-121.4f)*.873f))+.013f*expf(-sq((f-129.11f)*.473f));
        float shake=(.018f+.124f*ease(144.3f,149.7f,f))*ease(132.f,147.f,f)*(1.f-ease(148.8f,150.f,f));
        float end=Bastion::dollyAt(0);
        V aim=mix(V{2.887f-.274f*shift,1.126f+.211f*shift,-.091f},
                 V{.613f-1.137f*end,1.871f+.743f*end,0},pan);
        V eye=mix(V{2.556f+.101f*shift,.873f+.047f*shift,4.104f+.13f*shift},
                 V{1.784f-1.97f*end,1.023f,6.6f+2.31f*end},back);
        float bank=mix(.014f-.026f*shift,.051f-.074f*end,pan)+.037f*sin(f*.931f)*ease(142.f,149.f,f)*ease(150.f,149.f,f);
        aim+=V{sin(f*2.971f),cos(f*1.877f),0}*(jolt+shake);
        float chase=ease(133.f,142.f,f)*ease(150.f,146.f,f);
        aim+=V{.284f,.166f,.073f}*chase;
        if(frame==147)aim+=V{.196f,.121f,0};
        if(frame==148)aim+=V{.318f,-.073f,0};
        if(frame==149)aim+=V{.467f,.268f,0};
        s.camera(eye,aim,mix(33.439f,43.f-.97f*end,pan),bank);
    }
    // Each angular strip is cut into adjoining irregular six-sided prisms.
    // Spin entire prisms around their own centroids after the pressure wave.
    static constexpr int rings=17,sectors=16;
    static float separation(int i,int j){
        int k=i*919+j*389;
        if(i==1&&j==7)return breakAt;
        return breakAt+.27f+10.97f*i/rings+1.793f*rnd(k+7);
    }
    static V node(int i,int j,int layer){
        j=(j+sectors)%sectors;
        int k=2451+139*i+229*j;
        float x=mix(-.189f,.287f,i/float(rings))+.013f*sn(k);
        float a=(j+.297f*sn(k+1)+.23f*sin(.91f*i))*tau/sectors;
        float space=Clasp::freedom(x,a);
        float h=.014f+.027f*rnd(k+2)+.041f*sq(rnd(k+4));
        float r=mix(.104f,.108f,ease(.134f,.389f,x));
        r+=layer?space*h:-.001f;
        r-=.002f*(1.f-space);
        return X*x+Clasp::out(a)*r;
    }
    struct Shard {
        V p[8],v,axis,centre;
        float rate,birth;
        V position(float f,int corner)const{
            float dt=max(0.f,(f-birth)/60.f);
            if(dt==0)return p[corner];
            return centre+turn(p[corner]-centre,axis,rate*dt)+v*dt-Y*(4.905f*dt*dt);
        }
    };
    static Shard shard(const Grip& g,int i,int j){
        Shard chunk{};
        for(int k=0;k<8;k++){
            chunk.p[k]=g.world(node(i+(k%4==1||k%4==2),j+(k%4>1),k/4));
            chunk.centre+=chunk.p[k]*.125f;
        }
        V radial=g.relative(chunk.centre);
        radial=norm(radial-X*radial.x);
        int k=i*6337+j*337;
        V ahead=g.vector(radial);
        V along=cross(ahead,g.x);
        chunk.v=ahead*(1.43f+2.983f*rnd(k+5))+Y*(1.11f+.83f*rnd(k+6))
            +g.x*(3.87f*sn(k+1)-.513f)+along*(.936f*sn(k+3));
        chunk.axis=norm(randomVec(k+11));
        chunk.rate=sn(k+2)*29.13f;
        chunk.birth=separation(i,j);
        return chunk;
    }
    static void fragments(Flight& view,Flight::Mesh& mesh,const Grip& g,float f){
        Scene& s=view.actor;
        for(int pass=0;pass<2;pass++){
            for(int i=0;i<rings;i++)for(int j=0;j<sectors;j++){
                float birth=separation(i,j);
                if((f>birth)!=bool(pass)||f>birth+21.6f)continue;
                auto chunk=shard(g,i,j);
                V p[8];
                for(int k=0;k<8;k++)p[k]=chunk.position(f,k);
                if(len(p[4]-p[0])<.002f&&len(p[6]-p[2])<.002f)continue;
                s.quad(p[4],p[5],p[6],p[7],O,ICE);
                s.quad(p[3],p[2],p[1],p[0],O,ICE);
                for(int k=0;k<4;k++){
                    int h=(k+1)%4;
                    s.quad(p[k],p[h],p[h+4],p[k+4],O,FROST);
                }
            }
            view.emit(mesh,pass?CHIP:GLAZE);
        }
    }
    static float radius(float f){
        return .156f*ease(118.f,121.81f,f)+.119f*ease(124.31f,129.218f,f)
             +.452f*ease(127.119f,147.81f,f)+.106f*ease(130.f,141.f,f)*ease(150.f,145.f,f);
    }
    static V tip(V palm,float f){
        float blast=ease(118.f,121.81f,f);
        float push=ramp(125.341f,150.f,f);
        V early=palm+V{-.102f,.217f,-.449f}*blast;
        float arc=.141f*sin(kPi*push);
        float thrust=ease(131.f,143.f,f)*ease(150.f,146.f,f);
        return mix(early,Bastion::entry,push)+V{-.939f*thrust,arc+.191f*thrust,-.99f*arc-.229f*thrust};
    }
    static void fire(Flight& view,Flight::Mesh& mesh,V palm,V nose,float f){
        if(f<118.001f)return;
        Scene& s=view.actor;
        float span=radius(f);
        V d=norm(nose-palm);
        if(f<128.791f){
            s.moltenFist(nose,d,Z,span,max(.033f,len(nose-palm)-1.069f*span),.87f,72,false);
            V hand=mix(palm,nose,.673f);
            for(int i=0;i<16;i++){
                int k=407+i*317;
                V p=hand+randomVec(k)*span*.731f;
                s.loftRock(p,X,Y,Z,span*(.237f+.219f*rnd(k+3)));
            }
        }else if(f<145.53f){
            s.moltenFist(nose,d,Z,span,max(.219f,len(nose-palm)-1.069f*span),.85f,72,false);
            V side=norm(cross(d,Z));
            float end=max(.01f,len(nose-palm)-span*.981f);
            for(int i=0;i<19;i++){
                int k=127*i+673;
                float a=tau*rnd(k)+f*.117f;
                V out=turn(side,d,a);
                V p=mix(nose,palm,.317f+.481f*rnd(k+1))+out*span*.593f;
                s.loftRock(p,X,Y,Z,span*(.186f+.267f*rnd(k+4)));
                if(i%3==0)s.flameTongue(p,-d*(end*.371f),norm(cross(out,d)),out,
                                          span*.179f,a,k,.913f);
            }
        }else Bastion::strike(s,nose,palm,span,f-150.f);
        // A seated collar joins the rolling crust to the wrist and
        // fans the hot trail backwards as the fist reaches full size.
        float growth=ease(125.17f,133.3f,f)*ease(149.1f,144.8f,f);
        if(growth>.001f){
            V side=norm(cross(d,Z));
            for(int i=0;i<17;i++){
                float a=i*tau/17.f;
                int k=i*73+41;
                V ray=turn(side,d,a);
                V p=mix(palm,nose,.126f)+ray*(span*growth*(.41f+.13f*rnd(k)));
                s.loftRock(p,side,d,cross(side,d),span*growth*(.191f+.216f*rnd(k+1)));
                if(i%2==0){
                    V wind=X*(.327f+.753f*rnd(k+2))+ray*.269f+Y*.514f-Z*.073f;
                    float tail=growth*ease(134.f,139.f,f);
                    s.flameTongue(p,wind*tail,ray,Y,.093f*tail,i*.647f,k,.637f);
                }
            }
        }
        view.emit(mesh,HEAT);
        for(int j=0;j<141;j++){
            int k=7317+227*j;
            float dt=(f-119.3f-21.f*rnd(k))/60.f;
            if(dt<=0||dt>.281f)continue;
            float a=tau*rnd(k+2);
            V radial=turn(norm(cross(d,Z)),d,a);
            V v=radial*(.811f+2.77f*rnd(k+4))-d*(2.421f+6.137f*rnd(k+6));
            V offset=mix(nose,palm,.09f+.437f*rnd(k+8))+radial*span*.653f;
            V stop=offset+v*dt+Y*sq(dt)*2.93f;
            float w=(.001f+.0081f*rnd(k+5))*sin(kPi*dt/.281f);
            s.slash(stop-v*min(dt,.064f),stop,w,O,EMBER,.71f);
        }
        view.emit(mesh,BRASH);
    }
    static void set(Flight& view,Flight::Mesh& mesh,float f){
        Scene& s=view.actor;
        V hot=Bastion::hotFoot;
        V dock=Bastion::wallFoot(Bastion::dollyAt(0));
        Bastion::terrain(view,mesh,hot,dock,0,0,0);
        Bastion::deck(s);
        s.floe(V{1.512f,.015f,-.148f},X,Z,Y,2.282f,1.617f,.417f,813,false,0.f);
        view.emit(mesh,3);
        for(int j=0;j<42;j++){
            int k=3707+j*143;
            float x=-2.044f+.319f*(j%14);
            float z=-1.231f-.91f*floorf(j/14.f)+.173f*sn(k+1);
            float h=.584f+1.871f*(2.277f-x)+.627f*sn(k+2);
            V p={x,-.438f,z};
            V up={-.249f*h,h,-.129f*h};
            float w=.274f+.431f*rnd(k);
            s.crag(p,up,X,Z,w,w*1.619f,false,k);
        }
        view.emit(mesh,PEAK);
    }
    static void build(int frame,float ratio,Flight& v,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=exposure(frame);
        lens(v,frame,f,ratio);
        Grip g=stage(v,mesh,f);
        V palm=v.actor.poses[1].palm[1];
        V nose=tip(palm,f);
        // Before the last cell leaves, this grip and the fixed mount
        // coincide. Once airborne, no cell inherits the moving wrist.
        fragments(v,mesh,anchor(),f);
        fire(v,mesh,palm,nose,f);
        set(v,mesh,f);
        float r=radius(f);
        auto boot=[&](int guard,int which){
            V pos=v.actor.poses[guard].ankle[which];
            pos.y=guard?.019f:.015f;
            return v.screen(pos);
        };
        Q a=boot(0,0),b=boot(0,1),c=boot(1,0),d=boot(1,1);
        Q u=v.screen(palm),w=v.screen(nose),grip=v.screen(g.o);
        v.cues={{u.x,u.y,b.x,b.y},{w.x,w.y,w.z,d.x},{grip.x,grip.y,c.x,c.y},
                {f,d.y,r,ease(118.f,128.f,f)},{ease(127.f,149.f,f),float(frame),a.x,a.y}};
    }
};
