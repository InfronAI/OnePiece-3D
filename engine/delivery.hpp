#pragma once
#include "flight.hpp"
#include "encase.hpp"

// Motion between two ridges. Land on the hot bank, turn through a planted
// stance and let the lava flow off the clenched fist. Ease the field of view
// open when the camera overtakes the shoulder, then chase the leading knuckles.
struct Delivery {
    static constexpr int first=2372,ground=2381,release=2416,stop=2448;
    static V high(){return {-9.416f,1.463f,-2.214f};}
    static V low(){return {.53f,.04f,.077f};}
    static float timing(int f){
        if(performancePass()){
            auto arc=[&](float a,float b,float k){return k*sq(sin(kPi*ramp(a,b,f)));};
            return f+arc(2372,2381,-1.781f)+arc(2381,2393,-1.064f)+arc(2393,2409,-1.164f)
                   +arc(2409,2418,-.731f)+arc(2418,2428,.887f)+arc(2428,2436,.781f)
                   +arc(2436,2447,-1.373f);
        }
        static constexpr float exposure[]={
            2372.f,2372.085f,2372.13f,2372.31f,2372.54f,2373.46f,2375.143f,
            2377.56f,2379.63f,2381.f,2381.78f,2381.92f,2382.54f,2384.39f,
            2385.33f,2386.36f,2387.17f,2388.37f,2388.61f,2388.81f,2389.34f,
            2389.45f,2390.35f,2392.50f,2392.68f,2393.35f,2393.65f,2395.24f,
            2397.79f,2397.98f,2398.19f,2398.37f,2401.86f,2405.67f,2405.82f,
            2405.99f,2406.17f,2408.56f,2411.24f,2411.36f,2411.48f,
            2411.6f,2412.79f,2414.41f,2414.96f,2416.97f,
            2418.29f,2419.34f,2419.91f,2421.13f,2422.38f,2423.09f,2424.03f,
            2424.84f,2425.41f,2426.37f,2427.53f,2428.04f,2428.33f,2431.16f,
            2432.64f,2433.19f,2433.82f,2434.36f,2434.75f,2436.54f,2437.56f,
            2438.33f,2438.97f,2439.72f,2440.58f,2440.71f,2440.91f,2441.11f,
            2441.33f,2447.f};
        static_assert(sizeof(exposure)/sizeof(float)==stop-first);
        return exposure[f-first];
    }
    static bool sampleBoth(int f){return (f>=2377&&f<2404)||(f>=2432&&f<2447);}
    static float shutter(int f,bool early){
        float close=timing(f);
        if(!early||!sampleBoth(f))return close;
        float amount=f<2382?.33f:f<2389?.581f:f<2404?.417f:.541f;
        if(performancePass())amount*=.637f;
        return mix(close,timing(f-1),amount);
    }
    static void stand(Scene& s,bool hot,V base,V heading,Scene::Act act){
        size_t start=s.vertices.size();
        s.fighter(hot,base,heading,act);
        float bottom=10.f;
        for(size_t i=start;i<s.vertices.size();i++){
            auto &v=s.vertices[i];
            if(int(v.pigment.w)==HIDE)bottom=min(bottom,v.p.y);
        }
        auto place=[=](V p){return p+Y*(base.y-bottom);};
        for(size_t i=start;i<s.vertices.size();i++)s.vertices[i].p=place(s.vertices[i].p);
        s.transformPose(hot,place);
    }
    struct Mark {
        float f,bx,by,ax,ay,height,lens,roll;
    };
    static Mark framing(float f){
        // Reference marks on the character rigs. The first is the crown
        // of the far fighter. The second moves from the hips to the basalt
        // and stays with the leading edge as the camera clears the wrist.
        static constexpr Mark keys[]={
            {2372,.176f,.322f,.482f,.168f,1.807f,55.f,.015f},
            {2374,.176f,.325f,.483f,.172f,1.807f,55.f,.013f},
            {2376,.177f,.318f,.517f,.291f,1.747f,54.f,.011f},
            {2378,.174f,.316f,.536f,.421f,1.626f,53.f,.011f},
            {2380,.174f,.317f,.525f,.446f,1.453f,53.f,.018f},
            {2382,.173f,.322f,.516f,.452f,1.41f,52.6f,.016f},
            {2384,.171f,.326f,.517f,.479f,1.44f,52.3f,.031f},
            {2386,.169f,.327f,.516f,.574f,1.598f,53.6f,.023f},
            {2389,.169f,.316f,.522f,.793f,1.814f,56.f,-.024f},
            {2391,.169f,.322f,.53f,.809f,1.827f,57.f,-.037f},
            {2395,.168f,.327f,.539f,.811f,1.83f,57.f,-.054f},
            {2398,.174f,.33f,.546f,.799f,1.831f,57.f,-.078f},
            {2401,.171f,.333f,.573f,.742f,1.774f,57.f,-.079f},
            {2406,.158f,.322f,.693f,.574f,1.718f,58.f,-.066f},
            {2410,.136f,.327f,.738f,.509f,1.667f,58.13f,-.054f},
            {2413,.136f,.327f,.739f,.508f,1.661f,58.17f,-.051f},
            {2416,.153f,.347f,.701f,.507f,1.463f,58.72f,-.089f},
            {2418,.171f,.311f,.574f,.493f,1.386f,59.f,-.093f},
            {2420,.164f,.297f,.481f,.521f,1.349f,58.99f,-.097f},
            {2423,.174f,.296f,.467f,.487f,1.309f,59.f,-.102f},
            {2426,.17f,.291f,.458f,.511f,1.237f,59.f,-.102f},
            {2428,.16f,.258f,.478f,.498f,1.171f,58.61f,-.114f},
            {2430,.161f,.273f,.51f,.522f,1.189f,58.43f,-.092f},
            {2432,.183f,.264f,.465f,.571f,1.253f,57.86f,-.087f},
            {2436,.181f,.287f,.437f,.586f,1.272f,56.74f,-.039f},
            {2439,.177f,.296f,.417f,.548f,1.314f,55.1f,-.029f},
            {2442,.176f,.292f,.409f,.507f,1.446f,53.5f,-.022f},
            {2447,.18f,.309f,.389f,.492f,1.481f,52.f,-.011f}};
        for(size_t i=1;i<sizeof(keys)/sizeof(*keys);i++){
            auto p=keys[i-1],q=keys[i];
            if(f>q.f)continue;
            float u=ramp(p.f,q.f,f);
            auto a=[u](float v,float w){return mix(v,w,u);};
            return {f,a(p.bx,q.bx),a(p.by,q.by),a(p.ax,q.ax),a(p.ay,q.ay),
                    a(p.height,q.height),a(p.lens,q.lens),a(p.roll,q.roll)};
        }
        return keys[sizeof(keys)/sizeof(*keys)-1];
    }
    // With the lens and height of the field at A given, A's distance
    // from the eye is known. Solve the other distance by intersecting
    // B's viewing ray with a sphere of radius |AB| about A.
    static void camera(Flight& v,V a,V b,Mark k){
        float mag=1.f/tanf(k.lens*kPi/360.f);
        auto ray=[&](float x,float y){return V{(x-.5f)*v.aspect,.5f-y,-.5f*mag};};
        V near=ray(k.ax,k.ay)*k.height;
        V far=norm(ray(k.bx,k.by));
        V world=b-a;
        float radius=len(world);
        float segment=dot(near,far);
        float depth=segment+sqrtf(max(0.f,sq(radius)-dot(near,near)+sq(segment)));
        V local=turn(far*depth-near,-Z,k.roll);
        // Pitch then yaw the pair of camera rays onto the world line AB.
        float pitch=asinf(std::clamp(world.y/len(local.y*Y+local.z*Z),-1.f,1.f))
                    -atan2f(local.y,-local.z);
        float horizontal=-local.z*cos(pitch)-local.y*sin(pitch);
        float yaw=atan2f(world.x,-world.z)-atan2f(local.x,horizontal);
        V forward=V{sin(yaw),0,-cos(yaw)};
        V side=norm(cross(forward,Y));
        V look=forward*cos(pitch)+Y*sin(pitch);
        V right=turn(side,look,k.roll),up=norm(cross(right,look));
        V eye=a-right*near.x-up*near.y+look*near.z;
        v.actor.camera(eye,eye+look,k.lens,k.roll);
    }
    static V anchor(const Scene& s,V nose,float f){
        return mix(s.poses[1].hip,nose,ease(2388.f,2403.f,f));
    }
    // Two rows of embroidery follow the cloth as it swings across the
    // guard's shoulders. Integrating a unit tangent down each strip keeps
    // the cloth from stretching when the leading shoulder checks its fall.
    static void cape(Scene& s,float f){
        Scene::Dye d(true);
        auto& rig=s.poses[1];
        V side=norm(rig.shoulder[1]-rig.shoulder[0]);
        V back=norm(cross(Y,side));
        V along=norm(rig.collar-rig.hip);
        V root=rig.collar+back*.113f-along*.067f;
        float fan=ease(2373,2383,f);
        float open=ease(2381,2392,f);
        float swing=ease(2390,2404,f);
        float escape=ease(2406,2417,f);
        float lift=ease(2382,2389,f)*(1.f-ease(2394,2404,f));
        float time=(f-2372)/60.f;
        constexpr int strips=48,steps=34;
        V prev[strips+1]{};
        for(int j=0;j<=steps;j++){
            float u=j/float(steps);
            V a=O,b=O;
            for(int k=0;k<=strips;k++){
                float v=k*2.f/strips-1.f;
                V at=prev[k];
                float arc=.43f-.81f*open+.266f*sin(6.611f*time-3.13f*u+.93f*v);
                float g=14.317f*time+3.718f*v-6.553f*u;
                float rag=.128f*sin(17.53f*v+6.27f*time-2.93f*u)+.086f*sin(1.113f*g+4.133f*v);
                float w=1.311f+.113f*sq(v)+.136f*sin(8.149f*v-1.426f);
                float drop=arc-.411f*fan+.261f*escape+.311f*rag+.263f*lift;
                float roll=.413f*sin(g-.612f*v)+.151f*cos(.961f*g)+1.077f*rag;
                V wind=norm(V{.88f-.263f*swing,drop+.237f*open,-.221f-.516f*open+.461f*swing-.153f*escape});
                V pleat=norm(cross(wind,side));
                V dir=norm(wind+side*(v*(.342f+.146f*open+.164f*lift))
                     +pleat*(roll-.116f*v*u)+Y*(.187f*v+.189f*sin(g)));
                dir=norm(mix(back+Y*.087f,dir,ease(0,.197f,u)));
                V p=j?at+dir*(w/steps):root+side*.334f*v-along*.09f*sq(v);
                float ridge=.91f+.214f*rag+.107f*sin(11.71f*v+g);
                V col;
                if(admiralCast()){
                    // Akainu's white Marine Admiral Justice Coat billowing across his shoulders!
                    col=rgb(0xedf1f8)*ridge;
                    float reflect=ease(.037f,.347f,u)*ease(-.742f,-.653f,v)*(1.f-ease(.437f,.551f,v));
                    col=mix(col,rgb(0xffc79e)*ridge,.55f*reflect*ease(-.61f,.391f,dir.y+.476f));
                    if(j>=steps-3||fabsf(v)>.92f)col=rgb(0x7c1724)*ridge; // crimson cuff / hem accent
                    if(fabsf(v)<.13f&&u>.22f&&u<.72f)col=rgb(0x1f2b3f)*ridge; // "正義" back kanji stripe
                }else{
                    col=mix(d.cloth,d.inner,.154f+.183f*sq(v))*ridge;
                    // The turned-over hem catches the pale light from the cliff.
                    float reflect=ease(.037f,.347f,u)*ease(-.742f,-.653f,v)*(1.f-ease(.437f,.551f,v));
                    col=mix(col,rgb(0xffc191)*ridge,.77f*reflect*ease(-.61f,.391f,dir.y+.476f));
                    float r=sqrtf(sq((u-.414f)*1.974f)+sq(v*.576f));
                    if(r<.209f||fabsf(v)>.873f)col=mix(d.inner,d.cloth,.218f);
                    if(fabsf(r-.203f)<.0171f||fabsf(r-.123f)<.019f||
                       j==steps-2||k==2||k==strips-1)col=d.trim*ridge;
                    // Keep the pennant on the hem during the turn. The
                    // forearm passes the left panel at the end of the stroke.
                    if(k>=43&&k<=46)col=(k==44?d.trim:d.lining)*ridge;
                    if(fabsf(v)<.044f&&u<.847f&&r>.24f)col=d.trim;
                }
                if(j&&k)s.quad(a,p,at,b,col,FABRIC);
                a=p;b=at;prev[k]=p;
            }
        }
    }
    // Over the shoulder, the counterpunch is still attached to the
    // glove. Fit the origin of the same ice shell used on the cut out.
    static V frost(Flight& view,Flight::Mesh& mesh,float f){
        auto& s=view.actor;
        auto& pose=s.poses[0];
        V palm=pose.palm[1];
        if(f<=2427)return palm;
        float rise=ease(2427,2446,f);
        float launch=ease(2441,2447,f);
        float size=.966f+1.931f*rise;
        V z=norm(mix(norm(palm-pose.elbow[1]),norm(V{1,.08f,.236f}),.481f+.519f*rise));
        V x=turn(norm(cross(Y,z)),z,1.031f-.763f*rise),y=cross(z,x);
        auto apply=[&](V a){return x*a.x+y*a.y+z*a.z;};
        V p=palm+z*(.026f+.121f*launch);
        Encase::glaze(s,f);
        V stretch={1.123f,1,1};
        for(auto& v:s.vertices){
            v.p=p+apply(v.p*stretch)*size;
            v.n=norm(apply(v.n/stretch));
        }
        size_t start=mesh.size();
        view.emit(mesh,Encase::GLAZE);
        for(size_t i=start;i<mesh.size();i++){
            auto& w=mesh[i];
            V a=(w.impulse.xyz-p)/size;
            w.impulse=vec(V{dot(x,a),dot(y,a),dot(z,a)}/stretch,f);
        }
        return p;
    }
    static void build(int frame,float ratio,Flight &view,Flight::Mesh &mesh,bool early=false){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        Scene &s=view.actor;
        const float f=shutter(frame,early);
        float fall=ease(2372,2381,f);
        float crush=ease(2379,2384,f)*(1.f-ease(2384,2395,f));
        float coil=ease(2381,2408,f);
        float glow=ease(2388,2403,f);
        float aim=ease(2407,2419,f);
        float lunge=ease(2424,2429,f)*(1.f-ease(2429,2434,f));
        // Cock the wrist first. The shoulder stays down until the
        // flash, then the elbow opens and the camera overtakes it.
        float windup=ease(2412,2421,f);
        float follow=ease(2426,2433,f);
        float hit=.323f*windup+.677f*follow;
        float thrust=ease(2426,2449,f);
        float flight=ease(2423,2446,f);
        float rise=ease(2427,2447,f);
        float shine=ease(2434,2447,f);
        float gritTime=max(0.f,(f-ground)/60.f);
        // Start to the right of the striking shoulder. The orbit follows
        // the shoulder roll, holding the ice guard on the far left.
        V foot=low()+V{-.471f,.372f,.112f}*(1.f-fall);
        V perch=high()+V{.846f,.481f,.159f}*rise+Y*(.343f*sin(kPi*rise));
        V point=perch+V{.611f,1.336f,.129f};
        V pull=foot+V{-.151f+.854f*coil,.86f+.431f*coil,.451f-.626f*coil};
        V hand=mix(pull,foot+V{-1.056f,1.382f,-.593f},hit);
        V drive=norm(point-hand);
        V path=mix(hand,point,(.379f+.367f*flight)*thrust);
        s.begin(frame,60,1902,1080,false);
        s.t=f/60.f;
        view.aspect=ratio;view.tick=f;
        Scene::Act cold;
        cold.energy=.713f+.264f*shine;
        cold.crouch=.23f+.17f*thrust-.311f*rise;
        cold.turn=.183f-.559f*thrust+.411f*shine;
        cold.punch=.47f+.342f*rise;
        cold.lean=.144f+.057f*rise;
        cold.run=.797f*ease(2428.f,2444.f,f);
        cold.stride=.355f+.194f*rise;
        cold.stance=.236f;
        cold.lock=true;
        cold.target=perch+V{.681f+.243f*shine,1.168f-.363f*rise,.173f+.216f*rise};
        stand(s,false,perch,norm(X+Z*.238f),cold);
        V ice=s.poses[0].palm[1];
        Scene::Act act;
        act.run=.463f*(1.f-fall);
        act.stride=.478f+.23f*fall;
        act.crouch=.164f+.623f*crush-.081f*hit;
        act.energy=.54f+.447f*coil;
        act.turn=.537f-1.256f*coil+1.423f*hit;
        act.punch=.176f+.753f*hit;
        act.lean=.13f+.226f*crush-.286f*coil+.286f*hit;
        act.tilt=.186f-.359f*coil+.306f*hit;
        act.stance=.34f;
        act.lock=true;act.target=hand;act.customCape=true;act.boundRibbon=true;
        act.draft=V{1.,.08,.138}*(.619f+.41f*fall);
        if(performancePass()){
            float scoop=expf(-sq((f-2390.f)/4.71f));
            float set=expf(-sq((f-2407.61f)/6.27f));
            float driveAt=expf(-sq((f-2428.24f)/4.696f));
            auto hold=[&](float a,float b){return ease(a,b,f);};
            // The near elbow crosses the chest ahead of the shoulder.
            // Pivot the empty side out of the way of the forearm.
            act.pitch=.127f*set-.217f*crush-.087f*driveAt;
            act.look=.397f*scoop+.173f*set-.146f*driveAt;
            act.headLag=V{.021f*set+.024f*driveAt,.029f*crush,-.037f*scoop};
            act.hairLag=V{.178f*scoop+.191f*driveAt,.146f*crush-.091f*set,.087f*scoop-.14f*driveAt};
            act.eyelids=.893f*expf(-sq((f-2384.16f)/1.78f));
            act.secondWeight=.891f*hold(2372,2381)*(1-hold(2432,2447));
            act.otherGuard=foot+V{-.323f-.226f*set+.671f*hit,1.476f-.724f*crush-.274f*hit,.38f+.143f*driveAt};
            act.turn+=.184f*scoop-.153f*set+.219f*driveAt;
            act.tilt-=.109f*scoop-.071f*set;
            act.lean+=.083f*scoop-.041f*set+.083f*driveAt;
        }
        stand(s,true,foot,norm(-X+Z*.176f),act);
        V wrist=s.poses[1].palm[1];
        V forearm=norm(wrist-s.poses[1].elbow[1]);
        V unitPull=norm(V{.911f,.127f,-.133f});
        // Roll the leading knuckles around the elbow into the drive.
        float swing=.389f*ease(2411,2419,f)+.611f*ease(2424,2431,f);
        V axis=norm(mix(mix(forearm,unitPull,coil),drive,swing)
                  -Z*(1.105f*sin(kPi*swing)));
        float r=(.122f+.281f*coil+.201f*aim+.052f*thrust+.058f*lunge)*glow;
        float length=max(.046f,len(path-hand));
        V tip=glow>.0001f?wrist+axis*(r*.811f+length):wrist;
        auto key=framing(f);
        float heel=ease(2373,2379,f)*(1-ease(2384,2391,f));
        key.ax+=.037f*heel;key.ay-=.053f*heel;
        float draw=ease(2386,2395,f)*(1.f-ease(2395,2406,f));
        key.ay-=.128f*draw;
        key.ay-=.173f*ease(2393,2401,f)*(1.f-ease(2404,2411,f));
        float focus=ease(2383.f,2391.f,f)*(1.f-ease(2411.f,2419.f,f));
        key.height-=.172f*focus;
        key.ay+=.067f*focus;
        key.ay-=.09f*ease(2384.f,2388.f,f)*(1.f-ease(2388.f,2399.f,f));
        float tighten=ease(2406.f,2411.f,f)*(1.f-ease(2413.f,2417.f,f));
        key.ax+=.089f*tighten;
        key.ay+=.072f*tighten;
        key.height-=.218f*tighten;
        float forge=ease(2410,2421,f);
        float over=ease(2411,2419,f)*(1-ease(2426,2433,f));
        key.ax+=.171f*over;
        key.ay+=.023f*over;
        key.ax+=forge*(.12f-.032f*flight);
        key.ay+=forge*(.029f-.08f*flight);
        key.height+=forge*(.162f+.114f*flight);
        key.lens-=forge*(5.1f+9.08f*flight+5.72f*over);
        float transfer=ease(2423,2429,f)*(1-ease(2431,2437,f));
        key.bx-=.026f*transfer;
        key.ax+=.056f*transfer;
        key.lens-=13.476f*transfer;
        key.height+=.082f*transfer;
        V mark=anchor(s,tip,f);
        camera(view,mark,s.poses[0].head,key);
        if(performancePass()&&f>2418.f&&f<2440.f){
            // Arc around the line between the fist and the opposing face.
            // Both marks keep the same position in frame. Only the near
            // shoulder moves out of the line of sight during the handoff.
            float angle=.681f*sq(sin(kPi*ramp(2418,2440,f)));
            V hinge=norm(s.poses[0].head-mark);
            V eye=mark+turn(s.eye-mark,hinge,angle);
            V look=turn(s.look,hinge,angle);
            V right=turn(s.right,hinge,angle);
            V r=norm(cross(look,Y));
            key.roll=atan2f(dot(cross(r,right),look),dot(r,right));
            s.camera(eye,eye+look,key.lens,key.roll);
        }
        view.fist=mark;
        view.tip=tip;
        // Re-evaluate the face contours with the final direction of view.
        s.vertices.clear();
        stand(s,false,perch,norm(X+Z*.238f),cold);
        stand(s,true,foot,norm(-X+Z*.176f),act);
        cape(s,f);
        view.emit(mesh,0);
        // A separate lava shell stretches past the wrist, leaving both arm
        // segments intact. The wrist and counter-rotating cape stay visible.
        if(glow>.0001f){
            s.moltenFist(tip,axis,Y,r,length+.082f,.927f,149,false);
            V rim=tip-axis*r*.811f;
            V right=Scene::sideOf(axis,Y);
            V across=cross(axis,right);
            float bend=ease(2410,2418,f)*(1.f-ease(2429,2435,f));
            for(int i=0;i<18;i++){
                int seed=i*47+6;
                float b=tau*rnd(seed)+.041f*(f-2390.f);
                float u=.21f+.69f*rnd(seed+1);
                V ray=right*cos(b)+across*sin(b);
                V p=rim+ray*(.853f-.132f*bend+.079f*sin(4.f*b))*r-axis*(r*u*(1-.516f*bend));
                V outflow=norm(mix(-axis,norm(X*1.11f-Z*.527f+Y*.214f),.88f*bend));
                V airflow=outflow*r*(.79f+.736f*rnd(seed+3))+Y*(.854f*r*(1.-hit));
                s.flameTongue(p,airflow,cross(ray,axis),ray,r*(.096f+.131f*rnd(seed+2)),b,i,1);
            }
            for(int i=0;i<49;i++){
                int seed=537+i*21;
                float u=frac(rnd(seed+4)+f*(.023f+.036f*rnd(seed+11)));
                float b=tau*rnd(seed)+.081f*(f-2390.f)*sn(seed+3);
                V radial=right*cos(b)+across*sin(b);
                V spark=tip+radial*r*(.731f+u*.689f)-axis*r*(u*2.763f);
                float depth=view.project(spark).w;
                float size=(.003f+.006f*rnd(seed+1))*ease(.331f,1.83f,depth);
                if(size<.0001f)continue;
                s.brush(spark,spark-axis*r*.117f+Y*r*.013f,spark-axis*r*(.159f+.323f*rnd(seed+5)),
                        r*size*sin(kPi*u),rgb(0xff7d13),LIGHT,5,.958f);
            }
            view.emit(mesh,11);
        }
        ice=frost(view,mesh,f);
        s.floe(high(),Z,X,Y,1.94f,1.86f,2.41f,172,false,0);
        for(int i=0;i<21;i++){
            int id=418+i*93;
            float a=float(i%7)*.43f-1.371f;
            float r=1.19f+.787f*float(i/7);
            V dir=X*cos(a)+Z*sin(a);
            V base=high()-Y*3.531f+dir*r;
            V up=Y*(3.31f-.66f*(r-1.18f)+.216f*sn(id))+dir*(.516f+.791f*rnd(id+1));
            s.crag(base,up,Z,X,.918f,1.107f,false,id);
        }
        view.emit(mesh,10);
        s.floe(low()+X*.602f,Z,X,Y,3.196f,3.527f,1.033f,131,true,0);
        for(int j=0;j<53;j++){
            int id=57*j+421;
            float a=tau*rnd(id);
            float size=.031f+.091f*rnd(id+2);
            V direction={cos(a),0,sin(a)};
            // Keep the first row low enough for the lens to clear the landing.
            if(dot(direction,norm(V{.74f,0,1.f}))>.788f)direction=-direction;
            V origin=low()+direction*(.487f+.467f*rnd(id+19));
            float elapsed=max(0.f,gritTime-.052f*rnd(id+7));
            V velocity=direction*(1.1f+3.417f*rnd(id+4))+Y*(1.183f+3.877f*rnd(id+1));
            V p=origin+velocity*elapsed-Y*(4.905f*sq(elapsed)+.39f*size);
            float spin=elapsed*13.78f*sn(id+11);
            s.gem(p,V{size,.621f*size,.819f*size},rgb(0x272039),BASALT,5,4,turn(X,Z,spin),turn(Y,Z,spin),Z,.21f);
        }
        view.emit(mesh,12);
        V glowSource=mix(wrist,tip,.692f*ease(2418,2433,f));
        view.cues={view.screen(glowSource),view.screen(ice),view.screen(tip),
                   {f,glow,aim,thrust},{s.look.x,s.look.y,key.roll,s.view.eye.w}};
    }
};
