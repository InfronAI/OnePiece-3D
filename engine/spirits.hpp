// Each feather is a bowed vane following a curved rachis. The asymmetry of
// the two halves and notches on the trailing edge give the wing its fringe.
void feather(V a,V b,V c,V side,V dorsal,float width,V pigment,int seed,bool primary=true){
    if(width<.001f)return;
    const int n=primary?14:7;
    Point oldL{},oldR{},oldC{};
    V prev=O;
    float s=.19f*sn(seed);
    for(int j=0;j<=n;j++){
        float u=float(j)/n;
        V tangent=norm(mix(b-a,c-b,u));
        V axis=norm(side-tangent*dot(side,tangent));
        V face=norm(cross(tangent,axis));if(dot(face,dorsal)<0)face=-face;
        float breadth=(.48f+.55f*sin(powf(u,.85f)*kPi))*(1-.57f*sq(u))*(1-ease(.77f,1,u));
        float w=width*breadth;
        float barb=(j>n/3&&j<n-1&&rnd(seed+127*j)<.20f)?.36f:1.f;
        V pt=bez(a,b,c,u)+face*(width*.37f*sin(kPi*u));
        V stem=pt+face*w*.23f;
        V left=pt+axis*(w*(1+s))-tangent*(w*.21f);
        V rim=pt-axis*(w*barb*(1-s))-tangent*(w*.12f);
        Point L={left,norm(face+axis*.49f)},R={rim,norm(face-axis*.38f)},C={stem,face};
        if(j){
            patch(oldL,oldC,C,L,pigment,PLUME);
            patch(oldC,oldR,R,C,pigment*V{.72f,.91f,.98f},PLUME);
            if(primary){
                streak(oldC.p+face*.002f,stem+face*.002f,w*.032f,rgb(0xd4f8ff),EYE);
                slash(oldL.p+face*.002f,left+face*.002f,.057f*w,rgb(0xe0ffff),EYE);
                if(j%3==1&&u>.19f)slash(prev,rim,.042f*w,rgb(0x2977b2),EYE);
            }
        }
        oldL=L;oldR=R;oldC=C;prev=stem;
    }
}
// In a skimming pass the near wing pitches before the downstroke.
// Blend the joint directions, then put the elbow, wrist and hand back
// at their measured lengths. The outer vanes respond a little later.
struct Oar {
    float fold,roll,lower,drag,recover;
    static Oar at(float f){
        return {ease(3560,3573,f),ease(3572,3582,f),ease(3582.67f,3588.9f,f),
                ease(3587,3598,f),ease(3594,3619,f)};
    }
    float amount()const{return fold;}
    void pose(V shoulder,V& elbow,V& wrist,V& end)const{
        V a=elbow-shoulder,b=wrist-elbow,c=end-wrist;
        V high={.14f,.11f,1},mid={.47f,.21f,1},outer={.711f,.73f,1};
        V e=mix(mix(high,V{.24f,-.653f,1},roll),V{.397f,-.281f,1},lower);
        V w=mix(mix(mid,V{.86f,-.736f,.71f},roll),V{.941f,-.136f,.731f},lower);
        V d=mix(mix(outer,V{.86f,.21f,.541f},roll),V{.989f,.117f,.191f},lower);
        e=mix(e,V{.351f,-.257f,.941f},recover);
        w=mix(w,V{.196f,-.518f,.761f},recover);
        d=mix(d,V{-.183f,-.747f,.629f},recover);
        // Water pressure lifts the forearm on the return stroke.
        // Rotate about each joint instead of shortening the wing.
        auto joint=[&](V start,V axis,V goal,float floor){
            float length=len(axis);
            V out=norm(mix(norm(axis),norm(goal),amount()));
            float lift=lower*ease(.08f,.84f,recover);
            float y=(floor-start.y)/length;
            if(lift>0&&out.y<y){
                float r=mix(out.y,min(.923f,y),lift);
                out=norm(V{out.x,0,out.z})*sqrtf(1-r*r)+Y*r;
            }
            return start+out*length;
        };
        elbow=joint(shoulder,a,e,.513f);
        wrist=joint(elbow,b,w,.357f);
        end=joint(wrist,c,d,.41f);
    }
    V featherAxis(float v,V regular,float rootY)const{
        float u=2*v-1;
        float angle=-.437f+.87f*v+.171f*roll+1.451f*lower;
        float length=1.009f-.39f*sq(u);
        V lift=V{sin(angle),cos(angle),.09f+.164f*v}*length;
        lift=mix(lift,V{.371f+.511f*v,-.083f+.129f*v,.041f},drag);
        lift=mix(lift,V{.68f+.19f*v,-.513f-.361f*v,-.181f+.317f*v},recover);
        V direction=mix(regular,norm(lift),amount());
        direction=norm(direction);
        float low=-(rootY+.287f)*.291f;
        if(direction.y<low&&lower>.001f){
            float y=mix(direction.y,min(low,.23f),lower*ease(.011f,.19f,recover));
            direction=norm(V{direction.x,0,direction.z})*sqrtf(1-y*y)+Y*y;
        }
        return direction;
    }
};
void falcon(V tip,V dir,float scale,float phase,float roll=0,float grow=1,float fold=0,bool sheath=false,bool ruff=false,float stroke=0,float rake=0){
    if(scale<.008f)return;
    V f=norm(dir),s=turn(sideOf(f,Y),f,roll),u=norm(cross(s,f));
    auto at=[&](float x,float y,float z){return tip+scale*(f*x+u*y+s*z);};
    const V belly=rgb(0xc1f2ff),mid=rgb(0x5fc8f6),mask=rgb(0x102e72);
    float r=scale;
    float flap=sin(phase),lift=cos(phase-.49f);
    loom(at(-.64f,.24f,0),at(-2.9f,-.18f,0),u,
        {{0,.14f*r,.146f*r},{.12f,.249f*r,.28f*r,-.045f*r},{.33f,.451f*r,.432f*r,-.095f*r},
         {.55f,.51f*r,.451f*r},{.69f,.39f*r,.36f*r},{.87f,.23f*r,.214f*r},{1,.117f*r,.112f*r}},
         mid,PLUME,23,.042f,.35f);
    oval(at(-.86f,.184f,0),V{.433f,.302f,.283f}*r,belly,PLUME,f,u,s,25,14);
    if(!sheath){
        // The hooked beak ends at the animation's actual strike point.
        loom(at(-.63f,.131f,0),tip,u,
             {{0,.204f*r,.114f*r},{.12f,.178f*r,.124f*r,.027f*r},{.43f,.147f*r,.089f*r,.071f*r},
              {.78f,.088f*r,.064f*r,.079f*r},{.91f,.047f*r,.043f*r,.059f*r},{1,.003f*r,.002f*r}},
             rgb(0x84d7fb),PLUME,16);
        loom(at(-.72f,.023f,0),at(-.118f,.054f,0),u,
             {{0,.123f*r,.023f*r},{.19f,.164f*r,.064f*r,.016f*r},{.69f,.082f*r,.037f*r,.016f*r},{1,.009f*r,.005f*r}},
             rgb(0x4675b6),PLUME,14);
    }
    for(int j=-5;j<=5;j++){
        float v=j/5.f;
        V root=at(-.59f-.11f*fabsf(v),.385f-.062f*sq(v),.13f*v);
        V end=at(-1.71f+.35f*fabsf(v),.67f+.11f*sn(j+224),.29f*v);
        feather(root,mix(root,end,.54f)-u*.071f*r,end,s,u,.087f*r,
                j%3?rgb(0xa2e4ff):belly,j+39,true);
    }
    for(int sign:{-1,1}){
        V z=sign*s;
        auto p=[&](float x,float y,float depth){return at(x,y,depth*sign);};
        if(!sheath){
            brush(p(-.681f,.067f,.188f),p(-.29f,.133f,.133f),p(-.024f,.074f,.025f),
                  .0091f*r,mask,PEN,12,.73f);
            oval(p(-.416f,.183f,.14f),V{.046f,.014f,.011f}*r,mask,PEN,f,u,z,10,6);
        }
        V orbit=p(-.759f,.241f,.276f);
        V a=norm(f-u*.19f),b=norm(u+f*.19f);
        blade(orbit+f*.081f*r,p(-1.16f,.31f,.35f),p(-1.58f,.55f,.251f),u,z,.092f*r,mask,PEN,12);
        oval(orbit,V{.141f,.094f,.035f}*r,mask,PEN,a,b,z,17,9);
        oval(orbit+z*r*.026f,V{.1f,.061f,.025f}*r,rgb(0x0b97ca),EYE,a,b,z);
        oval(orbit+r*(f*.032f+z*.047f),V{.048f,.052f,.013f}*r,rgb(0x4affff),LIGHT,a,b,z);
        oval(orbit+r*(f*.034f+z*.061f),V{.018f,.041f,.009f}*r,mask,PEN,a,b,z,12,7);
        oval(orbit+r*(f*.051f+z*.07f+u*.024f),V{.013f,.016f,.014f}*r,rgb(white),LIGHT,a,b,z,10,5);
        brush(p(-.554f,.238f,.25f),p(-.81f,.376f,.376f),p(-1.42f,.412f,.291f),.034f*r,mask,PEN,12,1);
        for(int j=0;j<10;j++){
            float v=j/9.f;
            V root=p(-.75f-.24f*v,.413f-.31f*v,.191f+.063f*sin(v*kPi));
            V crest=p(-1.71f-.14f*rnd(j*92),.823f-.83f*v,.12f+.41f*v);
            feather(root,mix(root,crest,.52f)-u*r*.119f,crest,u,z,.113f*r,
                    j<4?belly:j<7?mid:rgb(0x7ee5ff),j,j%3==0);
        }
        for(int j=0;j<9;j++){
            float v=j/8.f;
            V start=p(-.86f-.59f*v,.028f-.19f*v,.18f+.23f*v);
            V end=p(-1.21f-.71f*v,-.41f-.094f*sin(kPi*v),.21f+.24f*v);
            feather(start,mix(start,end,.43f)-u*.061f*r,end,norm(u-f),z,.12f*r,belly,31+j,false);
        }
        if(grow<.014f)continue;
        // Shoulder, elbow and wrist oscillate out of phase. On a downstroke
        // the tips follow the wrist instead of passing through the torso.
        V shoulder=p(-1.34f,.181f,.32f);
        float sweep=(-.11f-.63f*fold);
        float backwing=sign<0?ease(3582,3587,stroke)*(1-ease(3598,3613,stroke)):0;
        float turnPhase=mix(phase,1.364f,backwing);
        float e=(.30f+.79f*sin(turnPhase))*(1-fold)+fold*1.04f;
        float w=(.24f+.96f*sin(turnPhase-.49f))*(1-fold)+fold*2.16f;
        float h=(.21f+1.16f*sin(turnPhase-.83f))*(1-fold)+fold*3.18f;
        V elbow=shoulder+r*grow*(1.36f*(z*cos(e)+u*sin(e))-f*.186f);
        V wrist=elbow+r*grow*(1.21f*(z*cos(w)+u*sin(w))+f*(.39f-.24f*fold));
        V end=wrist+r*grow*(1.89f*(z*cos(h)+u*sin(h))+f*(-.36f+sweep+.13f*lift));
        if(rake!=0){
            // Sweep both full wings back around the shoulder joints. Keep
            // bone lengths fixed as the leading edge turns into the wind.
            elbow=shoulder+turn(elbow-shoulder,s,rake);
            wrist=shoulder+turn(wrist-shoulder,s,rake);
            end=shoulder+turn(end-shoulder,s,rake);
        }
        Oar oar=Oar::at(sign>0?stroke:0);
        float scull=oar.amount();
        if(scull>0)oar.pose(shoulder,elbow,wrist,end);
        if(oar.recover>.0001f){
            // Flexible coverts fan out across the forward shoulder as
            // the arm rises. Their roots stay under the breast feathers.
            for(int j=0;j<29;j++){
                float q=j/28.f;
                V a=mix(shoulder,elbow,.049f+.793f*q);
                V b=mix(elbow,wrist,.081f+.712f*q);
                V end=b+V{.614f+.393f*sn(489*j),.031f-.476f*q,.381f+.231f*sn(j+47)}*r;
                end=mix(a,end,oar.recover);
                V bend=mix(a,end,.463f)+V{.149f,.203f,.369f}*r*oar.recover;
                V across=norm(cross(Z,end-a));
                feather(a,bend,end,across,Z,.116f*r*oar.recover,j%2?belly:mid,1137+j,true);
            }
        }
        auto edge=[&](float v){
            if(v<.32f)return bez(shoulder,mix(shoulder,elbow,.49f)+u*.17f*r*grow,elbow,v/.32f);
            if(v<.59f)return bez(elbow,mix(elbow,wrist,.57f)+f*.14f*r*grow,wrist,(v-.32f)/.27f);
            return bez(wrist,mix(wrist,end,.57f)+u*.22f*r*grow,end,(v-.59f)/.41f);
        };
        V last=shoulder,tail=shoulder;
        for(int j=0;j<=31;j++){
            float v=j/31.f,second=ease(.49f,.93f,v);
            V root=edge(v);
            V lateral=norm(edge(min(1.f,v+.013f))-edge(max(0.f,v-.013f)));
            V normal=norm(cross(lateral,f))*sign;
            float chord=1.67f+.51f*sin(v*4.83f)+.48f*second;
            V dir1=norm(-f*(1.11f-.61f*second)+lateral*(.19f+.93f*second)+u*(-.29f+.28f*sin(v*4+phase-.8f)));
            if(scull>0){
                chord+=scull*(.31f-.373f*second+(.41f-.292f*oar.drag)*sn(161*j)-1.241f*oar.lower+.329f*oar.recover);
                dir1=oar.featherAxis(v,dir1,root.y);
                normal=norm(mix(normal,Z,scull));
            }
            V trailing=root+r*grow*(dir1*chord+u*.37f*lift*v);
            V tangent=norm(cross(dir1,normal))*sign;
            if(j&&scull<.74f)quad(last,tail,trailing,root,mid,PLUME);
            last=root;tail=trailing;
            float len=r*grow;
            V tip1=trailing+dir1*len*(.23f+.41f*rnd(237*j)+.39f*second);
            V control=mix(root,tip1,.61f)+normal*len*(.084f+.12f*second)+scull*V{-.284f,-.796f+.637f*oar.drag,.693f}*len+f*.06f*len;
            V color=mix(rgb(0x4eb7ee),rgb(0xcdf9ff),.28f+.47f*second+.17f*sn(87*j));
            feather(root,control,tip1,tangent,normal,len*(.17f+.064f*second+.093f*scull),color,j+61);
            for(int k:{-1,1}){
                V n=normal*k;
                V tip2=bez(root,control,tip1,.62f+.036f*sn(j*31))+n*len*.109f;
                V arc=mix(root,tip2,.58f)+n*.22f*len;
                feather(root+n*.046f*len,arc,tip2,tangent,n,.186f*len,
                        j%3==1?mid:rgb(0x4088d9),39+j,false);
                if(j%2==0){
                    V tip3=bez(root,arc,tip2,.63f)+n*.051f*len;
                    feather(root,arc+n*.13f*len,tip3,tangent,n,.214f*len,belly,j+76,false);
                }
            }
            if(ruff){
                // Narrow pointed underwing coverts follow the same elbow
                // and wrist as the main vanes. Overlap each adjacent root,
                // shortening the innermost row toward the tips.
                for(int layer=0;layer<3;layer++){
                    float along=.17f+.173f*layer+.041f*sn(171*j+layer);
                    float out=.587f+.179f*layer+.146f*sn(819*j+layer);
                    float drift=.06f+.17f*rnd(571*j+71*layer)+v*.417f;
                    V start=bez(root,control,tip1,along)-normal*(.291f*len);
                    V end=bez(root,control,tip1,out)-normal*len*(.29f+.047f*layer)
                        +lateral*drift*len+dir1*len*(.15f+.097f*layer);
                    V bow=mix(start,end,.5f)-normal*len*(.121f+.039f*sn(237*j));
                    float value=.373f+.144f*layer+.163f*sn(915*j+layer);
                    V c=mix(rgb(0x11559b),rgb(0xb8ecff),sat(value));
                    feather(start,bow,end,tangent,-normal,len*(.103f+.013f*layer),c,j*137+layer,true);
                    if(layer==2&&j%3!=0){
                        V tip4=end+dir1*len*(.223f+.789f*sq(rnd(j*77)))+lateral*(.211f*v*len);
                        crystal(bow,tip4,.063f*len,phase*.127f,j*619);
                    }
                }
            }
            if(j%5==1&&stroke==0){
                V whiff=tip1-f*len*(1.67f+.93f*rnd(j));
                brush(tip1,mix(tip1,whiff,.46f)+u*.16f*r,whiff,.017f*len,rgb(0xbcedff),EYE,10,1);
            }
        }
        haze(elbow,.68f*r*grow,1.23f,.37f,GLOW,.23f,17);
    }
    if(ruff){
        // Four rows sweep across the breast. Each quill curves in the
        // bird's local frame so banking never shears the throat feathers.
        for(int i=0;i<4;i++){
            for(int j=-10;j<=10;j++){
                int seed=311*i+j*749;
                float a=j*.153f+.059f*i;
                V back=norm(-u*cos(a)+s*sin(a));
                V lateral=cross(f,back);
                float x=-.993f-.313f*i+.131f*sq(j*.1f);
                V start=at(x,.071f-.053f*i,0)+back*r*(.285f+.055f*i);
                V end=at(x-.66f-.337f*rnd(seed),-.041f-.063f*i,0)+back*r*(.61f-.021f*i);
                V mid=mix(start,end,.49f)+back*r*.14f;
                V col=mix(rgb(0x2b9edb),belly,.41f+.27f*sn(seed+17)+.077f*i);
                feather(start,mid,end,lateral,back,.116f*r,col,seed,true);
            }
        }
        for(int sign:{-1,1}){
            V out=s*sign;
            for(int j=0;j<11;j++){
                float h=j/10.f;
                V root=at(-.713f-.316f*h,.237f-.3f*h,sign*(.29f-.13f*h));
                V end=at(-1.77f-.181f*h,.83f-.921f*h,sign*(.311f+.246f*h));
                V b=mix(root,end,.521f)+out*r*.116f;
                feather(root,b,end,u,out,r*.083f,j%2?mid:belly,981+j);
            }
            V brow=at(-.389f,.322f,.167f*sign);
            V corner=at(-.913f,.43f,.319f*sign);
            blade(brow,mix(brow,corner,.35f)+u*.073f*r,corner,u,out,.041f*r,mask,PEN,14);
            V eye=at(-.674f,.224f,.263f*sign);
            V direction=norm(out*.57f+f*.82f);
            V wide=norm(f*.57f-out*.82f-u*.43f);
            oval(eye,{.139f*r,.059f*r,.037f*r},mask,PEN,wide,u,direction,14,8);
            oval(eye+direction*r*.026f,{.093f*r,.034f*r,.023f*r},rgb(0x73f7ff),LIGHT,wide,u,direction,16,9);
            oval(eye+direction*r*.043f,{.017f*r,.026f*r,.011f*r},mask,PEN,wide,u,direction,10,6);
        }
    }
    for(int j=-7;j<=7;j++){
        float v=j/7.f;
        V end=at(-5.56f+1.41f*fabsf(v),.041f+.24f*sin(phase+v*3),1.07f*v);
        V root=at(-2.18f,-.05f,v*.26f);
        feather(root,mix(root,end,.53f)-u*(r*(.61f+.21f*v)),end,s,u,r*.192f,
                j%2?belly:mid,17+j);
    }
    for(int i=0;i<58;i++){
        float life=frac(t*1.73f+rnd(i+43));
        V p=at(-1.4f-6.21f*life,flap*1.21f+sn(i)*1.27f,3.7f*sn(i+73));
        slash(p,p-f*(.09f+.46f*life)*r,r*.013f*sin(kPi*life),rgb(0xa6f5ff),LIGHT);
    }
}
// Dark fangs with a hot bevel. The broad roots follow the curve of the
// palate. The tips are directed back towards the pivot of the jaw.
void fang(V a,V point,V inward,V toward,float radius,int seed,int material=CHAR){
    V bend=norm(inward);
    float r=radius;
    loom(a,point,bend,{{-.21f,.69f*r,.65f*r},{0,r,.83f*r},{.29f,.85f*r,.68f*r,-.28f*r},
        {.63f,.49f*r,.54f*r,-.25f*r},{.91f,.19f*r,.19f*r,-.09f*r},{1,0,0}},
        rgb(seed%3==1?0x541425:0x300e1c),material,10,.063f);
    V end=a+toward*.88f*r;
    brush(end,mix(end,point,.45f)-bend*.61f*r+toward*.17f*r,point,.083f*r,rgb(0xff5c16),FLAME,10,1);
}
void jaws(V point,V dir,float scale,float open,float roll=0,int enamel=CHAR){
    if(scale<.012f)return;
    const float r=scale;
    V f=norm(dir),s=turn(sideOf(f,Y),f,roll),u=norm(cross(s,f));
    auto at=[&](float x,float y,float z){return point+r*(f*x+u*y+s*z);};
    const V skin=rgb(0x8f2116),dark=rgb(0x461328),basalt=rgb(0x361729),ember=rgb(0xf34514);
    V pivot=at(-1.64f,.04f,0);
    float pitch=.097f+.34f*open;
    V forward=f*cos(pitch)+u*sin(pitch),up=u*cos(pitch)-f*sin(pitch);
    auto head=[&](float x,float y,float z){return pivot+r*(forward*x+up*y+s*z);};
    oval(head(-.201f,.207f,0),V{.99f,.941f,1.01f}*r,skin,CHAR,forward,up,s,25,16);
    loom(head(-.536f,.39f,0),head(1.54f,.27f,0),up,
        {{0,.68f*r,.51f*r},{.19f,.96f*r,.72f*r},{.38f,.83f*r,.64f*r},{.51f,.74f*r,.49f*r,-.016f*r},
         {.67f,.59f*r,.314f*r},{.91f,.43f*r,.28f*r},{1,.281f*r,.18f*r}},skin,CHAR,25,.041f);
    // Nose, low cheek and a long hot ridge across the snout.
    oval(head(1.48f,.362f,0),V{.196f,.173f,.354f}*r,basalt,CHAR,forward,up,s,18,10);
    brush(head(.29f,.89f,0),head(.73f,.5f,0),head(1.51f,.513f,0),.064f*r,ember,FLAME,14,.71f);
    oval(at(-1.47f,.04f,0),V{.41f,.61f,.63f}*r,ember,EMBER,f,u,s,20,12);
    oval(at(-1.13f,.073f,0),V{.19f,.37f,.43f}*r,rgb(0xffd34a),LIGHT,f,u,s,16,10);
    for(int j=0;j<14;j++){
        float a=tau*j/14;
        V v=s*cos(a)+u*sin(a);
        V base=at(-1.19f,0,0)+v*r*.383f;
        flameTongue(base,f*r*(.39f+.29f*rnd(33*j))*open,cross(v,f),-v,.084f*r,a,j,.88f);
    }
    haze(at(-.71f,.0f,.0f),1.16f*r,1.1f,.15f,GLOW,.63f,46,1.f);
    for(int sign:{-1,1}){
        V z=s*sign;
        auto loc=[&](float x,float y,float depth){return head(x,y,sign*depth);};
        V eye=loc(.463f,.613f,.719f);
        V normal=norm(.44f*forward+.28f*up+z),top=norm(up-.16f*z);
        V along=norm(cross(top,normal))*sign;
        V line=norm(along-top*.38f),axis=norm(top+along*.38f);
        oval(eye,V{.292f,.13f,.075f}*r,rgb(0x170f23),PEN,line,axis,normal,21,11);
        oval(eye+normal*.059f*r,V{.215f,.072f,.044f}*r,rgb(0xff7c24),LIGHT,line,axis,normal,17,9);
        oval(eye+(normal*.108f+along*.05f)*r,V{.067f,.076f,.025f}*r,rgb(0xfff47b),LIGHT,line,axis,normal,15,9);
        oval(eye+(normal*.137f+along*.056f)*r,V{.019f,.076f,.01f}*r,rgb(0x5c0e22),PEN,along,top,normal,13,8);
        blade(loc(.78f,.536f,.56f),loc(.21f,.917f,1.03f),loc(-.47f,1.161f,1.08f),top,normal,.194f*r,dark,CHAR,16,.27f);
        brush(loc(.72f,.474f,.59f),eye+.32f*r*(axis+normal),loc(-.39f,1.12f,1.17f),
              .044f*r,ember,FLAME,15,1);
        oval(loc(1.58f,.39f,.21f),V{.068f,.047f,.1f}*r,rgb(0x23162a),PEN,forward,up,z,12,8);
        // A triangular ear that folds backward at the root as the jaw opens.
        V root=loc(-.431f,.76f,.621f);
        V end=loc(-.69f-.05f*open,2.224f-.16f*open,1.016f);
        V ear=norm(end-root);
        V inner=norm(forward+z*.38f);
        loom(root,end,inner,{{-.16f,.31f*r,.26f*r},{.12f,.37f*r,.279f*r},{.44f,.281f*r,.14f*r},
            {.85f,.091f*r,.062f*r},{1,.015f*r,.015f*r}},dark,CHAR,14,.11f,.22f);
        V start=root+inner*.224f*r;
        V stop=end-ear*.17f*r+inner*.09f*r;
        blade(start,mix(start,stop,.46f)+inner*.15f*r,stop,sideOf(ear,inner),inner,.214f*r,ember,FLAME,12);
        for(int j=0;j<8;j++){
            float v=j/7.f;
            V a=loc(.54f-.11f*j,.39f-.72f*v,.74f+.081f*v);
            V b=loc(-.63f-.47f*v,.62f-1.16f*v,1.31f+.16f*sn(j+49));
            V c=loc(-1.59f-.86f*rnd(j+92),1.37f-2.47f*v+.21f*sn(82*j),1.14f+.27f*v);
            blade(a,b,c,up,z,.21f*r,j%3?skin:ember,j%3?CHAR:LAVA,12,.69f);
            brush(a+z*.087f*r,b+z*.13f*r,c,.043f*r,ember,FLAME,13,1);
            if(j%2)flameTongue(b,c-b,up,z,.186f*r,j*.38f,j,.63f);
        }
        for(int j=0;j<5;j++){
            float x=.973f+.117f*j;
            brush(loc(x,.31f,.61f-.044f*j),loc(x-.33f,.39f,.681f-.038f*j),
                  loc(x-.68f,.19f,.83f-.041f*j),.014f*r,dark,PEN,9,1);
        }
    }
    // Upper and lower jaws rotate about a single hinge. The fangs are
    // distributed over a U-shaped dental arch, with one prominent canine.
    for(int j:{-1,1}){
        float theta=j==1?pitch:-.103f-.58f*open;
        V axis=f*cos(theta)+u*sin(theta),normal=u*cos(theta)-f*sin(theta);
        V outer=normal*j;
        float size=j==1?1.46f:1.41f;
        auto arch=[&](float v,float h,float across){
            return pivot+r*(axis*(size*v)+outer*(h+.023f+.113f*(1-open))+s*across);
        };
        if(j<0)loom(arch(-.22f,.123f,0),arch(1.08f,.16f,0),outer,
                {{0,.71f*r,.316f*r},{.18f,.791f*r,.311f*r},{.47f,.631f*r,.218f*r},
                 {.71f,.48f*r,.206f*r},{.94f,.36f*r,.153f*r},{1,.17f*r,.081f*r}},skin,CHAR,22,.083f);
        oval(arch(.49f,.053f,0),V{size*.505f,.071f,.48f}*r,rgb(0xff6122),LAVA,axis,outer,s,17,9);
        if(j<0){
            V a=arch(.13f,-.08f,0),b=arch(.83f,-.08f,0);
            loom(a,b,outer,{{0,.31f*r,.17f*r},{.39f,.33f*r,.137f*r,-.068f*r},{.8f,.29f*r,.1f*r},
                {1,.118f*r,.044f*r}},ember,EMBER,14,.056f);
        }
        V last=O;
        for(int i=-11;i<=11;i++){
            float v=i/11.f;
            float q=.96f-.86f*powf(fabsf(v),1.63f);
            float z=.646f*sinf(v*1.59f);
            float h=.004f+.037f*sin(6*v+.7f);
            V root=arch(q,h,z);
            if(i>-11){
                tube(last,root,.096f*r,.088f*r,rgb(0xbe2918),LAVA,9);
                V a=last-outer*.05f*r,b=root-outer*.05f*r;
                streak(a,b,.019f*r,rgb(0xff8124),LIGHT);
            }
            float length=((abs(i)==5?.57f:abs(i)==7?.34f:.19f+.094f*rnd(i+23))*(j==1?1:.77f));
            length*=.39f+.61f*ease(.016f,.43f,open);
            if(enamel==HIDE&&abs(i)==5)length*=.76f;
            V tip=root+r*length*(-outer-axis*(.24f-.091f*abs(v))-s*(v*.16f));
            fang(root,tip,-axis,norm(axis+s*(2.6f*v)),r*(abs(i)==5?.124f:.083f)*(enamel==HIDE?.722f:1.f),i,enamel);
            last=root;
        }
    }
    V source=at(-1.79f,.23f,0);
    V trailing=at(-6.14f,-.281f,0);
    loom(source,trailing,u,{{0,1.07f*r,1.07f*r},{.23f,.86f*r,.901f*r},
         {.65f,.546f*r,.42f*r},{1,.162f*r,.24f*r}},ember,LAVA,21,.158f,.74f);
    plume(source,trailing,1.14f*r,297,27,.49f);
    for(int i=0;i<34;i++){
        float a=i*2.399f+.12f*sin(t*3+i);
        V radial=s*cos(a)+u*sin(a),tangent=cross(radial,f);
        float d=.93f+.24f*rnd(73*i);
        V start=at(-1.82f,.09f,0)+radial*r*d*.71f;
        V mid=start+r*(-f*.91f+radial*.71f);
        V tip=mid+r*(-f*(1.98f+.94f*sn(i))+radial*(.19f+.37f*sn(i*74))+u*(.28f+.41f*sin(a+t*3)));
        blade(start,mid,tip,tangent,radial,.33f*r,rgb(i%3?0xbc221e:0x500f1a),i%3?LAVA:CHAR,13,.49f);
        flameTongue(mix(start,mid,.46f),tip-start,tangent,radial,.26f*r,a,i,.53f);
        V plumeP=mix(mid,tip,frac(t*.91f+rnd(i)));
        haze(plumeP,r*(.26f+.29f*rnd(i+12)),1.41f,a,i%5?GAS:SOOT,.73f,i+154,.57f);
    }
}
