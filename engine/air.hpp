// The overhead shot and the chase share a world axis. At the cut the
// camera overtakes the thrower, moving with the expanding fan of spears.
void aerial(bool launch,float u){
    float v=smooth(u);
    V origin={-4.31f,8.42f,1.27f},base={3.41f,.03f,-.76f};
    V impact=base+Y*.61f;
    V d=norm(impact-origin),side=norm(cross(d,Y)),lift=norm(cross(side,d));
    V emitter=origin+lift*(.14f*sin(kPi*u))+side*(launch?.06f*u:0);
    float travel=launch?0:.126f*(1-v)+.51f*v+.089f*u;
    V eyeAt=launch?emitter-d*(1.42f+.53f*v)+side*(.86f+.22f*u)+lift*(.62f-.39f*u):
                mix(origin,impact,travel)+side*(.48f-.4f*u)+lift*.42f;
    V aim=launch?impact-side*(1.58f-.41f*u)+lift*.37f:impact-side*(2.97f*(1-v)+.04f)-lift*(1.29f*(1-u));
    establish(eyeAt,aim,launch?51:57,-.14f+.29f*u,launch?.17f+.41f*u:.57f+.39f*u);
    view.weather.x=1;
    if(launch){
        Act hurl{.11f+.82f*v,.42f,.62f,.41f*(1-v)};
        hurl.turn=-.69f+.89f*v;hurl.tilt=-.24f-.21f*v;hurl.spread=.18f+.62f*v;hurl.lean=.38f*v;
        fighter(false,emitter-lift*1.12f,d,hurl);
        for(int j=0;j<9;j++){
            V pt=emitter+side*(2.08f+.61f*sn(j))+d*(3.5f+1.6f*sn(71*j))-lift*(2.97f+.84f*sn(j*63));
            haze(pt,1.02f,.84f,sn(j)*.62f,CLOUD,.42f,87+j);
        }
    }
    V sidestep=launch?O:side*(.63f*sq(u))+lift*.034f;
    Act guard{.09f,.19f,.12f,.57f};guard.tilt=.35f*sq(u);guard.spread=.45f;
    fighter(true,base+sidestep,norm(origin-impact+X*.44f-Y*4.4f),guard);
    for(int i=0;i<6;i++){
        float a=tau*i/6+.11f*sn(i)+.083f*u;
        V offset=side*cos(a)+lift*sin(a);
        float walk=launch?-.076f+.41f*v:.29f+.34f*u+.29f*sq(u);
        float lenA=(launch?ease(.13f+.31f*rnd(i),.68f,u):1)*(.84f+.1f*rnd(i));
        V start=origin+offset*(1.04f+.24f*rnd(i));
        V end=impact+offset*(.29f+.59f*rnd(i+8));
        V tip=mix(start,end,walk+sn(7*i)*.043f);
        V dir=norm(end-start);
        if(lenA<.021f)continue;
        float width=(launch?.132f:.142f)*lenA;
        crystal(tip-dir*(lenA*3.18f),tip,width,a+t*1.31f,i*138);
        V edge=tip-dir*(lenA*.83f)+offset*width*.74f;
        slash(edge,tip-dir*(lenA*3.49f),width*.073f,rgb(white),EYE);
        haze(edge,width*1.83f,.84f,a,GLOW,.39f,i);
    }
    view.cold=vec(emitter,.39f);
    view.hot=vec(impact,.021f);
}
void slip(float u){
    float smith=ease(0,.37f,u),rise=ease(.48f,.89f,u),swipe=sin(kPi*smith);
    float fly=rise*(1.38f-.38f*rise);
    V body={1.58f-.93f*smith-3.19f*rise,.12f*swipe+1.37f*fly,u*.92f};
    V target=body+Y*(1.02f-.51f*fly)+X*(.27f+.68f*rise);
    V at=body+V{-2.1f+3.57f*smith,.67f-.68f*rise,2.49f+.82f*smith+.91f*rise};
    establish(at,target,43,.19f-.37f*smith+.26f*rise,.42f+.51f*swipe,.017f*swipe);
    view.weather.x=.86f;
    Act dodge{.28f+.58f*swipe,.16f+.63f*rise,.24f+.66f*swipe,.66f*(1-rise)};
    dodge.tilt=.41f*sin(u*5);dodge.turn=-.61f*sin(u*4.13f);
    V arm=fighter(true,body,norm(-X+Y*.23f*fly+Z*(.65f-.81f*rise)),dodge);
    if(swipe>.024f){
        V prev=arm+X*.71f+Y*(.21f+swipe*.31f)+Z*.32f;
        plume(arm,prev,.199f+.06f*swipe,921,9,.7f);
        for(int i=0;i<8;i++){
            V c=prev-X*(.44f+.29f*rnd(i));
            brush(prev+Y*(.21f*sn(i)),c+Y*.26f,arm,.013f*swipe,rgb(0xef2812),FLAME,11,1);
        }
    }
    crag({1.91f,-.23f,-.15f},V{.58f,2.24f,.05f},Z,X,.66f,.62f,true,269);
    for(int i=0;i<8;i++){
        V point={2.17f-i*.38f,0,.48f*sn(i)};
        float arrival=.04f+i*.101f;
        V dir=norm(X*.71f-Y-Z*.24f);
        V tip=point-dir*(max(0.f,arrival-u)*10.83f+min(0.f,arrival-u)*.87f);
        crystal(tip-dir*(1.53f+.46f*rnd(i)),tip,.121f,t*4+i,i);
        burst(point,(u-arrival)*1.49f,.39f,58,-1);
        if(u>arrival)haze(point+Y*.27f,.46f,1.41f,.15f,CLOUD,.53f*(1-ease(0,.19f,u-arrival)),i);
    }
    view.hot=vec(arm,.19f+.56f*swipe);
    view.cold.w=.42f;
}
void climb(float u){
    float arc=ease(.06f,.34f,u);
    V bottom={1.18f,1.38f,0};
    V top={-3.8f,22.47f,-3.61f};
    V d=norm(top-bottom);
    V aim=mix(bottom,top,ease(.035f,.92f,u));
    V at=V{.44f,.13f,2.17f}+V{-1.09f,-2.01f,-.044f}*arc;
    establish(at,aim,48+.0f+arc*2.36f,-.05f-.13f*sin(4*u),.29f+.36f*sin(kPi*arc));
    view.weather.z=ease(.75f,.99f,u)*.76f;
    if(u<.36f){
        Act lift{.34f+.65f*arc,0,1,.49f*(1-arc)};
        lift.turn=.42f*arc;lift.tilt=.18f;
        V p=fighter(true,{1.42f,.07f,0},norm(-X+Y*.61f),lift);
        moltenFist(p+d*.09f+Z*.36f-X*.63f,d,Z,.22f-.13f*arc,.72f,.97f);
        V other=poses[1].palm[0];
        moltenFist(other+d*.17f-Z*.091f+X*.35f,d,Z,.196f-.12f*arc,.57f,.79f);
    }
    for(int i=0;i<16;i++){
        int k=i*31+14;
        float launch=.105f+i*.024f+.047f*sn(k);
        if(u<launch)continue;
        // Continue through the apex. The previous clamped parabola
        // stopped every projectile at the top and left static blobs.
        float travel=(u-launch)*(1.47f+.072f*sn(k+44));
        V q=V{3.4f*sn(k+3),2.75f*sn(k+4),3.51f*sn(k+5)};
        float y=1-sq(1-travel);
        V fan=q+V{-1.15f,.0f,.17f};
        V p=bottom+(top-bottom)*y+fan*travel;
        V velocity=(top-bottom)*(2-2*travel)+fan;
        V trail=norm(velocity+Z*.079f);
        float r=.183f+.314f*rnd(k);
        float length=(.53f+1.26f*rnd(k+21))*(.32f+.68f*sat(len(velocity)/25.f));
        magma(p,p-trail*length,r);
        haze(p-trail*r,r*2.34f,1.23f,.21f,GLOW,.49f,k,1);
        if(travel>.52f){
            float gust=sin(9.1f*t+k);
            V fragment=p-trail*(length+r*.46f)+X*.27f*gust+Z*.13f*sn(k+8);
            haze(fragment,r*.86f,1.86f,gust,GAS,.71f,k+56,1.);
        }
    }
    view.hot=vec(aim,.61f*(1-arc)+.31f*ease(.73f,1,u));
    view.cold.w=.0f;
}
void descend(float u){
    float v=smooth(u),fall=ease(.54f,1,u);
    V ground={-.65f,.06f,0};
    V dir=norm(V{-.73f,-.92f,.094f});
    V p=ground-dir*(16.38f-14.37f*sq(u));
    V close=V{-1.31f,.49f,3.46f}*(.96f+.19f*cos(u*7.38f));
    V sight=norm(mix(norm(V{1.33f,.53f,-.62f}),norm(V{-.44f,-1.39f,-.76f}),fall));
    V cam=mix(p-sight*(5.28f-2.47f*v),p+close,ease(.06f,.5f,u));
    cam=mix(cam,p+V{-.26f,3.67f,3.29f},fall);
    establish(cam,p+V{-.42f*fall,-.63f*fall,.23f},52,-.37f+.66f*u,.57f+.44f*sin(u*4));
    view.weather.x=1;
    view.weather.z=.56f*(1-v);
    float radius=.57f+1.01f*ease(.03f,.53f,u)-.42f*fall;
    for(int i=0;i<8;i++){
        V a=p+V{2.57f*sn(i),2.16f*sn(i*21)+.28f,-2.86f-3.93f*rnd(i)};
        magma(a,a-dir*2.16f,.187f+.26f*rnd(i+56));
    }
    magma(p,p-dir*(2.77f+1.29f*fall),radius);
    haze(p,radius*2.04f,1.4f,-.38f,GLOW,.38f,37,1);
    if(fall>.13f)fighter(false,ground-X*2.11f+Z*.3f,X,Act{.28f,.26f,.05f,.39f});
    view.hot=vec(p,1.44f);
    view.cold.w=.17f;
}
