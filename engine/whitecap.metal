float4 saltFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float f=pt.facet.w,t=(f-1068.)/60.;
    float3 p=pt.impulse.xyz;
    float3 n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float sun=dot(n,normalize(float3(-.413,.76,.564)));
    float rim=1.-smoothstep(.041,.293,abs(pt.drawing.z));
    if(kind==54){
        float3 s=p*float3(1.76,.714,1.217)+float3(.176,-1.891,-.736)*t;
        float4 swell=billows(flow,s);
        float4 small=field(flow,s*5.14+.741*swell.yzw);
        float4 wind=field(flow,s*14.37+.791*small.yxw);
        float u=.031*(wind.y-.5)+.117*(small.b-.5)+.561*(swell.x-.51);
        float fall=abs(fract(p.x*.937-.083*p.y+u+.351*t)-.5);
        float line=1.-smoothstep(.004,.026+.013*small.r,fall);
        float cloud=.631*swell.y+.271*small.r+.123*wind.g;
        float stem=smoothstep(.361,.677,.541*swell.z+.31*small.x+.214*wind.r);
        float jet=1.-smoothstep(.002,.022,abs(fract(p.x*1.68+u*.53+.217*t)-.5));
        float l=saturate(.267+.163*sun+.761*(cloud-.521)+.074*rim);
        float3 c=mix(float3(.047,.171,.357),float3(.306,.527,.779),l);
        c+=float3(.467,.544,.581)*line*(.589+.43*stem);
        c+=float3(.317,.371,.411)*jet*step(.677,cloud);
        return float4(c,.226);
    }
    if(kind==55){
        float3 s=p*float3(3.61,3.41,2.271)+float3(.717,-1.473,-.417)*t;
        float4 salt=billows(flow,s);
        float4 drift=field(flow,4.871*s+1.317*salt.xyz);
        float band=.371*sun+.623*salt.b+.314*drift.y+.097*rim;
        float l=.336+.047*sun+.271*step(.517,band)+.087*step(.763,band);
        float3 c=mix(float3(.143,.376,.573),float3(.837,.941,1.),saturate(l));
        c-=float3(.136,.107,.051)*smoothstep(.3,.674,-n.y);
        c+=float3(.073,.086,.071)*smoothstep(.597,.84,band);
        return float4(c,.548);
    }
    float snow=1.-smoothstep(1089.,1102.,f);
    float3 s=p*float3(2.483,.861,1.514)+float3(.013,-.217,-.17)*t;
    float4 b=billows(flow,s);
    float4 d=field(flow,4.371*s+.846*b.zyx);
    float facets=.613*b.z+.419*d.y;
    float l=.289+.296*sun+.134*step(.367,sun)+.471*(facets-.514);
    float sheen=1.-smoothstep(.013,.037,abs(fract(.717*p.x-.27*p.y+.239*b.y+.042*d.z)-.5));
    float3 c=mix(float3(.011,.221,.439),float3(.417,.811,.914),saturate(l));
    c+=float3(.009,.079,.071)*snow;
    c+=float3(.117,.179,.187)*rim;
    c+=float3(.221,.267,.214)*sheen;
    if(mat==3||mat==14||mat==16)c+=float3(.314,.341,.347);
    return float4(c,.831);
}

float3 crystalTide(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-1068.)/60.,far=q.clock.z;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float3 w=float3(p*float2(3.471,5.173)+float2(.11,-.113)*t,.171*t);
    float4 b=billows(flow,w);
    float4 d=field(flow,w*3.187+.783*b.zyx);
    float4 h=field(flow,w*13.17+.881*d.xyz);
    float density=.631*b.y+.313*d.r+.13*h.x;
    float3 sky=mix(float3(.104,.149,.237),float3(.438,.541,.601),saturate(.383+1.379*(density-.537)));
    float4 v=surface.read(id);
    float3 c=mix(sky,v.rgb,smoothstep(.033,.17,v.a));
    float ice=smoothstep(.691,.79,v.a);
    float foam=1.-smoothstep(.069,.143,abs(v.a-.548));
    float wall=1.-smoothstep(.036,.13,abs(v.a-.226));
    float glaze=envelope(f,1099.58,7.47);
    float roar=smoothstep(1083.,1098.,f);
    float2 centre=(uv-q.hand.xy)*scale;
    float edge=centre.y-.137*abs(centre.x)-.073*(density-.537);
    float shimmer=1.-smoothstep(.009,.167,abs(edge));
    float gathering=0.,glow=0.;
    constexpr sampler bilinear(filter::linear,address::clamp_to_edge);
    float3 diffuse=0.;
    float soft=envelope(f,1075.,2.29)+envelope(f,1086.23,1.76);
    for(int i=0;i<16;i++){
        float angle=2.399963*float(i);
        float2 ray=float2(cos(angle),sin(angle))*sqrt(float(i)+.34)*float2(.0041,.0053+soft*.0053);
        float4 o=surface.sample(bilinear,uv+ray/scale);
        gathering+=saturate(1.-9.3*abs(o.a-.548))/16.;
        glow+=smoothstep(.313,.731,o.a)/16.;
        diffuse+=o.rgb*(.0625*smoothstep(.063,.18,o.a));
    }
    float light=smoothstep(.357,.73,density+.047*h.w);
    float white=envelope(f,1097.37,9.37);
    c=mix(c,diffuse,.067*wall+.247*foam+.091*ice+.471*soft*(ice+.371*wall));
    c+=float3(.04,.046,.033)*gathering;
    c+=float3(.041,.063,.053)*shimmer*(.29+light)*ice;
    c+=float3(.223,.221,.161)*glaze*glow*(.291+.461*light);
    c+=float3(.137,.122,.097)*shimmer*white*roar*ice;
    c+=float3(.142,.153,.141)*smoothstep(1106.,1114.,f)*ice;
    float froth=saturate(foam+gathering*.45);
    float stratus=smoothstep(.369,.618,.481*b.y+.337*d.w+.269*h.z);
    float3 flakes=mix(float3(.261,.536,.756),float3(.793,.917,.963),stratus);
    c=mix(c,flakes,.326*froth);
    c+=float3(.173,.191,.163)*foam*envelope(f,1098.7,4.61);
    c+=float3(.077,.061,.073)*glow*far;
    c*=1.-float3(.109,.066,.057)*far;
    float mist=1.-smoothstep(.027,.189,abs(edge+.13*(density-.531)));
    c+=float3(.104,.147,.181)*mist*(1.-roar)*light;
    c+=float3(.094,.136,.143)*mist*white*(.41+.53*light);
    c+=float3(.091,.131,.137)*envelope(f,1100.11,3.316)*wall;
    c+=float3(.107,.153,.216)*(1.-smoothstep(1075.,1083.,f))*smoothstep(.73,.984,uv.y)*stratus;
    c+=.056*(readCel(tint,float2(.247,.136)+.071*b.xy,2.57)-float3(.217,.316,.411));
    return c;
}
