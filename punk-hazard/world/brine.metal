// Seawater immediately under the floe. Optical path and caustic coordinates
// stay in metres, independently of the lens and screen resolution.
inline float3 blueWater(float3 base,float3 p,float3 eye){
    float d=length(p-eye);
    float3 filter=exp(-d*float3(.264,.072,.058));
    float lit=sm(-1.7,.941,p.y);
    float3 fog=mix(float3(.002,.022,.047),float3(.025,.273,.421),lit*lit);
    return base*filter+fog*(1.-exp(-d*.151));
}
inline float3 whiteSun(){
    return normalize(float3(.318,.884,-.342));
}
inline float streakUnder(Tex r,float3 p,float t){
    float2 p0=(p.xz+float2(.348,-.366)*p.y);
    float2 P=spin(p0*4.52+float2(.079,-.081)*t);
    float2 st=rand2(r,P*.37)-.5;
    float a=ns(r,P+st*2.7);
    float b=ns(r,P*2.43+st*2.+float2(1.,-.18)*t);
    float c=ns(r,P*.67-st*3.6+float2(t*.29,65.));
    float h=.67*a+.22*b+.11*c;
    return (.64+1.036*sm(.297,.719,a))*(.57+1.25*sm(.108,.011,abs(h-.49))+.42*b);
}
inline float3 underwaterHead(float t){
    float j=min(10.18,9.81+(t-56.497)*17.15265);
    float d=clamp(j,0.,5.)*.628318;
    return float3(.747+.582*sin(d)+.3657*(min(j,0.)-max(j-5.,0.)),
            .054-.275*sm(0.,5.,j)-.092*min(0.,j)-.019*max(0.,j-5.),
            -.582*cos(d)+.058*min(j,0.)+.016*max(j-5.,0.));
}
inline float3 bubblespec(float3 n, float3 V,float3 h) {
    float fr=pow(1.-saturate(dot(n,V)),1.8);
    float3 reflected=reflect(-V,n);
    float spec=pow(saturate(dot(reflected,whiteSun())),28.);
    float cap=sm(.48,.77,reflected.y);
    float hot=saturate(dot(h,reflected));
    return mix(float3(.009,.063,.073),float3(.412,.86,1.02),fr*.71+cap*.38)
            +float3(1.41,2.91,3.36)*spec+float3(1.23,.365,.028)*hot*hot*fr;
}
fragment float4 kelvin(World v [[stage_in]], constant Frame &f [[buffer(0)]],Tex r [[texture(0)]]){
    float3 p=v.p,eye=f.eye.xyz;
    float3 V=safe(eye-p),n=safe(v.n);
    if(dot(n,V)<0.)n=-n;
    float3 sun=whiteSun();
    float t=f.eye.w-55.5;
    float3 front=underwaterHead(f.eye.w);
    float3 toHot=front-p;
    float3 h=safe(toHot);
    float ao=1./(1.+sq(length(toHot)*3.18));
    float3 col=float3(0.);
    float fr=pow(1.-saturate(dot(V,n)),3.);
    float back=sm(.0,.92,dot(n,sun));
    float brine=streakUnder(r,p,t);
    float shatter=sm(.961,1.087,t)*exp(-max(0.,t-1.06)*4.2);
    float3 warm=float3(2.77,.493,.048)*ao*(.14+.86*saturate(dot(h,n)));
    if(v.tag==49u){
        float j=v.data.x*255.-21.;
        float3 space=p*24.;
        float cc=cloudNoise(r,space*.64);
        float crust=ns3(r,space*4.)*.43+cloudNoise(r,space*1.17)*.428+ns3(r,space*7.31)*.142;
        float w=ns3(r,space*27.);
        n=safe(n+(float3(cc,w,crust)-.5)*.241);
        float3 refl=reflect(-V,n);
        float rim=sm(.23,.967,refl.y);
        float spec=pow(saturate(dot(refl,sun)),35.);
        float3 patina=mix(float3(.016,.034,.067),float3(.137,.044,.008),sm(.48,.69,crust+.11*w));
        col=patina*(.3+brine*back*.361+.64*cc);
        col+=((.041+fr*.31)*rim+.72*spec+.044*back)*float3(.49,1.72,2.21)*brine;
        float heat=v.shade;
        float time=max(0.,f.eye.w-(56.497+(j-9.81)*.0583));
        float c=(.524+.247*w+.42*cc+.55*(crust-.5))*(1.-.59*sm(.584,.793,crust));
        float forge=saturate(heat*(c-.041-.39*sm(.028,.712,time))*mix(.63,.986,saturate(n.y*.4+.55)));
        float oxide=.32+.68*sm(.759,.355,.61*crust+.39*cc);
        float charred=sm(.544,.713,crust*.61+cc*.39+.083*ns3(r,space*.41))*(.24+.73*sm(.068,.493,time));
        forge*=.804+.205*oxide;
        float rimHot=pow(1.-saturate(dot(V,n)),1.8);
        float seam=sm(.343,.138,abs(crust-.52)+w*.084);
        col+=fire(forge)*(.741+.34*rimHot+.21*seam)*float3(1.,.575,.472);
        col+=float3(.72,.095,.008)*heat*(.389+.41*cc);
        col*=1.-.72*charred*heat;
        // Uneven iron cools first on the outer flanks of a ring.
        col+=float3(.375,.069,.003)*heat*(1.-charred)*rimHot;
        col+=float3(1.1,.309,.023)*heat*seam*sm(.83,.97,crust+cc*.47)*sm(.88,.44,time);
        col+=warm*(.094+.311*pow(saturate(dot(refl,h)),4.));
    }else if(v.tag==50u){
        n=safe(mix(n,faceted(p,n),.43));
        float2 P=float2(p.z*.92+p.y*.53,p.y*.79-p.z*.426);
        float vein=ridged(r,P*5.2+1.38*p.x);
        float broad=cloudNoise(r,p*5.72);
        float3 refr=refract(-V,n,.778);
        float deep=ns3(r,p*26.+4.*refr);
        float sparkle=sm(.864,.957,ns3(r,p*134.));
        float edge=sm(.799,.864,vein);
        float fault=abs(ns(r,P*11.+broad*3.)-.5);
        float line=sm(.012,.002,fault);
        float facing=saturate(dot(sun,n));
        float sheen=.5*fr+.48*facing+.38*broad;
        float3 core=mix(float3(.007,.065,.136),float3(.013,.231,.437),deep*.36+.41*facing+.32*vein);
        col=core*(.21+.73*brine)*v.shade;
        col+=float3(.266,.604,.935)*(.032+.31*edge+.124*line+.69*fr+.37*sheen*sheen+.18*sparkle);
        col+=warm*(.42+.39*edge+.21*deep)*(.67+.6*shatter);
        col+=float3(.267,.711,1.09)*shatter*ao*1.54;
    }else if(v.tag==51u){
        col=bubblespec(n,V,h)*v.shade+warm*.346;
    }else if(v.tag==54u){
        col=bubblespec(n,V,h)*.41+float3(.044,.173,.271)*(.87+1.364*back)+warm*.31;
    }else if(v.tag==53u){
        col=mix(float3(.007,.057,.119),float3(.084,.29,.47),shatter*v.shade)+warm*.061;
    }else if(v.tag==52u){
        col=float3(.348,.803,1.23)*v.shade*(.71+.89*shatter+brine*.47)+warm;
    }
    return float4(blueWater(col,p,eye),1.);
}
fragment float4 surfaceLight(Canvas s [[stage_in]],constant Frame &f [[buffer(0)]],Tex r [[texture(0)]]){
    float3 d=normalize(unproject(s.uv,f));
    float3 eye=f.eye.xyz;
    float t=f.eye.w-55.5;
    float3 surface=eye+d*(.875-eye.y)/max(.01,d.y);
    float back=sm(-.57,.33,d.y);
    float penumbra=pow(saturate(back),2.65);
    float3 field=mix(float3(.001,.014,.028),float3(.012,.123,.184),back);
    float x=dot(d,normalize(float3(.32,.54,-.93)));
    field+=float3(.019,.113,.138)*pow(saturate(x),7.);
    // Integrate a short shaft through the suspended sediment.
    float shaft=0.;
    for(int i=0;i<14;i++){
        float dist=.74+float(i)*.47;
        float3 p=eye+d*dist;
        float2 w=p.xz+float2(-.39,.47)*p.y+float2(.07,-.091)*t;
        shaft+=sm(.5,.83,ns(r,w*3.86+42.))*sm(.94,-1.73,p.y)*.072;
    }
    field+=float3(.019,.071,.079)*shaft;
    if(d.y>.016){
        float2 p=surface.xz;
        float2 displacement=rand2(r,p*1.37+t*.114)-.5;
        float broad=ns(r,p*4.+displacement*2.);
        float hatch=ns(r,p*22.+displacement*6.+t*.513);
        float l=sm(.27,.61,broad*.46+.39*hatch+.151*ns(r,p*16.+t));
        float caustic=streakUnder(r,surface,t);
        float3 ice=mix(float3(.004,.026,.041),float3(.093,.42,.48),l)*(.51+caustic*.83);
        ice+=float3(.49,.86,.934)*sm(.62,.96,hatch)*penumbra*caustic;
        field=mix(field,ice,sm(.031,.273,d.y)*sm(11.,3.,length(surface-eye)));
    }
    return float4(field,1.);
}
