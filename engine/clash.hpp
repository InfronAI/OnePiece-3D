void lance(V tip,V dir,float u){
    V f=norm(cross(dir,Z)),b=tip-dir*(3.7f*u);
    crystal(b,tip,.31f*u,t*3);
    for(int i=0;i<6;i++){
        float q=t*3+i*kPi/3;
        V d=f*cos(q)+Z*sin(q);
        crystal(b+dir*.87f*u+d*.09f*u,b-dir*(.38f*u)+d*.65f*u,.156f*u,q,i);
        slash(b+dir*.58f*u+d*.22f*u,tip,.021f*u,rgb(white));
    }
    tracer(tip-dir*1.85f*u,b-dir*3,.33f*u,false,-4,12);
    for(int i=0;i<65;i++){
        float z=frac(rnd(i)+t*1.36f);
        V p=tip-dir*(.59f+4.8f*z)*u+(f*sn(i)+Z*sn(i+246))*(.44f+.77f*z)*u;
        crystal(p-dir*.32f,p,.04f*(1-z),i);
    }
}
void wheel(V p,V d,float r){
    V f=turn(norm(cross(d,Z)),d,.49f+.21f*sin(t*2));
    V axis=cross(d,f);
    float q=t*3+sq(max(t-3.2f,0.f))*2.3f;
    arc(p,d,f,r*.952f,r*.048f,rgb(0xff9226),LIGHT,0,tau,96);
    arc(p,d,f,r*.6f,r*.26f,rgb(gold),EMBER,0,tau,72);
    for(int i=0;i<24;i++){
        float v=q+i*tau/24;
        V radial=d*cos(v)+f*sin(v), tang=f*cos(v)-d*sin(v);
        V c=p+radial*(r*.78f);
        gem(c,V{.137f,.191f,.198f}*r,rgb(0xf74717),LAVA,7,5,tang,radial,axis,.079f);
        for(float face:{-1.f,1.f}){
            V point=c+axis*r*.158f*face;
            gem(point,V{.098f,.146f,.056f}*r,rgb(i%4?0x46202d:0x822325),STONE,6,3,tang,radial,axis,.22f);
        }
        if(i%3==0)arc(p,d,f,r*(1.03f+.09f*rnd(i)),.04f*r,rgb(0xff9221),LIGHT,v,.83f,19);
        for(int j=0;j<4;j++){
            float z=frac(rnd(i+32*j)+t*2);
            V a=c+radial*(r*(.19f+z*.33f))+axis*r*sn(i*7+j)*z*.6f;
            slash(a-tang*r*z*.59f,a,.021f*r*(1-z),rgb(j%2?0xffb638:0xff4317));
        }
    }
}
struct Approach {V center,d,tip,ring;};
static Approach approach(int frame){
    V d=norm(V{1,-.4f,0}),center={0,2.46f,0};
    float gap=frame<113?2.04f-.0019f*frame:1.8253f*(1-sq(ramp(113,144,frame)));
    V tip=center-d*gap,ring=center+d*(gap+1.11f);
    return {center,d,tip,ring};
}
void clash(const Shot &s,int frame){
    const float u=s.progress(frame);
    const float age=(frame-144)/24.f;
    auto [center,d,tip,ring]=approach(frame);
    float k=.63f+.37f*ease(48,78,frame);
    if(s.slug=="establish")camera({-1.45f+u*.9f,.51f+u*.39f,11.8f-3.8f*u},center,39,-.025f);
    else if(s.slug=="ice"){
        V aim=tip-d*(1.18f*k);
        camera(aim+V{-1.56f+u*2,.43f-u*.78f,2.9f-.62f*u},aim,38,.15f-u*.26f);
    }else if(s.slug=="ring"){
        camera(ring+V{1.51f-u*2,.48f-.84f*u,3.7f-u*.76f},ring,40,-.12f+u*.23f);
    }else{
        float zoom=frame<144?8.3f-sq(ramp(113,144,frame))*4.36f:3.94f+6.6f*(1-expf(-2*age));
        camera(center+V{0,-.22f+1.25f*max(age,0.f),zoom},center,40);
    }
    view.fx.x=frame<113?.08f:frame<144?u*1.12f:1.34f*(1-u);
    view.fx.w=ease(143,170,frame);
    view.cold=vec(tip,1.12f);view.hot=vec(ring,1.72f);
    coast(.77f,1.11f);drift(center,{5,2.8f,1.8f},1);
    if(age<.09f){lance(tip,d,k);wheel(ring,d,1.11f);}
    if(age>=0){
        flare(frame,144);
        burst(center,age,1.65f,770);pulse(center,age,6);
        pulse(O,age,6);surf(O,min(4.f,age*6.f),max(0.f,3.4f-1.78f*age));
        bank(-1,3.4f,12,2.75f,age);bank(1,4.0f,12,2.5f,age);
        view.hot=vec(center+X*age,2.7f/(1+age*2));
        view.cold=vec(center-X*age,2.7f/(1+age*2));
        for(int i=0;i<11;i++){
            V p=Z*(.56f*i-.8f)+Y*.056f;
            slash(p-X*.083f,p+Z*1.2f+X*.09f,.16f*sat(age*4),rgb(0xff7234),EMBER);
        }
    }
}
