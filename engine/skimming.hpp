#pragma once
#include "glide.hpp"

// Follow the beak into the water. The low wing sweeps the surface, then
// the current rolls toward the hot jaws. A wave is a folded sheet of
// water and a fan of drops following ballistic trajectories off its lip.
struct Skimming {
    static constexpr int first=3582,stop=3635,entry=3585;
    static float exposure(int f){
        // The splash runs on ones before the longer held drawings.
        static constexpr float samples[]={
            3582.f,3582.86f,3583.73f,3585.11f,3586.f,
            3586.53f,3587.07f,3587.48f,3587.96f,3589.4f,
            3591.16f,3592.47f,3593.27f,3594.28f,3596.f,
            3596.12f,3596.31f,3596.59f,3596.91f,3598.63f,
            3601.75f,3602.12f,3602.35f,3603.77f,3606.f,
            3606.07f,3606.19f,3606.38f,3606.67f,3608.1f,
            3611.24f,3611.53f,3611.71f,3614.09f,3616.f,
            3616.11f,3616.2f,3616.27f,3616.39f,3619.43f,
            3621.81f,3622.06f,3622.21f,3624.87f,3626.f,
            3626.029f,3626.052f,3626.073f,3626.095f,3630.71f,
            3631.37f,3631.45f,3631.49f};
        static_assert(sizeof(samples)/sizeof(float)==stop-first);
        return samples[f-first];
    }
    static V water(float x,float z,float t){
        float a=1.98f*z+.847f*x+t*3.71f;
        float b=-2.97f*z+1.471f*x-t*4.13f;
        float c=4.97f*z+.413f*x+t*4.19f+.51f*sin(a);
        return {x+.061f*sin(b),-.093f+.142f*cos(a)+.121f*cos(b)+.081f*sin(c),z+.116f*sin(a)};
    }
    static void surface(Scene &s,float time,float pull=0){
        constexpr int rows=51,across=128;
        V next[across+1]{};
        for(int row=0;row<=rows;row++){
            float z=10.95f+pull-(28.47f+pull)*sq(float(row)/rows);
            V prev{},back{};
            for(int j=0;j<=across;j++){
                float x=(float(j)/across-.5f)*(21.37f-.846f*z+2.41f*pull);
                V p=water(x,z,time),last=next[j];
                if(row&&j)s.quad(back,last,p,prev,rgb(0x293763),WAVE);
                back=last;prev=p;next[j]=p;
            }
        }
    }
    struct Swell {
        V base;
        float amp,side,width,age;
        int seed;
        V curl(float u,float v,int j)const{
            float phase=u*5.931f-age*4.373f+seed;
            float tooth=.142f*sin(phase)+.109f*sin(phase*2.14f+.395f)+.139f*sn(j+71*seed);
            float local=amp*(.912f-.463f*u*u)*(1.f+tooth*sq(v));
            float y=local*(v+.134f*sin(v*3.541f));
            float x=local*(.467f*v+.163f*sq(v))+v*tooth*.163f;
            float z=local*(.091f*v+.412f*sq(v)+.19f*sin(phase));
            return base+V{side*x+u*width*(1.f-.118f*v),y-.147f,z-.296f*fabsf(u)};
        }
        void crest(Scene &s)const{
            if(amp<.034f)return;
            constexpr int cols=55,rows=12;
            V previous[cols+1]{};
            for(int i=0;i<=rows;i++){
                V last{},back{};
                float v=float(i)/rows;
                for(int j=0;j<=cols;j++){
                    float u=2.f*j/cols-1.f;
                    V p=curl(u,v,j),down=previous[j];
                    if(i&&j){
                        int mat=v>.714f+.189f*sn(j*41+seed)?FOAM:SURFACE;
                        s.quad(last,p,down,back,rgb(0x84d1ff),mat);
                    }
                    previous[j]=p;
                    last=p;
                    back=down;
                }
            }
            // Broken foam lobes adhere to the lip before the small drops
            // shear away. Their radii vary with the speed of the crest.
            for(int k=0;k<128;k++){
                int id=k*13+seed*71;
                float u=sn(id);
                float v=.811f+.149f*rnd(id+4);
                V p=curl(u,v,int((u+1.f)*.5f*cols));
                float r=(.054f+.177f*rnd(id+1))*min(amp,1.5f);
                p+=r*V{sn(id+2)*.411f,.336f*sn(id+3),.61f};
                V axis=norm(V{side*(.463f+.65f*rnd(id+6)),1,.05f});
                V edge=norm(cross(axis,Z));
                s.gem(p,V{.641f,1.213f,.788f}*r,rgb(0xb2e7ff),FOAM,6,4,edge,axis,cross(edge,axis),.241f);
            }
        }
        static V flight(V p,V v,float t){return p+v*t-Y*(4.905f*t*t);}
        void spray(Scene &s,int index)const{
            if(amp<.079f)return;
            for(int j=0;j<719;j++){
                int id=139*j+seed*47;
                float u=sn(id+21);
                float span=.189f+.453f*rnd(id+47);
                float dt=span*frac(rnd(id+4)+age/span);
                const Swell launch=wave(index,age-dt);
                float a=rnd(id+1);
                float radius=(.006f+.063f*sq(rnd(id+11)))*min(1.f,launch.amp)*sin(kPi*dt/span)*(1.f-.567f*ease(.39f,.82f,age));
                if(radius<.001f)continue;
                V p=launch.curl(u,.596f+.362f*rnd(id+12),int((.5f+.5f*u)*55.f));
                V v={side*(.357f+1.821f*rnd(id+6)),1.413f+3.579f*a,2.13f*sn(id+91)};
                V drop=flight(p,v,dt);
                V aim=norm(v-Y*(9.81f*dt));
                V edge=norm(cross(aim,Z));
                if(dot(edge,edge)<.5f)edge=X;
                float size=radius*(.93f+.473f*rnd(id+8));
                V near=drop+aim*size*(1.521f+1.423f*rnd(id)),far=drop-aim*size*1.031f;
                V port=drop+edge*size*.893f,star=drop-edge*size*.961f;
                V ridge=drop+cross(edge,aim)*size*.68f;
                V front=mix(near,port,.43f)+edge*size*.344f;
                V rear=mix(near,star,.46f)-edge*size*.329f;
                const V foam=rgb(0xb3e4ff);
                s.quad(near,front,port,ridge,foam,STEAM);
                s.quad(near,ridge,star,rear,foam,STEAM);
                s.tri(far,ridge,port,foam,STEAM);
                s.tri(far,star,ridge,foam,STEAM);
            }
        }
    };
    // A drop keeps the position of the lip at emission. Even after a
    // rewind it cannot be dragged upward by a later, taller swell.
    static Swell wave(int index,float time){
        float f=first+60.f*time;
        float dive=ease(3582,3587,f),drop=ease(3582,3591,f);
        float curl=ease(3586,3597,f),reach=ease(3596,3616,f);
        float rise=ease(3600,3621,f),light=ease(3608,3623,f);
        float wing=ease(3611,3634,f);
        float burst=expf(-sq((f-3596.7f)*.067f));
        switch(index){
            case 0:return {{-3.88f+.432f*reach,0,.693f},1.04f+drop*.562f+.631f*burst,-1.f,2.74f,time,19};
            case 1:return {{-1.195f+.758f*rise,0,1.43f},.339f+.673f*dive+1.68f*curl-1.59f*rise,1.f,2.31f,time,79};
            case 2:return {{1.462f+1.433f*light,0,1.316f},.351f+2.269f*curl-1.143f*rise,1.f,2.086f,time,131};
            case 3:return {{1.614f+.462f*rise,0,-2.936f},.541f+1.924f*curl-.372f*wing,1.f,2.193f,time,153};
            default:return {{-2.381f-.18f*rise,0,2.331f},.231f+.817f*curl+.379f*rise,-1.f,1.937f,time,177};
        }
    }
    static void headlands(Flight& view,Flight::Mesh& mesh){
        Scene& s=view.actor;
        for(int sign:{-1,1}){
            for(int i=0;i<=65;i++){
                int k=i*379+(sign<0?121:837);
                float depth=i*.656f;
                float width=.851f+.921f*rnd(k+15);
                float x=13.637f+.057f*depth+.417f*sn(k);
                float height=1.514f+.879f*rnd(k+2)
                         +(sign<0?3.091f:2.391f)*expf(-sq(depth*.113f))+.217f*sin(depth*.83f);
                V p={x*sign-.627f,-.677f,-6.183f-depth};
                s.crag(p,{sign*.641f,height+width*.37f,-.316f},X,Z,width,1.632f,sign>0,k);
            }
            view.emit(mesh,sign<0?91:92);
        }
        // A distant cone breaks the flat horizon in the gap between the banks.
        for(int i=0;i<=48;i++){
            int k=i*127+516;
            float u=i/24.f-1.f;
            float height=1.517f+3.181f*expf(-sq(u*3.731f))+.851f*rnd(k+2);
            V p={-.06f+u*22.73f,-.811f,-43.713f+2.31f*sn(k)};
            s.crag(p,{-u*2.361f,height,.379f},X,Z,1.523f,2.34f,true,k);
        }
        view.emit(mesh,92);
    }
    static void pose(int frame,float ratio,Flight& view,Flight::Mesh& mesh){
        const float f=exposure(frame);
        float dive=ease(3582,3587,f),drop=ease(3582,3591,f);
        float curl=ease(3586,3597,f),reach=ease(3596,3616,f);
        float rise=ease(3601,3621,f),light=ease(3608,3623,f);
        float wing=ease(3611,3634,f),wind=ease(3582,3634,f);
        float entryBlur=expf(-sq((f-3584.8f)*.58f));
        float burst=expf(-sq((f-3596.7f)*.067f));
        auto &s=view.actor;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        view.tick=f;view.aspect=ratio;
        V tip={-1.031f+.332f*drop+.729f*reach,1.071f-.689f*dive+1.872f*rise,.129f};
        V jaws={3.127f-.711f*drop-1.986f*reach,1.441f+.809f*reach+.031f*wing,-.323f};
        V line=norm(V{1.f,-.584f+.417f*dive+.153f*rise,.207f-.639f*reach});
        V target={.541f-.467f*reach,1.478f-.341f*dive+.682f*rise+.371f*burst+1.137f*dive*(1.f-rise),0};
        V eye={.71f-1.371f*wind,1.163f-.727f*drop+1.593f*rise,10.934f-1.394f*wind};
        float bank=.037f-.086f*curl+.103f*rise;
        s.camera(eye+randomVec(int(f)+22)*(.063f*entryBlur),target,38.61f+2.47f*burst-2.917f*rise,bank);
        float roll=-.816f+.719f*drop+.416f*rise+.169f*wing;
        float flap=1.824f+2.223f*dive+.621f*reach+1.916f*rise+.677f*wing;
        Glide::feathers(view,mesh,tip,line,1.069f-.161f*rise,flap,roll,.062f+.316f*curl*(1.f-rise),f);
        view.tip=tip;view.fist=jaws;
        view.cues={view.screen(jaws),view.screen(tip),view.screen({0,0,0}),
                   {f,dive,burst,rise},{bank,light,wing,wind}};
    }
    // A fixed release time always yields the same contact line, even
    // when the edit is rendered backwards or as an isolated frame.
    struct Launch {V point;float tick;};
    static std::vector<Launch> intersection(int frame){
        Flight view;
        Flight::Mesh points;
        pose(frame,1902.f/1080,view,points);
        auto &s=view.actor;
        auto world=[&](Q q){
            return s.eye+s.look*q.w+(s.right*q.x*view.aspect+s.up*q.y)/s.view.eye.w;
        };
        float tick=exposure(frame);
        surface(s,(tick-first)/60);
        struct Patch{V a,b,c,n,low,high;};
        std::vector<Patch> field;
        for(size_t i=0;i<s.vertices.size();i+=3){
            V a=s.vertices[i].p,b=s.vertices[i+1].p,c=s.vertices[i+2].p;
            V high=simd_max(a,simd_max(b,c)),low=simd_min(a,simd_min(b,c));
            if(high.z<0||low.z>7.7f||low.x>5.f||high.x< -5.f)continue;
            field.push_back({a,b,c,cross(b-a,c-a),low,high});
        }
        std::vector<Launch> out;
        for(size_t i=0;i<points.size();i+=3){
            if(points[i].drawing.x!=PLUME)continue;
            V p[]={world(points[i].clip),world(points[i+1].clip),world(points[i+2].clip)};
            V high=simd_max(p[0],simd_max(p[1],p[2])),low=simd_min(p[0],simd_min(p[1],p[2]));
            if(low.y>.26f||high.y<-.49f||high.z<0)continue;
            for(auto &tri:field){
                if(simd_any(tri.high<low)||simd_any(tri.low>high))continue;
                for(int j=0;j<3;j++){
                    V a=p[j],b=p[(j+1)%3];
                    float u=dot(tri.n,a-tri.a),v=dot(tri.n,b-tri.a);
                    if(u*v>0||fabsf(u-v)<1.e-9f)continue;
                    V q=mix(a,b,u/(u-v));
                    if(dot(tri.n,cross(tri.b-tri.a,q-tri.a))<0||
                       dot(tri.n,cross(tri.c-tri.b,q-tri.b))<0||
                       dot(tri.n,cross(tri.a-tri.c,q-tri.c))<0)continue;
                    out.push_back({q,tick});
                }
            }
        }
        return out;
    }
    static void wash(Scene &s,float f){
        if(f<exposure(entry))return;
        static const std::vector<Launch> edges[]={intersection(entry),intersection(3587),intersection(3592)};
        for(int layer=0;layer<3;layer++){
            auto &seeds=edges[layer];
            if(seeds.empty())continue;
            for(int i=0;i<813;i++){
                int k=871*i+layer*991;
                auto& start=seeds[size_t(rnd(k+17)*seeds.size())%seeds.size()];
                float life=.173f+.193f*rnd(k+3);
                float age=(f-start.tick)/60;
                if(age<=0||age>=life)continue;
                float side=sn(k+5),speed=1.619f+5.947f*rnd(k+2);
                V velocity={1.477f+3.171f*side,speed,3.077f*sn(k+71)};
                V p=Swell::flight(start.point,velocity,age);
                float r=(.011f+.061f*sq(rnd(k+7)))*sin(kPi*age/life);
                V dir=norm(velocity-Y*(9.81f*age)),axis=norm(cross(dir,Z));
                V base=p-dir*r*1.733f;
                s.tri(base-axis*r,base+axis*r,p+dir*r*2.393f,rgb(0xd6f7ff),STEAM);
                s.tri(base+axis*r*.93f,p+dir*r*1.437f,base+cross(dir,axis)*r,rgb(0xd6f7ff),STEAM);
            }
        }
    }
    static void build(int frame,float ratio,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        pose(frame,ratio,view,mesh);
        auto &s=view.actor;
        float f=view.tick,time=(f-first)/60.f;
        float reach=ease(3596,3616,f),wind=view.cues.wind.w;
        V attack=norm(V{-1,.041f+.141f*reach,.341f-.14f*wind});
        s.jaws(view.fist,attack,.721f+.222f*reach,.619f+.346f*reach,-.214f+.146f*wind);
        view.emit(mesh,15);
        headlands(view,mesh);
        surface(s,time);
        for(int i=0;i<5;i++){
            Swell current=wave(i,time);
            current.crest(s);
            current.spray(s,i);
        }
        wash(s,f);
        view.emit(mesh,16);
    }
};
