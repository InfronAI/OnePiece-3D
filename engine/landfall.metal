float4 basaltShore(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float f=pt.facet.w,t=(f-638.)/60.;
    float3 pos=pt.impulse.xyz,n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float l=dot(n,normalize(float3(-.437,.781,.453)));
    float edge=1.-smoothstep(.043,.193,abs(pt.drawing.z));
    if(kind==78){
        float3 p=pos*float3(1.671,.313,3.617)+float3(.361,0.,.47)*t;
        float4 a=billows(flow,p);
        float4 b=field(flow,p*4.387+1.119*a.yxz);
        float s=.719*a.g+.304*b.x;
        float frost=1.-smoothstep(.003,.026,abs(s-.54));
        float r=.246+.344*l+.174*step(.43,l)+.071*edge+.83*(s-.517);
        float3 c=mix(float3(.017,.161,.343),float3(.437,.893,.979),saturate(r));
        if(mat==20)c=mix(float3(.043,.291,.471),float3(.513,.931,.991),smoothstep(.277,.723,s));
        c+=float3(.17,.19,.24)*frost;
        return float4(mix(c,float3(.303,.513,.719),(.193+.163*step(20.,float(mat)))),.231);
    }
    if(kind==80||kind==81||mat==9){
        float3 w=pos*float3(6.439,2.713,5.83)+float3(.31,-6.371,.71)*t;
        float4 a=billows(flow,w);
        float4 b=field(flow,w*3.471+.917*a.ywz);
        float force=.371+.241*l+1.047*(.691*a.g+.311*b.r-.51);
        if(mat==3||mat==9)force+=.313;
        if(kind==80)force+=.061-.319*(1.-smoothstep(658.,669.,f));
        float3 c=burn(force);
        if(kind==80)c=mix(float3(.187,.029,.037),c,.731);
        if(kind==81&&mat==2){
            float veins=.651*a.x+.33*b.z+.137*b.x-.107*l;
            float ridge=1.-smoothstep(.005,.033,abs(veins-.637));
            float hit=smoothstep(.4,.59,veins)*(1.-smoothstep(.61,.77,veins));
            c=mix(float3(.079,.006,.041),float3(.734,.016,.051),
                  saturate(.14+.667*hit+.246*step(.557,veins)+.173*l));
            c+=float3(.937,.117,.027)*ridge+float3(.443,.037,.01)*edge;
            c+=float3(1.,.617,.019)*ridge*smoothstep(.457,.608,b.w);
        }
        return float4(c,kind==80?.614:.799);
    }
    float3 w=pos*float3(4.173,2.617,2.813);
    float4 a=billows(flow,w);
    float4 b=field(flow,w*4.59+.871*a.yxz);
    float4 d=field(flow,w*17.311+.613*b.zyw);
    float vein=1.-smoothstep(.003,.013,abs(.613*a.y+.267*b.r+.147*d.x-.513));
    float rough=saturate(.473+.226*l+.153*step(.573,a.w)+.83*(.621*a.x+.267*b.r+.117*d.w-.51));
    float3 c=mix(float3(.031,.017,.073),float3(.181,.157,.211),rough);
    c+=float3(.039,.043,.037)*vein;
    c-=float3(.056,.073,.083)*step(.693,a.w);
    if(mat==14)c*=.344;
    if(kind==79)c*=.64+.41*l;
    return float4(c,.421);
}
float3 onTheRocks(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-638.)/60.,brake=q.clock.z,heat=q.clock.w;
    float2 scale=float2(1.76111,1.),p=(uv-.5)*scale;
    float3 w=float3(p*float2(2.171,5.233)+float2(1.33,.136)*t,.231*t);
    float4 a=billows(flow,w);
    float4 b=field(flow,w*3.917+1.073*a.yzx);
    float4 h=field(flow,w*11.21+.417*b.zyw);
    float skyLight=.683*a.b+.271*b.y+.123*h.w;
    float3 sky=mix(float3(.138,.269,.417),float3(.491,.679,.889),
        saturate(.459+1.327*(skyLight-.511)+.213*p.y));
    float4 v=surface.read(id);
    float3 c=mix(sky,v.rgb,smoothstep(.056,.17,v.a));
    float sea=1.-smoothstep(.027,.137,abs(v.a-.231));
    float basalt=1.-smoothstep(.037,.137,abs(v.a-.421));
    float rock=1.-smoothstep(.037,.134,abs(v.a-.614));
    float lava=1.-smoothstep(.021,.119,abs(v.a-.799));
    float guard=smoothstep(.917,.973,v.a);
    float2 first=(uv-q.hand.xy)*scale;
    float2 second=(uv-q.beak.xy)*scale;
    float2 leg=(uv-q.centre.xy)*scale;
    float pressure=envelope(f,638.47,2.131);
    float trail=envelope(f,643.27,1.143)+envelope(f,649.39,1.079);
    float hit=envelope(f,657.817,1.379)+envelope(f,664.117,1.023);
    float fan=envelope(f,679.261,1.473)+envelope(f,685.193,1.716)+envelope(f,689.819,1.617);
    float2 tangent=float2(.00431*(pressure+.833*trail)+.00271*hit+.00163*fan,-.00173*pressure+.00871*hit+.00671*fan);
    float wide=0.,fire=0.,tall=0.;
    float3 sum=0.;
    constexpr sampler taps(filter::linear,address::clamp_to_edge);
    for(int i=0;i<16;i++){
        float d=2.399963*float(i);
        float2 ray=float2(cos(d),sin(d))*sqrt(float(i)+.347);
        float4 x=surface.sample(taps,uv+ray*(.00471+.00371*heat)/scale);
        wide+=saturate(1.-10.13*abs(x.a-.614))/16.;
        fire+=saturate(1.-10.13*abs(x.a-.799))/16.;
        tall+=smoothstep(.941,.991,x.a)/16.;
        float4 y=surface.sample(taps,uv+tangent*float(i-8));
        sum+=mix(sky,y.rgb,smoothstep(.046,.173,y.a))/16.;
    }
    float3 smoke=float3((second+float2(.061,.29))*float2(5.731,6.213)+float2(-1.71,2.79)*t,.731*t);
    float4 ash=billows(flow,smoke);
    float4 soot=field(flow,smoke*3.17+1.34*ash.yzw);
    float flakes=.631*ash.r+.326*soot.b+.117*h.g;
    float3 dust=mix(float3(.103,.064,.091),float3(.467,.359,.36),saturate(.411+1.114*(flakes-.547)));
    float fanout=smoothstep(655.,668.,f)*(1.-smoothstep(674.,694.,f));
    float floor=first.y-.067*first.x-.114*(flakes-.517);
    float impact=exp2(-63.*floor*floor)*exp2(-1.631*dot(first,first));
    float near=exp2(-3.01*dot(second,second));
    float halo=exp2(-4.71*dot(leg,leg));
    float abrasion=1.-smoothstep(.071,.231,abs(second.y+.147+.571*(flakes-.517)));
    c+=float3(.149,.031,.021)*rock+.043*sea;
    c+=float3(.39,.041,.017)*wide;
    c+=float3(.187,.019,.011)*fire;
    c*=1.-.072*guard;
    c=mix(c,dust,saturate((impact*.67+near*.32*abrasion)*fanout)*(1.-.47*guard));
    c+=float3(.107,.047,.029)*near*brake*(basalt+.36*guard);
    float veil=exp2(-7.71*dot(p-float2(.317,-.137),p-float2(.317,-.137)))*pressure;
    c=mix(c,float3(.317,.459,.617),saturate(veil*(.43+.33*b.y)));
    float white=fan*.261*tall;
    c+=float3(.547,.773,.911)*white;
    c+=float3(.149,.011,.019)*heat*(halo+.74*near)*guard;
    c+=float3(.109,.017,.013)*heat*fire;
    c+=float3(.031,.011,.147)*heat*sea;
    float cast=smoothstep(654.,669.,f);
    float filter=1.-.21*smoothstep(656.,672.,f)*(1.-.763*lava)*(1.-.54*rock)
        -.073*smoothstep(687.,696.,f)*(1.-lava);
    c*=filter;
    c+=float3(.037,.046,.023)*(1.-cast)*skyLight;
    c*=1.-smoothstep(662.,682.,f)*(.31*(1.-guard)*sea+.21*basalt);
    float cover=1.-smoothstep(.024,.093,abs(leg.x-.021*sin(3.91*leg.y*6.-t*1.4)+.141*(flakes-.521)));
    float plume=heat*cover*exp2(-2.53*leg.y*leg.y);
    c+=float3(.179,.017,.021)*plume;
    float blur=saturate(.53*pressure+.462*trail+.551*hit+.219*fan);
    c=mix(c,sum*filter,blur);
    float2 arc=(uv-float2(.672,.347))*scale;
    float flare=exp2(-2.71*dot(arc,arc))*smoothstep(675.,679.,f)*(1.-smoothstep(684.,688.,f));
    c+=float3(.231,.347,.413)*flare*(.143+.88*tall);
    float wind=heat*.133*exp2(-31.*abs(floor+.043+.071*h.x));
    c+=float3(1.,.149,.051)*wind*(1.-guard);
    float steam=1.-smoothstep(.047,.371,abs(second.y+.097+.31*(soot.y-.517)+.141*(ash.b-.51)));
    float haze=saturate(.311+1.73*(flakes-.543))*steam*(.37+.393*fanout)*brake;
    c=mix(c,dust+float3(.093,.043,.046),haze*(1.-.831*guard)*(1.-.747*lava));
    float fringe=.079*exp2(-31.*abs(uv.y-.744));
    c+=fringe*heat*float3(.961,.231,.043);
    return c+.047*(readCel(tint,float2(.213,.211)+.033*h.xy,2.711)-float3(.233,.327,.439));
}
