#pragma once
#include "rime.hpp"
#include "scene.hpp"

// Release of the ice falcon. The shot starts with the lens just beyond
// the frost-covered glove. Pan across the shoulder, pull back above the
// ledge and meet the bird as it banks towards the camera.
struct Flight {
    static constexpr int first=3245,stop=3342;
    using Mesh=std::vector<Rime::Corner>;
    Scene actor;
    float aspect=1.76111f,tick=0;
    V fist=O,tip=O;
    struct Cues {Q hand,beak,centre,clock,wind;} cues{};
    static_assert(sizeof(Cues)==80);
    // Exposures for the held poses, expressed on a 60 Hz clock.
    static float shutter(float local){
        static constexpr float keys[][2]={
            {0,0.000f},{1,1.728f},{2,2.194f},{5,3.698f},{6,5.077f},
            {7,7.108f},{8,8.159f},{10,12.209f},{11,13.890f},{15,15.230f},
            {18,19.771f},{21,23.001f},{23,23.412f},{25,23.839f},{27,27.194f},
            {28,27.584f},{29,28.441f},{30,30.272f},{31,30.774f},{35,30.79f},
            {36,35.433f},{37,36.981f},{39,36.995f},{40,37.212f},{41,41.884f},
            {43,42.96f},{44,44.715f},{47,45.917f},{49,45.93f},{50,50.13f},
            {51,51.733f},{55,51.747f},{56,56.015f},{57,57.381f},{59,57.395f},
            {60,60.922f},{61,62.477f},{65,62.49f},{66,63.258f},{67,68.015f},
            {68,69.121f},{70,71.013f},{71,72.052f},{75,72.704f},{77,75.623f},
            {79,77.878f},{81,81.24f},{84,83.23f},{85,84.045f},{87,87.283f},
            {89,89.691f},{91,92.441f},{93,93.522f},{95,94.452f},{96,96.f}};
        for(size_t i=1;i<sizeof(keys)/sizeof(keys[0]);i++){
            auto a=keys[i-1],b=keys[i];
            if(local<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],local));
        }
        return 96.f;
    }
    Q project(V p)const{
        V v=p-actor.eye;
        float z=dot(v,actor.look);
        float f=actor.view.eye.w;
        return Q{f*dot(v,actor.right)/aspect,f*dot(v,actor.up),z-.081f,z};
    }
    Q screen(V p)const{
        Q q=project(p);
        return Q{.5f+.5f*q.x/q.w,.5f-.5f*q.y/q.w,.5f*actor.view.eye.w/q.w,q.w};
    }
    void emit(Mesh &mesh,int surface){
        auto& vv=actor.vertices;
        for(size_t i=0;i<vv.size();i+=3){
            Q clip[]={project(vv[i].p),project(vv[i+1].p),project(vv[i+2].p)};
            if(max(clip[0].w,max(clip[1].w,clip[2].w))<.081f)continue;
            for(int j=0;j<3;j++){
                const auto &v=vv[i+j];
                V e=norm(actor.eye-v.p);
                auto view=[&](V n){return V{dot(n,actor.right),dot(n,actor.up),-dot(n,actor.look)};};
                Q id={v.pigment.w,float(surface),dot(v.n,e),12.f};
                V ink=surface==3||surface>=5?v.p:v.pigment.xyz;
                mesh.push_back({clip[j],id,vec(view(v.n),tick),vec(ink,v.p.y)});
            }
        }
        vv.clear();
    }
    void caster(Mesh& mesh,Scene::Act pose,float ice){
        fist=actor.fighter(false,O,norm(X+Z*.265f),pose);
        V wrist=actor.poses[0].wrist[1];
        V axis=norm(fist-wrist);
        V a=norm(cross(axis,Z)),b=cross(a,axis);
        V elbow=actor.poses[0].elbow[1];
        V collar=actor.poses[0].collar;
        V forward=norm(X+.272f*Z);
        // The low insert sees the underside of the folded collar. Add
        // the dark lining and the small cap visible through the bangs.
        actor.loom(collar-Y*.158f,collar+Y*.031f,forward,
                  {{0,.13f,.116f},{.54f,.14f,.119f},{1,.143f,.115f}},rgb(0x15375d),FABRIC,22,.031f);
        V scalp=actor.poses[0].head+Y*.082f-forward*.016f;
        actor.oval(scalp,{.12f,.083f,.128f},rgb(0xd2e6f2),HAIR,norm(cross(Y,forward)),Y,forward,22,11);
        emit(mesh,0);
        // The forearm plates grow towards the wrist. Their bases remain
        // locked to the articulated arm through the shoulder turn.
        actor.oval(fist+axis*ice*.252f,ice*V{.508f,.449f,.471f},rgb(0x58c6f1),ICE,axis,a,b,17,9);
        for(int j=0;j<29;j++){
            int s=j*53+6;
            float v=tau*j/29.f;
            float h=rnd(s);
            V spoke=a*cos(v)+b*sin(v);
            V root=mix(elbow,wrist,.114f+.74f*h);
            V end=fist+axis*(ice*(.381f+.647f*rnd(s+4)))+spoke*(ice*(.136f+.547f*h));
            actor.crystal(root+spoke*.07f,end,ice*(.236f+.401f*rnd(s+5)),v,s);
        }
        emit(mesh,1);
    }
    void perch(Mesh& mesh){
        // A level cap under the feet, with two pitched slabs leading off
        // the near edge into the rising mist.
        actor.floe(V{-1.91f,-.002f,0},X,Z,Y,6.56f,7.32f,2.21f,593,false,.0f);
        V ramp=norm(X-.401f*Y);
        actor.floe(V{2.94f,-.801f,.09f},ramp,Z,norm(cross(Z,ramp)),4.36f,6.86f,1.46f,57,false,.108f);
        for(int i=0;i<12;i++){
            int s=3124+i*41;
            V root={1.211f+.104f*sn(s),-.216f,3.6f-.627f*i};
            actor.crag(root,X*(.872f+.819f*rnd(s+1))-Y*.541f,Y,Z,.39f,.459f,false,s);
        }
        for(int i=0;i<10;i++){
            int q=710+i*31;
            V root={-4.24f+1.49f*sn(q),-1.37f,-5.67f+i*1.166f};
            actor.crag(root,Y*(1.671f+3.f*rnd(q+6))-X*1.36f,X,Z,1.56f,1.312f,false,q);
        }
        emit(mesh,3);
        for(int i=0;i<62;i++){
            int j=4573+57*i;
            V start={-1.814f+rnd(j)*3.f,-.013f,3.32f*sn(j+15)};
            if(len(start)<.816f)continue;
            float height=(.014f+.119f*sq(rnd(j+2)))*(.26f+.74f*ease(.64f,2.7f,len(start)));
            actor.crystal(start,start+Y*height+X*.61f*height,height*.456f,tau*rnd(j+7),j);
        }
        emit(mesh,1);
    }
    void build(int frame,float ratio,Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        aspect=ratio;
        tick=shutter(frame-first);
        float rack=ease(0.f,12.f,tick),windup=ease(0.f,18.f,tick);
        float punch=ease(13.f,34.f,tick),pull=ease(8.f,51.f,tick);
        float birth=ease(27.f,63.f,tick);
        float sweep=ease(59.f,86.f,tick);
        float fly=ease(76.f,96.f,tick);
        float pan=ease(7.f,33.f,tick);
        float distance=1.209f+.614f*rack+3.391f*pull+2.393f*birth+.49f*sweep;
        float azimuth=2.336f-1.537f*pan-.733f*pull-.612f*sweep+.238f*fly;
        float elevation=.239f+.522f*windup-.532f*pull-.307f*sweep;
        float bank=.174f-.389f*rack+.336f*pull-.197f*birth+.125f*fly;
        V sight=V{sin(azimuth)*cos(elevation),sin(elevation),cos(azimuth)*cos(elevation)};
        V centre=V{.838f-.227f*rack+1.946f*pull+1.327f*birth+.408f*sweep+.493f*fly,
                    1.09f+.041f*windup+.129f*punch+.143f*birth+.872f*fly+.421f*ease(82,96,tick),0};
        actor.begin(frame,60,1902,1080,false);
        actor.t=(first+tick)/60.f;
        actor.camera(centre+distance*sight,centre,46.5f+6.27f*pull-3.71f*fly,bank);
        Scene::Act pose;
        pose.stance=.392f;
        pose.punch=.91f-.715f*windup+.761f*punch;
        pose.energy=.83f+.166f*punch;
        pose.turn=.091f-1.033f*windup+1.121f*punch;
        pose.lean=.249f-.352f*windup+.296f*punch;
        pose.crouch=.384f+.26f*windup-.326f*punch;
        pose.tilt=-.19f+.532f*windup-.489f*punch;
        pose.look=.236f-.14f*punch;
        pose.lock=true;
        pose.target=V{1.12f-.771f*windup+.944f*punch,
                      .819f+.732f*rack-.337f*punch,.162f+.446f*rack-.479f*punch};
        float ice=.271f+.17f*windup+.197f*punch-.429f*birth;
        caster(mesh,pose,ice);
        float size=.153f+.942f*birth+.267f*sweep+.198f*fly;
        float yaw=.116f+.136f*birth+.11f*sweep+1.38f*fly;
        V line=norm(V{cos(yaw),.107f-.171f*birth-.073f*fly,sin(yaw)});
        V origin=fist+V{.521f,.153f,0};
        V path={1.82f+4.853f*birth+.921f*sweep-3.592f*fly,1.399f+.286f*birth+.389f*sweep+.499f*ease(82,96,tick),
                .17f+.797f*birth+.63f*sweep+4.613f*fly};
        tip=mix(origin,path,ease(26.f,42.f,tick));
        float unfold=ease(42.f,75.f,tick);
        float flap=2.773f-1.59f*unfold+2.913f*fly-.41f*ease(80,94,tick)-.166f*ease(89,96,tick);
        if(tick>=29){
            actor.falcon(tip,line,size,flap,.267f-.553f*sweep+.651f*fly-.393f*ease(81,96,tick),
                         .193f+.807f*unfold,.846f*(1.f-unfold));
            emit(mesh,2);
        }
        // Ice condenses in a corkscrew around the line of action. The
        // tips accelerate ahead of the cold jet and part around the beak.
        float power=ease(10,28,tick)*(1.f-ease(55,81,tick));
        if(power>0.f){
            for(int i=0;i<61;i++){
                int seed=941+53*i;
                float u=frac(rnd(seed)+tick*.021f);
                float angle=tau*(rnd(seed+2)+u*.541f)-tick*.041f;
                V r=Y*cos(angle)+Z*sin(angle);
                V p=mix(fist,tip,u)+(r*(.136f+.403f*sq(rnd(seed+7)))+Y*.267f)*sin(kPi*u);
                float w=(.029f+.097f*rnd(seed+11))*sin(kPi*u)*power;
                V d=norm(tip-fist+.81f*r);
                actor.crystal(p,p+d*w*(1.56f+3.26f*rnd(seed+6)),w,angle,seed);
            }
            emit(mesh,1);
        }
        perch(mesh);
        for(int i=0;i<137;i++){
            int q=i*87+223;
            float age=(tick-3.f-rnd(q)*76.f)/60.f;
            if(age<=0||age>.66f)continue;
            V r=norm(randomVec(q+23));
            V p=fist+X*(age*(3.1f+rnd(q)*6.22f))+r*(.41f+age*2.51f)+Y*(2.164f*age-4.905f*sq(age));
            float width=(.018f+.064f*sq(rnd(q+7)))*sin(kPi*age/.66f);
            actor.crystal(p,p-normalizeVelocity(r,age)*width*(1.49f+6*rnd(q+14)),width,age*5.f,q);
        }
        emit(mesh,4);
        cues={screen(fist),screen(tip),screen(tip-line*(size*1.47f)),
             Q{tick,punch,birth,fly},Q{azimuth,elevation,bank,actor.view.eye.w}};
    }
    static V normalizeVelocity(V r,float age){
        return norm(X*4.42f+r*2.36f+Y*(2.164f-9.81f*age));
    }
};
