// A solid, clenched ice gauntlet. Coordinate zero is the foremost knuckle.
// The wrist, dorsal plates and flexed fingers share the same longitudinal
// axis, both for the macro shot and the distant accelerating punch.
void glacierFist(V nose,V forward,V back,float radius,float length,float amount){
    if(amount<.008f)return;
    float r=radius*amount;
    V f=norm(forward),s=sideOf(f,back),u=norm(cross(s,f));
    auto at=[&](float a,float b,float c){return nose+(f*a+s*b+u*c)*r;};
    V c=rgb(0x68c5ef),pale=rgb(0xb9effc);
    V wrist=at(-1.33f,0,0),end=wrist-f*(length*amount);
    loom(wrist+f*.79f*r,end,u,
         {{0,.67f*r,.58f*r},{.19f,.664f*r,.54f*r},{.42f,.61f*r,.53f*r},
          {.67f,.71f*r,.57f*r},{.91f,.67f*r,.54f*r},{1,.53f*r,.51f*r}},c,SHELF,17,.074f,.31f);
    oval(at(-.86f,0,.074f),V{.93f,.66f,.76f}*r,c,ICE,s,u,f,16,11);
    for(int i=0;i<4;i++){
        float b=(i-1.5f)*.426f,j=1-.059f*abs(i-1);
        V front=at(-.29f-(1-j)*.91f,b,.32f-.069f*abs(i-1));
        V middle=front-u*.63f*r*j-f*.093f*r;
        V low=middle-f*.53f*r+u*.086f*r;
        float thick=.245f*r*j;
        V q=at(-1.49f,b*.74f,.37f);
        loom(q,front,u,{{-.04f,.11f*r,.098f*r},{.21f,.188f*r,.213f*r},{.74f,thick,.32f*r},
            {1.03f,thick*.86f,.29f*r}},i%2?c:pale,ICE,10,.037f,.28f);
        oval(front,V{.238f,.341f,.309f}*r*j,c,ICE,s,u,f,11,7);
        loom(front,middle,f,{{0,thick,.29f*r},{.39f,thick*.93f,.27f*r},
            {.81f,thick*.93f,.25f*r},{1,thick*.86f,.22f*r}},pale,ICE,12,.048f);
        oval(middle,V{.222f,.264f,.261f}*r,c,ICE,s,u,f,10,7);
        loom(middle,low,u,{{0,.21f*r,.239f*r},{.74f,.208f*r,.18f*r},{1,.182f*r,.19f*r}},c,ICE,9);
        V seam=front+s*.21f*r+f*.16f*r;
        if(i!=3){
            brush(seam+u*.14f*r,seam-u*.44f*r+f*.087f*r,middle+s*.193f*r+f*.16f*r,
                 .036f*r,rgb(0x174273),PEN,10,.81f);
            brush(seam,seam+u*.41f*r-f*.31f*r,q+u*.14f*r,.013f*r,rgb(white),EYE,10,1);
        }
    }
    V thumb=at(-.86f,-.74f,-.23f),curl=at(-.46f,-.59f,-.67f),tip=at(-.31f,.19f,-.63f);
    oval(thumb,V{.38f,.44f,.52f}*r,c,ICE,s,u,f,11,8);
    loom(thumb,curl,u,{{0,.37f*r,.27f*r},{.53f,.31f*r,.31f*r},{1,.24f*r,.23f*r}},pale,ICE,10);
    oval(curl,V{.27f,.27f,.26f}*r,c,ICE,s,u,f,11,7);
    loom(curl,tip,u,{{0,.26f*r,.23f*r},{.48f,.221f*r,.229f*r},{.95f,.16f*r,.19f*r},{1,.117f*r,.15f*r}},c,ICE,11);
    for(int i=0;i<13;i++){
        V v=turn(s,f,i*2.399f),root=mix(wrist,end,rnd(i+13)*.66f)+v*.57f*r;
        V dest=root-f*(.41f+.83f*rnd(i*27))*r+v*r*(.14f+.33f*rnd(i*47));
        crystal(root,dest,(.108f+.18f*rnd(i))*r,i+t*.39f,51+i);
    }
}
void ricochet(float u,bool first){
    float recoil=first?0:ease(.0f,.63f,u);
    float swing=first?ease(.04f,.59f,u):1;
    float split=first?0:ease(.31f,.91f,u);
    V pivot={.0f,2.14f,.047f};
    V red=V{1.51f-.58f*swing,.59f-.29f*split,.03f};
    V blue={-1.71f+.84f*swing-2.31f*recoil,.67f+1.14f*recoil,-.23f-1.43f*recoil};
    V elbow=red+V{-.27f-.93f*swing+.59f*split,1.25f+.26f*swing+.11f*split,.31f};
    V at=first?V{-.31f+.71f*swing,1.52f+.16f*swing,2.11f-.22f*swing}:
                 V{-.18f+1.1f*split,1.67f-.27f*recoil,1.74f+1.91f*split};
    V aim=first?pivot+Y*.07f:pivot-X*(.34f*split)+Y*.11f;
    establish(at,aim,first?44:48,.081f-.23f*swing+.29f*split,.41f+.47f*swing,.03f*expf(-sq((t-37.f)*12)));
    Act rush{.21f+.69f*swing,.13f,.12f,.07f,0,elbow,true};
    rush.lean=.31f*swing-.76f*split;rush.turn=.54f*swing-.39f*split;rush.tilt=.28f*split;
    V palm=fighter(true,red,norm(-X-Z*.38f),rush);
    Act swept{.37f,.16f+.34f*recoil,.36f,.21f};
    swept.lean=.22f-.89f*recoil;swept.turn=-.47f+.88f*split;
    swept.tilt=.14f+.42f*recoil;swept.yield=.92f*recoil;
    fighter(false,blue,norm(X+Z*.34f),swept);
    float age=t-36.89f;
    V q=pivot-X*(.084f+1.12f*recoil)+Y*(.34f-.37f*recoil)-Z*.47f*split;
    float grow=ease(-.13f,.21f,age);
    if(grow>.02f){
        gem(q,V{.81f,.85f,.73f}*grow,rgb(0x75c8fc),SHELF,13,8,
            turn(X,Z,age),turn(Y,Z,age),Z,.117f);
        for(int k=0;k<12;k++){
            V p=q+norm(randomVec(51*k+113))*grow*.71f;
            gem(p,{.17f,.29f,.19f},rgb(0x65cef9),ICE,7,4,X,Y,Z,.21f);
        }
    }
    if(!first){
        V base=V{-4.11f,-.16f,-2.27f};
        crag(base,Y*1.91f-X*1.11f,Z,X,2.19f,2.32f,false,67);
        view.weather.x=.74f;
    }
    for(int i=0;i<36;i++){
        V start=V{sn(i+61)*2.34f,3.24f+.91f*sn(81*i+64),-.34f+1.24f*sn(i+44)};
        V p=start+V{sn(142*i+91),.77f,-.21f}*age-Y*2.4f*sq(age);
        float r=(i==0?.79f:.08f+.14f*rnd(173*i))*(.59f+.41f*split);
        gem(p,V{1,.76f,.91f}*r,rgb(0x64c6f4),SHELF,7,4,turn(X,Y,age*3+i),Y,turn(Z,Y,age*3+i),.19f);
    }
    float cloud=sin(kPi*ramp(-.02f,.84f,age));
    if(cloud>.01f)for(int i=0;i<27;i++){
        V v=norm(randomVec(i+32));
        V pos=pivot+v*(.21f+.62f*rnd(17*i+198)*cloud)+Z*.36f;
        haze(pos,.62f*cloud,1.37f,sn(i),HAZE,cloud,i+109);
    }
    burst(pivot,age,.93f,156,-1);
    view.hot.w=.0f;view.cold=vec(palm,.39f);
    view.exposure.x=-.94f*expf(-sq((age-.18f)*4.8f));
}
void powerStroke(bool buildup,float u){
    float draw=buildup?ease(.07f,.81f,u):1.f;
    float shoot=buildup?0:ease(.03f,.86f,u);
    V base={1.77f-.29f*draw,.19f,.24f};
    V perch={-3.84f,2.15f,-.96f};
    V target=perch+Y*.91f+Z*.14f;
    V load=base+V{-.42f+.86f*draw,1.37f+.03f*draw,.14f+.46f*draw};
    V drive=norm(target-load);
    V nose=mix(load,target,.76f*shoot);
    V cam=buildup?V{4.33f-.97f*u,.67f+.43f*smooth(u),2.68f-.17f*u}:
            mix(V{2.98f,1.71f,2.89f},V{-.19f,1.92f,2.31f},shoot);
    V focus=buildup?mix(V{1.11f,1.31f,.28f},base+Y*1.32f,.41f*draw):
                   mix(load-X*.24f,nose+drive*1.11f,.21f+.76f*shoot);
    establish(cam,focus,buildup?46:52,-.089f+.16f*u,.41f+.51f*shoot,.021f*draw);
    crag(perch-Y*2.34f,Y*2.31f,Z,X,2.84f,2.53f,false,431);
    crag(base-Y*1.06f,Y*.97f,Z,X,2.06f,2.46f,true,455);
    Act dive{.81f,.17f,.47f,.39f};dive.turn=.62f;dive.lean=.33f;
    fighter(false,perch,norm(-drive+Z*.39f),dive);
    Act wind{.17f+.82f*shoot,0,.92f,.36f-.25f*shoot,0,load+drive*(1.64f*shoot),true};
    wind.turn=-.93f*draw+1.66f*shoot;wind.lean=-.021f+.31f*shoot;
    V fist=fighter(true,base,norm(-X+Z*.11f),wind);
    V front=mix(fist,nose,ease(.0f,.31f,shoot))+drive*.18f;
    float size=.119f+.371f*draw+.36f*shoot;
    moltenFist(front,drive,Z,size,.32f+.72f*draw+shoot*1.93f,.47f);
    plume(front-drive*.56f,front-drive*2.71f+Y*.24f,size*.81f,74,15,.41f);
    mist(base+Z*.31f,1.31f,.79f+.53f*draw,217,true,17);
    burst(fist,(u-.51f)*.69f,.54f,96,1);
    view.cold=vec(target,.21f);view.hot=vec(front,.83f+.21f*draw);
    view.exposure.x=shoot*.41f;
}
void finalContact(float u){
    const float age=t-40.99167f;
    float clash=ease(-.19f,.018f,age);
    float pin=ease(.03f,.35f,age);
    V point=Y*2.49f;
    V d=norm(V{1,.04f,-.083f});
    V fire=point+d*(.014f+.73f*(1-clash)-.117f*pin);
    V cold=point-d*(.013f+.64f*(1-clash)-.094f*pin);
    V at=point+V{.16f-.41f*u,.084f-.14f*u,1.74f-.44f*u};
    V aim=point+V{-.62f+.61f*clash,.016f,0};
    establish(at,aim,48,-.17f+.26f*u,.71f,.031f*clash);
    glacierFist(cold,d,Z,.43f,1.83f,1);
    moltenFist(fire,-d,Z,.61f,2.43f,.81f);
    if(age>-.043f){
        float flash=ease(-.043f,.04f,age);
        haze(point+Z*.39f,.83f*flash,1.21f,0,GLOW,.97f,54,.73f);
        for(int j=0;j<57;j++){
            float a=tau*rnd(17*j+47);
            V ray=X*cos(a)+Y*sin(a);
            float length=.19f+.76f*rnd(83*j+135);
            V p=point+Z*(.18f+.31f*rnd(123*j))+ray*.14f*rnd(j)+randomVec(37*j)*.053f;
            V tip=p+ray*(length*flash);
            V elbow=mix(p,tip,.43f)+Y*(.073f*sn(j+71));
            brush(p,elbow,tip,.002f+.008f*rnd(41*j),rgb(j%5?0xffce43:0xfcfdfc),LIGHT,9,1);
        }
        burst(point+Z*.24f,age+.012f,.69f,267);
        view.fx.z=.073f*flash+.15f*pin;
    }
    view.hot=vec(fire,.57f+1.17f*clash);view.cold=vec(cold,.57f+.23f*clash);
    view.exposure.x=.36f+.46f*pin;
}
