#pragma once
#include "camera.hpp"
enum Mat : unsigned {
    Pale=1, Iron, Rust, Stripe, Glass, Cement, Chain, Brass, Soot, Lamp, Slats, Zinc, Red,
    Alpine, Salt, Fire, Teal, Basalt, Glacier, Magma, Waterfall, Rime, VaporTrail, Foam, Cellar, Tile, Coal, Crystal, Spray, Crack, Sign, Cedar, Silver,
    Stain, Dry, Sunken, Spear, Decking, ChainHot, Rivet, Gold, Core, Calder, Cable, Amber, Port, Compass
};
struct Mesh {
    std::vector<Vertex> vertices;
    std::vector<unsigned> faces;
    size_t checkpoint() const {return vertices.size();}
    void warp(size_t at,F3 pivot,F3 axis,float angle,F3 add=zero){
        for (size_t k=at;k<vertices.size();k++) {
            Vertex &v=vertices[k];
            F3 p=pivot+turn(F3{v.x,v.y,v.z}-pivot,axis,angle)+add;
            F3 n=turn(F3{v.nx,v.ny,v.nz},axis,angle);
            v.x=p.x;v.y=p.y;v.z=p.z;v.nx=n.x;v.ny=n.y;v.nz=n.z;
        }
    }
    unsigned point(F3 p,F3 n,unsigned kind,float tint=1){
        unsigned k=vertices.size();
        vertices.push_back({p.x,p.y,p.z,kind,n.x,n.y,n.z,tint});
        return k;
    }
    void tri(unsigned a,unsigned b,unsigned c){
        faces.push_back(a);faces.push_back(b);faces.push_back(c);
    }
    void tri(F3 a,F3 b,F3 c,unsigned k,float tint=1){
        F3 n=unit(cross(b-a,c-a));
        unsigned j=point(a,n,k,tint);
        point(b,n,k,tint);point(c,n,k,tint);
        tri(j,j+1,j+2);
    }
    void quad(unsigned a,unsigned b,unsigned c,unsigned d){
        tri(a,b,c);tri(a,c,d);
    }
    void quad(F3 a,F3 b,F3 c,F3 d,unsigned kind,float tint=1){
        F3 n=unit(cross(b-a,d-a));
        unsigned i=point(a,n,kind,tint);
        point(b,n,kind,tint);point(c,n,kind,tint);point(d,n,kind,tint);
        quad(i,i+1,i+2,i+3);
    }
    void pane(F3 p,F3 u,F3 v,unsigned kind,float tint=1){
        quad(p-u-v,p+u-v,p+u+v,p-u+v,kind,tint);
    }
    void brick(F3 p,F3 u,F3 v,F3 z,unsigned kind,float tint=1){
        pane(p+u,v,z,kind,tint);pane(p-u,z,v,kind,tint);
        pane(p+v,z,u,kind,tint);pane(p-v,u,z,kind,tint);
        pane(p+z,u,v,kind,tint);pane(p-z,v,u,kind,tint);
    }
    // Arguments to box are full widths in each local axis.
    void box(F3 p,F3 size,unsigned kind,float tint=1,float yaw=0){
        F3 u=compass(yaw),w=cross(u,yAxis);
        brick(p,u*(size.x*.5f),yAxis*(size.y*.5f),w*(size.z*.5f),kind,tint);
    }
    void beam(F3 a,F3 b,float width,float thick,unsigned kind,float tint=1){
        F3 u=unit(b-a),w=unit(cross(u,fabsf(u.y)>.98f?zAxis:yAxis)),v=cross(w,u);
        brick((a+b)*.5f,(b-a)*.5f,v*(thick*.5f),w*(width*.5f),kind,tint);
    }
    void sweep(F3 a,F3 b,float ra,float rb,unsigned kind,int seg=16,float tint=1,bool caps=true,float phase=0){
        float L=len(b-a);
        if(L<.00001f)return;
        F3 z=(b-a)/L,u=unit(cross(fabsf(z.y)>.925f?zAxis:yAxis,z)),v=cross(z,u);
        unsigned start=vertices.size();
        for(int i=0;i<seg;++i){
            float ang=twopi*i/seg+phase;
            F3 p=u*cosf(ang)+v*sinf(ang),n=unit(p+z*((ra-rb)/L));
            point(a+p*ra,n,kind,tint);point(b+p*rb,n,kind,tint);
        }
        for (int i=0;i<seg;i++) {
            unsigned j=start+i*2,h=start+((i+1)%seg)*2;
            quad(j,h,h+1,j+1);
        }
        if(caps){
            for (int side=0;side<2;side++){
                F3 c=side?b:a,n=side?z:-z;
                float radius=side?rb:ra;
                if(radius<.00001f)continue;
                unsigned ix=vertices.size();
                for (int i=0;i<seg;i++) {
                    float ang=phase+(side?1:-1)*twopi*i/seg;
                    point(c+radius*(u*cosf(ang)+v*sinf(ang)),n,kind,tint);
                    if(i>=2)tri(ix,ix+i-1,ix+i);
                }
            }
        }
    }
    void tube(F3 a,F3 b,float radius,unsigned kind,int seg=12,float tint=1,bool caps=true) {
        sweep(a,b,radius,radius,kind,seg,tint,caps);
    }
    void cyl(F3 c,float from,float to,float radius,unsigned kind,int seg=32,float tint=1,bool caps=true) {
        tube(c+yAxis*from,c+yAxis*to,radius,kind,seg,tint,caps);
    }
    void pipe(const std::vector<F3> &pts,float radius,unsigned kind,int seg=10,float tint=1,bool close=false) {
        size_t count=pts.size();
        if(count<2)return;
        unsigned st=vertices.size();
        F3 prev=unit(pts[1]-pts[0]);
        F3 u=unit(cross(prev,fabsf(prev.y)>.91?zAxis:yAxis));
        for (unsigned i=0;i<count;i++){
            F3 dir;
            if(i==0 && !close)dir=prev;
            else if(i==count-1 && !close)dir=unit(pts[count-1]-pts[count-2]);
            else dir=unit(pts[(i+1)%count]-pts[(i+count-1)%count]);
            F3 v=unit(cross(dir,u));u=unit(cross(v,dir));
            for(int j=0;j<seg;++j){
                float a=twopi*j/seg;
                F3 n=u*cosf(a)+v*sinf(a);
                point(pts[i]+n*radius,n,kind,tint);
                if(i+1<count||close){
                    unsigned a0=st+i*seg,b0=st+((i+1)%count)*seg;
                    int k=(j+1)%seg;quad(a0+j,a0+k,b0+k,b0+j);
                }
            }
        }
    }
    void ring(F3 c,F3 u,F3 z,float radius,float width,unsigned kind,int seg=24,int sides=6,float tint=1){
        std::vector<F3> curve;
        for(int j=0;j<seg;j++) curve.push_back(c+radius*(u*cosf(twopi*j/seg)+z*sinf(twopi*j/seg)));
        pipe(curve,width,kind,sides,tint,true);
    }
    void torus(F3 c,float radius,float width,unsigned kind,int seg=24,int sides=6,float tint=1){
        ring(c,xAxis,zAxis,radius,width,kind,seg,sides,tint);
    }
    void ball(F3 p,F3 size,unsigned kind,int steps=7,int seg=16,float tint=1,float start=-.5*piF,float end=.5*piF){
        unsigned first=vertices.size();
        for (int j=0;j<=steps;j++){
            float b=blend(start,end,float(j)/steps);
            for(int i=0;i<seg;i++){
                F3 dir=compass(twopi*i/seg)*cosf(b)+yAxis*sinf(b);
                point(p+size*dir,unit(dir/size),kind,tint);
                if(j){
                    unsigned a=first+j*seg+i,c=first+j*seg+(i+1)%seg;
                    quad(a,c,c-seg,a-seg);
                }
            }
        }
    }
    void rock(F3 p,F3 size,unsigned kind,int seed,float tint=1,int steps=3,int seg=7){
        unsigned first=vertices.size();
        for (int j=0;j<=steps;j++){
            float b=blend(-piF*.5f,piF*.5f,float(j)/steps);
            for(int i=0;i<seg;i++){
                float a=twopi*i/seg+fs(j*11+seed)*.49f;
                F3 dir=compass(a)*cosf(b)+yAxis*sinf(b);
                float dist=1.f+fs(seed*173+i*19+j*331)*.207f*(j==0||j==steps?0:1);
                point(p+dir*size*dist,unit(dir/size),kind,tint);
                if(j){
                    unsigned a=first+j*seg+i,c=first+j*seg+(i+1)%seg;
                    quad(a,c,c-seg,a-seg);
                }
            }
        }
    }
    void wire(F3 a,F3 b,float sag,float rad,unsigned kind,int seg=22){
        std::vector<F3> pts;
        for(int j=0;j<=seg;j++){
            float u=j/float(seg);
            pts.push_back(blend(a,b,u)-yAxis*sag*(4*u*(1-u)));
        }
        pipe(pts,rad,kind,5);
    }
};
