#pragma once
#include "flight.hpp"

// A wave rolls into a barrel and freezes. The viewpoint stays inside the
// volume until the reverse cut, then backs away from the sealed mouth.
// The near face of the basalt fist is positioned from its real vertices.
struct Bore {
    enum Material {WATER=32,SALT,CLAW,BASALT_FIST};
    static constexpr int first=2585,reverse=2706,impact=2726,emerge=2743,stop=2756;
    static constexpr float radius=2.361f;
    static float clock(int frame){
        if(frame<2681){
            // The main stroke alternates six moving and four held ticks.
            int n=frame-2581;
            static constexpr float flow[]={.22f,1.47f,2.674f,3.928f,5.173f,6.38f,7.082f,7.733f,8.421f,9.083f};
            return 2581.f+(n/10)*10+flow[n%10];
        }
        if(frame<2706){
            static constexpr float close[]={
                2681.14f,2682.147f,2682.69f,2683.223f,2685.472f,2686.11f,2686.144f,2686.183f,
                2686.226f,2686.279f,2689.41f,2691.64f,2692.74f,2693.71f,2695.29f,2696.84f,
                2697.397f,2698.121f,2698.843f,2699.418f,2701.033f,2702.28f,2703.273f,2704.01f,2705.31f};
            return close[frame-2681];
        }
        if(frame<2721)return 2706.f+.0127f*(frame-2706);
        static constexpr float opening[]={2711.91f,2717.51f,2718.92f,2720.01f,2723.61f,2726.f,
            2726.42f,2727.32f,2728.17f,2729.f,2731.31f,2732.72f,2733.32f,2734.09f,2735.13f,2736.8f,
            2737.39f,2737.84f,2738.62f,2739.6f,2740.544f,2742.52f,2743.39f,2744.16f,2745.1f,
            2746.41f,2747.11f,2747.92f,2748.73f,2749.58f,2751.04f,2752.6f,2753.43f,2754.21f,2755.03f};
        static_assert(sizeof(opening)/sizeof(float)==stop-2721);
        return opening[frame-2721];
    }
    static float distance(float f){
        if(f>=reverse)return 9.74f-3.243f*ease(2707,2726,f)-4.018f*ease(2726,2736,f)+2.921f*ease(2738,2756,f);
        float cruise=ease(2584,2646,f);
        float advance=ease(2613,2666,f);
        float end=ease(2659,2693,f);
        return 22.31f-10.61f*cruise-7.33f*advance-2.374f*end-.921f*ease(2690,2704,f);
    }
    static V skin(float angle,float z,float f){
        float s=(f-first)/60.f;
        float theta=angle+.28f*z-.86f*s;
        float r=radius+.091f*sin(3*theta-.31f*z)+.084f*sin(6*theta+.169f*z);
        float spin=.077f*sin(.457f*z-1.31f*s);
        V offset=V{.171f*sin(.35f*z),.159f*cos(.35f*z),0};
        return V{cos(angle+spin)*r,sin(angle+spin)*r,z}+offset;
    }
    static void wall(Scene &s,float f,float depth){
        // All rings close on the same vertex. Looking straight down the
        // barrel, the distant sky is visible through the uncovered end.
        constexpr int segments=72;
        V before[segments+1]{};
        for(int i=0;i<=69;i++){
            float z=i*.353f;
            V left=O,past=O;
            for(int j=0;j<=segments;j++){
                float angle=tau*(j%segments)/segments;
                V p=skin(angle,z,f);
                if(i&&j)s.quad(left,past,before[j],p,rgb(white),WAVE);
                if(i)past=before[j];
                left=before[j]=p;
            }
            if(z>depth+1.237f)break;
        }
    }
    static void froth(Scene& s,float f,float depth){
        float t=(f-first)/60.f;
        for(int arm=0;arm<3;arm++){
            float front=3.384f+2.153f*arm;
            V last=O,rim=O;
            for(int j=0;j<148;j++){
                int seed=1731*arm+j*317;
                float z=.273f+j*.17f;
                if(z>depth+.531f)continue;
                float a=front+1.087f*t-z*.187f+.029f*sn(seed);
                float r=.193f+.162f*rnd(seed+8)+.147f*sin(.067f*j);
                if(arm>0)r*=.69f;
                V edge=skin(a,z,f);
                V radial=norm(V{edge.x,edge.y,0});
                V base=edge+radial*.122f;
                V end=base-radial*r+.173f*Z+V{-radial.y,radial.x,0}*r*.69f;
                if(j)s.quad(last,rim,end,base,rgb(white),FOAM);
                last=base;rim=end;
                for(int i=0;i<3;i++){
                    int k=seed+17*i;
                    float age=.29f*frac(t*.817f+rnd(k+1));
                    V v=-radial*.912f+V{-sin(a),cos(a),.413f}*1.633f;
                    V p=end+v*age-Y*4.905f*sq(age);
                    float w=(.012f+.042f*rnd(k+22))*sin(3.44f*kPi*age);
                    if(w>.009f)s.crystal(p,p-norm(v-Y*9.81f*age)*w*5.f,w*.529f,k,k);
                }
            }
        }
    }
    static V icicle(int k,float f){
        float a=.327f+k*.11273f+.034f*sn(k+177);
        V p=skin(a,.073f,f);
        float grow=ease(2619.f+3.716f*rnd(k+137),2634.f+3.243f*rnd(k+239),f);
        float h=.294f+.937f*rnd(k*31+177);
        return p+grow*(Y*(-h)+X*(.043f*sn(k+511))+Z*.121f);
    }
    static void spikes(Scene& s,float f){
        for(int k=0;k<23;k++){
            V end=icicle(k,f);
            V start=skin(.327f+.11273f*k+.034f*sn(k+177),.073f,f);
            float r=min(.159f,len(end-start)*.171f);
            if(r<.002f)continue;
            s.loom(start+Y*.314f,end,X,{{0,1.631f*r,1.742f*r},{.286f,r,r,.017f},
                {.617f,.473f*r,.54f*r},{.843f,.211f*r,.239f*r},{1,.005f,.005f}},
                rgb(white),ICE,7,.119f,.421f,k);
        }
    }
    static float advance(float f){
        if(f<reverse)return -15.74f+8.714f*ease(2622,2677,f)+3.126f*ease(2667,2687,f)
                +3.798f*ease(2687,2704,f);
        if(f<impact)return -.589f+.589f*ramp(2706,impact,f);
        return 1.044f*ease(impact,2735,f)-1.333f*ease(2737,2757,f);
    }
    static V fist(Scene& s,float f){
        float z=advance(f);
        float travel=ease(2633,2682,f);
        float pitch=.333f-.602f*travel+.494f*ease(2728,2753,f);
        V line=norm(V{.029f+.034f*sin(.079f*f),.083f-.231f*travel,1.f});
        V top=turn(norm(Y-line*line.y),line,pitch);
        V origin={.691f*(1.f-travel),.414f-.326f*travel,z};
        s.moltenFist(origin,line,top,.963f,3.743f,.936f,644,false);
        float maxZ=-1.e3f;
        V nose=origin;
        for(auto& v:s.vertices)if(int(v.pigment.w)==LAVA&&v.p.z>maxZ){
            maxZ=v.p.z;nose=v.p;
        }
        for(auto& v:s.vertices)v.p.z+=z-maxZ;
        nose.z=z;
        return nose;
    }
    static void embers(Scene& s,float f){
        float bloom=ease(2627,2637,f)*(1.-ease(2675,2687,f));
        if(bloom<.023f)return;
        for(int j=0;j<9;j++){
            float a=tau*j/9+.671f+.126f*(f-first)/60;
            float d=1.11f+2.127f*rnd(j+77);
            V p={.19f+d*cos(a),1.419f+.69f*d*sin(a),advance(f)-1.96f-3.141f*rnd(j+438)};
            float size=bloom*(.122f+.311f*rnd(j*93+571));
            s.loftRock(p,X,Y,Z,size);
        }
    }
    static float release(int i){return impact+.259f*float(i%12);}
    static V flight(V root,V velocity,float t){return root+velocity*t-Y*(4.905f*t*t);}
    static void shards(Scene &s,float f){
        if(f<=impact)return;
        for(int i=0;i<178;i++){
            float life=(f-release(i))/60.f;
            if(life<=0)continue;
            int seed=131*i+771;
            float angle=2.399963f*i;
            V radial=X*cos(angle)+Y*sin(angle);
            float falloff=rnd(seed+7);
            V start=radial*(.861f+.467f*rnd(seed));
            V speed=radial*(1.321f+4.582f*rnd(seed+14))+Y*1.381f+Z*(1.291f+6.323f*rnd(seed+5));
            V p=flight(start,speed,life);
            float w=(.044f+.157f*falloff)*(.714f+.37f*rnd(seed+4));
            V axis=turn(radial,norm(Z+.341f*X),life*4.817f*sn(seed+2));
            V top=turn(norm(cross(axis,Z)),axis,life*7.13f);
            V inward=cross(top,axis);
            s.floe(p,axis,top,inward,w,.741f*w,.126f+.251f*w,seed,false);
        }
    }
    static void build(int frame,float ratio,Flight&view,Flight::Mesh&mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        auto& s=view.actor;
        float f=clock(frame),d=distance(f);
        view.aspect=ratio;view.tick=f;
        s.begin(frame,60,1902,1080,false);s.t=f/60;
        float roll=.17f*(1.-ease(2585,2627,f))-.123f*ease(2637,2681,f)+.124f*ease(2681,2697,f);
        float drift=1.-ease(2612,2661,f);
        float tremor=ease(2724,2732,f)*(1.-ease(2739,2755,f));
        float x=drift*(-.647f+.431f*sin(.0821f*f))+.093f*tremor*cos(f*2.147f);
        float y=-.168f*drift+.059f*tremor*sin(1.87f*f);
        V eye={x,y,d};
        s.camera(eye,{.071f,.177f-.117f*ease(2663,2672,f),0},61.8f,roll);
        if(frame<reverse){
            wall(s,f,d);view.emit(mesh,WATER);
            froth(s,f,d);view.emit(mesh,SALT);
            spikes(s,f);view.emit(mesh,CLAW);
        }
        V nose=O;
        if(frame>=2627&&frame<emerge){
            nose=fist(s,f);view.emit(mesh,BASALT_FIST);
            embers(s,f);view.emit(mesh,BASALT_FIST);
        }
        if(frame>=emerge){
            float step=ease(emerge,2757,f);
            Scene::Act a;
            a.run=.913f;a.energy=1.f;a.punch=.19f;
            a.lean=-.174f;a.crouch=.234f;a.stride=.013f+(f-emerge)*.0463f;
            V start=V{.557f-.226f*step,-.893f-.116f*step,-3.417f+3.946f*step};
            nose=s.fighter(true,start,norm(Z-.176f*X-.071f*Y),a);
            view.emit(mesh,0);
            // The runner clears the burst, still above the sloping shelf.
            // Lower edge of the same rock that catches his next step.
            V slope=V{12,1.951f,0},forward=V{0,-.343f,9};
            V corner={-5.81f,-2.813f,-4.317f};
            s.quad(corner,corner+forward,corner+forward+slope,corner+slope,rgb(white),SURFACE);
            for(int j=0;j<46;j++){
                float u=rnd(36*j+311),v=rnd(721+j*31);
                V root=corner+u*slope+v*forward;
                if(fabsf(root.x)<1.43f)continue;
                s.crag(root-.252f*Y,Y*(.283f+.373f*rnd(j*71+91)),X,Z,.411f,.317f,false,j);
            }
            view.emit(mesh,CLAW);
        }
        if(frame>=impact){
            shards(s,f);view.emit(mesh,CLAW);
        }
        view.fist=nose;
        view.cues={view.screen(nose),view.screen(V{0,.073f,0}),view.screen(V{.019f,.152f,advance(f)-.391f}),
                   {f,float(frame),roll,advance(f)},vec(eye,s.view.eye.w)};
    }
};
