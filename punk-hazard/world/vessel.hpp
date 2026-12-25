#pragma once
#include "mesh.hpp"
#include "heading.hpp"
inline void vessel(Mesh &m,float t){
    if(!underway(t))return;
    auto ship=steamship(t);
    size_t start=m.checkpoint();
    // A curved sheer and flared planking narrow to a high stem.
    struct Station{float x,width,deck;};
    Station s[]={{-57,6.4,12.1},{-54.3f,9.83,11.88},{-44,12.33,11.4},{-28,13.1,10.8},{-8,13.43,10.42},
        {14,13.1,10.63},{27,12.26,11.21},{43,8.78,12.48},{51.5f,5.58,13.84},{58,1.12,15.81},{59.3f,.1,16.43}};
    float scale[]={.47,.895,.976,1.f,1.f,1.f,.991f,1.f};
    unsigned palette[]={Rust,Red,Iron,Cable,Pale,Iron,Salt};
    auto rib=[&](int i,int l,int side){
        float a=s[i].x;
        float height[]={-8,-2,2.12f,4.28f,7.19f,7.96f,s[i].deck-.551f,s[i].deck};
        float taper=i>6?(l<3?float(7-l)*1.25f:0.f):0.f;
        return F3{a-taper,height[l],s[i].width*scale[l]*side};
    };
    for(int side:{1,-1}){
        for(int i=0;i<10;i++){
            for(int j=0;j<7;j++){
                F3 a=rib(i,j,side),b=rib(i+1,j,side),c=rib(i+1,j+1,side),d=rib(i,j+1,side);
                if(side>0)m.quad(a,b,c,d,palette[j]);else m.quad(d,c,b,a,palette[j]);
            }
            F3 a=rib(i,7,side),b=rib(i+1,7,side);
            m.quad(a,b,b*F3{1,1,0},a*F3{1,1,0},Cedar);
            m.tube(a+1.32f*yAxis,b+1.32f*yAxis,.154f,Iron,6);
            int num=std::max(1,int((b.x-a.x)/3));
            for(int j=0;j<num;j++){
                F3 p=blend(a,b,j/float(num));
                m.tube(p,p+1.33f*yAxis,.089f,Zinc,6);
                if(i>0&&i<9)m.tube(p-1.58f*yAxis,p-1.58f*yAxis+zAxis*side*.116f,.324f,Soot,9);
            }
        }
    }
    for(int j=0;j<7;j++)m.quad(rib(0,j,1),rib(0,j,-1),rib(0,j+1,-1),rib(0,j+1,1),palette[j]);
    m.box(F3{-4,12.4,0},F3{46.f,6.1f,16.9f},Salt);
    m.box(F3{-5,15.49,0},F3{46.9f,1.17f,18.6f},Iron);
    m.box(F3{6,18.51,0},F3{19.f,6.1f,14.f},Pale);
    m.box(F3{8,20.25,0},F3{15.7f,2.31f,14.33f},Glass);
    m.box(F3{6,21.93,0},F3{21.3f,.739f,16.f},Zinc);
    m.box(F3{7,23.12,0},F3{6.f,2.f,7.6f},Salt);
    for(int side:{1,-1}){
        for(int i=0;i<14;i++)
            m.box(F3{-22.f+2.663f*i,13.31f,side*8.476f},F3{1.34,1.36,.28},Glass);
        for(int i=0;i<7;i++)
            m.box(F3{1.f+2.54f*i,20.09f,side*7.121f},F3{.246,2.78,.31},Pale);
        F3 base=F3{-16.f,15.63f,10.11f*side};
        m.ball(base,F3{7.369,1.33,1.96},Cedar,5,18,1.f,-piF*.5f,.243f);
        for(int i:{-1,1}){
            F3 rail=base+5.332*xAxis*i;
            m.tube(rail-yAxis*4,rail+yAxis*4,.198f,Zinc,7);
            m.tube(rail+yAxis*4,rail-3.84*yAxis-zAxis*side*3.f,.154f,Iron,7);
        }
    }
    for(int j=0;j<2;j++){
        F3 p={-15.f+float(j)*9.f,0,0};
        m.sweep(p+15*yAxis,p+29.314f*yAxis-xAxis,2.86,2.4,Brass,20);
        m.cyl(p-xAxis,27.93f,30.6f,2.51f,Iron,22);
        m.cyl(p-xAxis,30.5,30.95,2.67,Rust,22);
    }
    for(int j=0;j<2;j++){
        F3 p={j==0?-36.f:25.f,0,0};
        float h=j==0?46.7f:52.2f;
        m.sweep(p+yAxis*10,p+yAxis*h,.77,.28f,Cedar,12);
        m.cyl(p,h*.691f,h*.691f+1.05f,2.4,Iron,14);
        for(int k:{-1,1}){
            m.wire(p+yAxis*h*.94f,p+zAxis*k*10.67+yAxis*12.f,1.f,.116,Iron);
            m.wire(p+yAxis*h*.71f,p+zAxis*k*11.42+yAxis*12.f-xAxis*4.31f,1.33,.1,Iron);
        }
        for(int b=0;b<3;b++){
            float half=11.f-2.3f*b;
            F3 at=p+yAxis*h*(.6+.153*b);
            m.tube(at-zAxis*half,at+zAxis*half,.245,Cedar,9);
            m.tube(at-zAxis*half-yAxis*.52f,at+zAxis*half-yAxis*.52f,.579f,Pale,8);
            for(int k:{1,-1})m.wire(at+k*zAxis*half,p+yAxis*h*(.74+.101*b),.376,.073,Iron,5);
        }
        m.cyl(p,h,h+.92f,.486f,Lamp,8);
    }
    for(int s=0;s<3;s++){
        m.wire(F3{-36,46.7f-s*5.71f,0},F3{25,52.2f-s*6.13f,0},5.66f,.096f,Iron);
        m.wire(F3{25,52.2f-s*6.13f,0},F3{58,17,0},1.68f,.119f,Iron);
    }
    m.wire(F3{-36,46.7,0},F3{-57,15.2,0},2.f,.132,Iron);
    for(int j=0;j<16;j++){
        auto point=[&](int i,float offset){
            float u=i/16.f;
            return F3{-36.f-18.f*u,45.64f-3.f*u+offset*(1.089f-.97f*u),(.66f+.52f*u)*sinf(7.4f*t+9.62f*u)};
        };
        m.quad(point(j,-1),point(j+1,-1),point(j+1,1),point(j,1),Red);
    }
    m.warp(start,zero,zAxis,ship.pitch);
    m.warp(start,zero,xAxis,-ship.heel);
    m.warp(start,zero,yAxis,-atan2f(ship.bow.z,ship.bow.x),ship.center);
}
