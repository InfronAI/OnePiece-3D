// The moving front of the ice follows the sleeve in cylindrical coordinates.
// The major cracks fork at a repeatable angle and the fire follows them back.
void frozenCloth(V root,V shaft,V towards,float radius,float length,float frost,float heat){
    V n=norm(towards-shaft*dot(towards,shaft));
    V s=cross(shaft,n);
    auto cylinder=[&](float a,float h,float inc){
        V r=n*cos(a)+s*sin(a);
        return root+shaft*h+r*(radius+inc+.0024f*sin(12*a+h*16)+.003f*cos(a*5-h*33));
    };
    for(int j:{-1,1}){
        V old[7]{};
        for(int i=0;i<=51;i++){
            float a=(i/51.f-.5f)*tau;
            float g=ease(.0f,.47f,frost+.073f*cos(8*a+j));
            for(int k=0;k<=6;k++){
                float v=k/6.f;
                float dist=length*v*j*frost*(.85f+.102f*sin(7*a+j)+.055f*sn(21*i+j)+.047f*sin(a*14));
                V p=cylinder(a,dist,.011f*g+.004f*sn(i+k*13));
                V a0=old[k];old[k]=p;
                if(i&&k&&frost>.01f){
                    float a1=a-tau/51;
                    float d1=length*(v-1.f/6)*j*frost*(.85f+.102f*sin(7*a1+j)+.055f*sn(21*(i-1)+j)+.047f*sin(a1*14));
                    V prev=cylinder(a1,d1,.011f*g+.004f*sn(i-1+(k-1)*13));
                    quad(a0,p,old[k-1],prev,rgb(k==6?0xb5dae8:0x90aec5),FROST);
                    if(k==6&&frost>.15f)streak(a0,p,.0018f,rgb(0xc9faff),EYE);
                }
            }
        }
        for(int i=0;i<12;i++){
            float angle=sn(i+j*39)*1.63f;
            V a=cylinder(angle,0,.019f);
            for(int k=1;k<10;k++){
                float v=k/9.f,h=length*v*j*frost*(.93f+.12f*sn(i+13*j));
                float bend=angle+.41f*sin(v*5+i)+.25f*sn(i*41+k);
                V b=cylinder(bend,h,.019f);
                if(v<heat*(1.19f+.23f*sn(i+11))){
                    streak(a,b,.0072f,rgb(0xbf3213),PEN);
                    streak(a+n*.0015f,b+n*.0015f,.0028f,rgb(0xffb760),LIGHT);
                }else if(frost>.07f&&v<.94f){
                    streak(a,b,.0025f,rgb(0x3c708f),PEN);
                    streak(a+n*.001f,b+n*.001f,.0011f,rgb(0xd2ffff),EYE);
                }
                if(k==5&&i%2==0&&frost>.1f){
                    brush(b,b+shaft*(j*.048f)+s*.026f,cylinder(bend+.28f,h+.085f*j,.019f),.0019f,
                          rgb(heat>.4f?0xff7b3c:0xe0fbff),heat>.4f?LIGHT:EYE);
                }
                a=b;
            }
        }
    }
}
void seal(float u){
    V p=Y*1.48f;
    float catchAt=ease(.0f,.25f,u),freeze=ease(.112f,.73f,u),burn=ease(.622f,.969f,u);
    V tangent=norm(X*.96f+Y*.073f+Z*.09f);
    V normal=norm(Y*.73f+Z*.72f+X*.31f);
    normal=norm(normal-tangent*dot(tangent,normal));
    V along=norm(cross(normal,tangent));
    V palm=p+normal*(.19f+.091f*(1-catchAt))+along*(.093f*catchAt-.122f);
    V at=p+normal*(.99f-.213f*smooth(u))+tangent*(-.213f+.26f*u)+along*(.28f-.17f*u);
    establish(at,p+normal*.128f+along*(.013f+.03f*u),31.5f,-.087f+.227f*smooth(u),.08f,.0021f+.0041f*burn);
    Dye hot(true),ice(false);
    hot.cloth=rgb(0x702536);hot.inner=rgb(0x2e1c2e);
    ice.skin=rgb(0xa57261);
    V cuff=p+tangent*.346f;
    // The shoulder, gathered lining and worn piping run out of frame.
    V bulge=cuff+tangent*.111f+along*.064f;
    loom(cuff-tangent*.054f,bulge+tangent*.47f,normal,
        {{0,.112f,.125f},{.13f,.19f,.191f},{.24f,.237f,.204f},
         {.48f,.302f,.251f},{.76f,.358f,.21f},{1,.303f,.21f}},hot.inner,FABRIC,34,.14f,.31f);
    for(int i=0;i<11;i++){
        V ray=turn(normal,tangent,i*.251f-1.29f);
        V a=bulge-tangent*.073f+ray*.169f;
        V b=bulge+tangent*.316f+ray*.292f;
        brush(a,mix(a,b,.31f)+ray*(.088f+.037f*sn(i)),b,
              i%3?.012f:.006f,i%3?hot.cloth:hot.trim,i%3?FABRIC:IRON,9,1);
    }
    oval(cuff-tangent*.014f,V{.19f,.19f,.227f},hot.cloth,FABRIC,tangent,normal,along);
    for(int j=0;j<3;j++){
        V a=cuff+tangent*(.027f*j-.133f);
        loom(a,a+tangent*.044f,normal,{{0,.195f,.183f},{1,.181f,.174f}},
             j==1?hot.trim:hot.inner,j==1?IRON:FABRIC,21,.04f,.21f);
    }
    loom(p-tangent*.86f,p+tangent*.82f,normal,{{0,.097f,.087f},{.25f,.127f,.123f},
        {.42f,.124f,.123f},{.62f,.128f,.128f},{.75f,.147f,.144f},{1,.124f,.119f}},
        hot.cloth,FABRIC,25,.048f,.16f);
    for(float i:{-.33f,.236f,.284f}){
        V a=p+tangent*i;
        loom(a,a+tangent*.035f,normal,{{0,.144f,.143f},{1,.144f,.143f}},hot.boot,HIDE,22,.035f,.04f);
    }
    frozenCloth(p,tangent,normal,.132f,.71f,freeze,burn);
    for(int i=0;i<12;i++){
        float a=i*2.399963f;V ray=norm(tangent*cos(a)+along*sin(a));
        V point=p+ray*(.18f+.16f*rnd(i))*freeze;
        haze(point+normal*.163f,.156f,1.27f,a,HAZE,.59f*freeze,i,.35f+burn*.41f);
    }
    V direction=norm(along+tangent*(-.38f+.36f*catchAt)-normal*.043f);
    V row=norm(cross(direction,normal));
    gauntlet(palm-direction*.62f+normal*.23f,palm-direction*.084f,normal,ice,freeze*.42f);
    hand(palm,direction,row,normal,ice,-.016f+.318f*catchAt,1.37f,freeze*.32f);
    view.cold=vec(palm+normal*.32f,freeze*.34f);
    view.hot=vec(p+normal*.19f+along*.15f,.04f+.69f*burn);
    for(int j=0;j<24;j++){
        float age=ease(.61f+.27f*rnd(j),1,u);
        if(age<.01f)continue;
        V a=p+normal*.154f+tangent*(sn(j)*.35f)+along*(sn(23*j)*.111f);
        haze(a+normal*.005f,.122f*age,.51f,sn(j),GLOW,.73f*age,713+j,.92f);
    }
}
void frostFist(float u){
    float m=ease(.0f,.41f,u),lock=ease(.08f,.63f,u);
    V handAt=Y*(1.31f+.063f*sin(u*3.4f))+X*(.14f*u-.12f);
    V f=norm(X+Y*(.39f-.63f*m)),out=turn(Z,f,.16f+.84f*lock);
    V row=norm(cross(out,f));
    establish(handAt+V{.62f-.34f*m,.059f-.21f*u,.67f-.11f*u},handAt+f*.016f,
              34-.81f*lock,.29f-.69f*smooth(u),.29f,.0021f);
    V elbow=handAt-X*.431f+Y*.291f;
    sleeve(elbow-X*.38f-Y*.148f,-X*.001f+elbow,f,Z,Dye(false),1);
    gauntlet(elbow,handAt-f*.085f,out,Dye(false),lock);
    hand(handAt,f,row,out,Dye(false),.69f+.31f*m,1.39f,lock);
    for(int j=0;j<17;j++){
        float q=ease(.39f+.31f*rnd(j),.95f,u);
        if(q<.05f)continue;
        V tip=turn(out,f,j*2.399f),a=handAt+tip*.043f-f*(.079f+.042f*sn(13+j));
        crystal(a,a+(tip*(.036f+.056f*rnd(j))-f*(.081f+.167f*rnd(17+j)))*q,.034f*q,j,j*273);
    }
    float shell=ease(.12f,.54f,u);
    if(shell>.01f){
        glacierFist(handAt+f*.118f,f,out,.145f,.247f,shell);
        for(int j=0;j<16;j++){
            V ray=turn(out,f,tau*j/16);
            float age=frac(t*1.53f+rnd(71*j+31));
            V pos=handAt+ray*(.153f+.088f*age)-f*(age*.21f);
            haze(pos,.061f+.06f*rnd(j),.82f,j,CLOUD,.74f*sin(kPi*age)*shell,j);
        }
    }
    view.exposure.x=-.54f*ease(.77f,.99f,u);
    view.cold=vec(handAt+out*.24f,.13f+lock*.72f);
    view.hot.w=.013f;
    burst(handAt,(u-.54f)*.86f,.27f,97,-1);
}
void sight(float u){
    Dye ice(false);
    ice.skin=rgb(0xafd8e8);
    V h=Y*1.63f;float m=smooth(u);
    V face=norm(Z+X*(.45f-.38f*m)-Y*(.19f-.127f*m));
    V collar=h-Y*.162f-face*.058f;
    V eyeLine=h+face*.107f-Y*.006f-X*.036f;
    V at=h+V{-.34f+.245f*m,.016f-.04f*u,.462f-.18f*m};
    establish(at,mix(h-Y*.023f,eyeLine,.34f+.63f*m),32,-.21f+.32f*u,.14f);
    coat(collar-Y*.56f-X*.22f,collar,face,X,1,ice,.83f);
    neckwear(collar,Y,face,X,ice,1);
    portrait(h,face,Y,ice,.43f+.56f*m,-.47f+1.18f*m,.64f*(1-ease(.04f,.35f,u)));
    float sweep=ease(.48f,.92f,u);
    view.exposure.w=.261f*expf(-sq((u-.234f)*4.22f))+.13f*expf(-sq((u-.792f)*6.4f));
    if(sweep>.01f){
        V d=norm(right-look*.164f);
        V p=mix(at,eyeLine,.46f)+right*(sweep*.51f-.21f)-up*.016f;
        glacierFist(p,d,-look,.071f,.19f,1);
        view.exposure.x=-.81f*sweep;
    }
    view.cold=vec(h+Z*.22f+X*(.28f-.31f*m),.33f+.45f*m);
    view.hot.w=.02f;
}
