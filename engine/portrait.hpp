// Original silhouettes: a silver-haired tide runner with a swept ponytail,
// and a copper-bearded forge keeper with a high knot and a braid.
struct Dye {
    bool fire;
    V skin, lip, hair, hairTip,cloth,lining,inner,trim,glow,boot,band;
    int element;
    explicit Dye(bool hot):fire(hot),
        skin(rgb(admiralCast()?(hot?0xc58865:0xc89a78):(hot?0xc87b58:0xf5b896))),
        lip(rgb(admiralCast()?(hot?0x6d3632:0x8c594c):(hot?0x6d3031:0x973e4a))),
        hair(rgb(admiralCast()?(hot?0x16141a:0x16151c):(hot?0x331a28:0xd2e6f2))),
        hairTip(rgb(admiralCast()?(hot?0x2b2731:0x2a2936):(hot?0x963327:0xf9fbff))),
        cloth(rgb(admiralCast()?(hot?0x7c1724:0xebf0f7):(hot?0xb72c28:0x9cbddb))),
        lining(rgb(admiralCast()?(hot?0xedf1f7:0x1c2c4a):(hot?0xe45021:0xe7f3ff))),
        inner(rgb(admiralCast()?(hot?0xc83926:0x1e4072):(hot?0x471e31:0x13355a))),
        trim(rgb(admiralCast()?0xe3be4b:(hot?0xf4a23d:0x63eef5))),
        glow(rgb(hot?0xff6220:0x35d7fb)),
        boot(rgb(admiralCast()?(hot?0x1a1720:0x242a36):(hot?0x251529:0x112040))),
        band(rgb(admiralCast()?(hot?0xe3769a:0x5a9e91):(hot?0x66302c:0x106586))),
        element(hot?LAVA:ICE){}
};
void portrait(V head,V forward,V upHint,Dye d,float grit,float gaze=0,float blink=0,
              float jawOpen=0,V strandLag=O){
    V f=norm(forward),s=norm(cross(upHint,f)),u=norm(cross(f,s));
    float vowelWidth=1.f,accent=0;
    if(performanceFrame>=0){
        float tone=0,smile=0;
        if(admiralCast()){
            auto cue=AdmiralVoice::at(int(roundf(t*60.f)),d.fire);
            tone=cue.jaw/255.f;
            smile=cue.spread/255.f;
            accent=cue.force/255.f;
        }else{
            auto cue=StraitVoice::at(performanceFrame,d.fire);
            tone=cue.jaw/255.f;
            smile=cue.spread/255.f;
            accent=cue.force/255.f;
        }
        if(tone>.023f){
            jawOpen=max(jawOpen*(1.f-.64f*accent),min(1.f,.02f+tone*1.171f));
            vowelWidth=.713f+.448f*smile+.061f*accent;
        }
        grit=min(1.f,grit+.271f*accent);
        blink=sat(blink+.097f*accent);
    }
    const float wide=d.fire?1.14f:.963f;
    const V line=rgb(0x1a111e),shadow=rgb(d.fire?0x733933:0xb16358);
    auto at=[&](float x,float y,float z){return head+s*(x*wide)+u*y+f*z;};
    // Forehead, temples, orbital ridge and the tapered planes of the jaw.
    struct Slice {float y,width,front,back;};
    const float jaw=d.fire?.092f:.076f;
    const Slice skull[]={
        {-.138f,.025f,.089f,.051f},{-.124f,.058f,.102f,.013f},{-.088f,jaw,.105f,-.044f},
        {-.052f,.096f,.111f,-.087f},{-.022f,.106f,.113f,-.1f},
        {.006f,.106f,.108f,-.116f},{.037f,.11f,.115f,-.123f},
        {.081f,.106f,.111f,-.117f},{.116f,.086f,.089f,-.103f},
        {.142f,.046f,.046f,-.067f},{.148f,.006f,.006f,-.008f}};
    constexpr int sides=28;
    Point last[sides+1]{};
    for(int i=0;i<11;i++){
        auto ring=skull[i]; Point prev={},old={};
        for(int j=0;j<=sides;j++){
            float a=tau*j/sides;
            float q=cos(a),x=sin(a);
            float z=q>0?ring.front*powf(q,.69f):-ring.back*q;
            float fall=jawOpen*.018f*ease(-.049f,-.136f,ring.y);
            V p=at(x*ring.width,ring.y-fall,z);
            V normal=norm(s*x*(q>0?.8f:1.f)+f*q+u*(.15f+(i>7?(i-7)*.45f:0.f)-(i<4?(4-i)*.21f:0.f)));
            Point now={p,normal},down=last[j];
            if(i&&j)patch(prev,now,down,old,d.skin,SKIN);
            old=down;prev=now;last[j]=now;
        }
    }
    // A slightly recessed eye is drawn on a curved face plane.
    for(float k:{-1.f,1.f}){
        auto face=[&](float x,float y,float extra=.0f){
            float dx=x/.109f;
            float z=.115f*powf(max(.001f,1-dx*dx),.339f);
            return at(k*x,y,z+extra);
        };
        oval(at(k*.104f,-.019f,-.004f),{.019f,.033f,.024f},d.skin,SKIN,s,u,f,10,7);
        brush(at(k*.122f,-.029f,.006f),at(k*.13f,.015f,.018f),at(k*.112f,.002f,.012f),.0028f,shadow);
        if(!admiralCast()){
            V ear=at(k*.112f,-.048f,.012f);
            arc(ear,s,u,.012f,.003f,d.trim,IRON,0,tau,15);
            if(!d.fire)tube(ear-u*.011f,ear-u*(.054f+.008f*sin(t*21+k))+s*.006f,.006f,0,d.trim,IRON,5);
        }
        const float visibility=dot(norm(eye-head),norm(f*.75f+s*k*.66f));
        if(visibility<.105f)continue;
        float open=(d.fire?.79f:1.f)*(1-.31f*grit)*(1-blink);
        float brow=.028f-.012f*grit;
        V in=face(.013f,-.007f,.004f),tip=face(.088f,.007f,.004f);
        V m0=face(.046f,.017f*open,.008f),m1=face(.045f,-.022f*open,.008f);
        V top0=O,bot0=O;
        for(int j=0;j<=10;j++){
            float v=j*.1f;
            V top=bez(in,m0+u*.008f*open,tip,v),bot=bez(in,m1-u*.009f*open,tip,v);
            if(j&&open>.11f)quad(top0,top,bot,bot0,rgb(0xfff7eb),EYE);
            top0=top;bot0=bot;
        }
        float pupil=.043f+k*gaze*.008f;
        V iris=face(pupil,.0007f,.0064f);
        V horizontal=norm(s*k-f*.29f);
        if(open>.13f){
            float irisH=.0125f*open;
            V irisCol=admiralCast()?rgb(0x2d2428):d.glow;
            oval(iris,{.0127f,irisH,.003f},line,PEN,horizontal,u,f,14,6);
            oval(iris+f*.002f,{.0104f,irisH*.86f,.002f},irisCol,EYE,horizontal,u,f,13,6);
            oval(iris+f*.004f+u*.001f,{.0056f,.74f*irisH,.0016f},line,PEN,horizontal,u,f,10,5);
            oval(iris+f*.006f+u*(.42f*irisH)+s*.003f,{.0025f,.0025f,.001f},rgb(white),EYE);
        }
        brush(in+f*.004f,m0+u*.008f*open+f*.005f,tip+f*.004f,.0029f,line);
        brush(in+f*.003f,m1-u*.009f*open+f*.005f,tip+f*.003f,.00135f,line);
        tri(tip+f*.003f,face(.073f,.011f,.009f),face(.094f,.021f,.006f),line,PEN);
        brush(face(.014f,brow-.009f,.007f),face(.061f,brow+.015f,.014f),
              face(.093f,brow+.023f,.013f),d.fire?.0075f:.005f,
              admiralCast()?rgb(0x16141a):rgb(d.fire?0x2b1920:0x344464),PEN,10,.41f);
        brush(face(.021f,-.019f,.004f),face(.065f,-.027f,.005f),face(.086f,-.012f,.002f),.0014f,shadow);
        if(!admiralCast()){
            if(d.fire){
                for(int i=0;i<4;i++){
                    V p=face(.064f+i*.006f,-.036f-i*.002f,.009f);
                    slash(p,p-u*(.012f+sn(i)*.005f)-s*k*.003f,.0012f,shadow,PEN);
                }
                V a=face(.087f,-.039f,.006f);
                tri(a,at(k*.071f,-.113f,.076f),at(k*.043f,-.106f,.109f),d.hair,HAIR);
                blade(a+u*.016f,at(k*.087f,-.096f,.079f),at(k*.018f,-.17f,.12f),s,f,.026f,d.hair,HAIR);
            }else{
                for(int j=0;j<2;j++){
                    V a=face(.084f,-.022f-.009f*j,.004f);
                    tri(a,face(.05f+j*.009f,-.056f-.004f*j,.008f),a+u*.008f,d.band,PEN);
                }
            }
        }else if(d.fire){
            // Rugged cheekbone & jaw crease for Admiral Sakazuki.
            brush(face(.038f,-.042f,.007f),face(.069f,-.074f,.009f),face(.082f,-.096f,.005f),.0024f,shadow);
        }
    }
    V nose=at(0,-.045f,.144f);
    for(float sign:{-1.f,1.f}){
        V wing=at(.017f*sign,-.054f,.114f);
        tri(at(0,.021f,.115f),nose,wing,d.skin,SKIN);
        tri(nose,at(0,-.057f,.112f),wing,shadow,SKIN);
    }
    brush(at(-.013f,-.052f,.117f),at(.0f,-.055f,.136f),at(.011f,-.054f,.118f),.0016f,shadow);
    V cornerA=at(-.044f,-.082f,.102f),cornerB=at(.044f,-.082f,.102f);
    V lip=at(0,-.069f,.127f);
    if(jawOpen>.012f){
        V a=at(-.044f*vowelWidth,-.082f-.004f*jawOpen,.115f);
        V b=at( .044f*vowelWidth,-.082f-.004f*jawOpen,.115f);
        V high=lip+u*(.009f*jawOpen)+f*.011f;
        V low=lip-u*(.021f+.067f*jawOpen)+f*.011f;
        V top0=a,bot0=a,teeth0=a;
        for(int j=1;j<=18;j++){
            float k=j/18.f;
            V top=bez(a,high,b,k),bot=bez(a,low,b,k);
            V teeth=mix(top,bot,.25f)+f*.0009f;
            quad(top0,top,bot,bot0,rgb(0x431e29),PEN);
            quad(top0+f*.0009f,top+f*.0009f,teeth,teeth0,rgb(0xffebcc),EYE);
            top0=top;bot0=bot;teeth0=teeth;
        }
        brush(a,high,b,.0027f,line,PEN);
        brush(a,low,b,.0023f,d.lip,PEN);
    }else brush(cornerA,lip,cornerB,.0026f,d.lip);
    if(grit>.32f&&jawOpen<=.012f){
        float h=.004f+.008f*grit;
        brush(cornerA,lip-u*.005f,cornerB,h,line,PEN,14,1);
        brush(cornerA,lip-u*.004f+f*.003f,cornerB,h*.55f,rgb(0xffe4cd),EYE,12,1);
    }
    float chinDrop=.0191f*jawOpen;
    brush(at(-.022f,-.104f-chinDrop,.106f),at(0,-.095f-chinDrop,.114f),at(.022f,-.104f-chinDrop,.106f),.0017f,shadow);
    if(!admiralCast()){
        if(d.fire)for(int j=-4;j<=4;j++){
            float k=j*.011f;
            blade(at(k,-.104f+.004f*abs(j)-chinDrop,.109f),at(k,-.151f-chinDrop,.111f),at(k*.68f,-.191f+abs(j)*.011f-chinDrop,.092f),s,f,.015f,
                  j%3==0?rgb(0x58232a):d.hair,HAIR);
        }
        // A wind-driven crest and side locks. The bang roots ride the forehead,
        // while individual tips lag the turn and the long tail follows behind.
        oval(at(0,.061f,-.046f),{.127f*wide,.111f,.123f},d.hair,HAIR,s,u,f,18,11);
        for(int i=0;i<21;i++){
            float a=(i-10)*.276f,k=sin(a),z=cos(a);
            V radial=s*k+f*z,width=s*z-f*k;
            V root=at(.055f*k,.125f,.042f*z-.011f);
            V side=at(.138f*k,.122f,.137f*z-.014f);
            float fan=sin(t*12.3f+i*.67f)*.012f;
            float h=d.fire?.23f+.045f*sn(i):.093f+.076f*sn(i);
            V end=at(.144f*k,h+fan-.172f*max(-z,.0f),-.124f+.05f*z-.093f*rnd(i));
            end+=strandLag*(.149f+.044f*sn(i+172));
            blade(root,side+u*(d.fire?.112f:.045f),end,width,radial,.036f,
                  i%4==0?d.hairTip:d.hair,HAIR);
        }
        for(int j=-5;j<=5;j++){
            float x=j*.0187f;
            float m=fabsf(j*.2f);
            V r=at(.61f*x,.142f-.024f*m+.012f*sn(j+11),.021f-.045f*m);
            V b=at(x-.064f,.168f+sn(j+71)*.014f,.191f-.048f*m);
            V e=at(x-.005f+.012f*sin(t*11+j*.55f),d.fire?.077f+.043f*sn(j):.053f-.119f*m*m+.042f*sn(j+63),
                   .135f-.052f*m);
            blade(r,b,e,s,f,.037f+sn(j+12)*.009f,j%3?d.hair:d.hairTip,HAIR,8);
            if(j%2==0)brush(r+u*.02f,b-f*.012f,e,.0013f,d.fire?d.hairTip:d.band,PEN,8,1);
        }
        for(float side:{-1.f,1.f}){
            for(int i=0;i<6;i++){
                float v=i/5.f;
                V a=at(side*(.069f+v*.016f),.113f,.073f-.112f*v);
                V b=at(side*(.134f+.019f*sn(i)),.064f,.103f-.138f*v);
                V c=at(side*(.114f+.043f*v),-.037f-.078f*rnd(9+i),.076f-.251f*v-.022f*sin(t*11+i));
                blade(a,b,c,f,s*side,.031f,i%3?d.hair:d.hairTip,HAIR);
                brush(a,b+s*side*.008f,c,.00165f,d.fire?line:rgb(0x5f7895),PEN,9,1);
            }
        }
        V knot=at(0,d.fire?.172f:.091f,-.127f);
        oval(knot,{.081f,.071f,.085f},d.hair,HAIR,s,u,f);
        tube(knot-f*.038f,knot-f*.064f,.054f,.056f,d.trim,IRON,11);
        for(int j=0;j<11;j++){
            float length=d.fire?.267f:.51f;
            V end=knot-f*(length*(.71f+rnd(j)*.45f))+s*(sn(j+18)*.107f)
                   +u*(.082f*sin(t*13+j*.36f)-.078f+rnd(j)*.049f);
            end+=strandLag*(.89f+.11f*sn(j+72));
            V bow=knot-f*.213f+u*(.121f+.063f*sn(j))+strandLag*.346f;
            blade(knot-f*.058f,bow,end,
                  turn(s,f,j*.58f),turn(u,f,j*.58f),.033f,j%4?d.hair:d.hairTip,HAIR);
        }
    }else if(!d.fire){
        // Admiral Aokiji (Kuzan): voluminous black curly afro-like hair + teal quilted sleep mask on forehead.
        brush(at(-.028f,-.123f-chinDrop,.102f),at(0,-.131f-chinDrop,.106f),at(.028f,-.123f-chinDrop,.102f),.0035f,d.hair);
        brush(at(-.029f,-.063f,.118f),at(0,-.059f,.129f),at(.029f,-.063f,.118f),.0018f,d.hair);
        oval(at(0,.056f,-.038f),{.142f*wide,.112f,.132f},d.hair,HAIR,s,u,f,18,11);
        // Sculpted curly locks wrapping crown, temples, sides, and nape.
        for(int i=0;i<26;i++){
            float a=tau*i/26.f;
            float ring=(i%2)?1.f:.76f;
            float ca=cos(a),sa=sin(a);
            if(ca>.54f && ring>.8f)continue; // leave forehead open for sleep mask
            float yOff=ca>.2f?.088f:(.038f-.108f*max(0.f,-ca)+.032f*sn(i+9));
            float rCurl=.054f+.019f*rnd(i+3);
            V lag=strandLag*(.19f+.08f*rnd(i+51));
            V c=at(sa*(.142f*ring),.002f+yOff,-.034f+ca*.114f*ring)+lag;
            oval(c,{rCurl*1.12f,rCurl,rCurl*1.06f},i%3?d.hair:d.hairTip,HAIR,s,u,f,10,7);
        }
        for(float k:{-1.f,1.f}){
            for(int j=0;j<5;j++){
                float v=j/4.f;
                V lag=strandLag*(.25f+.12f*v);
                V c=at(k*(.128f+.030f*sin(v*2.6f)),.052f-.152f*v,.006f-.088f*v)+lag;
                oval(c,{.054f,.056f,.055f},j%2?d.hair:d.hairTip,HAIR,s,u,f,10,7);
            }
        }
        // Teal-green quilted sleeping mask pushed up on forehead + dark elastic strap.
        V maskCenter=at(0,.088f,.095f);
        V maskUp=norm(u*.84f-f*.54f),maskFwd=norm(f*.84f+u*.54f);
        oval(maskCenter,{.096f*wide,.046f,.026f},rgb(0x1e3836),HIDE,s,maskUp,maskFwd,16,9);
        oval(maskCenter+maskFwd*.006f,{.088f*wide,.038f,.022f},d.band,FABRIC,s,maskUp,maskFwd,16,9);
        for(int q=-2;q<=2;q++){
            V a=maskCenter+s*(q*.028f*wide)+maskUp*.029f+maskFwd*.022f;
            V b=maskCenter+s*(q*.028f*wide)-maskUp*.029f+maskFwd*.022f;
            streak(a,b,.0018f,rgb(0x285651),PEN);
        }
        arc(at(0,.076f,-.018f),s,f,.136f*wide,.009f,rgb(0x1f2833),HIDE,0,tau,22);
    }else{
        // Admiral Akainu (Sakazuki): thick short cropped black hair + iconic white Marine cap (worn before frame 1490).
        oval(at(0,.076f,-.016f),{.122f*wide,.106f,.128f},d.hair,HAIR,s,u,f,18,11);
        oval(at(0,.105f,.032f),{.106f*wide,.062f,.095f},d.hair,HAIR,s,u,f,16,9);
        for(int j=-3;j<=3;j++){
            float x=j*.025f;
            V r=at(x,.136f,.045f),b=at(x,.118f,.115f),e=at(x,.072f-.008f*abs(j),.112f);
            blade(r,b,e,s,f,.022f,j%2?d.hair:d.hairTip,HAIR,6);
        }
        for(float k:{-1.f,1.f}){
            oval(at(k*.098f,.042f,.004f),{.034f,.062f,.062f},d.hair,HAIR,s,u,f,10,6);
        }
        bool hasCap=(t*60.f<1490.f);
        if(hasCap){
            V capBase=at(0,.078f,-.012f);
            V capUp=norm(u*.95f-f*.31f),capFwd=norm(f*.95f+u*.31f);
            // White structured Marine cap crown + blue band + dark navy peak visor.
            V capWhite=rgb(0xf0f3f7),capDark=rgb(0x1c2536),capBlue=rgb(0x1e4074);
            loom(capBase-capUp*.012f,capBase+capUp*.095f,capFwd,
                 {{0,.123f*wide,.129f},{.32f,.127f*wide,.133f},{.78f,.121f*wide,.126f},{1,.089f*wide,.094f}},
                 capWhite,FABRIC,22);
            oval(capBase+capUp*.092f,{.101f*wide,.024f,.108f},capWhite,FABRIC,s,capUp,capFwd,16,7);
            loom(capBase-capUp*.015f,capBase+capUp*.016f,capFwd,
                 {{0,.126f*wide,.132f},{1,.125f*wide,.131f}},capBlue,FABRIC,22);
            // Front peaked visor brim curving over his eyes.
            V brimTip=capBase-capUp*.034f+capFwd*.214f;
            V brimL=capBase-capUp*.014f+capFwd*.078f-s*(.112f*wide);
            V brimR=capBase-capUp*.014f+capFwd*.078f+s*(.112f*wide);
            V brimFL=brimTip-s*(.078f*wide)-capFwd*.025f;
            V brimFR=brimTip+s*(.078f*wide)-capFwd*.025f;
            quad(brimL,brimFL,brimFR,brimR,capWhite,FABRIC);
            quad(brimL-capUp*.009f,brimR-capUp*.009f,brimFR-capUp*.009f,brimFL-capUp*.009f,capDark,HIDE);
            brush(brimL,brimTip,brimR,.0045f,capDark);
        }
    }
}
