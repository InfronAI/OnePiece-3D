// Uppercut meets the guard, then the camera follows the turn of the hips.
// The kick has its own contact, delayed from the deflection of the fist.
static constexpr int firstBlock=280,bootHit=311;
void parry(float frame){
    float wind=ease(260,273,frame),upcut=ease(271,278,frame);
    float hit=ease(277,280,frame),throwOff=ease(282,296,frame);
    V target=V{-.073f,1.46f,.237f}+V{-.108f,.167f,-.15f}*throwOff;
    V punch=target+V{.085f,0,0}+V{.51f,-.69f,-.17f}*(1-upcut);
    V guard=target-X*.08f+V{-.34f,.21f,0}*(1-wind);
    V anvil=V{1.49f-.49f*wind,.094f*upcut,-.042f}+V{.19f,-.094f,.073f}*throwOff;
    V tide=V{-1.18f+.116f*wind,0,0}-X*.12f*throwOff;
    const float arc=ease(260,280,frame),roll=ease(281,296,frame);
    V axis=norm(V{.64f-1.01f*arc+.62f*roll,.28f-.49f*arc+.21f*roll,1});
    V focus=mix(V{-.84f,1.42f,.183f},target,arc)+X*.32f*roll;
    float dist=3.35f-1.28f*arc+.94f*roll;
    establish(focus+axis*dist,focus,38+roll*4,-.28f+.41f*arc-.59f*roll,.34f+.78f*sin(kPi*arc),
              .048f*expf(-sq((frame-firstBlock)*.38f)));
    Act def{.39f+.47f*wind,0,.56f+.39f*wind,.13f+.3f*(1-upcut),0,guard,true};
    def.turn=.14f*wind-.53f*throwOff;def.lean=.13f*(1-upcut)-.23f*throwOff;
    def.tilt=-.17f*upcut-.097f*throwOff;
    Act atk{.39f+.52f*upcut,0,.51f+.45f*wind,.45f*(1-upcut),0,punch,true};
    atk.turn=.48f*upcut-.25f*throwOff;atk.lean=.28f*(1-upcut)+.16f*throwOff;
    V ice=fighter(false,tide,X,def);
    V forge=fighter(true,anvil,-X,atk);
    V core=forge+X*.025f;
    float r=.086f+.165f*wind+.39f*hit-.44f*throwOff;
    V direction=norm(-X+Y*(.21f+1.02f*(1-upcut)));
    moltenFist(core+direction*.079f,direction,Z,r,1.18f,.63f);
    if(frame>=281){
        float age=(frame-281)/30.f;
        V lead=target+X*(.91f*throwOff)+Y*(.33f*sin(age*7.4f));
        plume(lead,lead+X*2.23f+Y*1.16f,.98f-.47f*throwOff,52,19,1);
        burst(target,age,.89f,193,1);
        view.fx.z=.18f*expf(-sq((frame-285)*.129f));
    }else{
        for(int i=0;i<9;i++){
            float a=tau*i/9;
            V v=turn(Z,X,a)*.102f;
            crystal(ice+v,ice+v*(1.12f+rnd(i)*.91f)-X*(.096f+.27f*rnd(i)),.036f,i,i);
        }
    }
    view.cold=vec(ice,1.f-hotSuppression(frame));
    view.hot=vec(core,.17f+upcut*.89f+.68f*hit);
    if(frame>=firstBlock&&frame<firstBlock+1)view.fx.y=1;
}
static float hotSuppression(float frame){return .78f*ease(277,287,frame);}
void roundhouse(float frame){
    float u=ramp(296,315,frame);
    float coil=ease(296,306,frame),strike=ease(306,bootHit,frame);
    float recover=ease(bootHit,314,frame);
    V base=V{-.957f+.54f*coil,.284f*sin(u*kPi),-.06f+.16f*strike};
    // The foot reaches a fixed chest contact. The recipient stays put until
    // the sole touches, then recoils with the force, first chest then feet.
    V redStart={.888f,0,0};
    V redBase=redStart+V{1.26f,.37f,.09f}*recover;
    V contact={.601f,1.38f,.103f};
    V direction=norm(X+Z*(.71f*sin(kPi*coil)-.13f));
    V heel=base+V{.083f,.16f,.19f};
    heel=mix(heel,base+V{.175f,.84f,.56f},coil);
    heel=mix(heel,contact-V{.177f,.013f,0}+X*.14f*recover,strike);
    V follow=mix(base+V{.25f,1.3f,.46f},contact,ease(303,311,frame));
    float sweep=ease(296,311,frame);
    V viewDir=norm(V{1.12f-1.74f*sweep,.65f-.98f*sweep,1});
    float zoom=1.26f+1.41f*sweep+.44f*recover;
    establish(follow+viewDir*zoom,follow,43,-.41f+.67f*coil-.35f*strike,.84f,.047f*expf(-sq((frame-bootHit)*.46f)));
    Act kick{.26f,0,.64f,.11f,.62f*coil+.38f*strike};
    kick.footLock=true;kick.toe=heel;kick.turn=-.18f-.92f*coil+.63f*strike;
    kick.tilt=.36f*coil-.64f*strike;kick.lean=.063f-.16f*strike;
    kick.yield=.84f*coil;
    fighter(false,base,direction,kick);
    Act victim{.43f,0,.16f,.11f,0};
    victim.turn=-.39f+.41f*recover;victim.lean=-.84f*recover;victim.yield=.56f+.44f*recover;
    fighter(true,redBase,-X,victim);
    V boot=poses[0].toe[1];
    float round=ease(294,298,frame)*(1-ease(307,312,frame));
    if(round>.003f){
        // Look through a real hole in a fractured wave, centered on the turning hip.
        V viewNormal=-look;
        V center=eye+look*(zoom*.53f);
        float radius=zoom*(.41f-.176f*round);
        aperture(center,viewNormal,up,radius,zoom*1.29f,zoom*.083f,.61f*(1-ease(296,302,frame)),61);
        for(int j=0;j<17;j++){
            float a=j*2.399f+.76f*u;
            V v=right*cos(a)+up*sin(a);
            haze(center+v*radius*.97f+viewNormal*.041f,radius*.33f,.81f,a,SPRAY,.61f*round,52+j);
        }
    }
    if(frame>=302){
        for(int j=0;j<5;j++){
            float v=rnd(j+22)*.18f;
            V start=base+V{-.28f+sn(j)*.38f,.44f,.65f+v};
            V pivot=base+V{.08f,1.12f+sn(j)*.21f,1.12f};
            V end=boot+Y*(sn(j)*.076f);
            brush(start,pivot,end,.004f+.007f*rnd(j*74),rgb(j%3?0x83ccee:0xd4ffff),j%3?EYE:LIGHT,14,1);
        }
    }
    view.cold=vec(boot,.8f+strike*.51f);
    view.hot=vec(contact,.17f+.92f*recover);
    burst(contact,(frame-bootHit)/30.f,.86f,134);
    if(frame>=bootHit&&frame<bootHit+1)view.fx.z=.088f;
    view.exposure.w=.276f*expf(-sq((frame-301)*.42f))+.113f*ease(310,313,frame);
}
void groundStrike(float frame,float u){
    float land=1-ease(314,326,frame),plant=ease(326,335,frame);
    float lift=ease(338,355,frame);
    V body={2.04f-land*.99f-1.86f*lift,.49f*land+lift*lift*3.27f,.06f};
    V aim=body+V{-.34f,.12f+.56f*land+.48f*lift,.16f};
    V at=aim+V{-.44f-.98f*land,.22f+.58f*land-.73f*lift,1.11f+1.43f*land+.74f*lift};
    establish(at,aim,43,-.23f*land+.28f*lift,.45f+.64f*lift,.043f*expf(-sq((frame-327)*.42f)));
    Act stomp{.14f+.56f*lift,.24f*lift,.41f+.58f*lift,.72f*plant*(1-lift)};
    stomp.lean=.27f*plant-.29f*land;stomp.turn=-.31f*land+.47f*lift;
    fighter(true,body,-X,stomp);
    V p={1.61f,0,.133f};
    for(int i=0;i<64;i++){
        V center=p+X*(2.9f*sn(i))+Z*(1.36f*sn(i+103))-Y*(.26f+.296f*rnd(i+27));
        float size=.47f+.39f*rnd(i+33);
        gem(center,{size,-center.y+.025f,size*.84f},rgb(0x282433),STONE,8,5,X,Y,Z,.17f);
    }
    for(int i=0;i<23;i++){
        V a=p;
        float q=i*2.41f;
        V dir=X*cos(q)+Z*sin(q);
        for(int j=0;j<8;j++){
            V b=a+dir*(.24f+.27f*sn(146*i+j))*plant+Z*.119f*sn(i*7+j*5)*plant;
            a.y=b.y=.044f;
            if(plant>.05f)streak(a,b,.015f*plant,rgb(0xfa431d),EMBER);
            a=b;
        }
    }
    V foot=poses[1].ankle[0];
    if(plant>.12f)plume(p+Y*.1f,p+X*.47f+Y*(.21f+.86f*lift),.24f*plant,117,9);
    if(lift>.03f)plume(foot,p-X*.11f,.41f,149,12);
    burst(p,(frame-327)/30.f,.81f,134,1);burst(p,(frame-342)/30.f,.68f,91,1);
    view.hot=vec(p+Y*.23f,.2f+1.14f*lift);view.cold.w=.12f;
}
