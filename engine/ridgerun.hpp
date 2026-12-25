#pragma once
#include "intercept.hpp"
#include "counterturn.hpp"

// Come through the spray, land on the lip of the tilted ice and turn
// into a second volley. The camera tracks along the projectile for the
// overhead view. All five shafts and the two figures share one scale.
struct Pursuit {
    enum Material{GLACIER=36,SPEAR,VENT};
    static constexpr int first=2756,land=2762,reverse=2825,launch=2841,impact=2875,stop=2904;
    static float exposure(int f){
        if(performancePass()){
            // Continuous strides. The stance leg stays planted for the same
            // six contacts even under the ramp into the overhand throw.
            if(f<reverse)return f+.331f*ease(land,2772,f)+.291f*ease(2813,2817,f);
            auto wind=[&](float a,float b,float k){return k*sq(sin(kPi*ramp(a,b,f)));};
            return f+wind(2825,2841,-1.46f)+wind(2875,2886,-1.51f)+wind(2889,2904,.94f);
        }
        if(f<2761)return float(f);
        if(f<reverse){
            static constexpr float keys[]={.621f,3.011f,3.641f,4.105f,4.69f,
                8.011f,8.274f,8.557f,8.794f,9.021f};
            static constexpr float holds[]={.854f,3.112f,3.154f,3.221f,5.664f,
                7.929f,7.943f,7.957f,7.976f,7.995f};
            int n=f-2761;
            return 2761.f+10*(n/10)+(f>=2781?holds[n%10]:keys[n%10]);
        }
        if(f<2842){
            static constexpr float key[]={2825,2827.12f,2827.37f,2827.62f,2827.87f,2828.12f,
                2829.83f,2832.19f,2833.04f,2833.89f,2834.93f,2836.73f,2837.39f,
                2838.09f,2838.86f,2839.51f,2841.f};
            return key[f-reverse];
        }
        if(f<=impact)return float(f);
        if(f<2886)return float(f);
        static constexpr float key[]={2886.81f,2887.277f,2887.94f,2889.031f,2889.714f,
            2890.671f,2891.411f,2892.641f,2894.324f,2894.881f,2895.752f,2896.233f,
            2896.79f,2898.44f,2899.353f,2900.721f,2902.36f,2903.28f};
        return key[f-2886];
    }
    static V course(){return norm(Z-.523f*X);}
    static float stride(float f){return 1.f+.0454f*(f-land);}
    static V footpath(float f){
        float u=ramp(first,land,f);
        float elevation=.429f*(1.f-u*u);
        return course()*(2.28f*(stride(f)-1.f))+Y*(elevation+Counterturn::soleLevel-.102f);
    }
    static void ice(Scene& s,bool running){
        V a={-21,0,-19.5f};
        V b=a+Z*47.f,c=b+X*53.f,d=c-Z*47.f;
        s.quad(a,b,c,d,rgb(white),SURFACE);
        for(int j=0;j<46;j++){
            int k=3471+j*111;
            float x=(j-15)*.733f;
            V p={x,-1.39f,-6.811f+1.117f*sn(k)};
            if(running)p+=Z*1.412f;
            float h=(running?3.773f:2.117f)+1.17f*sn(k+3);
            s.crag(p,Y*h-.611f*X+.661f*Z,X,Z,.781f,1.112f,false,k);
        }
        for(int j=0;j<95;j++){
            int k=4731+j*17;
            V p=running?V{sn(k)*9.f,-.39f,3.914f+7.41f*sn(k+5)}:
                         V{7.41f+9.411f*sn(k),-.38f,6.13f*sn(k+5)};
            if((running&&fabsf(dot(p,norm(cross(course(),Y))))<1.41f)||(!running&&fabsf(p.z)<1.47f))continue;
            float w=.143f+.517f*rnd(k+9);
            s.crag(p,Y*(.471f+.421f*rnd(k+1))+X*.271f,X,Z,w,w*1.27f,false,k);
        }
    }
    static void plumes(Scene& s,float f){
        for(int j=0;j<6;j++){
            float takeoff=land+(.34f+.5f*j)/.0454f;
            if(f<=takeoff||f>takeoff+22.f)continue;
            float side=j%2==0?1.f:-1.f;
            V across=-Scene::sideOf(course(),Y)*side;
            V toe=footpath(takeoff)-.224f*course()+across*.114f-Y*(Counterturn::soleLevel-.102f);
            for(int i=0;i<38;i++){
                int k=1463*17*j+421*i;
                float t=(f-takeoff)/60.f-.024f*rnd(k+1);
                if(t<=0)continue;
                V velocity=-course()*(.937f+2.374f*rnd(k))+Y*(.48f+1.349f*rnd(k+2))
                          +across*(.71f+1.317f*sn(k+3));
                V a=toe+velocity*t-4.905f*t*t*Y;
                float w=(.0081f+.023f*rnd(k+5))*(1.f-ease(.11f,.29f,t));
                if(a.y<=w||w<.002f)continue;
                s.crystal(a,a+norm(velocity-Y*9.81f*t)*w*2.81f,w,t*8.f,k);
            }
        }
    }
    static void opening(Scene& s,V centre,float f){
        for(int j=0;j<52;j++){
            float a=tau*j/52;
            V radial=X*cos(a)+Y*sin(a),tangent=cross(Z,radial);
            int seed=181*j+317;
            V root=centre+radial*(2.114f+.137f*sn(seed));
            if(root.y<-.184f)continue;
            float size=.179f+.107f*rnd(seed+1);
            s.crag(root,radial*(.23f+.583f*rnd(seed+3))+Z*.344f,tangent,Z,size,.52f,false,seed);
            V lip=root-radial*.233f;
            s.tube(root,lip,.224f,.147f,rgb(white),GLASS,9);
        }
        for(int j=0;j<90;j++){
            V a=centre+2.17f*(X*cos(tau*j/90.f)+Y*sin(tau*j/90.f));
            V b=centre+2.17f*(X*cos(tau*(j+1)/90.f)+Y*sin(tau*(j+1)/90.f));
            if(a.y>-.373f)s.tri(centre-Z*.29f,a-Z*.29f,b-Z*.29f,rgb(white),CHAR);
        }
        V smokeCentre=centre+Y*.671f+Z*.313f;
        float time=(f-first)/60.f;
        if(time<.13f)return;
        for(int i=0;i<76;i++){
            int k=421+i*67;
            float age=time-.69f*rnd(k);
            if(age<=0)continue;
            V up=Y*(1.317f+1.083f*rnd(k+5))+X*(.621f+1.962f*rnd(k+2));
            V p=smokeCentre+up*age+V{sn(k+7),sn(k+8),sn(k+9)}*.542f;
            float w=(.311f+.63f*rnd(k+13))*ease(0,.27f,age);
            if(w>.01f)s.oval(p,V{w,w,w},rgb(white),ASH,X,Y,Z,10,6);
        }
    }
    static void chase(float f,Flight& view,Flight::Mesh& mesh){
        auto& s=view.actor;
        float leap=1.f-ease(first,land,f);
        float charge=ease(land,2825,f);
        float near=ease(2795,2824,f);
        V base=footpath(f);
        float distance=3.521f+.081f*leap-.936f*charge+.096f*near;
        float shift=-1.422f+1.281f*charge;
        V aim=base+V{shift,.817f+.139f*leap+.049f*charge,0};
        V eye=aim+norm(V{-.01f-.12f*charge,.011f-.124f*near,1.f})*distance;
        float bank=.307f-.066f*charge+.021f*sin(stride(f)*tau);
        s.camera(eye,aim,55.12f,bank);
        Scene::Act run;
        run.run=1;run.energy=.916f;run.punch=.041f;run.crouch=.073f;
        run.stride=stride(f);
        run.lean=-.247f+.21f*charge;
        run.tilt=.071f*sin(tau*run.stride);
        run.look=.064f;
        // Keep the hot wrist low to leave a window on the eyes, even
        // as the forward swing comes between the face and the lens.
        float sweep=-sin(run.stride*tau);
        run.lock=true;
        run.target=base+Y*(.941f+.171f*sweep)+course()*(.461f+.511f*sweep)
                  -Scene::sideOf(course(),Y)*(.44f+.039f*sweep);
        if(performancePass()){
            float load=expf(-sq((f-land-3.f)/3.071f));
            float rear=sin(tau*(run.stride-.109f));
            float footfall=cos(2.f*tau*(run.stride-.083f));
            run.crouch+=.181f*load+.037f*footfall;
            run.turn-=.123f*rear;
            run.tilt+=.096f*rear;
            run.look-=.136f*near+.039f*rear;
            run.pitch=.124f*near-.14f*load-.018f*footfall;
            run.headLag=Y*(.027f*load-.023f*footfall)-course()*.016f*rear;
            run.hairLag=-course()*(.079f+.026f*rear)+Y*(.081f*footfall+.053f*load);
            run.jawOpen=.12f+.163f*sq(rear)+.321f*load;
            run.eyelids=.98f*expf(-sq((f-land-2.f)/1.82f))+.17f*near;
            run.target+=course()*(.069f*rear)+Y*(.056f*rear-.085f*load);
        }
        V hand=s.fighter(true,base,course(),run);
        auto &pose=s.poses[1];
        view.emit(mesh,0);
        V line=norm(hand-pose.elbow[1]);
        V nose=hand+line*.139f;
        Intercept::flames(s,nose,line,.132f+.073f*charge,.473f,.973f,9);
        view.emit(mesh,19);
        V crater={1.03f,.11f,-1.781f};
        opening(s,crater,f);view.emit(mesh,VENT);
        plumes(s,f);view.emit(mesh,SPEAR);
        ice(s,true);view.emit(mesh,GLACIER);
        view.cues={view.screen(nose),view.screen(crater+Y*1.231f),view.screen(base),
                   {f,0,leap,charge},vec(eye,s.view.eye.w)};
    }
    static V anchor(bool hot){return hot?V{13.389f,0,.161f}:V{0,0,-.214f};}
    static void stand(Scene& s,bool hot,float f){
        float push=ease(2831,2844,f);
        float block=ease(2865,2874,f);
        float lift=ease(2889,2905,f);
        float hit=ease(2875,2883,f);
        V base=anchor(hot);
        V heading=hot?norm(-X+.119f*Z):norm(X+.157f*Z);
        V right=Scene::sideOf(heading,Y)*(hot?-1.f:1.f);
        Scene::Act a;
        a.energy=hot?.914f:.971f;
        a.punch=hot?.61f*block:.412f+.521f*push;
        a.turn=hot?-.241f-.49f*block+.931f*hit:.341f-.83f*push;
        a.crouch=hot?.18f+.136f*block-.19f*lift:.331f-.114f*push;
        a.lean=hot?.116f-.294f*hit+.103f*lift:-.194f+.488f*push;
        a.tilt=hot?.173f-.139f*block-.291f*hit:.164f-.246f*push;
        a.target=hot?base+V{-.541f-.278f*block+.161f*hit,1.193f+.143f*block+.761f*hit,.317f}:
                     base+V{.161f+1.217f*push,1.468f-.621f*push,.211f};
        a.spread=hot?.01f:.891f;
        a.lock=a.footLock=a.brace=true;
        V heel=base+Y*Counterturn::soleLevel;
        a.toe=heel+.301f*heading+right*.241f;
        a.support=heel-.271f*heading-right*.241f;
        if(hot&&lift>0){
            V velocity=V{2.491f,4.717f,-1.079f};
            float t=(f-2889)/60.f;
            V delta=velocity*t-Y*4.905f*t*t;
            base+=delta;a.target+=delta;
            a.toe+=delta+Y*(.271f*lift)-X*(.156f*lift);
            a.support+=delta+Z*(.278f*lift);
        }
        if(performancePass()){
            if(hot){
                float take=expf(-sq((f-impact-3.457f)/3.37f));
                float slack=expf(-sq((f-impact-8.431f)/4.711f));
                a.look=.041f-.192f*block+.214f*hit+.136f*lift;
                a.pitch=.077f*block+.286f*hit-.393f*lift;
                a.headLag=X*(.051f*take-.021f*slack)+Y*(.024f*slack);
                a.hairLag=X*(.13f*slack-.062f*take)-Y*(.089f*take+.178f*lift);
                a.jawOpen=.31f*take+.54f*lift;
                a.eyelids=sat(1.086f*take-.33f*slack);
                a.secondWeight=.92f*block;
                a.otherGuard=base+V{-.326f+.617f*hit,1.42f-.39f*hit+.31f*lift,-.333f-.115f*lift};
                a.lean+=.103f*slack-.072f*take;
                a.crouch+=.152f*take+.194f*expf(-sq((f-2888.f)/3.38f));
                a.turn+=.187f*slack;
                // Keep the actual parry wrist on its solved intercept curve.
                float give=ease(2876,2881,f)*(1.f-ease(2881,2892,f));
                a.target+=V{.11f*give,-.137f*give,.09f*give};
            }else{
                float pull=expf(-sq((f-2831)/4.268f));
                float snap=expf(-sq((f-2842)/3.571f));
                a.turn+=.273f*pull-.201f*snap;
                a.crouch+=.149f*pull-.048f*snap;
                a.lean+=.131f*snap-.063f*pull;
                a.look=.171f*pull-.129f*push;
                a.pitch=.122f*pull-.01f*push;
                a.target+=V{-.179f*pull,.341f*pull-.064f*snap,-.113f*pull};
                a.secondWeight=.828f;
                a.otherGuard=base+V{.453f-.86f*push,1.29f-.119f*pull-.311f*push,-.367f-.113f*push};
                a.headLag=V{-.021f*snap,.017f*pull,.026f*pull};
                a.hairLag=V{-.17f*snap,.211f*push-.074f*pull,.091f*pull};
                a.jawOpen=.451f*snap;
                a.forwardCurl=.55f*(1-push)+.081f*snap;
            }
        }
        s.fighter(hot,base,heading,a);
    }
    // Axis-aligned ray through the gauntlet. Intersect the actual triangles
    // in the YZ plane, including the thumb and the tips of the knuckles.
    static V intercept(const Scene& s,V centre){
        float x=1.e5f;
        for(size_t i=0;i<s.vertices.size();i+=3){
            const auto &a=s.vertices[i];
            if(int(a.pigment.w)!=LAVA)continue;
            V b=s.vertices[i+1].p-a.p,c=s.vertices[i+2].p-a.p;
            V d=centre-a.p;
            float det=b.y*c.z-b.z*c.y;
            if(fabsf(det)<1.e-9f)continue;
            float u=(d.y*c.z-d.z*c.y)/det,v=(d.z*b.y-d.y*b.z)/det;
            if(u>=0&&v>=0&&u+v<=1.f)x=min(x,a.p.x+u*b.x+v*c.x);
        }
        return V{x,centre.y,centre.z};
    }
    static void spear(Scene &s,V tip,V direction,float scale,int seed){
        V axis=norm(direction);
        float r=scale;
        V tail=tip-axis*(1.491f*r);
        s.loom(tail,tip,Y,{{0,.021f*r,.014f*r},{.13f,.044f*r,.051f*r},
           {.63f,.053f*r,.042f*r},{.68f,.141f*r,.088f*r},
           {.796f,.084f*r,.047f*r},{.96f,.016f*r,.012f*r},{1,.0007f,.0007f}},
           rgb(white),ICE,7,.021f,.021f*seed);
        for(int j=0;j<3;j++){
            V pin=turn(Y,axis,tau*j/3.f);
            V a=tip-.37f*axis*r;
            s.crystal(a,a+(pin*.153f-axis*.364f)*r,.056f*r,j,seed+j);
        }
    }
    // Solve once for the braced hand, then release. The tip cannot home
    // in on the moving defender while the blocking arm is still rising.
    static V strike(){
        static const V mark=[](){
            Scene s;
            s.begin(impact,60,1902,1080,false);
            stand(s,true,impact);
            s.vertices.clear();
            V line=norm(-X+Y*.319f+Z*.117f);
            float radius=.388f;
            V nose=s.poses[1].palm[1]+line*(radius*.727f);
            Intercept::flames(s,nose,line,radius,.617f,.959f,17);
            return intercept(s,nose-line*radius*.271f);
        }();
        return mark;
    }
    static void high(float f,Flight& view,Flight::Mesh& mesh){
        auto &s=view.actor;
        float lift=ease(2825,2837,f);
        float swing=ease(2834,2845,f);
        float fire=ease(2841,2873,f);
        float skim=ease(2850,2856,f)-ease(2861,2866,f);
        float zoom=ease(2857,2866,f);
        float pass=ease(2863,2878,f);
        float hit=ease(2875,2883,f);
        float whip=ease(2881,2884,f);
        float back=ease(2881,2898,f);
        float yaw=.691f-.474f*swing+.047f*fire-.541f*pass-.09f*hit+.271f*back;
        float pitch=.881f-.594f*swing+.197f*pass+.391f*hit-.114f*back-.141f*skim;
        float roll=-.61f+.432f*lift-.183f*swing+.091f*pass-.287f*hit+.617f*back-.166f*skim+.146f*whip;
        float travel=ramp(launch,impact,f);
        float track=1.163f-.436f*swing+11.043f*travel+.441f*pass+.264f*hit+.569f*back+.15f*whip;
        float distance=2.688f+.814f*lift-.741f*swing-.514f*zoom+.916f*pass+.39f*hit+.17f*back-.43f*skim;
        V aim={track,1.313f-.56f*lift+.53f*swing-.274f*pass+.331f*hit+.787f*back+.16f*skim,.179f+.17f*pass};
        V axis={sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch)};
        V eye=aim+axis*distance;
        s.camera(eye,aim,49.471f,roll);
        stand(s,false,f);stand(s,true,f);
        if(f>2889){
            auto& hot=s.poses[1];
            V axis=norm(Z+.43f*X);
            float rise=.947f*ease(2889,2905,f);
            V hip=hot.hip;
            auto twist=[&](V p){return hip+turn(p-hip,axis,rise);};
            for(auto& v:s.vertices)if(v.p.x>6){
                v.p=twist(v.p);v.n=turn(v.n,axis,rise);
            }
            s.transformPose(true,twist);
        }
        V palm=s.poses[1].palm[1];
        view.emit(mesh,0);
        V line=norm(-X+Y*(.319f+.983f*hit)+Z*.117f);
        float radius=.261f+.127f*ease(2861,2874,f)+.046f*hit-.094f*back;
        V nose=palm+line*(radius*.727f);
        Intercept::flames(s,nose,line,radius,.617f,.959f,17);
        V target=intercept(s,nose-line*radius*.271f);
        view.emit(mesh,19);
        V tip=target;
        if(f<=impact+1){
            float u=ramp(launch,impact,f);
            float thrust=ease(2828,2841,f);
            V release={1.291f,.966f,-.067f};
            V start=mix(V{.471f,.778f,-.51f},release,thrust);
            tip=mix(start,strike()+X*.009f,u)+Y*(.5f*9.81f*sq((impact-launch)/60.f)*u*(1.f-u));
            if(f>impact)tip+=X*.153f;
            spear(s,tip,norm(strike()-release+Y*(.5f*9.81f*sq((impact-launch)/60.f)*(1.f-2.f*u))),.78f+.623f*thrust,3);
            for(int j=0;j<4;j++){
                int side=j%2==0?1:-1;
                float h=(j/2?-.39f:.37f)+.187f*side;
                float z=(j/2?.741f:1.217f)*side;
                V off=V{-.361f-.227f*j,h,z};
                V p=tip+off*(.276f+.724f*thrust);
                spear(s,p,norm(X+Y*(h*.075f+.091f-.194f*u)-Z*z*.052f),.621f+.543f*thrust,2*j+7);
            }
        }
        if(f>impact){
            for(int i=0;i<94;i++){
                int k=677+i*89;
                float t=(f-impact)/60.f-.091f*rnd(k+53);
                if(t<0)continue;
                float a=tau*i*.618f;
                V dir=norm(V{-.371f-.536f*rnd(k),sin(a),cos(a)});
                V p=strike()+dir*t*(1.57f+6.417f*rnd(k+6))-Y*(4.905f*t*t);
                float w=.027f+.091f*rnd(k+7);
                s.crystal(p,p+turn(dir,X,t*8.71f)*w*2.93f,w,a,k);
            }
        }
        view.emit(mesh,SPEAR);
        if(f>2879){
            for(int i=0;i<37;i++){
                int k=131*i+47;
                float t=(f-2879)/60.f-.193f*rnd(k);
                if(t<0)continue;
                float a=tau*i*.618f;
                V v=norm(V{-.97f,sin(a),cos(a)})*(2.23f+4.21f*rnd(k+2));
                V p=strike()+v*t+Y*t*(4.87f-4.905f*t);
                float r=.019f+.08f*rnd(k+4);
                s.crag(p,v*.031f,X,Z,r,r*.741f,true,k);
            }
            view.emit(mesh,VENT);
        }
        ice(s,false);view.emit(mesh,GLACIER);
        view.fist=target;view.tip=tip;
        view.cues={view.screen(nose),view.screen(tip),view.screen(s.poses[1].hip),
                   {f,1,hit,back},vec(eye,s.view.eye.w)};
    }
    static void build(int frame,float ratio,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        auto &s=view.actor;
        float f=exposure(frame);
        view.tick=f;view.aspect=ratio;
        s.begin(frame,60,1902,1080,false);s.t=f/60;
        if(frame<reverse)chase(f,view,mesh);
        else high(f,view,mesh);
    }
};
