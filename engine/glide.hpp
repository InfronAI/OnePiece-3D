#pragma once
#include "plunge.hpp"

// Continue the launch in world coordinates. Keep the reef, the caster
// and the two needles stationary as the lens retreats past the bird.
struct Glide {
    enum Material {FEATHERS=82,NEEDLE,FIN,SPRAY};
    static constexpr int first=3342,stop=3412;
    static float clock(int frame){
        static constexpr float keys[][2]={
            {3341,0},{3342,1.571f},{3343,3.853f},{3344,4.911f},{3345,6.931f},{3346,8.907f},
            {3350,10.42f},{3352,14.779f},{3355,17.272f},{3356,19.781f},
            {3360,20.444f},{3361,21.713f},{3362,24.32f},{3364,24.673f},
            {3366,28.47f},{3370,28.47f},{3371,31.613f},{3372,33.74f},
            {3374,34.136f},{3376,39.73f},{3380,39.73f},{3381,41.218f},
            {3382,44.617f},{3384,47.193f},{3386,50.781f},{3390,52.72f},
            {3392,57.817f},{3394,59.211f},{3395,60.537f},{3396,62.963f},{3400,64.191f},
            {3402,66.331f},{3404,67.183f},{3406,69.551f},
            {3410,69.988f},{3411,70}};
        for(size_t i=1;i<sizeof(keys)/sizeof(keys[0]);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return 70.f;
    }
    static V origin(){return {4.002f,2.573f,6.21f};}
    static V initial(){return norm(V{cos(1.742f),-.137f,sin(1.742f)});}
    static V tip(float f){
        float t=f/60.f;
        V start=initial()*6.14f;
        return origin()+start*t+V{-2.947f,1.781f,5.39f}*t*t+
                 Y*(2.249f*ease(0.f,25.f,f)-.639f*ease(37,68,f));
    }
    static V heading(float f){
        float t=f/60.f;
        V d=initial()*6.14f+V{-5.894f,3.562f,10.78f}*t;
        // The neck stays level as the body gains height on the upstroke.
        return norm(d+Y*(-1.083f*sin(kPi*ramp(0,42,f))-4.979f*ease(19,57,f)));
    }
    static float bank(float f){
        return -.028f-.011f*ease(0,10,f)-.199f*ease(9,42,f)
             -.013f*ease(39,44,f)+.253f*ease(44,70,f);
    }
    static float flap(float f){
        return 3.52f-.373f*ease(0,8,f)+.604f*ease(8,28,f)+.061f*ease(28,43,f)
            -.231f*ease(43,58,f)+.117f*ease(58,72,f);
    }
    static void camera(Flight& v,float f){
        const V point=tip(f);
        float easeOff=ease(0,24,f),rise=ease(6,34,f),rush=ease(35,56,f),sail=ease(55,70,f);
        float angle=-.381f-.097f*easeOff-.037f*rise+.024f*rush+.011f*sail;
        float dy=-.217f+.154f*rise-.079f*rush+.113f*sail;
        float roll=.041f-.153f*easeOff+.11f*rise-.071f*rush+.089f*sail;
        float dist=3.413f+2.697f*easeOff+.817f*rise-1.627f*rush+.376f*sail;
        float lens=52.87f-4.61f*easeOff-2.72f*rush+.77f*sail;
        V eye=point+norm(V{angle,dy,1.f})*dist;
        float u=.537f-.081f*easeOff-.02f*rise-.049f*rush-.043f*sail;
        float y=.412f+.017f*easeOff-.017f*rise+.017f*rush-.013f*sail;
        Plunge::frameAt(v,eye,point,u,y,lens,roll);
        v.cues.wind={angle,dy,roll,v.actor.view.eye.w};
    }
    static void ledge(Flight& v,Flight::Mesh& mesh,float f){
        Scene::Act a;
        float brake=ease(0,51,f);
        a.stance=.392f;
        a.punch=.956f-.179f*brake;
        a.energy=.996f-.083f*brake;
        a.turn=.179f-.23f*brake;
        a.lean=.193f-.149f*brake;
        a.crouch=.318f-.163f*brake;
        a.tilt=-.147f+.073f*brake;
        a.look=.096f+.137f*brake;
        a.lock=true;
        a.target=mix(V{1.293f,1.214f,.129f},V{.784f,1.054f,.43f},brake);
        v.caster(mesh,a,.209f-.093f*brake);
        v.perch(mesh);
        // The ledge is rooted in a tall spur above the surf. Continue
        // below the launch shelf as the camera sees more of its underside.
        Scene &s=v.actor;
        for(int i=0;i<49;i++){
            int k=587+i*53;
            float a=tau*rnd(k);
            float z=3.3f*sin(a)+.523f*sn(k+2);
            float x=-1.3f+3.49f*cos(a)+.23f*sn(k+17);
            V top=V{x,-1.41f-.551f*rnd(k+1)-.36f*x,z};
            V h=V{1.27f*sn(k+4),9.33f+2.18f*sn(k+10),.7f*sn(k+7)};
            s.crag(top-h,h,X,Z,.581f+.59f*rnd(k+6),.913f,false,k);
        }
        V q={-5.761f,-8.713f,-.91f};
        for(int i=0;i<43;i++){
            int k=4331+i*317;
            V p=q+V{-21.f*rnd(k),-2.94f*rnd(k+17),9.671f*sn(k+23)};
            V h=V{.471f*sn(k+2),9.761f-5.49f*rnd(k+1),-.331f};
            s.crag(p,h,X,Z,2.267f,1.771f,false,k);
        }
        v.emit(mesh,3);
    }
    static constexpr int strike=3382;
    static V axis(){return {8.42f,0,14.573f};}
    static V contact(){
        static const V p=[](){
            const float f=clock(strike);
            Scene s;
            s.begin(strike,60,1902,1080,false);
            s.t=(3341+f)/60.f;
            s.falcon(tip(f),heading(f),1.56f,flap(f),bank(f),1,0,false,true);
            V pt=O;float best=1.e5f;
            for(auto& v:s.vertices){
                if(v.pigment.w!=PLUME)continue;
                V d=v.p-axis();
                float dist=sq(d.x)+sq(d.z);
                if(dist<best){best=dist;pt=v.p;}
            }
            return pt;
        }();
        return p;
    }
    // Construct all the wedges from matching rings. Until the impact
    // they share edges. The foot of the column keeps its torn upper cap.
    static void crown(Flight& v,Flight::Mesh& mesh,float f){
        auto& s=v.actor;
        float t=max(0.f,f-clock(strike))/60.f;
        const int sides=13,steps=7;
        auto corner=[&](int i,int j){
            int m=i%sides;
            int k=m*491+357;
            float a=m*tau/sides;
            float u=float(j)/steps;
            float r=(1.014f+.091f*sn(k))*(1.f-.093f*u-.397f*sq(u));
            float z=j<0?-11.37f:3.097f+.341f*sn(k+2)+u*(4.754f+.517f*sn(k+11));
            if(j<0)r=1.721f;
            return axis()+V{r*cos(a)-.214f*u,z,r*sin(a)+.147f*u};
        };
        auto centre=[&](int j){
            float u=float(j)/steps;
            return axis()+V{-.214f*u,3.217f+5.114f*u,.147f*u};
        };
        for(int i=0;i<sides;i++){
            V a=corner(i,0),b=corner(i+1,0);
            s.quad(corner(i,-1),a,b,corner(i+1,-1),rgb(white),SHELF);
            s.tri(a,centre(0),b,rgb(white),SURFACE);
            if(i%2)s.slash(corner(i,-1),a,.016f,rgb(white),EYE);
        }
        v.emit(mesh,FIN);
        for(int i=0;i<sides;i++)for(int j=0;j<steps;j++){
            int k=771+131*i+1511*j;
            float a=(i+.5f)*tau/sides;
            float u=float(j)/steps;
            V rad={cos(a),0,sin(a)};
            V centreOfMass=(corner(i,j)+corner(i+1,j+1)+centre(j))/3.f;
            V spin=norm(V{sn(k),sn(k+1),sn(k+2)});
            V vel=V{-4.17f+8.71f*sn(k+7),.91f+3.14f*u+9.17f*sn(k+3),23.7f+8.13f*rnd(k+4)};
            vel+=rad*(2.471f+7.31f*rnd(k+9));
            float life=1.-ease(.016f,.116f+.121f*rnd(k+5),t);
            if(life<.007f)continue;
            auto fly=[&](V p){
                V d=turn(p-centreOfMass,spin,t*(4.31f+5.71f*rnd(k+6)));
                return centreOfMass+vel*t+Z*(.68f*(1.f-expf(-63.f*t)))-Y*(4.905f*t*t)+d*life;
            };
            V p=fly(corner(i,j)),q=fly(corner(i+1,j)),b=fly(centre(j));
            V r=fly(corner(i,j+1)),a1=fly(corner(i+1,j+1)),d=fly(centre(j+1));
            s.quad(p,r,a1,q,rgb(white),SHELF);
            if(j==steps-1||t>0)s.tri(r,d,a1,rgb(white),SURFACE);
            if(t>0){
                s.tri(p,q,b,rgb(white),SURFACE);
                s.quad(p,b,d,r,rgb(white),ICE);
                s.quad(q,a1,d,b,rgb(white),ICE);
            }
        }
        v.emit(mesh,FIN);
        if(f<clock(strike))return;
        V hit=contact();
        for(int i=0;i<283;i++){
            int k=i*47+941;
            float age=t-.037f*rnd(k);
            if(age<0)continue;
            V vel=V{-3.71f+10.67f*sn(k+3),1.917f+9.3f*sn(k+4),12.7f+7.413f*sn(k+1)};
            V pt=hit+randomVec(k+55)*.441f+vel*age-Y*(4.905f*sq(age));
            float life=.136f+.36f*rnd(k+6);
            if(age>life)continue;
            V dir=turn(norm(vel),norm(randomVec(k+7)),age*17.13f);
            float size=(.027f+.163f*sq(rnd(k+8)))*(1.-ease(.021f,life,age));
            s.crystal(pt,pt+dir*size*(1.137f+2.29f*rnd(k+9)),size,age*6.81f,k);
        }
        v.emit(mesh,SPRAY);
    }
    static void pillar(Flight& v,Flight::Mesh& mesh){
        Scene& s=v.actor;
        V top=V{9.49f,2.31f,-3.133f};
        V base=top+V{-.471f,-13.14f,.263f};
        float width=1.319f;
        int seed=17;
        s.crag(base,top-base,X,Z,width,width*.76f,false,seed);
        for(int k=0;k<7;k++){
            int id=4169+13*k;
            V e=turn(X,Y,k*2.3917f);
            V b=base+e*width*(.61f+.43f*rnd(id+2));
            V t=top+e*width*(.444f+.261f*rnd(id+1))-Y*(.49f+4.631f*sq(rnd(id+6)));
            s.crag(b,t-b,X,Z,width*.391f,width*.31f,false,id);
        }
        v.emit(mesh,NEEDLE);
    }
    // Each train of spindrift is shed by a point along the tail. Keep
    // the tips behind the body even when the front crosses the lens.
    static void train(Flight& v,Flight::Mesh& mesh,float f){
        auto& s=v.actor;
        V axis=heading(f);
        V side=turn(Scene::sideOf(axis,Y),axis,bank(f)),up=norm(cross(side,axis));
        float spread=ease(1,23,f);
        if(spread<.016f)return;
        for(int i=0;i<49;i++){
            int k=71*i+207;
            float age=frac(.0087f*f+rnd(k));
            float r=sn(k+2);
            V origin=v.tip-axis*3.771f+side*(r*.261f)-up*.296f;
            V wind=norm(-axis*1.17f-up*.917f+side*.683f);
            V p=origin+wind*(age*3.69f)+side*(r*.273f+sn(k+3)*age*1.32f)
                +Y*(age*.319f*sin(1.91f*f/60.f+r*4.37f));
            V tangent=norm(wind+side*(.191f*r+.12f*sn(k+13))-.131f*up);
            float d=.19f+1.361f*rnd(k+8);
            float w=(.011f+.049f*rnd(k+6))*spread*sin(kPi*age);
            s.brush(p,mix(p,p+tangent*d,.51f)+side*.067f*r,p+tangent*d,w,
                rgb(white),i%3?ICE:LIGHT,9,.91f);
        }
        v.emit(mesh,SPRAY);
    }
    static void shards(Flight& v,Flight::Mesh& mesh,float f){
        Scene& s=v.actor;
        V axis=heading(f);
        V side=turn(norm(cross(axis,Y)),axis,bank(f)),up=cross(side,axis);
        for(int i=0;i<219;i++){
            int k=921+41*i;
            float life=frac(rnd(k)+f*(.011f+.014f*rnd(k+8)));
            float u=sn(k+4);
            float l=1.313f+6.94f*life;
            float turn=tau*rnd(k+3)+.63f*life+1.71f*u;
            V rad=side*cos(turn)+up*sin(turn);
            V p=v.tip-axis*l+side*(6.681f*u)+rad*(.319f+1.273f*life);
            p+=up*(.69f+1.21f*sq(u)*sin(flap(f)-.37f)-2.6f*life*life);
            float w=(.021f+.127f*sq(rnd(k+6)))*sin(kPi*life);
            V dir=norm(rad+axis*1.28f+Y*(.21f-life));
            s.crystal(p,p+dir*w*(1.761f+3.31f*rnd(k+5)),w,3.14f*life,k);
        }
        v.emit(mesh,SPRAY);
    }
    static void feathers(Flight& view,Flight::Mesh& mesh,V tip,V line,float size,float phase,
                         float roll,float fold=0,float stroke=0,float grow=1){
        Scene &s=view.actor;
        s.falcon(tip,line,size,phase,roll,grow,fold,false,true,stroke);
        V side=turn(Scene::sideOf(line,Y),line,roll),up=norm(cross(side,line));
        // Reserve one channel for the feather dye. Object coordinates
        // keep the fine veins attached to the body throughout the bank.
        size_t start=mesh.size();
        view.emit(mesh,2);
        for(size_t i=start;i<mesh.size();i++){
            auto &v=mesh[i];
            v.drawing.y=FEATHERS;
            if(v.drawing.x==PLUME||v.drawing.x==ICE){
                V p=s.eye+s.look*v.clip.w+(s.right*v.clip.x*view.aspect+s.up*v.clip.y)/s.view.eye.w;
                V d=(p-tip)/size;
                V local={dot(d,line),dot(d,up),dot(d,side)};
                v.impulse=vec(local,v.impulse.x);
            }
        }
    }
    static void build(int frame,float aspect,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=clock(frame);
        view.tick=f;view.aspect=aspect;
        Scene &s=view.actor;
        s.begin(frame,60,1902,1080,false);
        // A held drawing also holds the mouth. Resume the master sound
        // clock on the next exposure without delaying subsequent marks.
        if(s.performanceFrame>=0){
            if(frame>=3367&&frame<=3370)s.performanceFrame=3366;
            if(frame>=3377&&frame<=3380)s.performanceFrame=3376;
        }
        s.t=(3341+f)/60.f;
        camera(view,f);
        ledge(view,mesh,f);
        pillar(view,mesh);
        crown(view,mesh,f);
        V line=heading(f);
        view.tip=tip(f);
        feathers(view,mesh,view.tip,line,1.56f,flap(f),bank(f));
        train(view,mesh,f);
        shards(view,mesh,f);
        view.cues.hand=view.screen(view.fist);
        view.cues.beak=view.screen(view.tip);
        view.cues.centre=view.screen(view.tip-line*(1.56f*1.47f));
        view.cues.clock={f,flap(f),bank(f),float(frame)};
        if(frame>=3375){
            Q hit=view.screen(contact());
            view.cues.centre.z=hit.x;view.cues.centre.w=hit.y;
        }else{
            view.cues.centre.z=2;view.cues.centre.w=2;
        }
    }
};
