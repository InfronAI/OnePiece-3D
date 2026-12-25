// Element geometry is generated in world space so a shot can be reframed
// without baking particles, highlights or contrails into a camera plane.
void crystal(V a,V tip,float width,float spin=0,int seed=0){
    V d=tip-a,axis=norm(d);
    if(len(d)<.002f||width<.0001f)return;
    V e=turn(norm(cross(axis,fabs(axis.z)>.88f?Y:Z)),axis,spin);
    V f=cross(axis,e),ridge=a+d*(.39f+.16f*sn(seed+2));
    V prev=O,root=O;
    for(int i=0;i<=6;i++){
        int j=i%6;
        float b=j*tau/6;
        V v=(e*cos(b)+f*sin(b))*width;
        V p=ridge+v+d*(sn(seed+13*j)*.092f),q=a+v*.53f;
        if(i){
            V k=mix(rgb(0x156bca),rgb(0x8ffbff),rnd(seed+i));
            quad(root,prev,p,q,k,ICE);
            tri(prev,p,tip,k,ICE);tri(a,q,root,k,ICE);
            if(i%2==0)slash(p+v*.012f,tip,.019f*width,rgb(0xa2efff));
            tri(p,prev,mix(ridge,tip,.26f)+v*.55f,rgb(0x246fd6),ICE);
        }
        prev=p;root=q;
    }
}
void tracer(V a,V b,float w,bool hot,float swirl,int count=9){
    V dir=norm(b-a),e=norm(cross(dir,fabs(dir.z)<.9f?Z:X)),f=cross(dir,e);
    for(int i=0;i<count;i++){
        float turn0=t*swirl+tau*i/count;
        float breadth=w*(.09f+.16f*rnd(i*11));
        V p=a,q=a;
        for(int j=0;j<=11;j++){
            float v=j/11.f,theta=turn0+swirl*v*.68f;
            V rad=e*cos(theta)+f*sin(theta);
            V mid=mix(a,b,v*(.48f+.52f*rnd(i*71)))+rad*w*(.66f+v*(.62f+sn(i)*.35f))+
                Y*(w*v*(hot?.69f:.23f));
            V offset=rad*(breadth*(1-v));
            if(j)quad(p,mid+offset,mid-offset,q,rgb(hot?(i%2?0xfc5422:0xffab34):(i%2?0x99ffff:0x3889fc)),i%3?LIGHT:(hot?EMBER:ICE));
            p=mid+offset;q=mid-offset;
        }
    }
}
void comet(V p,V tail,float r,bool hot=true){magma(p,tail,r,hot);}
void drift(V origin,V extent,float mult,int n=135){
    for(int i=1;i<=n;i++){
        V q=randomVec(17*i);
        bool hot=q.x>.0f;
        float speed=(.6f+rnd(i*8))*(hot?.29f:-.16f);
        q.y=2*frac(q.y*.5f+speed*t)-1;
        q.x+=.047f*sin(t*4+i)-.067f*q.y;
        V a=origin+q*extent;
        float b=(.002f+.016f*rnd(i*7))*mult*(1-q.y*q.y);
        V v=Y*(hot?1.6f:-1.f)+X*(.41f*sin(i*23+t*3));
        slash(a-v*b,a+v*b*2,b*.54f,rgb(hot?(i%4?0xff8a1a:0xff3719):0xbcf8ff));
    }
}
// A short-lived impulse. All particles follow ballistic paths from one source.
void burst(V p,float age,float size,int n=180,int element=0){
    if(age<0||age>2.4f)return;
    float fade=1-ease(.4f,1.46f,age);
    if(fade<=0)return;
    if(age<.52f && n>80){
        float vapor=sin(kPi*age/.52f);
        for(int j=0;j<11;j++){
            V ray=norm(randomVec(j+297));
            bool burning=element?element>0:ray.x>0;
            haze(p+ray*(age+.034f)*size*(1.6f+2.3f*rnd(j+6)),size*(.071f+.38f*age),.74f,2.7f*j,
                 burning?GAS:SPRAY,.56f*vapor,j+67,burning?.73f:0);
        }
    }
    for(int i=1;i<=n;i++){
        bool hot=element?element>0:i%2;
        V d=norm(randomVec(i+123));
        if(element==0)d.x=(hot?1:-1)*fabsf(d.x);
        if(p.y<.5f)d.y=fabsf(d.y);
        V v=d*size*(1.7f+7*rnd(i*3));
        float dt=age*(.87f+.28f*rnd(748*i));
        V a=p+(dt+.012f)*v-Y*size*(2.12f*dt*dt);
        float r=size*(.01f+.10f*sq(rnd(i*5)))*fade;
        if(i%4==0){
            if(hot)gem(a,{r,r*.85f,r*1.24f},rgb(0xff7125),LAVA,5,3,X,Y,Z,.39f);
            else crystal(a-norm(v)*r,a+norm(v)*r*2.5f,r*.85f,t*6+i,i);
        }else {
            float streakTime=.066f*(1-ease(.054f,.29f,age))+.008f;
            slash(a-v*min(dt*.66f,streakTime),a,r*.24f,rgb(hot?(i%3?0xff601b:0xffcf46):(i%3?0x91fdff:0x368fff)));
        }
    }
}
void pulse(V p,float age,float size,bool heat=false){
    if(age<0||age>1.14f)return;
    float r=(1.f-expf(-age*2.43f))*size, fade=sq(1-age/1.14f);
    for(int i=0;i<18;i++){
        float a=2.4f*i+age*.12f;
        V d=X*cos(a)+Z*sin(a),span=Z*cos(a)-X*sin(a);
        float length=r*(.17f+.36f*rnd(i+71));
        V q=p+d*r*(.87f+.22f*rnd(i+3))+Y*(size*(.026f+.036f*sin(a*3)));
        brush(q-span*length,q+d*r*.18f,q+span*length,size*(.002f+.009f*rnd(i))*fade,
              rgb(heat?0xffb65b:0xb3e6fc),EYE,12,1);
        if(i%3==0&&p.y<.23f)haze(q,.11f*size,1.64f,-a,heat?GAS:SPRAY,.81f*fade,i,.62f);
    }
}
void flare(float frame,int hit){
    int age=int(floorf(frame-hit));
    if(age==0)view.fx.y=1;
    if(age==1)view.fx.y=-1;
    if(age>=2&&age<8)view.fx.z=max(view.fx.z,1.44f*(1-ease(2,8,age)));
}
