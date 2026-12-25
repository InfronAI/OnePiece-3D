// Three clear pikes over a darker striated slope. The path of each
// point and the meeting with the fist are determined in world space.
float4 shaftFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float f=pt.facet.w,t=(f-1330.)/60.;
    float3 p=pt.impulse.xyz,n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float sun=dot(n,normalize(float3(-.336,.761,.554)));
    float rim=1.-smoothstep(.017,.226,abs(pt.drawing.z));
    if(kind==67){
        float3 w=p*float3(3.441,4.37,3.673)+float3(3.477,-.117,2.741)*t;
        float4 b=billows(flow,w);
        float4 u=field(flow,w*4.81+.973*b.xyz);
        float heat=.327+.27*sun+.77*(b.x-.514)+.313*(u.g-.531)-.143*rim;
        if(mat==3)heat+=.29;
        if(mat==17||mat==9)heat+=.193;
        float3 c=burn(heat);
        if(mat==14)c=float3(.169,.017,.039);
        return float4(c,.719);
    }
    float3 w=p*float3(.723,.684,1.171);
    float4 b=billows(flow,w);
    float4 u=field(flow,w*3.371+.841*b.zyw);
    float4 v=field(flow,w*9.311+.941*u.zxy);
    float strength=.621*b.y+.271*u.x+.176*v.z;
    float seam=1.-smoothstep(.003,.033,abs(.697*b.x+.271*u.b+.129*v.w-.517));
    if(kind==65){
        float l=.451+.387*sun+.736*(strength-.537)+.177*step(.647,strength);
        float3 c=mix(float3(.047,.273,.596),float3(.449,.837,.961),saturate(l));
        c+=float3(.04,.077,.091)*seam;
        c+=float3(.079,.137,.164)*rim;
        c-=float3(.126,.161,.186)*smoothstep(.571,.731,.651*b.w+.176*v.x+.17*u.y);
        if(mat==14)c*=.417;
        if(mat==7)c*=float3(.61,.787,.847);
        return float4(c,.213);
    }
    float l=.337+.344*sun+.68*(strength-.516);
    float3 c=mix(float3(.017,.28,.634),float3(.474,.921,1.),saturate(l));
    c+=float3(.187,.241,.291)*step(.51,sun);
    c+=float3(.341,.411,.436)*rim;
    c+=float3(.187,.219,.241)*seam;
    if(mat==3||mat==21||kind==68)c+=float3(.356,.31,.286);
    return float4(c,kind==66?.447:.61);
}
float3 ridgeStrike(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-1330.)/60.;
    float send=q.clock.y,stop=q.clock.z,press=q.clock.w;
    float2 scale=float2(1.76111,1.),p=(uv-.5)*scale;
    float2 palm=(uv-q.hand.xy)*scale;
    float2 arrow=(uv-q.beak.xy)*scale;
    float2 block=(uv-q.centre.xy)*scale;
    float3 w=float3(p*float2(3.617,5.14)+float2(1.137,.473)*t,.28*t);
    float4 b=billows(flow,w);
    float4 d=field(flow,w*3.93+.813*b.zyw);
    float4 u=field(flow,w*12.347+.717*d.zyx);
    float cloud=.619*b.w+.316*d.x+.113*u.r;
    float3 sky=mix(float3(.051,.107,.239),float3(.386,.503,.663),saturate(.483+1.23*(cloud-.547)));
    float4 v=surface.read(id);
    float3 c=mix(sky,v.rgb,smoothstep(.046,.169,v.a));
    float wall=1.-smoothstep(.026,.103,abs(v.a-.213));
    float lance=1.-smoothstep(.031,.133,abs(v.a-.447));
    float splash=1.-smoothstep(.026,.094,abs(v.a-.61));
    float hand=1.-smoothstep(.014,.096,abs(v.a-.719));
    float body=smoothstep(.86,.97,v.a);
    float blue=0.,hot=0.;
    float3 blur=0.;
    float speed=envelope(f,1357.41,14.137);
    constexpr sampler taps(filter::linear,address::clamp_to_edge);
    for(int i=0;i<17;i++){
        float phi=2.399963*float(i);
        float2 delta=float2(cos(phi),sin(phi))*sqrt(float(i)+.347);
        float4 near=surface.sample(taps,uv+delta*.00473/scale);
        blue+=saturate(1.-9.1*abs(near.a-.447))/17.;
        hot+=saturate(1.-10.31*abs(near.a-.719))/17.;
        float4 along=surface.sample(taps,uv+float2(.00441,-.00093)*speed*float(i-8));
        blur+=along.rgb/17.;
    }
    c=mix(c,blur,speed*(.413*wall+.124*lance+.217*body));
    float cast=envelope(f,1348.17,7.137);
    float glint=exp2(-16.531*dot(palm,palm))*(1.-send);
    float release=exp2(-4.177*dot(arrow,arrow))*cast;
    float falloff=exp2(-4.91*dot(block,block));
    float middle=smoothstep(1348.,1357.,f)*(1.-smoothstep(1369.,1381.,f));
    c+=float3(.071,.163,.216)*blue;
    c+=float3(.216,.347,.421)*glint;
    c+=float3(.117,.149,.216)*release;
    c+=float3(.047,.061,.063)*wall*middle;
    float trough=envelope(f,1376.03,10.619);
    c*=1.-.073*wall*trough;
    c+=float3(.074,.143,.176)*splash;
    c+=float3(.204,.061,.014)*hot;
    c*=1.-body*.119;
    float2 crack=block;
    float a=atan2(crack.y,crack.x),r=length(crack);
    float spoke=ink(a,31.,13.);
    float pulse=envelope(f,1389.84,2.671);
    float burst=envelope(f,1398.41,4.317);
    float radial=1.-smoothstep(.013,.127,r-.097*spoke*(.217+stop));
    float white=stop*radial+.39*pulse*falloff;
    c+=float3(.516,.651,.731)*white;
    c+=float3(.106,.371,.481)*blue*stop;
    float3 wind=float3(crack*float2(6.281,5.171)+float2(-1.331,.371)*t,t*4.51);
    float4 flare=billows(flow,wind);
    float4 jet=field(flow,wind*3.781+.733*flare.yzx);
    float melt=.681*flare.r+.313*jet.w+.073*d.z;
    float power=press*(.871+.134*burst);
    float front=r-.143*spoke-.491*(melt-.511);
    float mask=1.-smoothstep(.047,.161,front-.129*power);
    float3 fire=burn(.717+1.031*(melt-.513)-r*.51);
    c=mix(c,fire,saturate(mask*power*.919));
    c+=float3(.187,.108,.071)*press*(hand+hot*.617+falloff*.571);
    c+=float3(.079,.047,.014)*press*falloff;
    if(f>1400.25){
        // The glass darkens around the same contact as the first heat
        // front then white-hot seams run outwards along the fissures.
        float force=smoothstep(1400.36,1404.61,f);
        float flareup=smoothstep(1400.36,1402.06,f);
        float split=a+.049*sin(16.31*r+a*2.714)+.117*(melt-.51);
        float row=ink(split,19.,4.373);
        float spur=ink(split-.114*sin(a*17.4+r*3.14),4.,7.931);
        float edge=.561*jet.w+.341*flare.r+.138*u.z;
        float path=r-.314*row-.327*(edge-.461)-.086*spur;
        float bridge=1.-smoothstep(-.019,.247,path-.157*force);
        float fine=1.-smoothstep(.011,.073,abs(row-.613+.137*(melt-.482)));
        float radiate=1.-smoothstep(.147,.869,path-.11*force);
        float3 soot=float3(.341,.117,.093);
        float3 glow=mix(float3(.54,.016,.013),float3(1.,.433,.093),
                        smoothstep(.314,.813,melt+.179*bridge+.117*force-.617*r));
        c*=1.-float3(.173,.419,.561)*(.391*flareup+.627*force);
        c=mix(c,soot,force*(1.-bridge)*.119);
        c=mix(c,glow,bridge*(.387*flareup+.497*force)*(.869+.131*edge));
        c+=float3(.241,.117,.051)*(.521*flareup+.513*force)*radiate*(fine+.491*row);
        c+=float3(.169,.217,.093)*radiate*flareup*exp2(-19.*dot(block,block));
        c+=float3(.109,.091,.081)*force*exp2(-2.433*dot(block,block));
        c+=float3(.011,.024,.029)*force;
    }
    return c+.043*(readCel(tint,float2(.216,.197)+.046*u.xy,2.417)-float3(.279,.437,.591));
}
