// The camera stays on the same side of the incoming fire for the splash
// and submerges with the tide runner before looking up at thin ice.
void splashdown(float u){
    float strike=ease(.0f,.28f,u),explode=ease(.21f,.63f,u),wash=ease(.61f,1,u);
    V core=V{.59f,2.07f,.0f}-V{.66f,1.86f,.029f}*strike;
    V runner=V{-1.07f-2.46f*ease(.1f,.76f,u),.51f*sin(u*kPi),.47f+1.06f*u};
    establish({-1.71f-u*.51f,.69f+.14f*u,3.61f+1.31f*wash},Y*(.96f-.28f*u)-X*(.69f-.31f*u),46,
              .17f-.21f*u,.34f,.051f*expf(-sq(10*(u-.26f))));
    view.weather.x=.91f-.83f*wash;
    Act flung{.21f,.26f,.013f,.52f};
    flung.lean=-.67f*explode;flung.tilt=-.45f;flung.yield=.46f+.29f*u;
    fighter(false,runner,X,flung);
    V plumeTop=core+V{1.15f,3.81f,-.14f};
    magma(core+Y*.22f,plumeTop,.94f+.47f*explode);
    for(int i=0;i<43;i++){
        int k=21*i+9;
        float age=frac(u*.73f+rnd(k));
        float power=ease(.13f,.39f,u);
        V pos=core+V{sn(k+7)*1.5f,.19f+age*2.37f,sn(k+3)*.98f}*power;
        haze(pos,(.39f+.53f*rnd(k+4))*power,.77f+.68f*rnd(k+5),sn(k+6),
             i%6==0?SOOT:GAS,.93f*sin(kPi*age),k+61,.92f-.31f*age);
    }
    surf(O,.78f+u*1.44f,.16f+.72f*explode,73);
    jet(core-Y*.23f,norm(-X+Y),1.32f*explode,.54f,u,89);
    burst(O,u-.215f,1.18f,177,1);
    mist({-1.13f,.14f,.88f},2.23f,1.86f*wash,128);
    roller(V{0,0,1.2f+.44f*u},X,Z,7.6f,.14f+1.28f*wash,u*3,181,true);
    view.hot=vec(core,1.73f);
}
void immerse(float u){
    float dive=ease(.02f,.64f,u);
    V body={-.42f+.67f*u,.08f-2.83f*dive,-.13f};
    V front=norm(X-Y*(.37f+.41f*dive)+Z*.21f);
    V lift=norm(cross(norm(cross(front,Y)),front));
    V head=body+lift*1.16f;
    V target=mix(body+Y*.48f,head+front*.39f,dive);
    V bottom=target+V{1.24f-.41f*u,.13f+u*.063f,3.3f-u*1.76f};
    establish(bottom,target,42,.25f-.57f*dive,.38f);
    view.lens.w=dive>.22f?1:0;
    if(dive<.59f){
        roller({-.24f,0,-1.81f},X,Z,9.06f,2.93f,t*4,186,true);
        roller({-.24f,0,.67f},X,Z,6.1f,.51f+.56f*dive,t*5,136,true);
    }
    Act plunge{.71f,.27f,.19f+.74f*u,.59f};
    plunge.tilt=.19f;plunge.lean=.39f;plunge.spread=.98f;
    V palm=fighter(false,body,front,plunge);
    if(dive>.21f){
        view.cold=vec(palm,.47f+u*.58f);
        haze(palm,.38f+.63f*u,1.12f,.037f,GLOW,.59f,22);
        for(int i=0;i<23;i++){
            float v=frac(u*.69f+rnd(59*i));
            V p=palm+V{.43f*sn(i+27)+.12f,v*.69f-.16f,.23f*sn(i+118)};
            haze(p,.11f+.135f*rnd(i*61),.97f,.73f*sn(i),CLOUD,.64f*v*dive,i);
        }
        for(int i=0;i<62;i++){
            float v=frac(rnd(i+59)+u*.39f);
            V p=body+randomVec(i)*V{1.67f,.28f,1.02f}+Y*(v*1.57f);
            float r=.006f+.017f*rnd(i);
            oval(p,V{r,r*1.28f,r},rgb(0x3c8bc4),WAVE,X,Y,Z,7,4);
            slash(p+Y*r,p+Z*r,r*.21f,rgb(0xbff7ff),EYE);
        }
    }
    view.hot.w=0;
}
void seaWall(float u){
    float lift=ease(.1f,.89f,u);
    establish({.06f+.59f*u,.39f+1.46f*u,4.38f+u*.32f},Y*(1.43f+1.41f*lift),46,.03f-.07f*u,.41f,.017f);
    view.weather.x=.59f;
    roller(V{0,0,-2.24f},X,Z,11.68f,4.39f+u*.34f,t*1.87f,36,true);
    for(int i=0;i<17;i++){
        float h=(.21f+.79f*lift)*(3.14f+.88f*sn(43*i+39));
        V base={.55f*(i-8),-.36f,.46f*sn(i+344)};
        crag(base,V{.27f*sn(i*78),h,.24f*sn(i*72)},X,Z,.43f,.54f,false,667+i);
        V point=base+Y*(h*.86f);
        if(i%2)jet(point,Y,h*.43f,.36f,.37f+u*.69f,i*39+7);
        haze(point+Y*.32f,.59f+.19f*rnd(i),1.03f,sn(i),SPRAY,.97f,i*29);
    }
    roller({0,2.49f*lift,.37f},X,Z,8.22f,.87f+.21f*sin(t*7),u*2.84f,78,true);
    view.cold=vec(Y*2,.77f);view.hot.w=.0f;
}
void belowIce(float u){
    view.lens.w=1;
    float m=smooth(u),crack=ease(.16f,.72f,u),rupture=ease(.712f,.967f,u);
    V burn={.23f,.003f,-.24f};
    establish({-.87f+u*.43f,-4.27f+.44f*m,2.09f+.87f*u},burn+Y*(.18f-.63f*m),66,
              .093f-.183f*m,.13f+.41f*rupture,.03f*rupture);
    V a=X*34.f,b=Z*34.f;
    quad(-a-b,a-b,a+b,-a+b,rgb(0x409ecc),UNDERSIDE);
    view.hot=vec(burn,crack*(1.21f+1.72f*m));
    view.cold=vec(V{-.89f,-1,-.24f},.23f+.41f*u);
    {
        V p=V{-1.68f-1.91f*u,-.37f-.42f*rupture,.12f+1.43f*m};
        V axis=norm(-X+Z*(.31f-.38f*m));
        Act swim{.57f,.39f,.033f,.43f};
        swim.lean=.52f+.31f*rupture;swim.tilt=.56f;
        fighter(false,p-Y*.87f,axis,swim);
        // Bubbles rise to the underside of the ice with a lateral current.
        for(int j=0;j<75;j++){
            float age=frac(t*(.61f+.37f*rnd(j+99))+rnd(j+433));
            V q={.72f+2.7f*rnd(33*j)-.74f*age,-1.98f+1.87f*age,
                 -1.02f+2.19f*sn(j*36)+.076f*sin(age*6.28f)};
            float size=(.008f+.041f*sq(rnd(j+177)))*sin(age*kPi);
            if(size>.002f)haze(q,size,1.13f,0,SPRAY,.71f,j+53,.67f);
        }
    }
    for(int j=0;j<19;j++){
        float a=tau*j/19+sn(j)*.19f;
        V p=burn+X*cos(a)*1.12f+Z*sin(a)*.98f;
        V d=norm(p-burn);
        float r=.55f+.93f*rnd(j*51);
        if(rupture>.009f){
            V point=p+d*rupture*1.97f-Y*rupture*r;
            crystal(point,point-Y*r*.59f-d*.26f,.19f*rupture,j,j);
            haze(point,.64f+.67f*rupture,1.26f,sn(j),CLOUD,rupture,j+27,.91f);
        }
    }
    if(rupture>.024f){
        haze(burn-Y*.86f,3.66f,1.48f,0,SPRAY,rupture,31);
        burst(burn-Y*.13f,(u-.73f)*1.2f,.89f,191,-1);
        view.fx.z=.181f*expf(-sq((u-.891f)*14.6f));
    }
    drift({0,-.78f,.47f},{3.97f,2.34f,1.67f},.72f,74);
}
void tiltedShelf(float u){
    float v=smooth(u);
    V pivot={-4.28f,.21f,.14f};
    V edge=norm(X+Y*(.243f+.48f*v)+Z*.008f);
    V normal=norm(cross(Z,edge));
    V top=pivot+edge*3.74f;
    establish({4.89f+u*1.87f,5.64f+.18f*u,12.21f+1.36f*u},Y*(1.18f+.33f*u),43,.071f-.068f*u,.14f,.014f);
    view.weather.x=.24f;
    floe(top,edge,Z,normal,8.31f,5.89f,1.27f,196,false,.123f);
    V stride=pivot+edge*(.64f+3.16f*v);
    Act run{.17f,.89f,.08f,.13f};run.stride=.31f+u*1.57f;
    fighter(false,stride,edge,run);
    for(int j=0;j<13;j++){
        V q={-.47f+sn(j+56)*4.91f,.16f*sn(j*31)+.13f,sn(128*j)*4.32f};
        V a=norm(X+Y*(sn(132*j)*.11f)+Z*sn(j*81));
        floe(q,a,norm(cross(a,Y)),Y,.76f+rnd(19*j)*2.36f,1.41f+rnd(j+337)*1.19f,.34f,j+134);
    }
    shelfSide(1,.62f,.23f,-6.21f,23.61f,14.91f,1.23f,19);
    bank(1,7.31f,25.74f,1.5f);
    jet(pivot+Z*1.42f,norm(Y-X*.57f),1.83f,.72f,u*.71f,61);
    jet(top+Z*2.37f-Y*(top.y-.36f),Y,1.81f,.89f,u*.81f,85);
    surf({-.67f,0,1.37f},2.97f,1.08f,172);
    for(int j=0;j<12;j++){
        float life=frac(u*.82f+rnd(27*j));
        V a=V{3.04f*sn(j),.19f+sin(kPi*life),2.23f+1.86f*rnd(j)};
        V b=a+randomVec(71*j+111)*.49f;
        crystal(a,b,.19f*j/12+.083f,u*6,j);
    }
    float heat=(1-ease(.12f,.69f,u));
    haze(top+edge*1.64f+Z*1.78f,2.91f,.82f,.42f,GLOW,.63f*heat,13,1);
    view.hot=vec(top+X*.61f+Z*.64f,1.93f*heat);
    view.cold=vec(top,.59f);
    roller({-.38f,0,4.84f},X,Z,8.21f,.41f,u*4,77);
}
