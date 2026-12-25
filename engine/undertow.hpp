// A continuous curling wave. The tunnel's crest breaks in a nonuniform
// helix. Streaks of foam and icicles originate on this same moving surface.
V whirl(float a,float z,float phase,float inset=0){
    float h=phase+z*.59f;
    float ripple=.076f*sin(a*7+h)+.081f*sin(a*13+h*3.42f)+.051f*cos(a*24+h*7.1f);
    float radius=2.72f+.19f*cos(a*3+h*1.41f)+.17f*sin(2*a-z*.81f)+ripple-inset;
    return V{radius*cos(a)+.12f*sin(.39f*z),3.17f+radius*.94f*sin(a)+.127f*cos(.31f*z),z};
}
void pipeWave(float u){
    float surge=ease(.71f,.99f,u),travel=.24f*smooth(u)+.76f*u;
    float phase=4.61f*u;
    V eyeAt={-.16f+.29f*sin(4.73f*u),3.07f+.16f*cos(4.1f*u),11.76f-10.96f*travel};
    V far={.23f,3.03f,-4.71f};
    establish(eyeAt,far,58,-.16f+.69f*sin(kPi*u)-.29f*u,.42f+.26f*u);
    view.weather.x=.77f;
    view.lens.z=1.f;
    constexpr int N=110,M=68;
    Point prev[N+1]{};
    for(int i=0;i<=M;i++){
        float z=-1.44f+14.34f*i/M;
        Point last{},before{};
        for(int j=0;j<=N;j++){
            float a=tau*j/N-.43f*z-phase*.31f;
            V p=whirl(a,z,phase);
            V dx=whirl(a+.009f,z,phase)-p,dz=whirl(a,z+.019f,phase)-p;
            V normal=norm(cross(dz,dx));
            Point now={p,normal},old=prev[j];
            if(i&&j){
                float edge=sat(.17f+.57f*ease(6,-1.52f,z)+.09f*sn(46*j));
                patch(last,now,old,before,mix(rgb(0x17619f),rgb(0x7ddcfc),edge),BARREL);
            }
            before=old;last=now;prev[j]=now;
        }
    }
    for(int i=0;i<293;i++){
        int seed=731+i*97;
        float a=i*2.399963f+.71f*phase;
        float z=rnd(seed)*14.f-.36f;
        float length=.19f+.67f*rnd(seed+78);
        float fall=z-1.49f*length;
        V p=whirl(a,z,phase,.046f);
        V q=whirl(a+length*.59f,fall,phase,.049f);
        V c=whirl(a+length*.26f,(z+fall)*.5f,phase,.081f);
        float w=.007f+.039f*rnd(seed+3);
        brush(p,c,q,w,rgb(i%4?0x86cbf6:0xe2fbff),i%4?WAVE:FOAM,9,1);
        if(p.y<1.4f||i%9==0){
            haze(p,.081f+.21f*rnd(seed+44),1.57f,a,SPRAY,.61f,i);
        }
    }
    for(int j=0;j<31;j++){
        float a=kPi*(.09f+.8f*j/30.f),r=.057f+.127f*rnd(j+54);
        V p=whirl(a,-1.39f+.49f*rnd(j),phase);
        V tip=p-Y*(.44f+1.36f*rnd(j+104))*sin(a)+Z*.09f*sn(j+56);
        crystal(p+Y*r,tip,r,a,j);
        brush(p+Z*r,tip+Z*r*.46f,tip,r*.061f,rgb(white),EYE,9,1);
    }
    for(int i=0;i<4;i++){
        V center={-.13f+.37f*sn(i),.23f,-3.21f*i-.91f};
        roller(center,X,Z,17.1f,1.19f+.61f*rnd(i),phase+i*3.1f,183+i,true);
    }
    V p=far+Z*(4.11f*surge)+Y*(1.71f*(1-surge));
    for(int j=0;j<15;j++){
        float v=sat(u+.16f*sn(j+13));
        V start=far-Z*(6.13f+7.21f*rnd(78*j))+V{3.21f*sn(23*j),4.37f*rnd(53*j),0};
        V dest=start+Z*7.3f-Y*2.17f;
        V a=mix(start,dest,v);
        float size=(.11f+.18f*rnd(j+174))*ease(.02f,.53f,u+.21f*sn(j+17));
        if(size>.02f){
            loftRock(a,X,Y,Z,size);
            haze(a,size*2.83f,1.54f,.37f,GLOW,.76f,j,1);
        }
    }
    magma(p,p-Z*4+Y*2,.17f+1.03f*surge);
    view.hot=vec(p,.34f+.83f*surge);
    view.cold=vec(far+Z*2.38f,.51f);
}
void drawFilm(){
    translucentStart=vertices.size();
    V origin=view.cage.xyz;
    float bulge=-view.cage.w;
    constexpr int rings=18,sides=71;
    Vertex prev[sides+1]{};
    for(int j=0;j<=rings;j++){
        float r=.009f+3.53f*sq(j/float(rings));
        Vertex last{},old{};
        for(int i=0;i<=sides;i++){
            float a=tau*(i%sides)/sides;
            V dir=X*cos(a)+Y*sin(a);
            float ripple=.053f*sn((i%sides)*32+j)+.033f*cos(a*8.21f);
            float envelope=1-ease(.29f,1.44f,r);
            V p=origin+dir*r+Z*(bulge*envelope+.21f*ripple+envelope*ripple);
            V n=norm(Z+dir*(.93f*envelope*bulge)+randomVec(i*29+j)*.27f);
            Vertex pt{p,n,vec(dir*r,float(MEMBRANE))},down=prev[i];
            if(i&&j)vertices.insert(vertices.end(),{last,old,down,last,down,pt});
            last=pt;old=down;prev[i]=pt;
        }
    }
}
void throughIce(float u){
    float m=smooth(u),push=ease(.13f,.93f,u),hole=ease(.81f,1,u);
    V p=Y*2.31f;
    V eyeAt=p+V{-.26f+.59f*m,-.03f+.27f*u,2.81f-.43f*m};
    establish(eyeAt,p,52,-.11f+.14f*m,.14f,.028f*sin(kPi*push));
    float bulge=.18f+.57f*push;
    V fist=p+Z*(bulge-.71f*(1-push)+hole*.53f);
    moltenFist(fist,Z,Y,.73f+.16f*m,2.74f,.51f,128);
    view.cage=vec(p,-bulge);
    view.weather.w=hole;
    aperture(p,Z,Y,.84f+.39f*push,5.76f,.39f,.26f+hole*.69f,412);
    for(int j=0;j<37;j++){
        float a=j*2.399f;
        V v=X*cos(a)+Y*sin(a);
        V pos=p+v*(.54f+.64f*rnd(j+92))+Z*.19f;
        haze(pos,.19f+.23f*rnd(j+31),1.37f,a,CLOUD,.73f*(.31f+m*.68f),j,.33f);
    }
    splinterFan(p,Z,(u-.791f)*1.21f,.96f,.71f,52,false);
    view.cold=vec(p,.32f);
    view.hot=vec(fist,.66f+.61f*push);
    view.fx.z=.29f*expf(-sq(u*11));
}
void escapeTunnel(float u){
    float m=smooth(u);
    V start={.18f,1.76f,.17f};
    V d=norm(Z-X*.47f-Y*.21f),along=norm(cross(Y,d)),lift=norm(cross(d,along));
    V base=start+d*(5.76f*u);
    V center=start+Y*1.14f;
    V at=base+V{-.43f+.93f*m,.82f-.11f*m,3.92f-.47f*m};
    V focus=mix(base+Y*.81f,center,.22f*(1-m));
    establish(at,focus,45,-.19f+.24f*u,.68f+.24f*u,.016f*(1-u));
    V n=norm(Z-X*.21f+.12f*Y);
    aperture(center,n,Y,1.18f+.27f*u,7.68f,1.18f,.94f-.51f*u,55);
    floe(start+d*4.38f,d,along,lift,10.34f,8.27f,.83f,971,false,.038f);
    Act dash{.12f,1,.86f,.16f};dash.stride=.41f+u*2.52f;dash.tilt=.149f*sin(14*u);
    V fist=fighter(true,base,d,dash);
    plume(fist,fist-d*.86f+Y*.11f,.14f,113,11);
    for(int j=0;j<59;j++){
        float a=2.39996f*j;
        V ray=along*cos(a)+Y*sin(a);
        float life=frac(t*.89f+rnd(j));
        V p=center+ray*(.91f+life*.87f)+d*(.37f+.54f*life)+Y*sq(life)*1.76f;
        haze(p,.31f+.41f*rnd(j+7),1.17f,a,j%4?SOOT:CLOUD,sin(kPi*life),18+j,.59f);
        haze(center+ray*.91f,.34f+.25f*rnd(j),1.33f,a,GAS,.94f,187+j,.72f);
    }
    burst(center,.115f+u*1.18f,.94f,227);
    ankleWake(d,.52f);
    view.hot=vec(center,.94f-.29f*u);view.cold=vec(start+d*2.1f,.34f);
}
void ankleWake(V d,float amount){
    auto &pose=poses[1].active?poses[1]:poses[0];
    for(int j=0;j<2;j++){
        V foot=pose.ankle[j];
        for(int i=0;i<17;i++){
            int k=17*j+71*i;
            float age=frac(3.41f*t+rnd(k));
            V p=foot-d*(age*.91f*amount)+Y*((1.3f*age-1.36f*age*age)*amount-.029f)
                +sideOf(d,Y)*(.33f*age*sn(k+17));
            haze(p,amount*(.07f+.16f*rnd(k+71)),1.41f,.41f,SPRAY,.83f*sin(kPi*age),51+k);
        }
    }
}
void aerialTurn(float u){
    float roll=ease(.04f,.93f,u),swing=ease(.53f,.93f,u);
    V dir=norm(-X-Y*.23f+Z*.24f);
    V pivot=V{1.31f,2.58f,.24f}+dir*(2.81f*u)+Y*(1.11f*sin(kPi*u));
    V base=pivot-Y*.91f;
    V eyeAt=pivot+V{-.33f+.89f*u,3.83f-2.82f*roll,2.46f-.17f*smooth(u)};
    establish(eyeAt,pivot+Y*.076f+dir*.19f,44,.71f-1.49f*roll,.69f+.14f*swing);
    V along=norm(X+Y*.26f);
    floe(Y*.38f,along,Z,norm(cross(Z,along)),17.1f,5.26f,1.64f,162);
    view.weather.x=.94f;
    size_t from=vertices.size();
    Act coil{.19f+.78f*swing,.37f,.86f,.59f*sin(kPi*u)};
    coil.turn=-.36f+1.08f*swing;coil.tilt=.31f;coil.lean=.34f;
    V palm=fighter(true,base,dir,coil);
    V axis=norm(Z+X*.41f);
    float angle=tau*roll;
    auto rot=[&](V p){return pivot+turn(p-pivot,axis,angle);};
    for(size_t i=from;i<vertices.size();i++){
        auto &q=vertices[i];q.p=rot(q.p);q.n=turn(q.n,axis,angle);
    }
    transformPose(true,rot);
    V fist=rot(palm),forward=turn(dir,axis,angle);
    moltenFist(fist+forward*.21f,forward,Z,.22f+.24f*swing,.63f+.98f*swing,.76f);
    V tail=mix(pivot+X*1.46f+Y*.38f,pivot+X*2.73f+Y*.71f,swing);
    plume(fist,tail,.32f+.27f*swing,72,21,.63f);
    view.hot=vec(fist,1.31f);view.cold=vec(pivot-Y*1.93f,.41f);
}
