// A skewed slab seen edge-on. The video camera can travel through the
// opening, so the inner, front and rear surfaces share the fracture line.
void aperture(V origin,V normal,V upAxis,float hole,float extent,float wall,float energy,int seed){
    V side=norm(cross(upAxis,normal)),vertical=cross(normal,side);
    constexpr int segments=64,layers=8;
    V front[layers+1]{},rear=O;
    for(int i=0;i<=segments;i++){
        int k=i%segments,id=seed+137*k;
        float a=tau*k/segments;
        float wobble=1+.115f*sn(id)+.075f*sin(a*5+.27f)+.057f*sin(a*11);
        float r=max(.012f,hole)*wobble;
        V ray=side*cos(a)+vertical*sin(a);
        V tangent=vertical*cos(a)-side*sin(a);
        V root=origin+ray*r+normal*wall*(.28f*sn(id+1)-.061f);
        V other=origin+ray*(r+.137f*wall)-normal*wall*(.9f+.14f*sn(id+4));
        if(i){
            quad(front[0],root,other,rear,rgb(0x6fb2d9),SHELF);
            tri(rear,other,origin+ray*extent-normal*wall,rgb(0x74acd9),SHELF);
            tri(rear,origin+ray*extent-normal*wall,
                origin+(side*cos(a-tau/segments)+vertical*sin(a-tau/segments))*extent-normal*wall,
                rgb(0x5195ca),SHELF);
        }
        rear=other;
        V old=O,last=O;
        for(int j=0;j<=layers;j++){
            float v=float(j)/layers;
            float depth=wall*(.08f+.14f*sn(id+23*j)+.074f*sin(6*a+.62f*j));
            V p=(j==0?root:origin+ray*(r+sq(v)*(extent-r))+
                 tangent*sq(v)*(.31f*sn(id+12*j))+normal*depth);
            V down=front[j];
            if(i&&j){
                V col=mix(rgb(0x2175bc),rgb(0xaee7ff),.59f+.19f*cos(a*7)+.12f*sn(21*i+j));
                quad(last,old,down,p,col,SHELF);
            }
            if(j&&j<7&&k%4==0&&r>.05f){
                V off=normal*(.009f+.021f*rnd(i)),end=p+off;
                if(j+sn(i)<energy*5.16f){
                    streak(last+off,end,.039f*(1-v),rgb(0xff591c),FLAME);
                    streak(last+off*1.08f,end+off*.11f,.016f*(1-v),rgb(0xffd25a),LIGHT);
                }else slash(last+off,end,.018f*(1-v),rgb(0xc5eeff),EYE);
                if(j==3&&i%8==0){
                    V mid=mix(last,p,.57f)+off;
                    brush(mid,mid+tangent*.13f,p+tangent*.42f+off,.011f,rgb(white),EYE,7,1);
                }
            }
            old=down;last=p;front[j]=p;
        }
        if(energy>.01f){
            float flick=.57f+.33f*sin(7*t+i);
            V leading=root+normal*.092f;
            if(i%3==0)haze(leading,.23f+.47f*energy,1.33f,a,GLOW,energy*(.26f+.19f*flick),id,1);
            if(i%3==1){
                haze(leading+ray*.12f,.19f+.21f*flick,1.39f,a,GAS,.76f*energy,id,.83f);
                V p=leading+ray*.21f;
                crystal(p,p+normal*(.37f+.21f*sn(id+43))+ray*.14f,.093f+.07f*sn(id+28),a,id);
            }
        }
    }
}
void javelins(bool high,float u){
    float m=smooth(u),follow=ease(.36f,.89f,u);
    V start=high?V{-5.43f,6.91f,.85f}:V{-3.53f,4.53f,.74f};
    V target=high?V{2.47f,2.21f,.13f}:V{5.41f,2.96f,-.33f};
    V direction=norm(target-start);
    V lateral=norm(cross(direction,Y)),lift=cross(lateral,direction);
    V p=mix(start,target,high?.032f+min(.961f,1.38f*u):.04f+.81f*m);
    V focus=high?mix(p,target,.88f*follow):p+direction*(.71f+.54f*u);
    V offset=high?V{-1.52f+1.39f*follow,1.86f+.58f*u,2.48f-1.92f*m}:
                  V{1.22f-2.94f*m,.36f-.59f*u,2.96f+.96f*follow};
    establish(focus+offset,focus,high?52:49,high?-.28f+.39f*m:.37f-.53f*m,.54f+.39f*sin(u*3.13f));
    view.weather.x=high?1.f:.13f;
    V top=start+direction*(high?5.44f:3.66f)-lift*(high?1.051f:1.47f)-lateral*(high?.47f:3.27f);
    if(high){
        floe(top,direction,lateral,lift,15.43f,10.71f,1.44f,486,false,.088f);
    }else{
        floe(top,direction,lift,lateral,9.81f,8.62f,1.61f,119,false,.104f);
        for(int i=0;i<9;i++){
            V root=start+direction*((i-1)*.78f)-lift*(3.26f+.37f*rnd(i+19))-lateral*(1.49f+.31f*sn(i+120));
            crag(root,(lift+direction*.49f)*(4.29f+.56f*sn(i+21)),direction,lateral,.93f,.93f,false,58*i+31);
        }
    }
    V smith=target-Y*1.19f+direction*(high?.61f:.17f);
    float intercept=high?ease(.56f,.73f,u):0;
    Act counter{.29f+.68f*intercept,.34f,.04f+.93f*intercept,.38f-.28f*m,0,
               target+direction*(.38f-.47f*intercept),true};
    counter.lean=-.21f*m;counter.turn=-.81f+.93f*intercept;counter.tilt=-.31f+.37f*u;
    V palm=fighter(true,smith,norm(-direction+lateral*.43f),counter);
    if(!high||u<.81f){
        Act send{.64f+.34f*m,.13f,.47f,.34f};send.spread=.72f;send.turn=.19f;send.lean=.12f;
        V source=fighter(false,start-direction*.81f-Y*1.16f,direction,send);
        burst(source,.02f+.93f*u,.54f,85,-1);
        for(int i=0;i<7;i++)
            haze(start+lift*(.37f*sn(i))+lateral*.21f,.32f*sin(kPi*m),1.33f,1.f,SPRAY,.68f,i+7);
    }
    for(int j=0;j<6;j++){
        float a=2.39f*j;
        V offset=(lift*cos(a)+lateral*sin(a))*(j==0?0:.48f+.39f*rnd(j*27));
        float time=(high?1.48f*u:1.01f*u)-.087f*rnd(j*4);
        float point=(j==0?0:.15f*sn(77*j))+time;
        float scale=ease(-.01f,.27f,point);
        if(high)scale*=1-ease(.94f,1.12f,point);
        if(scale<.001f)continue;
        V origin=start+offset,end=target+offset*.34f;
        V tip=mix(origin,end,point);
        V d=norm(end-origin);
        float size=(.077f+.075f*rnd(j+65))*scale;
        V tail=tip-d*(2.48f*scale+.38f);
        crystal(tail,tip,size,a+t*.61f,173*j);
        V line=mix(tip,tail,.49f)+lift*size*.86f;
        slash(tip,line,size*.119f,rgb(0xd1ffff),LIGHT);
        for(int k=0;k<5;k++){
            V curve=turn(lateral,d,k*2.39f+t*.93f);
            V pt=line+curve*size*.49f;
            V dest=tail-d*(.74f+rnd(k+32*j))*scale+curve*size*(1.2f+.74f*rnd(j+21));
            brush(pt,mix(pt,dest,.41f)+curve*.114f,dest,(k==0?.29f:.12f)*size,
                  rgb(k%3?0xf3ffff:0xa1d4ff),k%3?EYE:LIGHT,9,1);
        }
        if(j%2==0)haze(line,.3f,.72f,a,SPRAY,.31f,j+131);
    }
    view.cold=vec(p,.39f);view.hot=vec(palm,.012f);
    if(intercept>.005f){
        V f=norm(-direction+Z*.23f);
        V tip=palm+f*.188f;
        moltenFist(tip,f,Z,.12f+.37f*intercept,.76f,.84f);
        burst(tip,(u-.618f)*1.23f,.72f,236);
        view.hot=vec(tip,1.22f*intercept);
    }
}
void punchThrough(bool late,float u){
    float hit=late?.36f:.06f;
    float pressure=ease(0,hit,u);
    float heat=ease(hit*.11f,hit+.24f,u);
    float pass=ease(hit+.06f,.94f,u);
    float slide=ease(.45f,.98f,u);
    V point=Y*2.63f;
    V normal=norm(X+Y*.083f+Z*(late?.16f:-.09f));
    V direction=-normal;
    V nose=point+normal*((1-pressure)*1.27f-.08f-pass*(late?.37f:1.72f));
    V actor=point+normal*((late?3.14f:2.21f)-1.14f*pass+(1-pressure)*.79f)-Y*1.33f-Z*.23f;
    V cam=late?nose+V{.75f+.44f*u,.43f+.36f*u,2.81f+1.46f*slide}:
            point+V{1.38f-4.58f*ease(.61f,.97f,u),.21f+.19f*u,3.16f-2.31f*ease(.41f,.709f,u)};
    V aim=late?mix(nose,actor+Y*1.31f,.34f+.25f*pass):mix(point+X*.93f,point-X*.31f,slide);
    establish(cam,aim,late?44:51,.153f-.31f*u,.61f+.42f*pressure,.041f*expf(-sq((u-hit)*13)));
    Act ram{.93f,.26f,.72f+.28f*pass,.26f-.19f*pass};
    ram.turn=.42f*pressure;ram.yield=.06f;ram.look=.35f*pass;
    V palm=fighter(true,actor,direction,ram);
    float radius=.37f+.13f*heat-.17f*pass;
    if(!late&&u>.57f){
        V guard=point-normal*(2.21f-.31f*slide)-Y*1.61f-Z*.44f;
        Act brace{.45f,.14f,.35f,.3f,0,nose-normal*.16f,true};
        brace.turn=-.79f;brace.lean=-.31f*slide;brace.spread=.94f;
        fighter(false,guard,normal,brace);
    }
    aperture(point,normal,Y,.03f+.72f*heat+.91f*pass,7.39f,.51f,heat,74);
    V d=norm(nose-palm+direction*.19f);
    moltenFist(nose,d,Z,radius,max(.33f,len(palm-nose)-radius*.63f),.48f);
    for(int j=0;j<16;j++){
        float t1=frac(t*1.53f+rnd(j));
        V center=mix(nose,palm,t1)+V{0,.36f*sin(j*2.41f),.248f*cos(j*2.41f)};
        haze(center,.17f+.23f*rnd(j+93),.85f,j,j%3?GAS:SOOT,.77f*sin(kPi*t1),j+17,j%3?.6f:.23f);
    }
    float age=(u-hit)*1.34f;
    burst(point+Z*.23f,age,.92f,237);
    if(pass>.01f)burst(nose,(u-.66f)*.73f,.58f,176,1);
    float glow=late?ease(.76f,1,u):.106f*pass;
    haze(nose+Z*.46f,.61f+1.73f*glow,1.12f,.41f,GLOW,.19f+.21f*glow,88,1);
    if(late&&glow>.01f)for(int i=0;i<14;i++){
        V a=point+normal*.34f+Z*(1.42f*sn(i+4))+Y*(.81f*sn(i+139));
        haze(a+Z*.39f,.08f+glow*.89f,1.26f,i,GAS,.91f*glow,i,.54f+.32f*sn(i*71));
    }
    view.hot=vec(nose,1.51f+.53f*heat);view.cold=vec(point,.14f*(1-heat));
}
void reversal(float u){
    float m=ease(.04f,.78f,u),roll=ease(.19f,.96f,u),release=ease(.62f,1,u);
    V center={0,2.17f+1.73f*m,.11f};
    // An almost vertical boom passes over the pair as their hold breaks.
    float angle=.12f+2.96f*roll;
    V axis=norm(-X*cos(angle)+Z*sin(angle));
    V strafe=cross(axis,Y);
    V at=center+V{1.08f-2.12f*m,-.08f+4.21f*sin(kPi*roll),1.68f+2.09f*m};
    V aim=center+Y*(.12f-.27f*m)-axis*(.04f+.31f*release);
    establish(at,aim,48,.29f-.55f*roll,.57f+.36f*sin(kPi*roll),.014f);
    V blueBody=center-axis*(.74f+release*.66f)-Y*(1.14f+.47f*release)+strafe*.11f;
    V redBody=center+axis*(.91f+.57f*release)-Y*(1.15f-.29f*release)-strafe*.07f;
    V hook=center+Y*(.07f+.64f*release)+strafe*.07f;
    V stop=center+axis*(.09f-.36f*release)+Y*.04f;
    Act ice{.39f,.41f,.63f,.37f,0,stop,true};
    ice.spread=.87f;ice.turn=-.67f+.92f*m;ice.tilt=.36f-.51f*release;ice.lean=-.41f+.49f*m;
    Act fire{.81f,.37f,.98f,.21f,0,hook,true};
    fire.turn=.69f-.91f*m;fire.tilt=-.47f+.83f*m;fire.lean=.09f-.64f*release;
    V palm=fighter(false,blueBody,axis,ice);
    V fist=fighter(true,redBody,-axis,fire);
    plume(fist,fist+axis*(.91f-.71f*release)+Y*.22f,.136f+.12f*release,89,9);
    view.weather.x=.13f+.87f*sin(kPi*roll);
    if(roll>.51f){
        float h=ease(.51f,.94f,roll);
        shelfSide(1,.36f,.23f,-4.38f,23.6f,14.83f,1.29f*h,803);
        shelfSide(-1,.36f,.31f,-4.38f,23.6f,14.81f,0,856);
    }
    for(int i=0;i<39;i++){
        float a=i*2.399f+t*3.26f;
        float age=frac(u*1.18f+rnd(i));
        V dir=strafe*cos(a)+Y*sin(a);
        float len=.08f+age*1.16f;
        V p=palm+dir*len+axis*(.22f*sn(22*i)+.31f*age);
        float fade=sin(kPi*age)*(1-.6f*release);
        haze(p,.14f+.22f*rnd(i+37),.74f,a,CLOUD,.87f*fade,33+i);
        slash(p,p+dir*.14f,.006f*fade,rgb(0xbcf4ff));
    }
    burst(palm,u-.34f,.56f,98,-1);
    view.cold=vec(palm,.34f+.76f*m);view.hot=vec(fist,.81f-.39f*m);
}
