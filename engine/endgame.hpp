// Volcanic pressure advances along the channel. The leading edge pushes two
// breakers outwards, each with its own lip, spray and reflected light.
void leviathan(float u,bool front){
    float m=smooth(u);
    V direction=norm(V{-1,-.039f+.046f*u,.16f+.14f*u});
    V p={3.21f-u*6.94f,2.19f-.31f*u,.11f};
    float radius=front?3.98f:3.14f+.86f*m;
    V core=p-direction*(radius*.94f);
    V camera=front?p+V{-4.35f+1.06f*u,.27f+1.01f*u,1.66f-u}:
                     p+V{-2.38f-u*1.11f,.49f-.51f*u,5.53f+1.04f*u};
    V target=front?p+Y*.61f:mix(p,core,.37f)-Y*.28f;
    establish(camera,target,front?54:49,-.26f+.31f*u,.49f+.43f*m,.052f*expf(-sq((u-.49f)*6)));
    V back=turn(Y,direction,-.78f+1.36f*m);
    moltenFist(p,direction,back,radius,9.3f,.61f,384);
    V channel=p-Y*p.y;
    for(int j:{-1,1}){
        V axis=norm(Z*j+direction*.51f);
        V d=norm(cross(axis,Y));
        V foot=channel+axis*(2.29f+1.13f*u)-direction*1.31f;
        float h=front?1.06f:.79f+u*(j==1?.39f:2.36f);
        roller(foot,d,axis,11.3f,h,t*3.41f,j+29);
        for(int i=0;i<3;i++){
            V q=foot+d*(i*1.47f-.83f);
            jet(q,Y+axis*.59f,h*(.41f+.43f*rnd(i+17)),.64f,u+i,j+34*i);
        }
    }
    for(int j=0;j<17;j++){
        V v=turn(Y,direction,2.399f*j);
        V pos=core+v*radius*.887f-direction*(.47f+3.31f*rnd(j+243));
        haze(pos,radius*.48f,1.45f,j,GAS,.69f,j,.49f);
        haze(pos+Y*.61f,radius*.61f,.83f,j,SOOT,.51f,j+83,.57f);
    }
    burst(channel+Y*.53f,u*.73f,1.97f,137,1);
    if(front){
        for(int j=0;j<9;j++){
            float contact=.13f+.42f*rnd(47*j);
            V tip=p+right*(1.74f*sn(j+15))+up*(.23f+1.71f*sn(j+71));
            V f=norm(-direction+right*(.68f*sn(31*j))+up*(.61f*sn(j+135)));
            V start=tip-f*(2.73f+.47f*rnd(721*j));
            V shoot=f*(-14.69f*max(0.f,contact-u));
            float q=1-ease(.0f,.21f,u-contact);
            if(q>.01f){
                crystal(start+shoot,tip+shoot,.127f*q,j,j);
                slash(start+shoot+Y*.061f,tip+shoot,.037f*q,rgb(0xe0fbff),LIGHT);
            }
            float age=u-contact;
            if(age>0){
                burst(tip,age*.91f,1.18f,58,-1);
                for(int i=0;i<7;i++){
                    V ray=norm(randomVec(9*i+j*127));
                    V pos=tip+ray*(age*1.65f)-X*.39f;
                    haze(pos,age*(.43f+.93f*rnd(i)),1.31f,j,GAS,.78f,i+39*j,.68f);
                }
            }
        }
        view.fx.z=.12f*ease(.91f,1,u)+.125f*expf(-sq((u-.821f)*8));
    }else{
        for(int i=0;i<8;i++){
            V a={-6.34f+i*2.16f,-.13f,-8.11f+sn(i+77)};
            crag(a,Y*(1.47f+rnd(42*i)*1.68f),X,Z,1.87f,1.31f,false,i+23);
        }
        roller(channel+Z*(1.91f+2.16f*u),X,Z,12.51f,.46f+.51f*u,t*4.26f,827);
    }
    view.hot=vec(p-Y*1.06f,2.53f);view.cold=vec(channel+Z*3.47f,.44f);
}
void overhang(float u){
    float drift=ease(.14f,.89f,u);
    V runner={-.81f+.23f*u,.04f,-1.31f+4.73f*u};
    V q=runner+V{1.11f-.41f*drift,6.27f-.84f*drift,-.41f-1.39f*drift};
    V at=runner+V{.31f+.47f*u,.19f+.29f*u,5.41f+2.27f*u};
    V aim=runner+V{.64f,2.23f,-.41f};
    establish(at,aim,58,-.14f+.17f*u,.54f,.044f);
    float r=5.39f-.77f*drift;
    moltenFist(q,norm(Z-Y*.11f),turn(Y,Z,-.21f+.42f*u),r,14.3f,.48f);
    Act flee{.17f,1,.16f,.16f};flee.tilt=.21f*sin(11*u);flee.stride=.381f+2.07f*u;
    fighter(false,runner,Z,flee);
    ankleWake(Z,.46f);
    view.weather.x=.96f;
    for(int i:{-1,1})bank(i,7.93f,36.14f,4.14f,1,0,true);
    // Contact shadow extends towards the lens under the hot backlight.
    for(float sign:{-1.f,1.f}){
        V a=runner+X*.114f*sign; a.y=.004f;
        V b=a+Z*1.81f-X*.38f;
        V c=b+Z*4.39f-X*.61f;
        brush(a,b,c,.067f,rgb(0x122a4c),PEN,9,.33f);
    }
    for(int j=0;j<44;j++){
        float life=frac(t*1.24f+rnd(j));
        V a=q+V{sn(3*j+64)*3.71f,-q.y+.21f+1.16f*life,-life*4.11f};
        haze(a,.39f+.72f*life,1.04f,.31f,j%4?SOOT:CLOUD,.74f*sin(kPi*life),31+j,.37f);
        if(j%3==0)haze(a+Z*.63f,1.84f,.54f,.09f,GLOW,.33f,j+12,1);
    }
    view.hot=vec(q-Y*(r*.86f),1.83f);view.cold=vec(runner,.31f);
}
void sprintOut(bool side,float u){
    float m=smooth(u);
    V dir=side?-X:Z;
    V base=side?X*(.64f-u*7.79f):Z*(4.69f*u-.14f);
    V cam=side?V{-.14f-2.31f*u,.59f,4.29f-.54f*m}:base+V{-.61f+.53f*u,.69f+.53f*u,4.69f-u*2.46f};
    V aim=side?V{-2.36f*u,.87f-.41f*u,0}:base+Y*.91f;
    establish(cam,aim,side?44:49,side?.083f-.11f*m:.16f-.26f*m,.67f+u*.24f,.013f);
    Act stride{.14f,1,.53f,.15f};stride.lean=.19f;
    stride.stride=side?.47f+3.41f*u:.41f+2.06f*u;stride.tilt=.22f*sin(9*u);
    V handAt=fighter(false,base,dir,stride);
    ankleWake(dir,.94f);
    if(side){
        for(int j=0;j<5;j++){
            V p=base+X*(1.1f+1.54f*j)-Z*(.24f+.07f*j);
            float h=(.71f+.67f*rnd(j+111))*(.61f+.39f*m);
            jet(p,norm(X*(1.04f+.39f*rnd(j))+Y),h*1.49f,.64f,t+.13f*j,68+j);
            roller(p, X,Z,5.89f,h,t*4.51f+j,43+j);
        }
        view.hot.w=0;
        view.cold=vec(base+X*3.81f,.97f);
        view.exposure.x=-.29f*(1-m);
    }else{
        for(int j:{-1,1})bank(j,4.11f,27.91f,4.13f,1,.91f,true);
        view.weather.x=.81f;
        V fire=base-dir*(3.31f+4.87f*m)+Y*2.36f;
        float size=1.72f*(1-ease(.14f,.72f,u));
        if(size>.08f)moltenFist(fire,dir,Y,size,4.61f,.63f,528);
        splinterFan(fire*.43f+Y*1.36f,dir,u+.27f,1.27f,1.44f,361,false);
        burst(fire,.16f+u*.4f,1.86f,132);
        surf(base,.57f,.71f);
        haze(fire,1.91f,.92f,-.21f,GLOW,.57f*(1-m),63,1);
        view.hot=vec(fire,1.56f*(1-m));view.cold=vec(handAt,.26f);
    }
}
void narrows(float u){
    float approach=ease(.16f,.92f,u),freeze=ease(.19f,.54f,u);
    V at={-.11f+.19f*u,1.04f+.36f*u,6.76f-2.21f*u};
    V aim={0,1.53f,-6.71f};
    establish(at,aim,56,.043f-.069f*u,.28f+.69f*approach,.073f*sq(u));
    float width=4.49f-.37f*freeze;
    view.lens.z=-1;
    view.weather.w=freeze;
    for(int sign:{-1,1}){
        for(int j=0;j<21;j++){
            int seed=512+j*61+sign*341;
            float z=5.67f-1.84f*j;
            V base={sign*(width+1.23f+.31f*sn(seed)), -.51f, z};
            float altitude=8.04f+1.69f*sn(seed+76);
            V v=Y*altitude+X*sign*.49f+Z*.37f*sn(seed+47);
            crag(base,v,Z,X*sign,1.83f,1.42f,sign>0,seed);
            if(j%2)crag(base-X*sign*.93f,v*(.43f+.16f*sn(seed+643)),Z,X,1.42f,.86f,sign>0,seed+555);
            if(sign>0&&freeze<.9f&&j%3==1){
                mist(base+Y*(altitude*.77f),1.14f,4.57f*(1-freeze),117+j,true,13);
            }
        }
    }
    float depth=25.97f-23.86f*sq(u)-1.67f*sq(sq(u));
    V p=at-Z*depth+Y*(.61f+.16f*approach);
    float r=1.69f+.39f*u+.53f*approach;
    if(depth>r*.63f){
        loftRock(p,X,Y,Z,r);
        plume(p-Z*.56f,p-Z*6.27f+Y*.41f,r,382,19,.76f);
        for(int j=0;j<18;j++){
            float a=tau*j/18;
            V ray=X*cos(a)+Y*sin(a);
            V pos=p+ray*r;
            haze(pos+Z*.61f,.53f+.42f*u,1.27f,a,GAS,.83f,j,.491f);
        }
    }
    for(int i:{-1,1}){
        V base=p+X*i*(r*.83f)+Z*.17f;base.y=.06f;
        jet(base,Y+X*i*.39f,.63f+1.89f*approach,.91f,u*2.31f,183+i);
        V stem=base+X*i*.93f;
        float height=.32f+1.36f*approach;
        roller(stem,Z,X*i,7.47f,height,u*6.63f+2*i,371+i);
        for(int j=0;j<15;j++){
            float life=frac(2.7f*t+rnd(j+17*i));
            V pos=stem+V{sn(j+68)*.43f,.46f+life*4.31f,-6.76f*rnd(j)};
            haze(pos,.61f+.46f*rnd(j+85),1.46f,sn(j+68),GAS,approach*sin(kPi*life),j,.66f);
        }
    }
    surf(p-Y*p.y,2.71f,1.36f*u);
    float swell=ease(.86f,.99f,u);
    if(swell>.01f){
        V q=at+look*1.24f;
        for(int j=0;j<21;j++){
            V pos=q+right*(sn(71*j)*1.03f)+up*(sn(39*j+54)*.49f);
            haze(pos,.71f+.36f*rnd(j+71),1.21f,j,GAS,swell,314+j,.22f+.37f*rnd(j));
        }
        haze(q,3.73f,1.3f,.31f,GLOW,.81f*swell,3,1);
    }
    view.hot=vec(p,2.37f);view.cold=vec(Y*3,.13f);
    view.fx.z+=.205f*expf(-sq((u-.909f)*23.));
}
