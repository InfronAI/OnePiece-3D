// Start on a held impact. Two small splashes on opposite sides leave the
// center and both silhouettes clear. A low foreground swell crosses the lens.
void intro(bool opening,float u){
    float v=smooth(u),release=opening?0:ease(.54f,1,u);
    float recoil=opening?0:ease(.73f,1,u);
    V vcenter=Y*1.33f+Z*.297f;
    V camera=opening?V{-.18f+.48f*u,.68f,4.42f-u*.68f}:V{.59f-1.01f*v,1.06f+.34f*v,3.86f+v*1.32f};
    establish(camera,Y*(opening?.82f:.97f),opening?38:35,opening?-.05f+.037f*u:.044f-.065f*u,
              .21f+.46f*release,opening?.013f*(1-u):.025f*recoil);
    float power=opening?.49f:.34f+.6f*release;
    closeCombat(O,.083f+1.113f*recoil,.94f-.11f*sin(u*kPi),power);
    float time=opening?.087f+u*.48f:(u-.41f)*.8f;
    if(opening){
        for(int j=0;j<8;j++){
            V v=norm(X*(.36f+.68f*rnd(j))+Y*(.72f+.42f*rnd(15*j))+Z*sn(j+34)*.47f);
            V tip=vcenter+v*(.63f+.19f*rnd(j)+time);
            V inner=vcenter+v*(.08f+time*.56f);
            brush(inner,mix(inner,tip,.43f)+Y*.139f,tip,.008f+.016f*rnd(j+254),
                  rgb(0xcf331e),FLAME,9,1);
        }
        for(int s:{-1,1}){
            V start=V{s*1.29f,0,.13f};
            jet(start,norm(Y+X*(.73f*s)),.49f,.24f,.36f*u+1,332+s);
        }
    }
    V ridge={-2.62f,.0f,-1.31f};
    for(int j=0;j<6;j++){
        V a=ridge+V{-.081f*sn(j),-.31f,j*.43f-1.47f};
        crag(a,V{-.96f,3.69f+.51f*sn(j+275),.31f*sn(j+18)},Z,X,.62f,.91f,false,214+j*23);
    }
    floe({-1.49f,.015f,0},norm(X-Y*.13f),Z,norm(Y+X*.13f),2.31f,1.77f,.73f,91);
    for(int i=0;i<5;i++){
        V at=V{3.34f+.56f*sn(i)-.23f*u,-.27f,-.09f-1.27f*i};
        crag(at,V{.37f,1.15f+.94f*rnd(i+7),.23f},Z,-X,1.34f,1.21f,true,82+i*43);
        mist(at+Y*.96f,1.01f,1.37f+.33f*sn(i),i*23+131,true,12);
    }
    if(opening){
        roller({-.38f,0,1.39f+.38f*u},X,Z,5.86f,.32f,2.4f+u*2.4f,75,true);
        roller({-.41f,0,2.077f+.37f*u},norm(X+Z*.18f),Z,5.1f,.26f+.073f*u,3.64f+u*3.1f,42,true);
    }
    if(opening){
        V c={1.37f,.022f,1.98f};
        for(int j=0;j<13;j++){
            V v=c+V{.39f*sn(j+14),.066f*sn(j+81),.61f*sn(j+38)};
            oval(v,{.416f,.119f,.24f},rgb(0xcc2421),LAVA,X,Y,Z,9,6);
            V k=v+X*(.45f+.27f*sn(j+37))+Y*.18f;
            flameTongue(v,k-v,Z,Y,.082f,j*2.7f,j,.42f);
            haze(v+Y*.19f,.69f,1.15f,0,GLOW,.21f,j,.93f);
        }
        surf({-.45f,0,1.92f},.52f,.41f+.1f*u,240);
        haze(vcenter,.67f,.66f,0,GLOW,.72f-.51f*u,24);
        view.hot=vec(c,1.39f);
    }
    burst(vcenter,time,opening?.47f:.63f,opening?69:104,-1);
    if(!opening){
        V target=vcenter-X*(release*.92f)+Y*(.21f*release);
        V end=poses[1].palm[1];
        if(release>.001f){
            float r=.104f+.48f*release;
            moltenFist(target,norm(-X+Y*.24f),Z,r,len(end-target)+.07f,.58f);
            view.hot=vec(target,1.14f*release);
        }
        mist({1.97f,.11f,-.79f},.61f,.96f+release,29,true,16);
        view.fx.z=.11f*expf(-sq((u-.84f)*11));
    }
    view.cold=vec(V{-1.14f,1.61f,.94f},opening?1.18f:.39f);
}
void barricade(bool rise,float u){
    float v=smooth(u),jump=rise?ease(.04f,.87f,u):0;
    V wall={-1.36f,1.46f,0};
    V normal=norm(X-Y*.093f);
    V hot={2.27f,0,.44f};
    V target=mix(V{.05f,2.13f,.34f},wall+Y*.44f,rise?1:ease(.0f,.33f,u));
    V start=rise?V{3.87f+u*1.32f,1.19f-u*.69f,3.78f+v*1.64f}:V{-.57f+1.21f*u,.88f,5.34f+.29f*u};
    V focus=rise?V{.24f-u*.87f,1.53f+3.37f*jump,-.19f}:V{.038f,1.36f,.21f};
    establish(start,focus,41+.0f+v*3,.074f-.163f*u,.35f+.24f*jump,.019f*expf(-sq((u-.37f)*9)));
    view.weather.x=1;
    for(int i=-4;i<=4;i++){
        float h=3.93f+.56f*sn(i*35+12)+(i==0?.43f:0.f);
        V a={-2.3f+.29f*sn(i+17),-.36f,i*.96f-.67f};
        crag(a,V{-.44f,h,.11f*sn(i+6)},Z,X,1.04f,1.09f,false,348+i*97);
    }
    V launch={-.442f-.82f*jump,.017f+6.11f*jump,.56f-.69f*jump};
    Act vault{.42f-.27f*jump,.68f*jump,.14f,.91f*(1-jump)};
    vault.lean=.36f-.17f*jump;vault.tilt=.31f*jump;vault.turn=.64f*jump;
    fighter(false,launch,norm(X+Y*.3f*jump),vault);
    Act fire{.94f,0,.84f,.26f};
    fire.turn=.37f-.29f*v;
    V palm=fighter(true,hot,norm(-X+Y*(.04f+.29f*jump)),fire);
    float burn=rise?1-ease(0,.68f,u):ease(.03f,.68f,u);
    float r=rise?.55f*(1-ease(.17f,.76f,u)):.54f+.11f*burn;
    if(r>.021f){
        V f=norm(target-palm+Y*.14f);
        moltenFist(target,f,Z,r,len(target-palm)*.85f,.67f);
        vaporTrail(target-X*.04f,palm,r,75,.91f);
    }
    float crest=rise?.73f*(1-jump):burn;
    haze(target+normal*.24f,2.82f,.9f,.073f,GLOW,.46f*crest,6,.92f);
    for(int i=0;i<9;i++){
        float a=i*2.41f;
        V pt=target+Y*sin(a)*1.19f*crest+Z*cos(a)*1.07f*crest;
        haze(pt+X*.13f,.38f*crest,.88f,a,GAS,.74f*crest,i+33,.91f);
    }
    mist({2.77f,.28f,-.92f},1.21f,1.29f,187,true,12);
    if(rise)jet(launch-Y*jump*1.39f,Y,.83f,.41f,u,219);
    burst(target,rise?.62f+.96f*u:(u-.29f)*.88f,.84f,123);
    view.hot=vec(target,1.74f*crest);view.cold=vec(wall,.3f);
}
