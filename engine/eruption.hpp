// Swept, curling tongues of hot gas. The inner strand follows the same
// curve, leaving the cooler edge of the flame visible in silhouette.
void flameTongue(V base,V airflow,V across,V rise,float r,float phase,int id,float heat){
    if(r<.0001f||len(airflow)<.001f)return;
    V lastL=O,lastC=O,lastR=O,lastIn=O;
    const float h=rnd(id*57+132);
    float a=t*(6.3f+3.46f*h)+phase;
    float twist=sn(id+17)*1.1f;
    V axis=norm(airflow);
    for(int j=0;j<=14;j++){
        float s=float(j)/14;
        float bend=a-s*6.6f;
        float width=r*(1.08f+.24f*sin(3*bend+id)+.13f*cos(bend*1.9f));
        width*=powf(1-s,.81f)*(.79f+.33f*sin(3.5f*s));
        V tangent=turn(across,axis,twist*s+.29f*cos(bend*.86f));
        V radial=cross(axis,tangent);
        V center=base+airflow*s+rise*(r*s*(1+1.13f*s+.51f*sin(bend)))
              +across*(r*s*(.93f*sin(bend)+.41f*cos(.88f*bend+id)));
        V left=center-tangent*width,rightEdge=center+tangent*width;
        V peak=center+radial*(width*.27f),inside=mix(peak,left,.52f);
        if(j){
            V outer=V{1,.19f+.21f*heat+.064f*h,.077f};
            V inner=V{1,.41f+.32f*heat,.03f};
            quad(lastL,left,inside,lastIn,outer,FLAME);
            quad(lastIn,inside,peak,lastC,inner,FLAME);
            quad(lastC,peak,rightEdge,lastR,outer,FLAME);
        }
        lastL=left;lastIn=inside;lastC=peak;lastR=rightEdge;
    }
}
void plume(V p,V tail,float r,int seed,int count=16,float energy=.64f){
    if(r<.001f)return;
    vaporTrail(p,tail,r,seed,.67f+.31f*energy);
    V dir=norm(tail-p),s=sideOf(dir,Y),upward=cross(s,dir);
    for(int i=0;i<count;i++){
        int j=seed+i*73;
        float phi=tau*rnd(j)+.21f*sin(5.3f*t+i);
        V ray=s*cos(phi)+upward*sin(phi);
        float time=frac(rnd(j*31)+(1.94f+.66f*rnd(j+15))*t);
        V v=(tail-p)*(.52f+.69f*rnd(j*12+8));
        V x=norm(cross(ray,dir));
        float brightness=energy*(.47f+.69f*rnd(j*17+3));
        V root=p+ray*r*(.27f+.69f*rnd(j+79));
        flameTongue(root,v,x,ray,r*(.126f+.313f*rnd(j+3)),j*.82f,j,brightness);
        if(i%2==0)continue;
        V c=root+v*time+ray*(r*(.21f+.46f*sin(time*3.1f)));
        float size=.075f*r*sin(time*kPi);
        oval(c,V{size,size*.73f,size*2.2f},rgb(0xfa5120),EMBER,x,ray,dir,6,4);
    }
}
void magma(V p,V tail,float radius,bool hot=true){
    if(radius<.001f)return;
    V d=norm(tail-p),side=sideOf(d,Y),u=cross(side,d);
    if(!hot){crystal(tail,p,radius,t*2);tracer(p,tail,radius,false,-3);return;}
    const float r=radius;
    loftRock(p,side,u,d,r);
    V mid=mix(p,tail,.61f);
    loom(p,mid,u,{{0,r*.92f,r*.9f},{.24f,r*.83f,r*.87f},{.76f,r*.41f,r*.38f},{1,r*.055f,r*.07f}},
         rgb(0xf44212),EMBER,15,.125f,.54f);
    plume(p+d*r*.12f,tail,r,56,17);
}
void loftRock(V p,V x,V y,V z,float r){
    constexpr int count=19;
    Point previous[count+1]{};
    for(int i=0;i<=11;i++){
        float a=kPi*(i/11.f-.5f);
        Point last{},before{};
        for(int j=0;j<=count;j++){
            float q=tau*(j%count)/count+i*.18f;
            V radial=x*cos(q)+y*sin(q);
            V n=radial*cos(a)+z*sin(a);
            float stir=.063f*sn(72*i+j%count)+.038f*cos(q*6+t*6.9f+a*3);
            V pos=p+n*r*(1+stir)+z*(.23f*r*sq(cos(a))*sin(q*4+t));
            Point now{pos,norm(n+randomVec(i*36+j%count)*.31f)},old=previous[j];
            if(i&&j)patch(last,now,old,before,rgb(0xe63714),LAVA);
            previous[j]=now;last=now;before=old;
        }
    }
}
// A closed fist of volcanic stone. The four protruding metacarpals, folded
// finger joints, thumb and wrist remain readable even in a long shot.
void moltenFist(V nose,V direction,V backHint,float radius,float length,float heat,int seed=49,bool fireTrail=true){
    if(radius<.0005f)return;
    V d=norm(direction),w=sideOf(d,backHint),b=cross(w,d);
    float r=radius;
    auto loc=[&](float z,float x,float y){return nose+(d*z+w*x+b*y)*r;};
    V crust=rgb(0xcd2616),core=rgb(0xf34b14);
    V c=loc(-.92f,0,.11f);
    V handle=loc(-1.1f,0,.04f)-d*length;
    loom(c,handle,b,{{-.12f,r*.78f,r*.69f},{.04f,r*.75f,r*.71f},{.27f,r*.57f,r*.52f},{.58f,r*.66f,r*.59f},
         {.84f,r*.79f,r*.72f},{1,r*.56f,r*.48f}},crust,LAVA,24,.112f,.79f,.41f);
    oval(c,V{.98f,.71f,.75f}*r,crust,LAVA,w,b,d,19,12);
    for(int i=0;i<4;i++){
        float a=(i-1.5f)*.453f;
        float size=i==3?.86f:i==2?.956f:1.f;
        V knuckle=loc(-.263f-(1-size)*.83f,a,.32f-.053f*abs(i-1));
        V next=knuckle-b*r*.67f*size-d*.085f*r;
        V end=next-d*.5f*r+b*.06f*r;
        V pad=loc(-1.4f,a*.62f,.41f);
        loom(pad,knuckle,b,{{0,.124f*r,.148f*r},{.36f,.21f*r,.25f*r},
             {.74f,.246f*r,.31f*r},{.975f,.231f*r,.27f*r}},core,LAVA,11,.081f,.246f,i);
        oval(knuckle,V{.25f,.336f,.309f}*r*size,crust,LAVA,w,b,d,11,8);
        loom(knuckle,next,d,{{0,r*.25f,r*.268f},{.38f,r*.227f,r*.275f},
             {.78f,r*.23f,r*.257f},{1,r*.203f,r*.218f}},crust,LAVA,11,.067f);
        oval(next,V{.236f,.241f,.226f}*r,crust,LAVA,w,b,d,12,7);
        loom(next,end,b,{{0,r*.222f,r*.23f},{.63f,r*.206f,r*.183f},{1,r*.178f,r*.176f}},crust,LAVA,11,.071f);
        if(i<3){
            V seam=w*r*.228f+d*.136f*r;
            brush(knuckle+seam+b*.18f*r,mix(knuckle,next,.5f)+seam+d*.074f*r,next+seam,
                  .041f*r,rgb(0x471d25),PEN,9,.4f);
            brush(knuckle+seam,mix(knuckle,next,.5f)+seam+d*.093f*r,next+seam,
                  .012f*r,rgb(0xff8a24),LIGHT,9,.8f);
        }
        if(i%2==0){
            V a=knuckle+b*.272f*r;
            brush(a,mix(a,pad,.55f)+b*.385f*r,pad+b*.14f*r,.046f*r,rgb(0xf26b14),EMBER);
        }
    }
    V thumb=loc(-.79f,-.831f,-.3f);
    V curl=loc(-.383f,-.537f,-.667f),tip=loc(-.29f,.108f,-.581f);
    oval(thumb,V{.36f,.34f,.57f}*r,crust,LAVA,w,b,d,12,8);
    loom(thumb,curl,b,{{-.14f,.232f*r,.32f*r},{.41f,.294f*r,.318f*r},{1,.259f*r,.236f*r}},crust,LAVA,12);
    oval(curl,V{.263f,.243f,.265f}*r,crust,LAVA,w,b,d,11,8);
    loom(curl,tip,b,{{0,.248f*r,.228f*r},{.71f,.221f*r,.193f*r},{1,.108f*r,.115f*r}},crust,LAVA,12);
    if(!fireTrail)return;
    plume(c,handle,r,seed,23,heat);
    for(int i=0;i<17;i++){
        V ray=turn(w,d,tau*i/17);
        float u=frac(rnd(i+seed)+t*2.21f);
        V pos=nose+ray*r*(.88f+.44f*u)-d*length*u;
        slash(pos,pos-d*r*(.14f+.61f*rnd(i)),r*.023f*sin(kPi*u),rgb(i%2?0xf04615:0xffac40));
    }
}
