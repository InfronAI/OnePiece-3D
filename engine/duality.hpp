// Ice fracture glass. Larger, blade shaped pieces lead the flakes, widening
// into a cone along the axis of the impact. The warm edge grows from inside.
void splinterFan(V p,V direction,float age,float width,float power,int seed,bool onFire){
    if(age<0||age>1.69f)return;
    V side=sideOf(direction,Y),v=cross(side,direction);
    for(int j=0;j<106;j++){
        int k=j*83+seed;
        float a=2.399963f*j;
        V ray=side*cos(a)+v*sin(a);
        float life=age*(.84f+.39f*rnd(k))+sn(k+61)*.08f;
        if(life<0||life>1.3f)continue;
        V speed=(ray*(1.9f+4.87f*rnd(k+71))+direction*(1.06f+2.49f*sn(k+76)))*power;
        V pos=p+ray*(width*rnd(k+41))+speed*life-Y*4.63f*life*life;
        if(dot(pos-eye,look)<.83f)continue;
        V x=turn(ray,direction,life*(5.37f+11*rnd(k+34)));
        V y=turn(direction,x,a+life*6.51f);
        V z=cross(x,y);
        float r=(.046f+.23f*sq(rnd(k+84)))*(1-ease(.39f,1.19f,life))*power;
        if(r<.008f)continue;
        V col=onFire?mix(rgb(0x418dc7),rgb(0xff893e),rnd(k+611)):rgb(0x7fcdfc);
        gem(pos,V{1.17f,.36f,.78f}*r,col,onFire&&j%3==0?EMBER:SHELF,6,4,x,y,z,.28f);
        if(j%3==0)slash(pos+x*r,pos-y*.27f*r,r*.057f,rgb(white),EYE);
        if(j%11==1)haze(pos,1.93f*r,1.74f,a,onFire?GAS:SPRAY,.76f,k,.84f);
    }
}
void breakout(float u,bool second){
    float grow=second?ease(.54f,.86f,u):ease(.067f,.36f,u);
    float lunge=second?ease(.34f,.92f,u):ease(.26f,.88f,u);
    float hitch=ease(.0f,.33f,u);
    V origin=second?V{3.37f,.047f,.16f}:V{3.24f,.3f,-.32f};
    V focus=origin+Y*1.34f;
    V heading=norm(-X+Z*(second?.29f:.43f)+Y*(second?.28f+.21f*lunge:.063f-.23f*lunge));
    V tip=focus+heading*(second?1.79f+3.91f*lunge:1.86f+4.28f*lunge)+Y*(.46f*grow+(second?0:.94f));
    V blue={-4.17f-1.17f*lunge,.97f,.21f};
    V aim=second?mix(focus,tip-heading*1.31f,grow):
           mix(focus+heading*1.36f,tip-heading*.32f-Y*.19f,sat(.61f*hitch+.39f*lunge));
    V camera=second?aim+V{-3.81f+1.63f*lunge,-.36f-.86f*lunge,2.97f+2.47f*lunge}:
            aim+V{-2.81f+2.17f*lunge,.82f-.34f*lunge,1.61f+3.54f*hitch+1.29f*sin(kPi*lunge)};
    establish(camera,aim,47,second?.17f-.41f*lunge:-.063f+.12f*sin(kPi*u),
               .32f+.39f*grow,.031f*expf(-sq((u-.26f)*9)));
    Act release{.36f+.61f*hitch,.07f,.96f,.39f*(1-hitch)};
    release.turn=-.71f+1.33f*hitch;release.lean=.27f;
    V palm=fighter(true,origin,heading,release);
    if(second){
        for(int i=0;i<12;i++){
            V root=origin+V{sn(i*31)*2.52f,-.31f,-1.33f+sn(52*i)*1.82f};
            crag(root,Y*(.55f+.41f*rnd(182*i)),Z,X,.78f,.89f,true,i*19+31);
        }
        V a=mix(focus,tip,.36f+.49f*grow);
        moltenFist(a,heading,Z,(.27f+.63f*hitch)*(1-grow),1.42f,.58f);
        mist(origin-Z*.6f,2.42f,2.36f,708,true,38);
        float front=1-ease(.079f,.31f,u);
        if(front>.005f){
            V crest=mix(camera,focus,.61f)-Y*.91f;
            roller(crest-X*.41f+Y*front*.17f,right,-look,5.1f,1.69f*front,t*6,37,true);
            splinterFan(crest,Y,u*2.34f,1.29f,.47f,98,false);
        }
        burst(focus+heading*1.27f,(u-.49f)*2.03f,1.43f,163,1);
    }else{
        float amount=1-ease(.16f,.51f,u);
        V p=focus+heading*1.42f;
        if(amount>.003f){
            oval(p,V{1.74f,1.76f,1.78f}*amount,rgb(0xe24c1a),LAVA,X,Y,Z,28,15);
            for(int j=0;j<79;j++){
                V d=norm(randomVec(82*j+15));
                float radius=1.65f+.83f*hitch*rnd(j+52);
                V v=p+d*radius;
                if(j%3==0)haze(v,.41f+.43f*rnd(j),1.21f,j,GAS,.86f*amount,j,.93f);
                float s=amount*(.13f+.37f*rnd(j+82));
                if(s>.014f)gem(v,V{1,.63f,.58f}*s,rgb(0xbae5fb),j%5?SHELF:EMBER,6,4,
                       turn(X,d,u*7),turn(Y,d,u*7),turn(Z,d,u*7),.33f);
            }
            view.fx.z=.19f*expf(-sq((u-.18f)*9));
        }
        splinterFan(p,heading,(u-.082f)*1.67f,1.54f,1.52f,731,true);
        burst(p,(u-.08f)*1.74f,1.71f,312);
        V incline=norm(X-Y*.23f);
        floe(blue-Y*.13f,incline,Z,norm(cross(Z,incline)),7.86f,4.03f,1.64f,78);
        Act step{.07f,.26f,.12f,.39f};step.lean=-.66f;step.yield=.91f;step.spread=.93f;
        fighter(false,blue,norm(tip-blue-Y*.81f),step);
    }
    if(grow>.02f){
        float scale=second?1.26f*grow:grow*(1.15f+.071f*sin(kPi*lunge));
        jaws(tip,heading,scale,.16f+.83f*ease(second?.71f:.19f,second?.93f:.56f,u),.11f*sin(u*4.67f));
        plume(tip-heading*scale*1.71f,palm,scale*.49f,89,11,.59f);
    }
    view.hot=vec(tip,1.04f+grow*.47f);view.cold=vec(blue,.21f);
}
void wingRise(bool second,float u){
    float m=ease(.16f,.83f,u),rise=ease(.33f,.97f,u);
    float escort=ease(.0f,.76f,u);
    V base={-2.16f,.38f,.02f};
    V actor=base+X*.17f*m+Y*(.11f*sin(3.07f*u));
    V crest=actor+V{.86f+2.38f*rise,1.17f+1.11f*rise,.12f-.56f*rise};
    V aim=mix(actor+Y*1.39f+X*.29f,crest-X*1.31f,.13f+.68f*escort);
    V at=aim+V{1.63f+1.07f*rise,-.33f+1.23f*m,1.1f+4.56f*m};
    establish(at,aim,second?41:47,.17f-.37f*escort,.26f+.39f*sin(kPi*m),.012f*m);
    Act send{.11f+.87f*m,.0f,.29f+.7f*m,.39f*(1-rise)};
    send.turn=-.76f+.86f*m;send.lean=-.32f+.27f*m;send.tilt=.19f-.29f*rise;
    send.look=.27f-.29f*rise;send.spread=.78f;
    V handAt=fighter(false,actor,X,send);
    V line=norm(X+Y*(.36f-.49f*rise)-Z*.09f);
    float size=rise*(second?.94f:.81f);
    if(size>.03f)falcon(crest,line,size,1.54f+u*1.44f,.29f-.61f*u,ease(.29f,.77f,u));
    view.weather.x=.84f;
    V dir=norm(X-.21f*Y);
    floe(base-Y*.096f,dir,Z,norm(cross(Z,dir)),8.61f,6.77f,2.37f,417,false,.093f);
    for(int j=0;j<8;j++){
        float x=-6.61f-2.19f*rnd(14*j);
        V p={x,.01f,j*1.57f-7.37f};
        crag(p,Y*(4.37f+sn(j+23)*1.23f)-X*2.73f,Z,X,1.54f,1.79f,false,72+j*53);
    }
    for(int j=0;j<29;j++){
        float life=frac(t*1.4f+rnd(139*j));
        V v=norm(randomVec(j*23+18));
        V p=handAt+v*((.47f+2.31f*life)*m)-line*(.86f*m);
        haze(p,(.11f+.38f*rnd(j+74))*m,1.47f,j,SPRAY,.86f*sin(kPi*life),j);
        if(m>.011f)crystal(p,p-line*.33f*m,.079f*m*rnd(j),t*3+j,j);
    }
    burst(handAt,(u-.34f)*1.22f,.89f,167,-1);
    haze(crest,.94f*m,1,0,GLOW,.93f*(1-rise),61);
    view.cold=vec(handAt,.36f+.47f*m);view.hot.w=0;
}
void flyby(bool frontal,bool near,float u){
    float m=smooth(u);
    V target={5.83f*(u-.5f),4.13f+.67f*sin(kPi*u),.46f*m};
    V axis=norm(X+Y*(.18f-.46f*m)+Z*(frontal?.16f:.41f));
    V aim=target-axis*(near?.44f:.99f);
    V at;
    if(frontal)at=aim+axis*(6.49f-1.77f*m)+Y*(1.04f-1.61f*m)+Z*(1.77f-2.93f*m);
    else if(near)at=aim+V{.39f+.51f*sin(m*kPi),.26f-.36f*u,2.79f-1.64f*m};
    else at=aim+V{2.46f-.77f*m,2.97f-3.96f*m,4.51f-1.43f*m};
    establish(at,aim+X*(near?.41f-.19f*m:.0f),near?38:53,.22f-.39f*u,.49f+.31f*m);
    float roll=frontal?.19f-.46f*m:.54f-.76f*m;
    float phase=near?2.68f+u*2.19f:1.77f+u*5.09f;
    float dim=near?.86f:frontal?.97f:.94f;
    falcon(target,axis,dim,phase,roll);
    view.weather.x=.89f;
    if(frontal){
        V ledge={-4.18f,.81f,-.31f};
        floe(ledge,X,Z,Y,5.93f,6.51f,1.6f,18);
        fighter(false,ledge,X,Act{.89f,.0f,.81f});
    }
    for(int j=0;j<7;j++){
        float side=j%2?-1:1;
        V root={-6.43f+j*.95f,.0f,side*(6.19f+sn(j)*1.33f)};
        crag(root,Y*(2.66f+1.48f*sn(j+132))-X*1.62f,X,Z,1.07f,1.29f,false,561+j);
    }
    for(int j=0;j<37;j++){
        float life=frac(t*1.42f+rnd(j));
        V p=target-axis*(.84f+life*4.18f)+randomVec(31*j+19)*V{.51f,2.46f,4.11f};
        haze(p,(.12f+.36f*rnd(29*j))*sin(kPi*life),1.57f,sn(j),SPRAY,.86f,83+j);
        if(j%3==0)crystal(p,p-axis*.19f,.094f*sin(kPi*life),j+t,j);
    }
    float shadow=frontal||near?0:ease(.68f,.86f,u);
    if(shadow>.01f){
        view.middle.xyz-=V{.14f,.28f,.36f}*shadow;
        view.weather.z=.43f*shadow;
        for(int j=0;j<26;j++){
            V p=aim+right*(1.37f+.94f*sn(j))+up*(1.46f*sn(j+88))-look*.66f;
            haze(p,.49f+.57f*rnd(j+19),1.13f,.41f,GLOW,.29f*shadow,j,.86f);
        }
    }
    if(near){
        float heat=ease(.49f,.83f,u);
        V p=target+axis*(1.77f-1.63f*heat);
        if(heat>.01f){
            haze(p,1.39f,.88f,.13f,GLOW,.81f*heat,1,1);
            plume(p,p+axis*2.74f,.64f*heat,163,12);
            burst(p,(u-.66f)*.87f,.58f,162);
        }
        view.hot=vec(p,heat);
    }else view.hot.w=.09f*shadow;
    view.cold=vec(aim,.53f*(1-shadow));
}
void throughTeeth(float u){
    float fold=ease(.42f,.83f,u),bite=ease(.79f,.98f,u);
    V center={0,3.31f,0};
    V head=center-X*(10.41f-10.29f*(.51f*u+.49f*sq(u)))+Y*(.73f-1.03f*u);
    // The camera sits in the throat and looks through the arch.
    establish(center+X*.64f,center-X*6,69,-.04f+.13f*u,.43f+.33f*u);
    V axis=norm(X+Y*(.11f*u-.074f));
    falcon(head,axis,.946f,2.34f+u*1.92f,.13f*sin(u*3.72f),1,.72f*fold);
    V ledge=head-X*4.67f-Y*1.78f;
    crag(ledge-Y*4,Y*4-Z*.47f,X,Z,6.4f,9.37f,false,82);
    view.weather.x=.84f;
    for(int j:{-1,1}){
        V below=up*j;
        V previous=O;
        for(int i=-11;i<=11;i++){
            float q=i/11.f;
            float edge=.41f+.39f*(1-sq(q))-.48f*bite+.031f*sn(39*i+j);
            V tooth=center-X*(.475f-.137f*sq(q))+right*(q*1.27f)+below*edge;
            if(i>-11){
                tube(previous,tooth,.153f,.154f,rgb(0xd02817),LAVA,10);
                tube(previous+below*.22f,tooth+below*.22f,.216f,.22f,rgb(0xfb3a18),LAVA,9);
            }
            float h=(.14f+.148f*rnd(37*i+j)+(abs(i)==6?.21f:0.f));
            fang(tooth,tooth-below*h+X*.14f*h-right*q*.074f,-X,-right*q,.084f,i);
            previous=tooth;
            haze(tooth+below*.074f,.31f,1.41f,q,GLOW,.59f,42+i,.97f);
        }
        V side=center-X*.419f+right*j*(1.53f-.59f*bite);
        for(int k=-5;k<=5;k++){
            V p=side+up*(.135f*k)-right*j*(.014f*sq(k)+.037f*sn(k+31));
            oval(p,{.272f,.196f,.21f},rgb(0xc22219),LAVA,right,up,look,9,6);
            haze(p-right*j*.21f,.244f,1.44f,.24f,GAS,.79f,k+37,.51f);
        }
        plume(side,side-X*.48f,.19f,85+j,8,.71f);
    }
    view.hot=vec(center,.73f+.93f*bite);
    view.cold=vec(head,.61f);
}
void caldera(V p,float scale){
    V peak=p+Y*(6.43f*scale);
    loom(p-Y*scale*.13f,peak,X,{{0,14.f*scale,12.41f*scale},{.24f,9.19f*scale,10.41f*scale},
        {.77f,3.14f*scale,3.46f*scale},{1,1.46f*scale,1.48f*scale}},rgb(0x312b3b),STONE,38,.143f,.38f);
    for(int i=0;i<37;i++){
        float a=i*2.39f;
        V dir=X*cos(a)+Z*sin(a);
        V a1=peak+dir*scale*1.39f;
        V a2=peak+dir*scale*4.29f-Y*scale*2.1f;
        V a3=mix(p+dir*scale*12.34f,a2,.59f*rnd(i));
        brush(a1,a2,a3,.064f*scale,rgb(i%2?0xda4220:0x87211d),EYE,11,.61f);
    }
    mist(peak,2.61f*scale,7.07f*scale,72,true,16);
}
void expanse(bool hunt,bool spray,float u,float hit){
    float m=smooth(u);
    float elapsed=(t-35.63f);
    bool first=!hunt&&!spray;
    float gap=first?-.37f+.31f*(1-ease(.0f,.27f,u)):
               hunt?6.43f-2.74f*m:3.63f-3.49f*m;
    float lift=hunt?3.72f-2.15f*u:spray?1.57f-1.69f*ease(.0f,.33f,u):0;
    V target=Y*(hunt?4.49f-2.74f*u:spray?1.68f-.27f*sin(kPi*u)+.71f*m:3.31f+.18f*sin(kPi*u));
    V tip=target+V{-gap,lift,.063f};
    V point=target+V{gap,-.45f*lift,-.068f};
    V axis=norm(X+Y*(hunt?-.59f+.19f*u:spray?-.49f+.94f*m:.14f-.21f*u)+Z*(first?.07f:.26f));
    V flameDir=norm(-X+Y*(hunt?.21f:spray?.34f-.45f*m:.06f)+Z*.141f);
    V aim=first?target-Y*.67f:hunt?target+Y*(.71f+.97f*u):target+Y*.19f;
    V cam=first?V{.67f-.96f*u,1.43f+1.36f*u,14.39f+4.51f*m}:
          hunt?V{-.38f,1.86f+.48f*u,17.43f-1.94f*u}:V{.62f-u,1.34f-.31f*m,9.86f-3.33f*m};
    establish(cam,aim,hunt?47:44,.033f-.04f*m,spray?.46f:.19f,.072f*expf(-sq(hit*11)));
    view.weather.x=.13f;
    V edge=norm(X-.171f*Y);
    float distance=first?8.63f:11.57f;
    V left=V{-distance,1.32f,.23f},rightSide=V{distance,.89f,-.17f};
    floe(left,edge,Z,norm(cross(Z,edge)),6.67f,8.39f,2.86f,913);
    floe(rightSide,X,Z,Y,7.03f,7.76f,2.08f,317,true);
    if(!spray){
        bank(-1,distance+2.31f,39.47f,hunt?4.56f:2.04f,1,.0f);
        bank(1,distance+2.71f,42.13f,hunt?3.97f:1.86f,1,.0f);
    }
    if(!first)caldera({.11f,.0f,-24.41f},.83f);
    Act hold{.96f,0,.73f,.24f};hold.lean=.17f;
    V palm=fighter(false,left,X,hold);
    V arm=fighter(true,rightSide,-X,hold);
    float energy=first?1-ease(.0f,.39f,elapsed):1;
    float phase=first?1.27f+.66f*u:hunt?1.19f+u*2.23f:3.43f+u*2.91f;
    float roll=first?.43f:hunt?.19f-.87f*m:-.68f-.41f*m;
    float size=first?1.21f:hunt?1.32f:1.22f;
    falcon(tip,axis,size*energy,phase,roll);
    jaws(point,flameDir,(first?1.07f:.93f)*energy,first?.24f+.14f*sin(u*4.71f):.81f,-.099f);
    if(first&&energy>.02f){
        V p=tip-axis*1.7f;
        for(int j=0;j<14;j++){
            V dir=norm(randomVec(j+127));
            V a=palm+dir*.21f,b=p+dir*.79f*energy;
            brush(a,mix(a,b,.46f)+dir*.38f,b,.086f*energy,rgb(0x67d4ff),PLUME,13,1);
        }
        plume(point-flameDir*2.71f,arm,.47f*energy,58,14,.51f);
        haze(target,.59f*energy,1.7f,.02f,GLOW,.61f,134,.48f);
    }
    if(first){
        burst(target,elapsed+.04f,1.89f,418);
        splinterFan(target,-axis,elapsed,1.31f,2.23f,23,false);
        pulse(Y*.22f,elapsed,9.14f);
        if(elapsed>0){
            for(int j=0;j<41;j++){
                V v=norm(randomVec(427+j));
                V p=target+v*(.21f+elapsed*(4.39f+4.46f*rnd(j+18)));
                float fade=sin(kPi*sat(elapsed*1.07f));
                haze(p,.56f+.87f*elapsed,1.21f,j,j%4==0?SOOT:CLOUD,fade*.93f,17+j,j%3?.04f:.81f);
            }
        }
        view.fx.z=.109f*expf(-sq(elapsed*22));
    }
    for(int j=0;j<4;j++){
        float x=-6.37f+j*4.17f;
        float h=.36f+.31f*sin(t*3.6f+j*2.31f);
        roller({x,0,.17f+.61f*sn(j)},X,Z,6.43f,h+.29f,3.71f*t+j,71+j);
    }
    if(spray){
        float up=sin(kPi*sat(u+.09f));
        V base=tip-Y*tip.y;
        surf(base,1.78f,1.86f*up,36);
        for(int i:{-1,1}){
            V p={float(i)*(1.97f+.38f*u),0,1.67f+.67f*u};
            jet(p,Y+X*.63f*i,up*3.56f,1.13f,t*1.21f,37+i);
        }
    }
    if(!first)mist({8.78f,1.1f,-2.1f},2.51f,6.91f,171,true,41);
    roller({0,.0f,3.76f+u},X,Z,15.2f,spray?.76f:.62f,t*3.41f,13,true);
    view.cold=vec(tip,.63f);view.hot=vec(point,1.13f);
}
void biteDown(bool shatter,float u){
    float m=smooth(u),strike=shatter?ease(.03f,.49f,u):ease(.04f,.59f,u);
    float loss=shatter?ease(.25f,.89f,u):0;
    float age=shatter?1.57f*(u-.21f):1.17f*(u-.29f);
    V center={0,3.11f,0};
    V beak=center+X*(shatter?.53f+.33f*m:-.47f+1.37f*strike)+Y*(.41f*(1-strike)-.31f*loss);
    V nose=center+X*(shatter?-.46f+.31f*loss:.093f-.83f*strike);
    V dir=norm(X+Y*(-.14f+.27f*m)+Z*.09f);
    V toward=norm(-X+Y*.044f-Z*.12f);
    V at=shatter?V{-.21f-.98f*loss,3.47f-.52f*u,3.43f+1.57f*m}:
            V{-.47f+.91f*strike,3.13f+.37f*strike,3.79f-2.38f*strike};
    V aim=shatter?center+X*(.024f+loss*.61f):center-X*(.23f+.31f*strike);
    establish(at,aim,shatter?46:53,shatter?.036f-.17f*m:-.22f+.24f*m-.861f*sq(m),
              .63f+.36f*strike,.037f*expf(-sq(age*6.1f)));
    view.weather.x=.89f;
    view.weather.z=.27f*m;
    float size=shatter?1.02f*(1-loss):1.11f;
    falcon(beak,dir,size,shatter?1.46f+u*2.19f:4.83f+u*1.41f,
           shatter?.24f:1.04f+.36f*strike,1,shatter?.31f:0);
    jaws(nose,toward,(shatter?1.27f:1.12f)*(1-.87f*loss),
        shatter?1-.21f*loss:.91f-.67f*strike,-.057f);
    if(shatter){
        float emerge=ease(.58f,.94f,u);
        V actor=center+X*(3.18f-2.14f*emerge)-Y*1.16f+Z*(.37f+.59f*emerge);
        if(emerge>.01f){
            Act reach{.9f,.29f,.94f,.34f};reach.lean=.24f;
            V arm=fighter(true,actor,-X,reach);
            moltenFist(arm-X*.33f,-X,Z,.37f+.21f*emerge,.61f,.74f);
        }
        splinterFan(center-X*.23f,-X,age,1.14f,1.21f,186,true);
        splinterFan(center-X*.63f,norm(-X+Z*.44f),age-.43f,1.21f,1.47f,389,false);
        for(int j=0;j<41;j++){
            V dir=norm(-X*.69f+randomVec(33*j+34));
            V a=center+dir*(.03f+.79f*loss+.46f*rnd(j+72))+Z*.33f+.23f*randomVec(78*j+292);
            V b=a+dir*(.43f+1.37f*rnd(j+743))*(1-.87f*loss);
            brush(a,mix(a,b,.68f)+Y*.08f*sin(6*t+j),b,(1-.81f*loss)*(.007f+.017f*rnd(j)),rgb(0xff8a43),j%2?LIGHT:FLAME,8,1);
        }
        float heat=sin(sat(u*1.23f)*kPi);
        haze(center-X*.39f+Z*.66f,2.03f,.84f,0,GLOW,.84f*heat,42,1);
    }else{
        float sweep=ease(.59f,.94f,u);
        V wing=mix(center-X*.86f,center+Z*.73f,sweep);
        for(int j=0;j<16;j++){
            V p=wing+Y*((j-7.5f)*.223f);
            V tip=p+X*(.92f+.22f*sn(j))-Y*(.63f+sweep*.43f);
            float amount=sweep*ease(.47f,.73f,u);
            if(amount>.009f)feather(p-X*1.57f,p,tip,Y,Z,.29f*amount,j%3?rgb(0x66cef7):rgb(0xff8b3d),j);
            haze(tip,.49f,1.47f,-.76f,GAS,sweep*.78f,j,.68f);
        }
        if(sweep>.01f)plume(center+Z*.63f,center+V{1.87f,.91f,.34f},.79f*sweep,362,19,.88f);
    }
    burst(center,age+.06f,.91f,216);
    view.cold=vec(center-X*.89f,.57f*(1-loss));
    view.hot=vec(center+X*.44f,.58f+.62f*strike);
}
