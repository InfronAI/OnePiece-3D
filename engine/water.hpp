// Breaking fronts bend over in the direction of travel. Adjacent rows share
// vertices. The lip detaches into spray with the velocity of the crest.
void roller(V root,V span,V travel,float length,float height,float phase,int seed,bool broad=false){
    if(height<.012f)return;
    constexpr int steps=74;
    const V tint=rgb(0xa2def8);
    auto knot=[&](float x,float v){
        float hphase=phase+seed*.13f+x*11.63f;
        float noise=.093f*sin(hphase*1.91f)+.058f*cos(x*47+phase*.72f)
                    +.027f*sin(x*121-2*phase)+.053f*sin(71*x+2*phase);
        float center=broad?.84f+.16f*sin(kPi*x):max(.0f,sin(kPi*x));
        float h=height*center*(.93f+.172f*sin(hphase)+noise);
        float fold=.32f+.28f*sin(x*7+1.8f*phase)+.22f*sin(x*11+4*seed);
        float vert=1.12f*v-.15f*sq(v)-(.34f+fold*.26f)*sq(ramp(.71f,1,v));
        float sweep=sq(v)*(.32f+.21f*fold)+.53f*ease(.57f,1,v)+noise*.13f;
        float buckle=.17f*sin(hphase*.82f)*height+.08f*height*cos(x*13+.6f*phase);
        return root+span*(length*(x-.5f)+height*noise*v*.35f)
               +travel*(buckle+h*sweep)+Y*(h*vert-.077f*(1-v));
    };
    constexpr float rows[]={0,.14f,.27f,.43f,.57f,.64f,.7f,.75f,.79f,.84f,.89f,.947f,1};
    Point before[13]{};
    for(int i=0;i<=steps;i++){
        float x=float(i)/steps;
        float noise=sn(343*i+seed),lobe=.067f*noise+.063f*sin(i*1.36f+t*4);
        Point prev{},old{};
        for(int j=0;j<13;j++){
            float v=rows[j]+lobe*sin(kPi*rows[j])*.73f;
            V p=knot(x,v);
            V norml=norm(cross(knot(x+.005f,v)-p,knot(x,v+.004f)-p));
            if(dot(norml,norml)<.1f)norml=travel;
            Point now{p,norml},stale=before[j];
            if(i&&j) {
                bool lip=j>=7;
                V col=lip?(j<9?rgb(0xb7e1f8):rgb(0xf3fbff)):j==1?rgb(0x398bc4):rgb(0x63baed);
                patch(old,stale,now,prev,col,lip?FOAM:WAVE);
                if(j==6||j==2){
                    if(noise>-.56f)streak(p+travel*.006f,stale.p+travel*.006f,height*.007f,tint,EYE);
                }
            }
            old=stale;prev=now;before[j]=now;
        }
        V lip=knot(x,.815f);
        float w=height*(.138f+.095f*sn(i*13+seed))*(.11f+.89f*sinf(kPi*x));
        float life=frac(rnd(7*i+seed)+t*(1.11f+.62f*rnd(i+351)));
        if(w<.003f)continue;
        V splash=travel*(.47f+.55f*rnd(i+seed))+span*noise*.31f+Y*(.83f+.48f*cos(i*17.3f+.31f));
        V v=lip+splash*(height*life*.72f)-Y*(height*.86f*life*life);
        float amount=sin(kPi*life);
        if(i%2)haze(lip,w*1.72f,1.36f,.67f*noise,SPRAY,.97f,i+seed*.1f);
        if(i%3==0){
            V stem=knot(x,.29f)+travel*.012f;
            V control=knot(x+.014f,.62f)+travel*.044f;
            brush(stem,control,lip,w*.061f,rgb(0xbdedfc),FOAM,9,1);
            haze(v,w*(.52f+.5f*amount),1+.5f*noise,1.1f*noise,SPRAY,amount,i+144);
        }
        float drop=w*(.10f+.14f*rnd(i*3+1))*amount;
        if(drop>.003f){
            oval(v,V{.85f*drop,1.23f*drop,drop},rgb(0xd8f2ff),FOAM,span,Y,travel,6,4);
            V tip=v+splash*w*(.46f+.23f*rnd(i));
            slash(tip,tip-Y*drop*1.71f,drop*.46f,tint,EYE);
        }
    }
}
void breaker(V a,float length,float height,float phase,int seed){roller(a,X,Z,length,height,phase,seed);}
void surf(V p,float rad,float h,int seed=100){
    if(h<.015f||rad<.02f)return;
    // No geometric circle. Each breaking section rises at a different time.
    for(int i=0;i<64;i++){
        int id=i+seed*153;
        float a=i*2.3999632f;
        V dir=X*cos(a)+Z*sin(a),side=X*sin(a)-Z*cos(a);
        float life=frac(rnd(id)+t*(.76f+.91f*rnd(i+53)));
        float spread=rad*(.47f+life*.65f+.081f*sin(a*7+2*t));
        float high=h*(.24f+.87f*rnd(id+37));
        V source=p+dir*(.58f*rad);
        V v=p+dir*spread+Y*(4*life*(1-life)*high);
        V velocity=dir*rad*.65f+Y*(4*(1-2*life)*high);
        float size=h*(.021f+.076f*rnd(i+77))*sin(kPi*life);
        if(i%3==0) {
            V a=source+Y*.011f;
            V tip=v+velocity*.057f;
            blade(a,v+Y*.15f*h,tip,side,dir,size*.74f,rgb(0xb9eaff),FOAM,6,.46f);
        }
        haze(v,size*2.21f,1.21f,sn(i)*1.43f,SPRAY,.89f,id);
        if(size>.006f){
            V q=v+side*size*1.57f;
            V end=q+velocity*.044f;
            slash(q,end,size*.209f,rgb(0xe0f6ff),EYE);
            oval(v+dir*.74f*size,V{.36f,.62f,.31f}*size,rgb(0xd8f5ff),FOAM,side,Y,dir,6,4);
        }
        if(i%5==0){
            V r=p+dir*(rad*(.96f+.19f*sn(i*53)))+Y*.035f;
            brush(r-side*.28f*rad,r+dir*.24f*rad,r+side*.21f*rad,.017f*h,rgb(0x91d9fe),FOAM,10,1);
        }
    }
}
void jet(V p,V direction,float h,float r,float time,int seed){
    if(h<.01f)return;
    V dir=norm(direction),x=sideOf(dir,Z);
    for(int i=0;i<35;i++){
        int j=seed+i*53;
        V ray=turn(x,dir,i*2.399f);
        V side=norm(cross(dir,ray));
        V start=p+ray*r*rnd(i+seed);
        float life=frac(time*(.87f+.29f*rnd(j))+rnd(j*72));
        float q=h*life*(1.71f-life)*(.49f+.84f*rnd(i*88));
        V vel=dir+ray*(.32f+.18f*sn(j));
        V point=start+vel*q-Y*sq(life)*h*.36f;
        float w=r*(.075f+.22f*rnd(j+1))*sin(kPi*life);
        blade(start,mix(point,start,.47f)+dir*.26f*q,point,side,ray,w,rgb(0xb4deef),FOAM,9,.47f);
        haze(point,w*2.4f,1.41f,sn(i),SPRAY,.92f,j);
        V splash=point+ray*w;
        slash(splash,splash+vel*w*.62f,w*.154f,rgb(0xffffff),EYE);
    }
    haze(p+dir*h*.36f,r*1.44f,1.51f,.12f,HAZE,.54f,seed);
}
