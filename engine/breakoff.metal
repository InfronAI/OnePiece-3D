// The sea is lit independently of the floe. Inverting its rigid pitch
// keeps grain, fissures and the glowing seam fixed in the turning slab.
float4 bergFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float f=pt.facet.w,t=(f-1240.)/60.;
    float3 p=pt.impulse.xyz,n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float sun=dot(n,normalize(float3(-.517,.666,.589)));
    float rim=1.-smoothstep(.019,.236,abs(pt.drawing.z));
    if(kind==61){
        float3 w=p*float3(.417,.631,.731)+float3(.12,.11,-.671)*t;
        float4 ocean=billows(flow,w);
        float4 tip=field(flow,w*3.47+.739*ocean.zyx);
        float4 wave=field(flow,w*9.347+1.19*tip.rga);
        float height=.671*ocean.y+.31*tip.z+.087*wave.b;
        float sea=saturate(.227+.831*(height-.49)+.351*sun);
        float foam=1.-smoothstep(.006,.034,abs(height-.647));
        float3 c=mix(float3(.058,.116,.243),float3(.141,.286,.457),sea);
        float light=smoothstep(.36,.627,.741*ocean.b+.317*wave.y);
        c+=float3(.341,.431,.537)*foam*(.217+.971*light);
        c+=float3(.097,.194,.213)*smoothstep(.291,.747,p.y);
        c=mix(c,float3(.063,.143,.281),smoothstep(6.,37.,-p.z)*.817);
        float shade=(1.-smoothstep(12.,17.,abs(p.x+2.)))*(1.-smoothstep(4.,7.,abs(p.z)));
        c*=1.-.397*shade;
        return float4(c,.137);
    }
    if(kind==63){
        float4 wind=field(flow,p*1.71+float3(.06,.71,-.123)*t);
        float l=.311+.121*sun+.249*step(.561,.237*sun+.921*wind.w)+.077*rim;
        if(mat==8)l=.271+.174*sun+.29*step(.471,wind.x);
        float3 c=mix(float3(.191,.347,.539),float3(.863,.947,.987),saturate(l));
        return float4(c,.636);
    }
    if(kind==62&&p.z< -57.){
        float4 wind=field(flow,p*.23);
        float3 c=mix(float3(.056,.114,.214),float3(.191,.276,.37),.517+.243*sun+.227*wind.x);
        return float4(c,.201);
    }
    float3 point=p;
    float hot=smoothstep(1246.,1253.,f)*(1.-smoothstep(1274.,1317.,f));
    if(kind==60){
        float s=smoothstep(1245.,1255.,f),l=saturate((f-1251.)/32.);
        float phi=-.024+.204*s+.249*l+.146*smoothstep(1282.,1329.,f);
        float2 root=float2(-13.217-.51*smoothstep(1248.,1279.,f),.884-.607*smoothstep(1247.,1262.,f));
        point.xy=p.xy-root;
        point.xy=float2(point.x*cos(phi)+point.y*sin(phi),point.y*cos(phi)-point.x*sin(phi));
    }
    float3 w=point*float3(.46,.597,.617);
    float4 bed=billows(flow,w);
    float4 facets=field(flow,w*3.116+.71*bed.xyz);
    float4 edge=field(flow,w*9.73+.731*facets.xyz);
    float fb=.614*bed.z+.316*facets.r+.163*edge.b;
    float mask=.661*bed.r+.261*facets.y+.113*edge.w;
    float stripe=1.-smoothstep(.004,.031,abs(mask-.531));
    if(kind==62&&(mat==22||mat==5||mat==2||(mat==19&&p.x>10.5&&abs(p.z)<4.47))){
        float3 c=mix(float3(.037,.027,.083),float3(.213,.137,.197),saturate(.337+.371*sun+.716*(fb-.57)));
        float gap=smoothstep(.573,.821,fb+.123*facets.g)*stripe;
        c+=float3(.617,.084,.036)*gap;
        c+=float3(.193,.039,.012)*step(.623,mask);
        c+=float3(.361,.061,.047)*stripe*smoothstep(1267.,1311.,f);
        return float4(c,.361);
    }
    if(kind==64&&(mat==9||mat==2||mat==5||mat==22)){
        float3 c=mix(float3(.163,.346,.584),burn(.117+.137*sun+.913*(fb-.631)),smoothstep(.36,.79,fb));
        c=mix(float3(.093,.149,.294),c,.091+.91*hot);
        c+=float3(.19,.077,.014)*stripe*hot;
        return float4(c,.824);
    }
    float l=.46+.327*sun+.781*(fb-.574)+.181*rim;
    float3 c=mix(float3(.023,.156,.373),float3(.317,.603,.851),saturate(l));
    if(kind==60){
        bool table=mat==19||mat==5;
        float ridge=1.-smoothstep(.001,.031,abs(fract(.667*point.x+.267*point.y+.277*bed.z+.091*facets.w)-.5));
        float shard=smoothstep(.369,.746,fb+.196*edge.z);
        if(table)c=mix(float3(.073,.376,.639),float3(.371,.737,.921),saturate(l));
        else c+=float3(.014,.044,.107)*shard;
        if(mat==6)c+=float3(.133,.194,.216);
        if(mat==23)c*=.639;
        c+=float3(.227,.314,.361)*ridge*(table?.217:.616);
        c+=float3(.063,.101,.139)*stripe;
        c+=float3(.039,.081,.117)*step(.647,mask)*shard;
        float red=hot*exp2(-.104*(point.x-15.)*(point.x-15.));
        c=mix(c,float3(.997,.263,.137),red*(.117+.91*step(.563,mask))*.713);
        c+=float3(.29,.047,.007)*red*(.37+.541*shard);
        if(mat==14)c=float3(.019,.117,.264);
        return float4(c,.473);
    }
    if(kind==64)c+=float3(.171,.213,.254);
    else if(mat==19)c+=float3(.033,.081,.137);
    c+=float3(.047,.078,.117)*stripe;
    return float4(c,kind==64?.744:.294);
}

float3 tipping(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-1240.)/60.,pan=q.clock.z;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float3 w=float3(p*float2(3.137,5.119)+float2(.317,-.061)*t,.171*t);
    float4 b=billows(flow,w);
    float4 d=field(flow,w*3.72+.681*b.zxy);
    float4 e=field(flow,w*13.67+.816*d.zxy);
    float skyNoise=.617*b.w+.313*d.r+.137*e.b;
    float lift=smoothstep(1246.,1259.,f);
    float hot=smoothstep(1245.,1255.,f)*(1.-smoothstep(1274.,1316.,f));
    float shaft=uv.x-.371*uv.y+.173*pan+.054*(d.z-.5);
    float sun=pow(saturate(.49+.29*sin(35.*shaft)+.217*sin(67.*shaft+.171)),2.);
    float3 sky=mix(float3(.091,.157,.263),float3(.316,.429,.567),saturate(.537+.917*(skyNoise-.527)));
    sky+=float3(.126,.173,.211)*sun*(.837+.163*e.y);
    float4 obj=surface.read(id);
    float3 c=mix(sky,obj.rgb,smoothstep(.017,.12,obj.a));
    float foam=1.-smoothstep(.016,.102,abs(obj.a-.636));
    float ember=1.-smoothstep(.021,.081,abs(obj.a-.824));
    float actor=smoothstep(.91,.976,obj.a);
    float cliff=1.-smoothstep(.027,.107,abs(obj.a-.473));
    float coast=1.-smoothstep(.01,.053,abs(obj.a-.361));
    float sea=1.-smoothstep(.024,.069,abs(obj.a-.137));
    float2 a=(uv-q.hand.xy)*scale;
    float2 g=(uv-q.beak.xy)*scale;
    float2 foot=(uv-q.centre.xy)*scale;
    float point=exp2(-29.17*dot(a,a));
    float core=exp2(-14.31*dot(g,g));
    float white=exp2(-12.31*dot(foot,foot));
    float shine=0.,spray=0.;
    constexpr sampler taps(filter::linear,address::clamp_to_edge);
    for(int i=0;i<12;i++){
        float phi=2.399963*float(i);
        float2 shift=float2(cos(phi),sin(phi))*sqrt(float(i)+.317)*.00741;
        float4 near=surface.sample(taps,uv+shift/scale);
        shine+=saturate(1.93*(near.r-near.b)-.093)/12.;
        spray+=saturate(1.-10.31*abs(near.a-.636))/12.;
    }
    c+=float3(.211,.027,.016)*hot*point*(.427+.613*skyNoise);
    c+=float3(.437,.069,.031)*hot*core*(.513+.711*skyNoise);
    c+=float3(.231,.044,.023)*shine;
    c+=float3(.146,.197,.211)*white*lift*(.078+.377*foam+.43*spray);
    c+=float3(.067,.087,.093)*foam*spray;
    c+=float3(.114,.033,.029)*ember*hot;
    c+=float3(.047,.116,.174)*cliff*sun;
    c+=float3(.086,.031,.021)*coast*skyNoise;
    c+=float3(.074,.116,.147)*sea*smoothstep(.481,.731,skyNoise);
    float2 smoke=uv-float2(.84-.09*pan,.583-.233*pan);
    float4 ash=billows(flow,float3(smoke*float2(8.21,5.371),t*.671));
    float fissure=smoke.x+.421*smoke.y-.191*(ash.y-.513)-.063*(e.x-.57);
    float column=(1.-smoothstep(.011,.053,abs(fissure)))*smoothstep(1281.,1311.,f)*
                 (1.-smoothstep(-.141,.036,smoke.y))*smoothstep(.416,.737,ash.x+.197*d.g);
    c=mix(c,float3(.083,.071,.094),column*.73);
    c+=float3(.073,.117,.142)*skyNoise*(.381+.417*sun)*(1.-actor);
    c*=1.-.17*actor;
    float3 ambient=mix(float3(.127,.241,.414),float3(.234,.406,.577),skyNoise);
    c=mix(c,ambient,(.111+.167*pan)*(1.-.977*actor));
    c+=float3(.067,.094,.104)*pan*(1.-smoothstep(.373,.66,skyNoise));
    c*=1.-float3(.097,.06,.05)*smoothstep(.663,1.127,uv.y);
    float2 bank=uv-float2(.863,.592-.039*pan);
    float warm=exp2(-11.367*dot(bank,bank))*smoothstep(1271.,1319.,f);
    c+=float3(.141,.013,.009)*warm*(.47+.793*skyNoise)*(1.-cliff);
    c+=float3(.059,.069,.067)*cliff*(.471+.47*b.x);
    c+=float3(.016,.029,.017)*q.clock.w;
    float3 soft=0.;
    for(int i=0;i<6;i++){
        float phi=2.399963*float(i);
        float4 s=surface.sample(taps,uv+.00211*float2(cos(phi),sin(phi))/scale);
        soft+=s.rgb/6.;
    }
    c=mix(c,soft,(.131*cliff+.189*foam+.111*sea+.087*ember)*(1.-actor));
    c+=float3(.017,.047,.061)*(1.-.671*pan);
    c+=float3(.036,.054,.031)*envelope(f,1276.61,19.137)*(.72+.31*b.x);
    c+=float3(.34,.019,.009)*hot*shine;
    c*=1.-.064*smoothstep(.71,1.21,length(p));
    c+=float3(.047,.091,.097)*foam;
    return c+.041*(readCel(tint,float2(.137,.247)+.067*e.xy,2.3)-float3(.237,.391,.616));
}
