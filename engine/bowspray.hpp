#pragma once
#include "skimming.hpp"

// Track beside the fireball, overtaking the fragments that were ejected
// toward the camera. The horizon and the lip share the same moving lens.
struct Bowspray {
    static constexpr int first=3848,stop=3971;
    enum Material {SHARD=98, WATER, CURL, DROPS, REEF};
    static float exposure(int frame){
        float local=frame-first;
        float hold=floorf(local/5.f)*5.f;
        float phase=local-hold;
        if(frame>=3968)return 3963.947f+1.147f*phase;
        if(frame==3877)return 3874.573f;
        if(frame==3927||frame==3957)return first+hold+1.354f;
        if(frame>=3893)return first+hold+(phase==0?0.f:(frame<3927?.873f:.671f)+.034f*phase);
        return first+hold+(phase==0?0.f:phase<4?.147f+.049f*phase:.347f);
    }
    struct Plate{
        V start,velocity,axis;
        float speed,radius,drag;
        int seed;
        V center(float t)const{
            V fall=-Y*(9.81f/drag);
            return start+(velocity-fall)*((1.f-expf(-drag*t))/drag)+fall*t;
        }
        V point(float t,int corner,int side)const{
            int j=corner%6;
            float a=tau*(j*.1666667f+.034f*sn(seed+j+2));
            float r=radius*(.837f+.272f*sn(seed+j));
            V local={r*cos(a)*(1.76f+.71f*rnd(seed+3)),r*sin(a)*.784f,r*.13f*sn(j+seed)+side*r*.16f};
            return center(t)+turn(local,axis,speed*t+1.21f*sn(263+seed));
        }
        void draw(Scene& s,float t)const{
            V c=center(t);
            if(c.z>s.eye.z+3.f*radius||c.y<-.97f||c.x< -11.f||c.x>13.f)return;
            float a=speed*t+1.21f*sn(263+seed);
            V n=turn(Z,axis,a);
            V top=c+n*radius*.37f,base=c-n*radius*.27f;
            for(int j=0;j<6;j++){
                V p=point(t,j,1),q=point(t,j+1,1),b=point(t,j,-1),d=point(t,j+1,-1);
                s.tri(p,q,top,rgb(white),LAVA);
                s.tri(b,base,d,rgb(white),LAVA);
                s.quad(p,b,d,q,rgb(white),EMBER);
                s.streak(p+n*.004f,q+n*.004f,.029f*radius,rgb(white),LIGHT);
                if(j%2==0)s.streak(mix(p,top,.053f),mix(top,p,.134f),.013f*radius,rgb(white),LIGHT);
            }
        }
    };
    static Plate spall(int j){
        int k=j*241+197;
        float a=j*2.399f;
        V origin={.571f+2.911f*sn(k),4.273f+2.14f*sn(k+31),.417f+1.764f*sn(k+15)};
        V v=V{1.453f*cos(a)-.41f,.871f*sin(a)+.31f,1.076f+.931f*rnd(k+8)}*(6.2f+4.19f*rnd(k+3));
        return {origin,v,norm(randomVec(k+93)),sn(k+1)*8.79f,
                (.037f+.416f*powf(rnd(k+4),1.856f))*(j==19||j==35||j==29?1.711f:1.f),.391f+.732f*rnd(k+71),k};
    }
    struct Breaker {
        int bank;
        float time;
        float height()const{
            if(bank==0)return .097f+.861f*ease(0,.517f,time)+3.593f*ease(.333f,1.096f,time);
            if(bank==1)return .034f+1.836f*ease(.417f,1.278f,time);
            return .066f+1.137f*ease(.08f,.57f,time);
        }
        V point(float u,float v)const{
            float k=bank*17.31f;
            float a=sin(7.71f*u+3.417f*time+k);
            float tooth=.063f*a+.043f*sin(17.17f*u-5.91f*time+k)+.025f*sin(31.61f*u+3.79f*time);
            float taper=1.f-ease(.581f,1.f,fabsf(u));
            float h=height()*(.881f-.419f*sq(u)+tooth*v)*taper;
            float carry=ease(.32f,1.08f,time);
            V base=bank==0?V{-3.326f+.071f*carry,0,1.91f+2.017f*carry}
                :bank==1?V{3.061f-.616f*carry,0,3.724f+.497f*carry}
                :V{-1.594f-.794f*carry,0,-1.871f};
            float width=bank==0?2.531f:bank==1?2.683f:3.01f;
            float lift=v+.067f*sin(kPi*v)+.057f*v*sin(2.371f*v+4.91f*u+time*3.21f);
            float tilt=bank==0?-.327f:bank==1?.671f:-.31f;
            float x=u*width+tilt*lift*h+v*tooth;
            float z=.311f*a+.783f*sin(1.69f*u+k)+h*(.633f*sq(v)-.189f*v);
            V q=base+V{x,0,z};
            q.y=Skimming::water(q.x,q.z,time).y*(1-v)+h*lift-.216f*(1-v);
            return q;
        }
        void crest(Scene& s)const{
            constexpr int n=76;
            V old[n+1]{};
            for(int y=0;y<=19;y++){
                float v=y/19.f;
                V prev=O,back=O;
                for(int j=0;j<=n;j++){
                    float u=2.f*j/n-1;
                    V p=point(u,v),down=old[j];
                    if(j&&y){
                        int mat=v>.877f+.111f*sn(j*91+bank*179)?FOAM:SURFACE;
                        s.quad(prev,p,down,back,rgb(white),mat);
                    }
                    back=down;old[j]=prev=p;
                }
            }
            for(int j=0;j<145;j++){
                int k=bank*733+j*139;
                float u=sn(k);
                float v=.773f+.227f*rnd(k+21);
                V p=point(u,v);
                float radius=(.028f+.093f*rnd(k+1))*min(1.241f,height())*(1-ease(.71f,1.f,fabsf(u)));
                p+=randomVec(k+2)*radius*.49f;
                s.gem(p,V{.836f,1.116f,1.021f}*radius,rgb(white),FOAM,7,4,X,Y,Z,.257f);
            }
        }
        void spray(Scene& s)const{
            int count=bank==0?1137:781;
            for(int j=0;j<count;j++){
                int k=j*759+637*bank;
                float span=.161f+.477f*rnd(k+3),age=span*frac(rnd(k)+time/span);
                Breaker launch={bank,time-age};
                float power=min(1.571f,launch.height());
                float size=(.004f+.051f*sq(rnd(k+14)))*sin(age*kPi/span)*power;
                if(size<.004f)continue;
                float u=sn(k+11);
                V p=launch.point(u,.674f+.316f*rnd(k+51));
                V speed={sn(k+21)*2.617f+(bank==1?1.613f:-1.16f),2.136f+4.93f*rnd(k+7),1.931f+1.67f*sn(k+3)};
                V q=Skimming::Swell::flight(p,speed,age);
                V axis=norm(speed-Y*(9.81f*age)),edge=norm(cross(axis,X));
                s.gem(q,V{.81f,1.611f,.69f}*size,rgb(white),STEAM,4,3,edge,axis,cross(edge,axis),.196f);
            }
        }
    };
    static void build(int frame,float ratio,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=exposure(frame);
        Scene& s=view.actor;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        view.aspect=ratio;view.tick=f;
        float lower=ease(3867,3903,f),push=ease(3896,3931,f),flood=ease(3928,3963,f);
        V eye={1.237f-.974f*lower-.427f*push,3.817f-2.097f*lower-.513f*push,10.918f};
        V aim={.491f-.371f*push,4.29f-2.151f*lower+.516f*push,-.19f};
        float roll=.016f*sin(f*.11f)-.067f*flood;
        s.camera(eye,aim,39.18f-2.231f*push,roll);
        float t=(f-first)/60;
        if(frame<3898){
            for(int i=0;i<47;i++)spall(i).draw(s,t+.137f);
            view.emit(mesh,SHARD);
        }
        float time=(f-3893)/60;
        Breaker left={0,time};
        if(frame>=3893){
            Skimming::surface(s,time);
            view.emit(mesh,WATER);
            for(int side=0;side<3;side++)Breaker{side,time}.crest(s);
            view.emit(mesh,CURL);
            for(int side=0;side<3;side++)Breaker{side,time}.spray(s);
            view.emit(mesh,DROPS);
            for(int i=0;i<32;i++){
                int k=131*i+7;
                V p={-3.37f+.297f*sn(k)-.252f*i,-.411f,-7.213f+.716f*sn(k+31)};
                float h=.937f+.24f*rnd(k+1)+1.79f*expf(-sq((i-12.f)*.731f));
                s.crag(p,Y*h-X*.331f,X,Z,.51f,.69f,false,k);
            }
            for(int i=0;i<7;i++){
                float t=i/6.f;
                V root={-5.229f-.516f*t,1.421f+2.251f*t,-7.07f};
                V line=norm(V{-.273f+.421f*sin(3.27f*i),1.f,.31f*sn(i*31)});
                s.crystal(root,root+line*(.613f+.469f*rnd(i*51)),.177f+.179f*rnd(i*79),t,71*i);
            }
            view.emit(mesh,REEF);
        }
        view.cues={view.screen(left.point(.0f,.97f)),view.screen(left.point(.67f,.99f)),
                   view.screen({0,0,0}),{f,float(frame),push,flood},{lower,roll,time,0}};
    }
};
