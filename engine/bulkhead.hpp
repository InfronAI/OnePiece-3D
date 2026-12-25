#pragma once
#include "flight.hpp"

// A face of interlocking wedges, centred on the leading knuckle. Rings
// share their vertices until the crack reaches them. The front surface is
// planar in the contact patch, then sweeps back into the glacier.
struct Bulkhead {
    enum Kind {WALL=121, SHELL, CRATER};
    static constexpr int impact=162,release=177,rings=5,sectors=19;
    static constexpr V centre={-1.607f,1.579f,.076f};
    static V point(int i,int j,int layer){
        if(i==0)return centre-X*(layer*.567f);
        int index=(j+sectors)%sectors;
        int k=3389+index*137+i*743;
        float r=.286f*i+.063f*sn(k);
        float a=tau*(index+.227f*sn(k+1)+.211f*i)/sectors;
        float depth=.149f*sq(r)*ease(.36f,1.5f,r)+.738f*sq(max(0.f,r*cos(a)-.16f));
        if(i==1)depth=0;
        float back=layer*(.517f+.114f*sn(k+2));
        return centre+V{-depth-back,1.147f*r*sin(a),r*cos(a)};
    }
    struct Wedge {
        V p[8];
        V mid,velocity,axis;
        float at,rate;
        V frame(float f,int k)const{
            if(f<=at)return p[k];
            float t=(f-at)/60.f;
            float bend=rate*t*ease(0.f,.123f,t);
            return mid+velocity*t-Y*(4.905f*sq(t))+turn(p[k]-mid,axis,bend);
        }
    };
    static Wedge stone(int i,int j){
        Wedge w{};
        for(int k=0;k<8;k++){
            w.p[k]=point(i+(k%4==1||k%4==2),j+(k%4>=2),k/4);
            w.mid+=w.p[k]*.125f;
        }
        int k=317*i+j*139+1577;
        float r=lengthFromCore(w.mid);
        V out=norm(V{0,w.mid.y-centre.y,w.mid.z-centre.z});
        w.at=176.67f+3.61f*sq(r)+1.413f*rnd(k);
        if(i==0&&j==0)w.at=176.72f;
        w.velocity=out*(1.671f+.93f*rnd(k+1))+Y*(1.827f+1.237f*rnd(k+2))
             +Z*(.873f*sn(k+6))+X*(.174f+.396f*rnd(k+4));
        if(w.mid.z>.43f)w.velocity=V{-.611f-1.971f*rnd(k+8),1.71f+3.f*rnd(k+5),.44f*rnd(k+9)};
        w.axis=norm(randomVec(756+k));
        w.rate=sn(k+3)*12.73f;
        return w;
    }
    static float lengthFromCore(V p){return len(V{0,p.y-centre.y,p.z-centre.z});}
    static void put(Flight& view,Flight::Mesh& mesh,int frame){
        Scene& s=view.actor;
        float f=frame;
        for(int i=0;i<rings;i++)for(int j=0;j<sectors;j++){
            auto w=stone(i,j);
            bool split=f>w.at;
            int mat=split?FROST:ICE;
            auto face=[&](int a,int b,int c,int surface){
                V p=w.frame(f,a),q=w.frame(f,b),r=w.frame(f,c);
                V n=norm(cross(q-p,r-p));
                // Store rest coordinates alongside normals. Even on a
                // spinning shard the specular fissures stay on its facet.
                s.vertices.push_back({p,n,vec(w.p[a],float(surface))});
                s.vertices.push_back({q,n,vec(w.p[b],float(surface))});
                s.vertices.push_back({r,n,vec(w.p[c],float(surface))});
            };
            face(0,1,2,mat);face(6,5,4,mat);
            if(i){face(2,3,0,mat);face(4,7,6,mat);}
            for(int a=0;a<(i?4:3);a++){
                int b=(a+1)%4;
                face(a,b,b+4,SHELF);face(a,b+4,a+4,SHELF);
            }
            size_t start=mesh.size();
            view.emit(mesh,2);
            int tag=split?SHELL:WALL;
            for(size_t k=start;k<mesh.size();k++){
                mesh[k].drawing.y=tag;
                mesh[k].impulse.w=f-w.at;
            }
        }
        if(frame<release)return;
        V p=centre-X*.699f;
        float r=ease(176.f,185.f,f);
        s.gem(p,V{.296f,1.021f,.86f}*r,O,LAVA,27,16,X,Y,Z,.13f);
        for(int j=0;j<16;j++){
            int k=j*347+331;
            float a=tau*rnd(k);
            V delta=V{0,.751f*sin(a),.687f*cos(a)};
            s.loftRock(p+delta+X*.116f,X,Y,Z,r*(.133f+.197f*rnd(k+1)));
        }
        view.emit(mesh,CRATER);
    }
    // Broken fins on the seaward side shield the platform from the blast.
    // Their tips lag the central slab so the silhouette never rises as a box.
    static void buttress(Scene& s,float rise,float burst){
        for(int j=0;j<14;j++){
            int k=67*j+14;
            float u=j/13.f;
            float lift=ease(.071f+.064f*sn(k),.981f+.11f*rnd(k+1),rise);
            float h=.193f+.316f*rnd(k+6)+lift*(2.816f-1.13f*u+.471f*sn(k+2));
            float delta=-.474f+.691f*u+.193f*sn(k+3);
            float x=-3.031f+2.669f*u;
            float z=2.297f+.107f*sn(k+5)+.271f*sin(kPi*u);
            V root={x,-.38f,z};
            V tip={.127f+delta*lift,h,.372f*lift+.216f*sn(k+4)};
            s.crag(root,tip,X,Z,.219f+.172f*rnd(k+11),.366f,false,k);
        }
        if(burst<=.0001f)return;
        for(int j=0;j<17;j++){
            int k=39*j+17;
            float a=(j+.13f*sn(k))*tau/17.f;
            float r=1.f+.189f*sn(k+1);
            V d=V{cos(a),1.071f*sin(a),sn(k+8)*.214f};
            V q=V{-1.458f,1.71f,.874f}+burst*(V{0,0,1.576f}+d*r);
            V axis=norm(d+V{-.104f,.236f,.374f});
            float width=(.063f+.113f*rnd(k+3))*burst;
            V u=norm(cross(Z,axis)),v=cross(axis,u);
            s.crag(q-axis*burst*.133f,axis*burst*(.261f+.573f*rnd(k+5)),
                   u,v,width,width*1.56f,false,k+481);
        }
        for(int j=0;j<19;j++){
            int k=291*j+374;
            float a=rnd(k)*tau;
            float r=.81f+.412f*rnd(k+1);
            V rim=V{-.346f,-.037f,2.179f}+V{-.766f+.71f*cos(a),1.812f+1.147f*sin(a),.26f*sn(k+2)}*burst;
            V d={cos(a)-.27f,sin(a)+.21f,.313f+.16f*sn(k+3)};
            float w=(.13f+.253f*rnd(k+6))*burst;
            s.crag(rim-d*(.617f*r*burst),d*(.723f*r*burst),X,Z,w,w*1.16f,false,k+5);
        }
    }
    static void seat(Scene& s,float age,float aim){
        if(age<8||age>30)return;
        float left=1.e6f;
        for(const auto& v:s.vertices)if(int(v.pigment.w)==LAVA)left=min(left,v.p.x);
        float shift=(centre.x+aim-left)*ease(8.f,12.f,age)*ease(30.f,26.f,age);
        for(auto& v:s.vertices)v.p+=X*shift;
    }
};
