#pragma once
#include "mesh.hpp"
#include "fracture.hpp"
inline void guardrail(Mesh &m,F3 c,float r,float y,int count=32,float h=2.3f,float thickness=.16f){
    m.torus(c+yAxis*(y+h),r,thickness,Iron,count,5);
    m.torus(c+yAxis*(y+h*.45f),r,thickness*.62f,Iron,count,4);
    for(int i=0;i<count;i++) {
        F3 p=c+compass(twopi*i/count)*r+yAxis*y;
        m.tube(p,p+yAxis*h,thickness,Iron,5,.89,false);
    }
}
inline void fin(Mesh &m,F3 a,F3 b,float radius,int mat=Zinc,int detail=0,int seed=2){
    F3 v=unit(b-a);
    int n=std::max(1,(int)roundf(len(b-a)/(7*radius+4.3)));
    int steps=detail>0?24:12;
    m.tube(a,b,radius,mat,steps,.94f);
    for(int j=0;j<=n;j++){
        F3 at=blend(a,b,float(j)/n);
        m.tube(at-v*radius*.17f,at+v*radius*.17f,radius*1.17f,j%3==1?Rust:Iron,steps,1,false);
        m.tube(at-v*radius*.12f,at+v*radius*.12f,radius*1.185f,Zinc,steps,.87f,false);
        if(detail && radius>1.1){
            F3 side=unit(cross(v,fabsf(v.y)>.92?zAxis:yAxis)),up=cross(v,side);
            for(int k=0;k<10;k++){
                float ang=twopi*k/10;
                F3 nor=side*cosf(ang)+up*sinf(ang);
                m.tube(at+nor*radius*1.18,at+nor*radius*1.23,radius*.053,Iron,5);
            }
        }
    }
}
inline void gantry(Mesh &m,F3 a,F3 b,float radius,float bottom,int mat=Zinc,bool detailed=false){
    fin(m,a,b,radius,mat,int(detailed));
    F3 delta=b-a;
    int count=max(1,int(ceilf(len(delta)*.016f)));
    F3 tang=unit(delta),across=unit(cross(tang,yAxis));
    for(int i=0;i<count;++i){
        float u=(i+.38f)/count;
        F3 p=a+u*delta;
        float height=p.y-bottom-radius;
        if(height<1.)continue;
        F3 h=p-yAxis*radius;
        m.beam(h-across*(radius*1.38),h+across*(radius*1.38),.63*radius,.56*radius,Rust);
        for (int side:{1,-1}) {
            F3 off=across*side*radius;
            m.box(h+off-yAxis*height*.5f,F3{1.8f,height,1.8f},Iron);
            m.beam(h+off-yAxis*height*.84f,h-off-yAxis*height*.26f,.78,.78,Rust);
        }
    }
}
inline void portholes(Mesh &m,F3 base,float r,float y,int segments,float h,int seed){
    for(int i=0;i<segments;i++){
        if(fr(seed+i*997)<.192f)continue;
        F3 a=compass(twopi*i/segments);
        F3 w=cross(a,yAxis);
        float width=r*tanf(piF/segments)*.89f;
        F3 mid=base+yAxis*y+a*(r+.128f);
        m.brick(mid,w*width,yAxis*h*.5f,a*.27f,Iron,.82);
        m.brick(mid+a*.26f,w*(width*.92f),yAxis*h*.417f,a*.17f,Glass,.38f+.62f*fr(seed+i*79));
        if(width>4.8f)m.brick(mid+a*.56f,w*.19f,yAxis*h*.517f,a*.11f,Pale,.93);
    }
}
inline void lab(Mesh &m,F3 c,float r,float base,float lid,int seed,bool dome=true){
    F3 o=c;
    const int sides=r>=66.f?48:32;
    int splits=(lid-base)>44?3:2;
    m.cyl(o,base-36,lid,r,Pale,sides,.89f);
    m.cyl(o,base-3,base+5,r*1.049f,Cement,sides);
    m.cyl(o,base+5,base+6.5,r*1.07f,Iron,sides);
    for(int i=0;i<=splits;i++){
        float y=blend(base+6,lid-1,float(i)/splits);
        m.cyl(o,y-.59f,y+.59f,r+.87f,i==splits?Iron:Rust,sides,.86f,false);
        if(i>0)m.torus(o+yAxis*(y+.54),r+.66,.36,Zinc,sides,5);
    }
    for(int i=0;i<sides/2;i++){
        F3 u=compass(twopi*i/(sides/2)),z=cross(u,yAxis);
        F3 p=c+u*(r+.04f)+yAxis*(base+lid)*.5f;
        m.brick(p,u*.65f,yAxis*((lid-base)*.5f),z*.53f,fr(seed+i)>.52f?Salt:Rust);
    }
    portholes(m,o,r,lid-(lid-base)*.235f,sides/2,(lid-base)*.113f,seed);
    if(lid-base>52)portholes(m,o,r,lid-(lid-base)*.651f,sides/2,(lid-base)*.085f,seed+431);
    float yaw=fs(seed+1)*.81f;
    F3 L=compass(piF*.5f+yaw),w=cross(L,yAxis);
    m.brick(o+L*r+(base+8)*yAxis,L*.99f,yAxis*8.,w*6.3f,Slats);
    m.brick(o+L*(r+1.82f)+(base+17.2)*yAxis,L*3.41f,yAxis*.82f,w*7.8f,Iron);
    m.cyl(o,lid-.81f,lid+.91f,r+1.58f,Salt,sides);
    m.cyl(o,lid+.91f,lid+1.3f,r-.25f,Iron,sides,.68f);
    if(dome){
        F3 top=o+yAxis*(lid+.32f);
        float q=fr(seed+233);
        float ht=r*(.57f+.27f*q),rr=r*.981f;
        m.ball(top,F3{rr,ht,rr},Pale,12,sides,1.,0.,piF*.5f);
        for(int j=0;j<12;j++){
            std::vector<F3> ribs;
            F3 dir=compass(twopi*j/12);
            for(int i=0;i<=11;i++){
                float a=piF*.5f*i/11;
                ribs.push_back(top+(rr+.18f)*cosf(a)*dir+yAxis*(ht+.16f)*sinf(a));
            }
            m.pipe(ribs,max(.24f,r*.008f),Iron,4,.92f);
        }
        m.cyl(top,ht-.61,ht+2.4f,rr*.172f,Iron,16);
        m.cyl(top,ht+2.32f,ht+3.f,rr*.15f,Salt,16);
        if(fr(seed+2)>.36f){
            m.cyl(top,ht+2.36f,ht+21.2f,.61f,Rust,8);
            m.cyl(top,ht+21.2f,ht+22.f,.95f,Lamp,8);
        }
        if(r>50.f)guardrail(m,top,r-.49f,0.f,sides/2,2.3,.18);
    }else{
        guardrail(m,o,r+.33f,lid+.85f,sides);
        for(int i=0;i<8;i++){
            F3 u=compass(twopi*i/8);
            F3 mid=o+u*(.67f*r)+yAxis*(lid+1);
            m.cyl(mid,0,4,r*.11f,Iron,16);
            m.torus(mid+4*yAxis,r*.104f,.48f,Salt,16,5);
            m.cyl(mid,3.97,4.41,r*.088f,Soot,16);
        }
        m.cyl(o,lid+1,lid+5,r*.38f,Salt,32);
        m.cyl(o,lid+5,lid+5.4f,r*.35f,Slats,32);
        m.cyl(o,lid+5.2f,lid+13.f,r*.112f,Zinc,20);
        m.cyl(o,lid+13.f,lid+68.f,.9f,Rust,8);
        m.cyl(o,lid+68.f,lid+69.8f,1.27f,Lamp,8);
        for (int k=-1;k<=1;k++) {
            float y=lid+38+k*9.f;
            m.tube(o+yAxis*y-xAxis*float(11-k*3),o+yAxis*y+xAxis*float(11-k*3),.33f,Iron,6);
        }
        for (int k=0;k<4;k++) {
            m.wire(o+yAxis*(lid+44.f),o+compass(twopi*k/4)*r*.77f+yAxis*(lid+3.f),.38,.185,Iron,6);
        }
    }
}
inline void shed(Mesh &m,F3 p,F3 half,float yaw,int seed){
    F3 x=compass(yaw),z=cross(x,yAxis);
    F3 xw=x*half.x,zw=z*half.z;
    F3 top=p+half.y*yAxis;
    m.brick(p,xw,half.y*yAxis,zw,Tile,.73f+.27f*fr(seed));
    for (int k:{-1,1}){
        F3 v=(yAxis*half.y*.29f+z*half.z*k);
        F3 f=top+z*half.z*k*.5f+yAxis*half.y*.145f;
        m.brick(f,xw*1.05f,yAxis*.63f,v*.548f,Slats);
        m.brick(p+zw*k+yAxis*(half.y*.67f),xw*.956f,yAxis*half.y*.126f,z*.71,Glass,.81f);
    }
    if(fr(seed+12)>.48f){
        for(int j=0;j<3;j++){
            F3 v=top+xw*.61f+zw*(j*.28f-.38f);
            m.cyl(v,0,16+j,1.87f,Zinc,8);
            m.cyl(v,16+j,17+j,2.34f,Rust,8);
        }
    }
}
inline void stack(Mesh &m,float t){
    F3 pivot=stackBase+yAxis*75.f;
    m.sweep(stackBase-47.f*yAxis,stackBase+12*yAxis,31,26,Cement,48);
    m.cyl(stackBase,10,15,26,Iron,48);
    m.sweep(stackBase+15*yAxis,pivot,24,21,Stripe,48);
    m.cyl(pivot,-21,-18,23.6f,Zinc,48);
    m.cyl(pivot,-1.86f,.81f,22.81f,Rust,48);
    m.cyl(pivot,.74f,1.03f,17.89f,Soot,48);
    guardrail(m,pivot,22.42f,-18.f,24,2.9,.219f);
    size_t start=m.checkpoint();
    float h=42.f;
    for(int i=0;i<5;i++){
        float y=i*h;
        float r=21.f-1.18f*i;
        m.sweep(pivot+yAxis*y,pivot+yAxis*(y+h),r,r-1.18f,(i%2==0)?Pale:Stripe,56);
        for(int j=1;j<=3;j++){
            float f=y+h*j/3.f;
            m.cyl(pivot,f-.35f,f+.22f,r-1.18f*j/3+.36f,Rust,48,.72,false);
        }
        if(i==1||i==4){
            m.cyl(pivot,y+h-3.f,y+h-1.f,r+3.3f,Iron,56);
            guardrail(m,pivot,r+2.94f,y+h-1.f,28,3.2,.25f);
        }
    }
    float z=h*5;
    m.cyl(pivot,z-1.32f,z+2.1f,15.78f,Stripe,56);
    m.cyl(pivot,z+1.92f,z+2.24f,13.89f,Soot,56);
    m.torus(pivot+yAxis*(z+2),15.4,.87,Iron,48,5);
    F3 side=compass(piF*.39f),lat=cross(side,yAxis);
    for(int s:{1,-1}){
        m.tube(pivot+side*22.f+lat*s*1.16f,pivot+yAxis*z+side*16.22f+lat*s*1.16f,.19f,Iron,6);
    }
    for (int j=0;j<91;j++){
        F3 p=pivot+yAxis*(z*j/90)+side*blend(22.f,16.22f,j/90.f);
        m.tube(p-lat*1.16f,p+lat*1.16f,.19f,Iron,5,1.f,false);
    }
    for (int i=0;i<4;i++)m.ball(pivot+yAxis*(z+3.3f)+compass(i*piF*.5f)*15.4,F3{.72,.94,.72},Lamp,4,8);
    float v=ramp(58.82,62.07,t);
    float angle=powf(v,2.34f)*1.941f;
    if(t>62.07f)angle-=.102f*sinf(7.2f*(t-62.07f))*expf(-2.52f*(t-62.07f));
    m.warp(start,pivot,unit(F3{.215,0,1}),angle, -yAxis*ease(61.82,62.58,t)*8.2f);
}

inline void trestle(Mesh &m,float t){
    F3 center=pipeCenter;
    float depart=0;
    for(int side:{-1,1}) {
        F3 end=center+xAxis*side*203.0f;
        m.cyl(end,-95,-11,16.0f,Cement,24);
        m.cyl(end,-54,-44,18.f,Iron,24);
        m.box(end-yAxis*12,F3{52,8,59},Cement);
        m.box(end-yAxis*4,F3{31,11,48},Rust);
        size_t start=m.checkpoint();
        F3 to=center+xAxis*side*(.266f+depart);
        fin(m,end,to,8.8f,Zinc,1,side+47);
        for (int k:{-1,1}){
            F3 shift=zAxis*k*14.f-yAxis*.76f;
            fin(m,end+shift,to+shift,3.58f,(k==-1?Rust:Teal));
            F3 base=zAxis*k*18.01f-yAxis*7.34f;
            m.beam(end+base,to+base,2.13,3.46,Rust);
            m.beam(end+base+16*yAxis,to+base+16*yAxis,1.8f,1.9f,Zinc);
            for (int j=0;j<11;j++){
                F3 a=blend(end,to,j/11.f)+base;
                F3 b=blend(end,to,(j+1)/11.f)+base;
                m.beam(a,b+16*yAxis,1.35,1.6,Iron);
                m.beam(a+16*yAxis,b,1.35,1.6,Rust);
                m.beam(a,a+22*yAxis,1.65,1.52,Zinc);
                m.beam(a,b,1.7f,1.71f,Zinc);
                if(j%3==0)m.ball(a+22.6f*yAxis,F3{.64,.92,.64},Lamp,4,7);
                m.beam(a+22*yAxis,b+22*yAxis,.314,.317,Cable);
            }
        }
        for(int k=0;k<9;k++){
            F3 a=blend(end,to,k/8.f);
            m.beam(a-18*zAxis-yAxis*8.69f,a+18*zAxis-yAxis*8.69f,2.6,2.9,Iron);
        }
        m.beam(end-10.99f*yAxis,to-10.99f*yAxis,36.18f,2.6,Zinc);
        // Tube interiors exposed by the fracture.
        m.tube(to,to-side*.262*xAxis,7.96f,Soot,24);
        for(int j=0;j<11;j++){
            float ang=twopi*j/11;
            F3 dir=yAxis*cosf(ang)+zAxis*sinf(ang);
            m.tri(to+dir*8.79f+cross(xAxis,dir)*2.79f,to+dir*(9.6f+fs(j+8))-
               side*xAxis*(1.6f+fr(j+3)*5.2f),to+dir*8.79f-cross(xAxis,dir)*2.9f,Rust,.71);
        }
        fracture::crust(m,t,side);
        float startAt=side<0?49.27f:49.72f;
        float w=ramp(startAt,startAt+2.14f,t);
        float drop=.636f*powf(w,1.83f);
        float bounce=t-startAt-2.14f;
        if(bounce>0)drop+=.087f*sinf(bounce*5.92f)*expf(-1.43f*bounce);
        drop+=.017f*ease(48.24f,48.87f,t);
        m.warp(start,end,unit(F3{.13f*side,0.f,1.f}),drop*side,-yAxis*ease(50.72f,52.2f,t)*2.8f);
        m.warp(start,end,xAxis,.275f*side*ease(49.27,51.89,t));
    }
}
inline void town(Mesh &m){
    // The working district is visible from the water by the same silhouettes throughout.
    lab(m,F3{-238,0,26},94,60,159,372,false);
    lab(m,F3{-376,0,-151},85,58,115,279);
    lab(m,F3{-361,0,317},68,57,107,424);
    lab(m,F3{-504,0,147},89,53,127,711);
    lab(m,F3{-587,0,-137},77,55,104,17);
    lab(m,F3{-118,0,-392},108,57,133,491,false);
    lab(m,F3{-296,0,-485},49,47,102,419);
    lab(m,F3{385,0,-347},65,51,118,923);
    lab(m,F3{347,0,-29},51,54,90,344);
    lab(m,F3{299,0,253},48,57,97,221);
    lab(m,F3{383,0,477},59,53,96,176);
    lab(m,F3{171,0,-496},92,53,111,772,false);
    lab(m,F3{-479,0,594},63,52,113,167);
    for(int s:{-1,1}){
        for (int j=0;j<6;j++){
            float x=194.f+j%3*40.73f;
            float z=(s>0?-278.f:485.f)+(j/3)*41.8f;
            F3 b={x*s,0,z};
            float h=85+fs(458+j)*6;
            m.cyl(b,28,h,17,Salt,24,.82);
            m.cyl(b,h-4,h-1,17.2f,Stripe,24,1.f,false);
            m.cyl(b,h,h+2,17.61,Iron,24);
            m.ball(b+h*yAxis,F3{16.87,5.2,16.87},Pale,4,24,1.f,0,.5f*piF);
        }
    }
    for(int j=0;j<7;j++){
        float x=-608.+j*82.f;
        shed(m,F3{x,61,-656},F3{31.f,23.f+6.f*fr(j+57),67.f},0,349+j);
    }
    for (int i=0;i<12;i++) {
        F3 shift=F3{0,0,0};
        if(i<4)shift=F3{-399.f+i*68.f,61.f,695.f};
        else if(i<8)shift=F3{-233.f+(i-4)*59.f,59.f,-753.f};
        else shift=F3{191.f+(i-8)*67.f,67.f,594.f};
        shed(m,shift,F3{23.f,18.f+6.f*fr(i+152),44.f},0,351+i);
    }
    const F3 rows[][2]={
        {{-573,99,-421},{-572,99,494}},{{-196,101,25},{-196,101,605}},
        {{-331,96,-469},{-331,96,289}},{{-435,92,185},{-436,92,704}},
        {{-482,96,253},{-99,96,253}},{{-641,104,-237},{-154,104,-237}},
        {{-220,101,561},{-510,101,561}},{{-224,115,177},{-456,115,177}},
        {{198,103,-428},{198,103,287}},{{252,104,-64},{426,104,-63}},
        {{211,98,-159},{476,98,-158}},{{221,101,324},{491,101,324}},
        {{274,96,494},{277,96,165}},{{350,89,493},{374,89,388}},
        {{-184,81,-129},{-185,81,-340}},{{-615,91,-349},{-346,91,-350}}
    };
    int i=0;
    for (auto &d:rows){
        gantry(m,d[0],d[1],i%4==0?4.8f:3.77f,52,(i%3==2)?Salt:Zinc,i==4||i==1);
        if(i%2==1){
            F3 offset=unit(cross(d[1]-d[0],yAxis))*8.31;
            fin(m,d[0]+offset,d[1]+offset,2.f,Rust);
        }
        for(F3 edge:d){
            m.tube(edge-43*yAxis,edge,3.61f,Zinc);
            m.ball(edge,F3{4.4,4.4,4.4},Zinc,5,14);
        }
        i++;
    }
    // Two upright separator lines lean into the throat of the big stack.
    for(int i=0;i<6;i++){
        F3 c=F3{174.f+i*19.6f,0,-13.f-fs(579+i)*12.9f};
        float top=116.f+fr(681+i)*42.f;
        m.cyl(c,49,top,6.3f,i%2?Salt:Rust,16,.91);
        for(int j=0;j<4;j++)m.cyl(c,top-19*j-1.7f,top-19*j,6.67f,Iron,16,1,false);
        F3 a=c+top*yAxis,b=a-zAxis*(25.f+i*3.16f);
        fin(m,a,b,4.18f,Zinc);
        m.tube(b,b-yAxis*13.f,4.21f,Zinc);
        m.ball(b,F3{4.3,4.3,4.3},Zinc,6,12);
    }
}

