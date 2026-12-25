#pragma once
#include "math.hpp"
#include "viseme.hpp"
#include "viseme_op.hpp"

// Every frame is a pure function of its number. Coordinates are in metres,
// +Y is up. Screen right is +X from the neutral camera on +Z.
struct View {
    Q eye, right, up, forward; // vertical focal length, aspect, seconds, shutter
    Q cold, hot;              // xyz of each interactive light, w for intensity
    Q fx;                     // speed, signed impact, white flare, field of destruction
    Q middle,guardL,guardR;
    Q weather;                // ice cover, basalt, red storm light, surface scale
    Q exposure;               // shutter smear, impact white coverage, tint, fade
    Q cage;                   // center and radius of an icy shell
    Q trim;                   // odds ratios in stops, luma contrast
    Q light;                  // exposure and chroma key
    Q lens;                   // vanishing point XY, vortex, under water
    Q printGrade;             // final colour bias and contrast
};
enum Mat {CLOTH, ICE, LAVA, LIGHT, IRON, STONE, FROST, ASH, STEAM, EMBER, GLASS, SKIN, HAIR, FABRIC, PEN, HIDE, EYE, FLAME, SHELF, SURFACE, WAVE, FOAM, BASALT, UNDERSIDE, PLUME, CHAR, BARREL, MEMBRANE};
struct Vertex {V p,n;Q pigment;};
constexpr unsigned navy=0x13223d, ink=0x0b1020, white=0xf1fbff, aqua=0x56e6ff,
    blue=0x179bea, gold=0xffbb58, red=0xfb3722, coal=0x281a2b;
struct Scene {
    std::vector<Vertex> vertices;
    View view{};
    V eye,right,up,look;
    float t=0,aspect=1.76f;
    bool clay=false;
    int performanceFrame=-1;
    size_t translucentStart=SIZE_MAX;
    void camera(V at,V target,float degrees,float roll=0){
        eye=at;
        look=norm(target-at);
        right=turn(norm(cross(look,Y)),look,roll);
        up=norm(cross(right,look));
        view.eye=vec(at,1.f/tanf(degrees*kPi/360));
        view.forward=vec(look,0);
        view.right=vec(right,aspect);
        view.up=vec(up,t);
    }
    void begin(int frame,int fps,int w,int h,bool matte){
        t=float(frame)/fps;aspect=float(w)/h;clay=matte;
        performanceFrame=performancePass()&&fps==60?frame:-1; // sound lives on the master clock
        translucentStart=SIZE_MAX;veils.clear();poses[0]={};poses[1]={};vertices.clear();view={};view.trim.w=1;view.forward.w=0;
        view.cold=vec(V{-3,1,0},1);view.hot=vec(V{3,1,0},1);
        camera({0,1,6},{0,1,0},39);
        view.fx.w=ease(0,46,t);
    }
    void tri(V a,V b,V c,V color,int mat=CLOTH,V n=O){
        if(dot(n,n)<.01f)n=norm(cross(b-a,c-a));
        Q k=vec(color,float(mat));
        vertices.push_back({a,n,k});vertices.push_back({b,n,k});vertices.push_back({c,n,k});
    }
    void quad(V a,V b,V c,V d,V color,int mat=CLOTH){
        tri(a,b,c,color,mat);tri(a,c,d,color,mat);
    }
    // A ring loft with optional slant, taper and axial twist.
    void tube(V a,V b,float ra,float rb,V col,int mat=CLOTH,int count=7,float ratio=1,V ref=Z,float twist=0){
        V axis=norm(b-a);
        if(len(axis)<.5f)return;
        if(fabs(dot(axis,ref))>.98f)ref=fabs(axis.y)<.8f?Y:X;
        V side=norm(cross(axis,ref)),face=cross(side,axis);
        auto rim=[&](float theta){return side*cos(theta)+face*(ratio*sin(theta));};
        V last=a+side*ra,other=b+rim(twist)*rb;
        for(int j=1;j<=count;j++){
            float theta=tau*j/count;
            V p=a+rim(theta)*ra,q=b+rim(theta+twist)*rb;
            if(ra>.00001f){tri(last,other,p,col,mat);tri(a,last,p,col,mat);}
            if(rb>.00001f){tri(q,p,other,col,mat);tri(b,q,other,col,mat);}
            last=p;other=q;
        }
    }
    void gem(V p,V r,V col,int mat=CLOTH,int count=8,int rows=5,V x=X,V y=Y,V z=Z,float jag=0){
        V prev[40]{};count=min(count,39);
        for(int i=0;i<=rows;i++){
            float a=kPi*(float(i)/rows-.5f);
            V last{},first=prev[0],old{};
            for(int k=0;k<=count;k++){
                int j=k%count;float b=tau*j/count+.32f*i;
                V v=x*(r.x*cos(a)*cos(b))+z*(r.z*cos(a)*sin(b))+y*(r.y*sin(a));
                V q=p+v*(1+jag*sn(307*i+j));
                V down=k==count?first:prev[j];
                if(k&&i){
                    if(i>1)tri(last,old,down,col,mat);
                    if(i<rows)tri(last,down,q,col,mat);
                }
                if(k<count)prev[j]=q;
                last=q;old=down;
            }
        }
    }
    void slash(V a,V b,float w,V c,int m=LIGHT,float taper=.65f){
        V v=norm(cross(b-a,look))*w;
        V mid=mix(a,b,taper);
        quad(a,mid+v,b,mid-v,c,m);
    }
    void streak(V a,V b,float radius,V color,int m=LIGHT){
        V v=norm(cross(b-a,look))*radius;
        quad(a-v,a+v,b+v,b-v,color,m);
    }
    void arc(V p,V x,V y,float radius,float width,V c,int mat=LIGHT,float start=0,float span=tau,int n=50){
        V a,b;
        for(int i=0;i<=n;i++){
            float f=float(i)/n,q=start+span*f;
            V dir=x*cos(q)+y*sin(q);
            V next=p+dir*radius;
            V outer=next+dir*(width*(span<tau-.01f?sinf(kPi*f):1));
            if(i)quad(a,b,outer,next,c,mat);
            a=next;b=outer;
        }
    }
    #include "drawing.hpp"
    #include "atmosphere.hpp"
    #include "water.hpp"
    #include "elements.hpp"
    #include "eruption.hpp"
    #include "geology.hpp"
    #include "cast.hpp"
    #include "spirits.hpp"
    #include "choreography.hpp"
    #include "clash.hpp"
    void paint(const Shot& cut,int frame,int fps);
};
