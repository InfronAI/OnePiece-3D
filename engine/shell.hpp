// The shell uses a second, depth-tested render pass. The ink stream holds
// object coordinates so the glacial seams turn with the sphere.
void drawCage(){
    translucentStart=vertices.size();
    V center=view.cage.xyz;
    float radius=view.cage.w;
    float roll=-(t-26.28f)*1.34f+ease(27.81f,28.54f,t)*.89f;
    auto knot=[&](int i,int j){
        float a=tau*(i%58)/58,b=kPi*(j/35.f-.5f);
        V xyz={cos(a)*cos(b),sin(b),sin(a)*cos(b)};
        V n=turn(turn(xyz,Y,roll*.47f),Z,roll);
        V normal=norm(n+.114f*randomVec((i%58)*517+j)*cos(b));
        V p=center+n*radius*(1+.012f*sn(j*53+i%58)*cos(b));
        return Vertex{p,normal,vec(xyz,float(GLASS))};
    };
    Vertex previous[36]{};
    for(int i=0;i<=58;i++){
        Vertex last{},before{};
        for(int j=0;j<=35;j++){
            Vertex pt=knot(i,j),old=previous[j];
            if(i&&j)vertices.insert(vertices.end(),{last,before,old,last,old,pt});
            before=old;last=pt;previous[j]=pt;
        }
    }
}
void imprison(float u,bool close){
    float shape=close?ease(.0f,.72f,u):1;
    float fall=close?0:sat(u/.403f);
    float age=close?-.8f:(u-.403f)*1.9833f;
    float core=ease(.67f,.99f,close?0:u);
    float radius=1.235f+.305f*shape;
    float bounce=sin(kPi*ramp(.0f,.364f,age))*.36f+sin(kPi*ramp(.39f,.548f,age))*.091f;
    float lift=(close?3.66f:3.66f*(1-sq(fall)))+bounce;
    V center={1.23f+(close?.0f:1.12f*u),radius-.061f+lift,-.21f};
    V guard={-2.66f-.96f*u,close?3.23f:max(0.f,3.81f-17.81f*u*u),.61f};
    float pan=close?0:ease(.04f,.413f,u);
    if(close){
        V cam=center+V{-1.54f+1.47f*u,.08f-.16f*u,2.71f-.39f*u};
        establish(cam,center-X*(.79f*(1-shape)),52,-.21f*(1-u),.46f);
        V a=center-X*(1.73f-.02f*u)-Y*.09f+Z*.49f;
        V d=norm(X+Y*.35f),palmSide=-Z;
        V wrist=a-d*.094f;
        gauntlet(a-d*1.84f-Y*.81f,wrist,palmSide,Dye(false),.64f);
        hand(a,d,Y,Z,Dye(false),.16f+.21f*shape,1.39f,.23f);
    }else{
        V cam={-1.44f+1.97f*u,1.41f-pan*1.14f+u*.23f,7.96f+.11f*u};
        V focus=mix(center-X*.39f,center-X*1.91f,pan)-Y*(.06f+.29f*pan);
        establish(cam,focus,39,-.08f+.142f*u,.094f,.051f*expf(-sq(age*18)));
        Act tuck{.153f,.62f*(1-pan),.23f,.25f+.38f*pan};
        tuck.turn=-.64f*(1-pan);tuck.tilt=.57f*(1-pan);tuck.yield=.87f*(1-pan);
        tuck.lean=-.34f+.68f*pan;tuck.spread=.68f;
        V handAt=fighter(false,guard,norm(X+Y*.11f),tuck);
        tracer(handAt,handAt-X*.89f-Y*.46f,.142f,false,-1.3f,5);
        view.weather.x=.86f;
        bank(-1,8.61f,37.21f,2.38f,1,-2.54f);
        for(int k=0;k<9;k++){
            int j=651+k*34;
            V top={2.38f+sn(j)*1.64f,.21f*sn(j+48)-.25f,sn(j+52)*1.79f};
            float w=.71f+.37f*rnd(j+6);
            oval(top,{w,.47f,w*.81f},rgb(0x342637),STONE,X,Y,Z,12,8);
        }
        if(age>0){
            burst(center-Y*(radius-.24f),age,1.25f,142,-1);
            for(int i=0;i<28;i++){
                float life=ease(.087f*rnd(71*i),1.3f+.24f*rnd(32*i),age);
                float a=i*2.3999f;
                V drift=X*cos(a)+Z*sin(a);
                V p=center-Y*center.y+drift*(.83f+life*1.49f)+Y*(.19f+life*(.39f+.63f*rnd(i+52)));
                haze(p,(.24f+.53f*rnd(i))*(.57f+life),1.13f,.81f*sin(a),SOOT,
                     (1-life)*1.24f,i+59,.03f);
            }
            surf(guard,.84f,.811f*expf(-sq((age-.183f)*4.81f)));
            pulse(guard,age-.14f,2.91f);
        }
    }
    // The prisoner follows his own inertia as the ice rolls and rebounds.
    float angle=close?-.27f+.66f*u:.39f+1.18f*u+.41f*fall;
    V face=-X;
    V ortho=Y;
    Act guardPose{.53f+.47f*core,.49f-.41f*core,.19f,.38f+.13f*sin(t*4)};
    guardPose.lean=.31f;guardPose.turn=.78f*shape-.31f;guardPose.spread=.87f*(1-core);
    V base=center-ortho*.91f-face*.19f;
    size_t start=vertices.size();
    V fist=fighter(true,base,face,guardPose);
    // Rotate the complete pose, including the simulation of the trailing
    // cloth. A soft radius limit folds the cloth inside the forming shell.
    auto rotate=[&](V p){return center+turn(p-center,Z,angle);};
    for(size_t i=start;i<vertices.size();i++){
        V local=turn(vertices[i].p-center,Z,angle);
        float x=len(local)/radius;
        if(x>.833f)local*= (.833f+.14f*tanhf((x-.833f)/.14f))/x;
        vertices[i].p=center+local;
        vertices[i].n=turn(vertices[i].n,Z,angle);
    }
    fist=rotate(fist);
    transformPose(true,rotate);
    view.cage=vec(center,radius);
    view.cold=vec(center+Y*1.13f,.44f);
    view.hot=vec(fist,.033f+1.77f*core);
    if(core>.01f){
        haze(center+Z*1.62f-X*.61f,1.68f*core,.97f,0,GLOW,.39f*core,743,1);
        for(int j=0;j<8;j++){
            float a=j*2.39f;
            V ray=Y*sin(a)+X*cos(a);
            V p=center+ray*radius*.94f+Z*radius*.39f;
            brush(p,p+ray*.21f,p+ray*.52f*core,.008f*core,rgb(0xffbd58),LIGHT,8,1);
        }
    }else if(close){
        burst(center+Z*.69f,.37f*u,1.02f,107,-1);
        for(int i=0;i<24;i++){
            V ray=norm(randomVec(i*73+71));
            float age=sat(u*1.41f-.48f*rnd(i));
            V p=center+ray*radius*(.64f+.57f*age);
            haze(p,.33f+.34f*rnd(i+31),.82f,i,SPRAY,.87f*(1-age),i);
        }
    }
}
