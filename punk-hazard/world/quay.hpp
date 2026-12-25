#pragma once
#include "refinery.hpp"
inline void dockside(Mesh &m,F3 p,float size=1,int detailed=0,int seed=1){
    auto post=[&](float a,float b,float r,int mat,int seg=26){
        m.cyl(p,a*size,b*size,r*size,mat,detailed?seg:11);
    };
    post(-.04,.101,.52,Rust);
    post(.099,.124,.474f,Iron);
    m.sweep(p+yAxis*.122f*size,p+yAxis*.63f*size,.342f*size,.302f*size,Chain,detailed?44:12);
    post(.609,.729,.465f,Iron,42);
    post(.72,.761,.433f,Chain,44);
    if(!detailed)return;
    m.torus(p+yAxis*.64f*size,.449f*size,.024f*size,Salt,47,8);
    m.torus(p+yAxis*.727f*size,.437f*size,.021f*size,Chain,47,8);
    m.torus(p+yAxis*.132f*size,.351f*size,.013f*size,Rust,47,7);
    m.torus(p+yAxis*.094f*size,.509f*size,.013f*size,Chain,47,7);
    m.cyl(p,.757*size,.767*size,.387f*size,Chain,44,.862f);
    for(int i=0;i<10;i++) {
        F3 c=p+compass(twopi*(i+.11)/10)*.419f*size;
        m.cyl(c,.119f*size,.136f*size,.055f*size,Iron,13,.92);
        m.cyl(c,.134f*size,.191f*size,.047f*size,Rivet,6,1.f+fs(seed+i)*.19f);
        m.cyl(c,.192f*size,.207f*size,.031f*size,Chain,12);
    }
}
inline void lightPost(Mesh &m,F3 pos,float yaw,int type=0){
    F3 a=compass(yaw),b=cross(a,yAxis);
    float h=type?10.4:14;
    m.cyl(pos,0,.83,.49,Cement,12);
    m.sweep(pos+yAxis*.83,pos+yAxis*h,.22,.113f,Zinc,10);
    m.cyl(pos,1.4,2.4,.254,Rust,12);
    F3 L=pos+yAxis*h;
    m.tube(L,L+1.59f*a,.082,Zinc,6);
    m.tube(L-1.04f*yAxis,L+1.07f*a,.061f,Zinc,6);
    F3 s=L+1.52f*a;
    m.brick(s,a*.582f,yAxis*.144f,b*.412f,Iron);
    m.brick(s-yAxis*.19f,a*.433f,yAxis*.071f,b*.277f,Lamp,.61f);
}
inline void crane(Mesh &m,F3 p,float direction,int seed){
    F3 a=compass(direction),b=cross(a,yAxis);
    F3 base=p+yAxis*25.f,peak=base+yAxis*43.f;
    for(int s:{-1,1})for(int k:{-1,1}){
        F3 from=p+s*11.f*a+k*13.f*b;
        F3 to=base+s*7.f*a+k*6.f*b;
        m.beam(from-yAxis*14,to,4.7,4.7,Cement);
        m.beam(from,base-6.f*s*a+k*6.f*b,1.73,1.73,Rust);
        m.box(from,F3{7,3,7},Iron);
    }
    m.brick(base,a*10.f,yAxis*3.2f,b*11.f,Iron);
    m.cyl(base,3,9,10.53f,Rust,22);
    m.brick(base+yAxis*11.f-a*8.f,a*20.f,yAxis*2.6f,b*8.f,Stripe);
    m.brick(base+yAxis*18.8f-a*13.f,a*9.5f,yAxis*6.f,b*7.67f,Slats);
    m.brick(base+yAxis*17.f+a*5.f+b*7.f,a*5.f,yAxis*5.f,b*4.4f,Salt);
    m.brick(base+yAxis*19.4f+a*5.f+b*7.1f,a*5.14f,yAxis*2.37f,b*4.47f,Glass);
    F3 root=base+yAxis*11+a*9,end=root+a*74.f+yAxis*(36.f+28.f*fr(seed));
    for(int s:{-1,1}) {
        m.beam(peak+b*s*3.f,base+yAxis*7.f+b*s*6.f-a*16.f,1.98f,1.9f,Rust);
        m.beam(peak+b*s*3.f,base+yAxis*9.f+b*s*6.f,1.78f,1.7f,Red);
        for(int up:{1,-1}){
            F3 shift=3.f*s*b+up*3.f*yAxis;
            m.beam(root+shift,end+shift,1.52f,1.59f,Stripe);
            for(int j=0;j<13;j++){
                F3 pt=blend(root,end,j/13.f);
                F3 next=blend(root,end,(j+1)/13.f);
                m.beam(pt+shift,next+shift-up*6.f*yAxis,.72,.72,Rust);
                m.beam(pt+shift,pt+shift-6.f*s*b,.78,.78,Stripe);
            }
        }
        m.wire(end+s*3*b+3*yAxis,peak+s*3*b,1.47,.25f,Iron);
        m.wire(base-a*23.f+yAxis*13.f,peak+s*3*b,.48f,.31f,Iron);
        m.tube(end+s*.94f*b+yAxis*3.f,end+s*.94f*b-yAxis*37.f,.169f,Cable,6);
    }
    m.box(end-yAxis*38.f,F3{3,3,3},Brass);
    m.ring(end-yAxis*42,a,yAxis,2.44f,.63f,Iron);
    m.tube(peak+3*b,peak-3*b,.48,Iron);
    m.ball(end+3.47f*yAxis,F3{.69,.96,.69},Lamp,4,8);
}
inline void quayWall(Mesh &m,float t){
    for (int j=0;j<9;j++){
        size_t mark=m.checkpoint();
        F3 center={-371.f+57.f*j,0.f,826.f};
        float h=(j>=7?27.6f:20.f);
        m.box(center+yAxis*(h-13.f),F3{56.8f,26,56.f},Cement);
        m.box(center+yAxis*h,F3{56.74f,1.65,58.6f},Salt);
        for(int k=-1;k<=1;k++){
            F3 u=center+zAxis*28.1f+xAxis*float(k*18);
            m.box(u+10*yAxis,F3{2.91f,32.f,2.53f},Iron,.71);
            m.cyl(u,h-2,h+2.f,2.3f,Rust,9);
            m.cyl(u,h+2.f,h+2.75f,2.53f,Iron,9);
        }
        if(j%2==0){
            m.box(center+zAxis*28.1f+yAxis*11.f,F3{13.6,19,1.21},Slats);
            for(int k=-1;k<=1;k++){
                m.cyl(center+zAxis*29.f+xAxis*(4.f*k),-1,h,1.3f,Rust,9);
            }
        }
        lightPost(m,center+yAxis*h+15*zAxis,piF*.43);
        if(j==1||j==6)crane(m,center+h*yAxis,j==1?1.04:2.56,667+j);
        // Settling apron slabs drop into the breach before the tidal bore.
        if (j>=4 && j<=7){
            float after=max(0.f,t-(27.68f+.174f*abs(j-6)+.065f*fr(3782+j)));
            float settle=ease(0.f,1.57f,after);
            float tilt=j==4?-.61f:j==5?-1.38f:j==6?1.08f:.54f;
            float depth=j==4?19.f:j==5?66.4f:j==6?91.7f:23.6f;
            F3 down=F3{.14f*fs(j*36+9),-1.f,.13f}*depth*settle;
            m.warp(mark,center,unit(zAxis+xAxis*fs(j*16+63)*.375f),tilt*settle,down);
        }
    }
}
inline void quay(Mesh &m){
    // Stone breakwaters lead the eye to the two extremities of the island.
    for(int sign:{-1,1}) {
        int width=sign==1?17:13;
        for(int j=0;j<width;j++){
            float a=piF*.5f-sign*(.179f+j*.067f);
            F3 p={1232.f*cosf(a),0.f,1007.f*sinf(a)};
            if ((sign==-1&&j<2)||j==11)continue;
            F3 u=unit(F3{1232.f*sinf(a),0,-1007.f*cosf(a)}),z=cross(u,yAxis);
            float h=25.7f+fs(500+j)*2.8f;
            m.brick(p+yAxis*(h-16),u*39,yAxis*16.f,z*12.f,Cement);
            m.brick(p+yAxis*h,u*39.04f,yAxis*1.1f,z*13.43f,Salt);
            m.brick(p+yAxis*(h-6.2f),u*39.f,yAxis*1.52f,z*12.26f,Iron);
            for(int k=0;k<4;k++){
                F3 edge=p+z*12.f+u*(-31.f+k*18.62f);
                m.brick(edge+yAxis*(h-16),u*2.16f,yAxis*16.35f,z*1.72f,Iron,.53);
                m.cyl(edge,h-3,h+2,1.37f,Stripe,9);
            }
            if(j%2==0)lightPost(m,p+h*yAxis,piF*.5f,1);
        }
    }
    // Fingers of the old shipping berth.
    for(int j=0;j<28;j++){
        F3 p=pier+F3{-9,-1.f,-(float)j*11.5f+4.76f};
        if(j==0)p.z=1135.f;
        m.box(p,F3{26.f,2.f,11.46f},Decking,.95f+fs(30+j)*.06f);
        m.box(p-yAxis*1.62f,F3{26.72f,1.52f,3.72f},Cement);
        if(j%2==0){
            for(int k:{-1,1}){
                F3 u=p+xAxis*10.92f*k;
                m.cyl(u,-18,-1.87f,1.11f,Iron,12);
                m.cyl(u,-5.66f,-5.13f,1.18f,Rust,12);
                m.cyl(u,-2.84f,-1.59f,1.28f,Zinc,12);
                if(j>2)dockside(m,u+yAxis*1.0f,1.01f,0);
            }
        }
        if(j%5==4){
            F3 L=p-11.9f*xAxis+yAxis;
            lightPost(m,L,.65f,1);
            if(j>5)m.wire(L+yAxis*9.21f,L+yAxis*9.21f+zAxis*57.5f,1.75f,.056f,Iron);
        }
    }
    m.box(pier+F3{-9,-1,-5.68f},F3{26,2,11.31},Decking);
    m.box(pier+F3{-9,-.08f,10.61f},F3{26,.37f,.43f},Iron);
    dockside(m,pier,1.13f,1,9);
    // Fasteners are modelled at actual size for the macro lens.
    for(int j=-2;j<=1;j++){
        float x=j*2.72f+.622f;
        m.box(pier+F3{x,-.006f,1.87f},F3{.021f,.017f,13.74f},Soot);
        for (int k=-2;k<4;k++) {
            F3 a=pier+F3{x,.001f,k*1.94f+.39f};
            m.box(a-xAxis*.96f,F3{2.74f,.0027f,.018f},Soot);
            for(int h:{-1,1})m.cyl(a+xAxis*.081*h,0,.017f,.028f,Rivet,9,.86f);
        }
    }
    for(int k=0;k<170;k++){
        F3 u=pier+compass(twopi*fr(62+k))*(.697f+3.4f*fr(8+k*13));
        float r=.014f+.087f*powf(fr(k+9),6.f);
        m.rock(u,F3{r,.37f*r,r*.79f},Basalt,k+27,.59f+fr(k+19),2,5);
    }
}

inline void mooring(Mesh &m,F3 c,F3 axis,F3 wide,float rust,float t,int kind,int seed){
    // Forged stud link. Adjacent links are interlocked in alternating planes.
    float half=.115f,r=.105f,wire=.0365f;
    std::vector<F3> pts;
    F3 y=unit(cross(axis,wide));
    wide=unit(cross(y,axis));
    for(int pass=0;pass<2;pass++){
        float side=pass?-1:1;
        for(int i=0;i<=14;i++){
            float a=piF*(i/14.f-.5f);
            pts.push_back(c+side*(axis*(half+r*cosf(a))+wide*(r*sinf(a))));
        }
    }
    m.pipe(pts,wire,kind,13,rust,true);
    m.tube(c-wide*r,c+wide*r,.029,kind,10,rust,false);
}
inline void chain(Mesh &m,float t){
    float lift=ease(8.17,8.79,t)*ease(9.52,8.95,t)*.156f;
    float tight=ease(8.17,8.87,t);
    auto tangent=[&](float x){
        float slope=.079f+.199f*cosf(x*1.21f-1.4f)*(1.f-tight)-.021f*sinf(x*1.05f);
        float y=-lift*.514f*sinf(2.24f*x-17.2f*t);
        float a=ease(3.89f,4.4f,x)*piF*.5f;
        return unit(F3{cosf(a),y-sinf(a),slope*cosf(a)});
    };
    F3 start=pier+F3{0,.115f+lift*.53f,.815f-.156f*(1.f-tight)+.065f};
    for(int j=-23;j<=43;j++){
        float twist=.02f*sinf(.64f*j-1.5f)*(.23f+lift);
        float pitch=.3657f;
        float x=(float)j*pitch;
        F3 place=start;
        for(int k=0;k<abs(j);k++){
            int side=j<0?-1:1;
            float u=side*(k+.5f)*pitch;
            place+=side*pitch*tangent(u);
        }
        F3 axis=tangent(x);
        float a=(j&1)?piF*.25f+twist:-piF*.25f+twist;
        F3 across=unit(cross(zAxis,axis));
        F3 wide=unit(cross(axis,across))*cosf(a)+across*sinf(a);
        mooring(m,place,axis,wide,.92f+.19f*fs(j+176),t,ChainHot,j+67);
    }
}

