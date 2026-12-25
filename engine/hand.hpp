// Finger axis, thumb side and dorsal normal form a local hand basis. Charge
// travels from the cuff to the knuckles at different times along each digit.
void hand(V p,V f,V u,V n,Dye d,float curl,float scale=1,float charge=0){
    f=norm(f);u=norm(u-f*dot(f,u));n=norm(n-u*dot(n,u)-f*dot(n,f));
    auto at=[&](float a,float b,float c){return p+(f*a+u*b+n*c)*scale;};
    const bool gloved=admiralCast()&&d.fire;
    const V baseSkin=gloved?rgb(0x1d1922):d.skin;
    const int baseMat=gloved?HIDE:SKIN;
    const V crease=gloved?rgb(0x0c0a0f):(d.fire?rgb(0x722d32):rgb(0x9a5153));
    const V nail=gloved?rgb(0x2c2734):(d.fire?rgb(0xdb9472):rgb(0xffdbbe));
    auto segment=[&](V a,V b,V normal,float r,float r2,float power,int count){
        int mat=power>.72f?d.element:baseMat;
        V c=power>.72f?d.glow:mix(baseSkin,d.glow,power*.29f);
        loom(a,b,normal,{{-.08f,r*.87f,r*.88f},{.13f,r,r},{.59f,r2*.94f,r2*.95f},
             {.85f,r2,r2},{1.04f,r2*.94f,r2*.86f}},c,mat,count,.019f);
    };
    float palmPower=ease(.2f,.94f,charge);
    loom(at(-.077f,0,0),at(.049f,0,0),n,{{0,.036f*scale,.03f*scale},
         {.32f,.042f*scale,.031f*scale},{.56f,.052f*scale,.032f*scale},
         {.89f,.056f*scale,.028f*scale},{1,.05f*scale,.021f*scale}},
         mix(baseSkin,d.glow,.24f*palmPower),baseMat,16);
    oval(at(-.008f,.028f,-.015f),V{.048f,.025f,.021f}*scale,baseSkin,baseMat,f,u,n,10,7);
    const bool close=len(eye-p)<1.73f*scale;
    int detail=close?12:7;
    for(int i=0;i<4;i++){
        const float h=.039f-.026f*i,l=i==3?.784f:i==2?.94f:i==0?.93f:1.f;
        float flex=sat(curl+(curl-.8f)*.08f*i);
        V tangent=norm(f+u*(h*(1-flex)*8.7f));
        float spread=(.009f-abs(i-1)*.006f);
        V root=at(.039f+spread,h,.006f-.003f*abs(i-1)),a=root;
        float power=ease(.29f+i*.084f,.88f+i*.035f,charge);
        float radius=(i==3?.012f:.0142f)*scale;
        if(close){
            V end=at(-.083f,h*.48f,.023f),lead=root+n*(.015f*scale);
            brush(lead,at(-.012f,h*.76f,.041f),end,.00083f*scale,crease,PEN,9,1);
            brush(lead+u*.005f*scale,at(-.012f,h*.76f+.006f,.04f),end,.0014f*scale,nail,EYE,9,1);
        }
        if(palmPower>.04f){
            V back=at(-.056f,h*.48f,.024f);
            for(int j=0;j<4;j++){
                float w=sat((palmPower-j*.18f)*2);
                if(w<.005f)continue;
                float along=j*.258f;
                V center=mix(back,root,along)+n*(.006f+.013f*along)*scale;
                V dir=norm(-f+n*(.32f+.49f*rnd(j+5*i)));
                V r=V{.026f,.016f,.012f}*(w*scale);
                gem(center,r,d.glow,d.element,7,4,f,u,n,.21f);
                if(!d.fire&&i<3&&j==2)crystal(center,center+dir*(.045f+.03f*rnd(i))*scale*w,.016f*scale*w,float(i),i);
            }
        }
        for(int j=0;j<3;j++){
            float angle=(1.19f+1.38f*j)*flex+.055f*j-.127f*(1-flex)*(j==0);
            V direction=tangent*cos(angle)-n*sin(angle);
            V dorsal=tangent*sin(angle)+n*cos(angle);
            float length=(j==0?.045f:j==1?.028f:.021f)*l*scale;
            V b=a+direction*length;
            float q=sat(power*1.39f-.25f*j);
            V col=q>.72f?d.glow:mix(baseSkin,d.glow,q*.29f);
            int material=q>.72f?d.element:baseMat;
            float r=radius*(1-.079f*j);
            oval(a,V{r*1.06f,r*1.015f,r*1.01f},col,material,direction,u,dorsal,detail,close?7:4);
            segment(a,b,dorsal,r,r*.91f,q,detail);
            if(j==2){
                oval(b,V{r*.71f,r*.92f,r*.87f},col,material,direction,u,dorsal,detail,6);
                if(close&&q<.72f){
                    V tip=b+dorsal*r*.87f-direction*r*.31f;
                    oval(tip,V{r*.73f,r*.64f,r*.132f},nail,SKIN,direction,u,dorsal,10,5);
                    brush(tip-u*r*.55f,tip+direction*r*.22f+dorsal*r*.35f,tip+u*r*.55f,.00054f*scale,crease);
                }
            }else if(close){
                V ridge=a+dorsal*r*1.11f;
                brush(ridge-u*r*.84f,ridge+direction*r*.62f,ridge+u*r*.84f,.0011f*scale,crease);
            }
            a=b;
        }
    }
    V a=at(-.037f,.033f,-.012f),b=at(-.004f,.071f-.022f*curl,-.023f-.018f*curl);
    V c=at(.027f,.09f-.042f*curl,-.03f-.034f*curl);
    V e=at(.056f+.006f*curl,.126f-.128f*curl,-.036f-.032f*curl);
    float thumbPower=palmPower*.59f;
    segment(a,b,n,scale*.025f,scale*.018f,thumbPower,detail);
    segment(b,c,n,scale*.019f,scale*.016f,thumbPower,detail);
    segment(c,e,n,scale*.016f,scale*.014f,thumbPower,detail);
    for(V pt:{b,c,e})oval(pt,V{.016f,.016f,.015f}*scale,baseSkin,baseMat,f,u,n,detail,6);
    if(close)oval(e-n*.012f*scale,V{.01f,.008f,.004f}*scale,nail,SKIN,f,u,n,10,5);
}
// A sewn, tapered sleeve and overlapping strips of leather. A ragged front
// of frost or char appears on the wraps without hiding the fingers.
void gauntlet(V elbow,V wrist,V reference,Dye d,float charge=0){
    V dir=norm(wrist-elbow),side=sideOf(dir,reference),back=cross(side,dir);
    float m=d.fire?1.12f:1.f;
    loom(elbow,wrist,back,{{-.07f,.062f*m,.068f*m},{.09f,.092f*m,.081f*m},
        {.29f,.086f*m,.079f*m},{.52f,.062f*m,.058f*m},{.85f,.046f*m,.041f*m},
        {1.05f,.034f*m,.032f*m}},d.skin,SKIN,14);
    if(admiralCast()){
        // Clean tailored Marine Admiral suit forearm sleeve (white for Kuzan, crimson for Sakazuki).
        loom(elbow,wrist,back,{{-.12f,.088f*m,.091f*m},{.15f,.108f*m,.106f*m},
            {.55f,.091f*m,.087f*m},{.92f,.072f*m,.068f*m},{1.01f,.064f*m,.061f*m}},
            d.cloth,FABRIC,16,.052f,.14f);
        V cuffCol=d.fire?rgb(0x1d1922):rgb(0x1f3a66);
        loom(mix(elbow,wrist,.88f),wrist,back,{{0,.074f*m,.070f*m},{1,.066f*m,.062f*m}},
            cuffCol,d.fire?HIDE:FABRIC,14,.022f);
    }else{
        loom(elbow,wrist,back,{{-.16f,.068f*m,.072f*m},{.04f,.105f*m,.11f*m},
            {.12f,.117f*m,.119f*m},{.16f,.098f*m,.099f*m},{.23f,.124f*m,.108f*m},
            {.345f,.096f*m,.091f*m}},d.cloth,FABRIC,16,.083f,.12f);
        for(int i=0;i<7;i++){
            float v=.27f+i*.088f,r=(.098f-.0073f*i)*m;
            V a=mix(elbow,wrist,v),b=mix(elbow,wrist,v+.122f)+side*.005f;
            loom(a,b,back,{{0,r,r*.93f},{.29f,r*1.008f,r*.91f},{1,r*.911f,r*.86f}},
                 i==6?d.trim:i%3==0?d.band:d.boot,i==6?IRON:HIDE,14,.032f,.12f);
        }
    }
    if(charge>.05f)for(int i=0;i<11;i++){
        V ray=turn(side,dir,i*tau/11);
        float q=ease(.12f*rnd(i),.8f+.2f*rnd(i*7),charge);
        V a=wrist-dir*.028f+ray*.046f*m;
        V b=a+(ray*(.078f+.046f*sn(i))*m-dir*(.112f+.179f*rnd(i)))*q;
        blade(a,mix(a,b,.63f)+ray*.035f*q,b,cross(ray,dir),ray,.041f*q,d.glow,d.element,6,.43f);
        if(!d.fire&&q>.38f&&i%2){
            crystal(a,mix(a,b,1.38f)+ray*.026f*q,.024f*q,i,i);
        }
    }
}
