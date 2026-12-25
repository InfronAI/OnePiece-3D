float4 glacialFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float f=pt.facet.w,t=f/60.;
    float3 pos=pt.impulse.xyz,n=pt.facet.xyz;
    float rim=1.-smoothstep(.04,.216,abs(pt.drawing.z));
    float light=dot(n,normalize(float3(-.431,.753,.51)));
    if(kind==82){
        if(mat==14||mat==16||mat==3){
            float3 pigment=pos*float3(.8,1.,1.017);
            if(mat==14)pigment=pos*float3(.67,.763,.83);
            if(mat==3)pigment+=float3(.191,.273,.269);
            return float4(pigment,.713);
        }
        float3 uvw=pos*float3(.843,1.733,1.537);
        uvw.x+=.917*abs(pos.z);
        float4 a=billows(flow,uvw);
        float4 b=field(flow,uvw*3.17+.973*a.yxz);
        float4 d=field(flow,uvw*9.73+.717*b.zyx);
        float crack=.611*a.g+.297*b.w+.143*d.x;
        float vein=1.-smoothstep(.009,.031,abs(crack-.584));
        float dye=pt.impulse.w;
        float value=saturate(.232+.191*light+.271*dye+.061*step(.21,light)+.369*(crack-.489)+.096);
        float glint=smoothstep(.781,.843,light)+.49*smoothstep(.291,.831,dye);
        float3 deep=float3(.009,.193,.521);
        float3 clear=float3(.046,.637,.916);
        float3 milk=float3(.821,1.031,1.093);
        float3 c=mix(deep,clear,smoothstep(.061,.679,value));
        c=mix(c,milk,smoothstep(.571,1.08,value)*.917);
        c+=float3(.093,.131,.107)*glint;
        c=mix(c,float3(.017,.271,.761),rim*.491);
        c+=float3(.341,.333,.227)*smoothstep(.593,.911,dot(n,normalize(float3(.363,.166,-.917))));
        c+=float3(.047,.103,.116)*vein;
        c+=float3(.027,.046,.039)*step(.61,b.x);
        float mantle=smoothstep(.3,2.79,abs(pos.z));
        c+=float3(.093,.077,.016)*mantle*(.291+smoothstep(.761,1.,dye));
        c*=1.-.063*(1.-mantle);
        float edgeGlow=smoothstep(.183,.71,pos.y+.23*abs(pos.z));
        c+=float3(.023,.06,.073)*edgeGlow*step(.472,crack);
        if(f>1912.&&f<2019.){
            // Broader bands of light read through the fast side-on beat.
            // Keep the reflected sky on the edge of the shorter vanes.
            float band=smoothstep(.246,.971,.32+.41*dye+.21*light+.033*step(.3,light)+.14*(crack-.48));
            float3 blue=mix(float3(.027,.332,.694),float3(.139,.718,.962),.28+.67*band);
            float3 sharp=mix(blue,float3(.971,1.,1.),smoothstep(.413,.928,band));
            sharp+=float3(.071,.083,.07)*glint;
            sharp+=float3(.091,.147,.09)*smoothstep(.297,.882,pos.y);
            c=mix(c,sharp,.438+.339*smoothstep(.71,2.61,abs(pos.z)));
        }
        return float4(c,.713);
    }
    if(kind==85){
        float3 c=mix(float3(.019,.434,.868),float3(.796,1.,1.),saturate(.781+.63*light));
        if(mat==3)c=float3(.961,1.107,1.19);
        return float4(c,.865);
    }
    if(pt.drawing.z<0.)n=-n;
    float3 w=pos*float3(1.693,.371,1.13);
    float4 a=billows(flow,w);
    float4 b=field(flow,w*3.867+.713*a.zyw);
    float4 d=field(flow,w*15.131+1.173*b.zxy);
    float groove=.647*a.g+.271*b.r+.121*d.w;
    float vein=1.-smoothstep(.004,.026,abs(groove-.573));
    float band=.417+.267*light+.127*step(.441,a.b)+.916*(groove-.516)+.017*(pos.y-1.);
    float peak=mat==19?.257:mat==16?.391:0.;
    float3 c=mix(float3(.007,.263,.586),float3(.316,.824,.989),smoothstep(-.113,.763,band));
    c+=float3(.133,.137,.161)*(step(.698,band)+.711*rim);
    c+=float3(.191,.211,.243)*vein;
    c+=float3(.557,.473,.339)*peak;
    if(kind==84){
        c=mix(c,float3(.057,.327,.731),.131*(1.-rim));
        c+=float3(.047,.179,.31)*step(.611,groove);
    }
    return float4(c,kind==83?.267:.481);
}
float3 overSpires(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=f/60.;
    float2 scale=float2(1.76111,1.),p=(uv-.5)*scale;
    float cs=cos(q.wind.z),sn=sin(q.wind.z);
    float3 r=normalize(float3((p.x*cs+p.y*sn)*2./q.wind.w-q.wind.x,
                (p.y*cs-p.x*sn)*2./q.wind.w+q.wind.y,1.));
    float3 loc=r*float3(2.617,5.411,2.79)+float3(.271,-.19,.34)*t;
    float4 a=billows(flow,loc);
    float4 b=field(flow,loc*3.391+.873*a.yzx);
    float4 h=field(flow,loc*12.241+1.193*b.zyw);
    float layer=.711*a.g+.263*b.x+.111*h.w;
    float3 sky=mix(float3(.149,.247,.373),float3(.464,.706,.879),smoothstep(.261,.794,layer));
    sky+=float3(.137,.153,.183)*smoothstep(.641,.794,layer);
    sky+=float3(.014,.023,.034)*step(.586,.693*b.g+.347*a.x);
    sky-=float3(.053,.041,.052)*smoothstep(1.,26.,f);
    float4 v=surface.read(id);
    float3 c=mix(sky,v.rgb,smoothstep(.036,.217,v.a));
    float farIce=1.-smoothstep(.047,.127,abs(v.a-.267));
    float fin=1.-smoothstep(.021,.123,abs(v.a-.481));
    float feather=1.-smoothstep(.017,.083,abs(v.a-.713));
    float grains=1.-smoothstep(.019,.083,abs(v.a-.865));
    float2 hand=(uv-q.hand.xy)*scale;
    float2 beak=(uv-q.beak.xy)*scale;
    float2 wing=(uv-q.centre.xy)*scale;
    float glow=0.,cloud=0.;
    float3 featherLight=0.;
    float rush=envelope(f,1.1,3.341)+.411*envelope(f,15.63,3.11)
               +.661*envelope(f,46.71,4.191)+.321*envelope(f,56.517,2.113);
    constexpr sampler taps(filter::linear,address::clamp_to_edge);
    float2 velocity=float2(.00139,-.00048)*rush;
    float3 smear=0.;
    for(int i=0;i<16;i++){
        float phase=2.39996*float(i);
        float2 ray=float2(cos(phase),sin(phase))*sqrt(.513+float(i));
        float4 s=surface.sample(taps,uv+ray*.0063/scale);
        float radius=1.-smoothstep(.023,.116,abs(s.a-.713));
        glow+=radius/16.;
        featherLight+=s.rgb*radius/16.;
        cloud+=(1.-smoothstep(.017,.073,abs(s.a-.865)))/16.;
        float4 y=surface.sample(taps,uv+float(i-8)*velocity);
        smear+=mix(sky,y.rgb,smoothstep(.036,.211,y.a))/16.;
    }
    float mist=exp2(-6.711*dot(hand,hand));
    float focus=exp2(-10.43*dot(beak,beak));
    float arc=exp2(-2.83*wing.x*wing.x-6.89*wing.y*wing.y);
    float3 w=float3(wing*float2(5.71,8.73)+float2(1.31,-.73)*t,3.691*t);
    float4 foam=billows(flow,w);
    float4 drift=field(flow,w*4.73+foam.yzx);
    float white=smoothstep(.369,.681,.691*foam.y+.316*drift.g);
    float veil=arc*white*(.377+.556*(1.-smoothstep(3.,26.,f)));
    c+=farIce*float3(.047,.074,.093)+fin*float3(.026,.014,.024);
    float3 frost=mix(c,featherLight/max(glow,.04),.167*feather);
    c=mix(frost,smear,rush*(.211+.391*fin+.183*grains));
    c+=float3(.019,.051,.067)*glow;
    c+=float3(.019,.149,.151)*glow*(1.-feather);
    c+=float3(.054,.083,.113)*featherLight;
    c+=float3(.139,.231,.327)*cloud+float3(.083,.218,.261)*grains;
    c+=float3(.011,.109,.193)*mist+float3(.019,.067,.119)*focus;
    c+=float3(.023,.154,.233)*veil*(1.-feather);
    c+=float3(.071,.107,.13)*(1.-smoothstep(3.,18.,f));
    float slope=smoothstep(42.,56.,f);
    if(q.clock.w>=3382.){
        float age=f-44.617;
        float2 collision=(uv-q.centre.zw)*scale+float2(.0023,.0021)*age;
        float3 storm=float3(collision*float2(6.31,5.37)+float2(.171,.041)*age,age*.039);
        float4 m=billows(flow,storm);
        float4 n=field(flow,storm*3.231+1.71*m.yxw);
        float4 d=field(flow,storm*11.31+.94*n.zxy);
        float dust=.646*m.r+.264*n.x+.143*d.w;
        float rad=length(collision)+.296*(dust-.536);
        float burst=1.-smoothstep(4.61,16.31,age);
        c*=1.-(.099+.076*exp2(-3.21*dot(collision,collision)))*burst;
        float area=1.-smoothstep(.103+.017*age,.181+.023*age,rad);
        float halo=exp2(-17.*dot(collision,collision));
        float speck=smoothstep(.41,.73,dust);
        float3 powder=mix(float3(.073,.549,.981),float3(.811,.973,1.073),speck);
        c=mix(c,powder,area*burst*saturate(.311+.327*m.w+.256*n.y)*(1.-.631*grains));
        c+=float3(.151,.377,.463)*burst*halo*(.291+.471*speck);
        c+=float3(.187,.271,.261)*burst*area*smoothstep(.669,.722,dust);
        c+=float3(.141,.291,.213)*halo*envelope(age,.22,1.67);
    }
    c+=float3(.031,.043,.076)*slope*(.493+white*.517);
    float2 patch=float2(.3,.116)+.057*sin(1.36*r.xy+a.zw);
    float blue=smoothstep(16.,37.,f)*(1.-smoothstep(42.,56.,f))*smoothstep(.061,.67,layer);
    c+=float3(.021,.024,.033)*blue*(1.-feather);
    c+=.037*(readCel(tint,patch,2.36)-float3(.287,.507,.711));
    if(q.clock.w>=3411.){
        float wipe=smoothstep(-.171,.921,uv.x+.23*uv.y+.211*(layer-.491));
        c=mix(c,float3(.311,.097,.239),.219+.396*wipe);
    }
    return c;
}
