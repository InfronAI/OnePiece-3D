// Above the fault. Horizontal strata in the black rock and the little
// tributaries of magma are sampled at world positions, so the coastline
// doesn't crawl during the fast retreat from the point of impact.
float4 coastMaterial(RimePoint pt,Flow flow){
    float3 p=pt.impulse.xyz;
    int kind=int(pt.drawing.y+.5);
    if(p.y<-.017)discard_fragment();
    float f=pt.facet.w,age=(f-2501.)/60.;
    float3 n=pt.facet.xyz;if(pt.drawing.z<0.)n=-n;
    float sun=dot(n,normalize(float3(-.56,.715,.39)));
    float3 groundSample=p*float3(.277,.297,.185);
    if(kind==31)groundSample.y-=2.713*age;
    if(kind==30)groundSample.y-=1.41*age;
    float4 cloud=billows(flow,groundSample);
    float4 frost=field(flow,groundSample*4.37+cloud.xyz*1.741);
    float4 chip=field(flow,groundSample*17.41+2.14*frost.wxy);
    float diffuse=.619*cloud.z+.269*frost.r+.134*chip.y;
    float slit=1.-smoothstep(.002,.067,abs(.481*cloud.x+.397*frost.y+.121*chip.w-.557));
    float3 c;
    if(kind==28){
        float blade=abs(p.x+.109*p.z+.338*sin(.408*p.z));
        if(p.z>0.&&p.y<.366&&blade<.286*smoothstep(2523.,2527.,f-p.z*.098))discard_fragment();
        float glacier=.361+.149*n.y+.208*sun+.771*(diffuse-.541);
        c=mix(float3(.047,.193,.375),float3(.383,.699,.91),saturate(glacier));
        c+=float3(.051,.071,.097)*step(.347,sun);
        c+=float3(.077,.111,.141)*slit;
        c+=float3(.089,.111,.106)*smoothstep(.681,.782,frost.g+.193*chip.y);
        c*=1.-.213*(1.-smoothstep(.01,.173,abs(pt.drawing.z)));
    }else if(kind==29){
        float density=.487*cloud.x+.321*frost.g+.172*chip.r;
        float melt=smoothstep(.593,.698,density);
        float seam=1.-smoothstep(.001,.044,abs(density-.632));
        c=mix(float3(.039,.026,.064),float3(.233,.173,.231),saturate(diffuse+.201*sun));
        c*=.693+.312*step(.423,cloud.z+.198*sun);
        float3 hot=burn(.278+.344*chip.g+.931*(density-.611)+.042*sin(age*1.734));
        c=mix(c,hot,melt);
        c+=float3(.199,.036,.009)*seam;
        c+=float3(.401,.173,.021)*smoothstep(.694,.781,density);
        c+=float3(.092,.041,.047)*slit;
        c+=float3(.171,.053,.021)*exp2(-.053*dot(p.xz,p.xz));
    }else if(kind==30){
        float edge=smoothstep(.331,.607,diffuse+.127*chip.g);
        float value=saturate(.41+.231*sun+.469*(diffuse-.41)+.127*edge+.044*p.y);
        c=mix(float3(.189,.423,.611),float3(.824,.896,1.),value);
        c+=float3(.047,.094,.074)*step(.613,chip.z);
        c*=.811+.21*smoothstep(0.,1.63,p.y);
    }else{
        if(diffuse<.297)discard_fragment();
        c=mix(float3(.051,.039,.071),float3(.269,.253,.295),saturate(diffuse+.256*sun));
        c+=float3(.371,.094,.017)*exp2(-1.731*p.y);
    }
    float farHaze=smoothstep(17.,73.,-p.z);
    c=mix(c,float3(.216,.322,.492),.317*farHaze);
    return float4(c,1.);
}
float3 overCoast(Image tint,Image reef,uint2 id,float2 uv,Flow flow,constant FlightCues &q){
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float f=q.clock.x;
    float t=(f-2501.)/60.;
    float angle=q.clock.z;
    float sine=sin(angle),cs=cos(angle);
    float3 eye=q.wind.xyz;
    float3 ray=normalize(float3(2.*p.x,-2.*p.y*cs-q.wind.w*sine,2.*p.y*sine-q.wind.w*cs));
    float3 pos=eye+ray*(eye.y/max(.001,-ray.y));
    float3 skyRay=ray*float3(1.613,7.463,1.353)+float3(.073*t,.0,-.043*t);
    float4 storm=billows(flow,skyRay);
    float4 haze=field(flow,skyRay*3.932+1.253*storm.gbr);
    float4 wisps=field(flow,skyRay*11.83+1.717*haze.rbg);
    float density=.614*storm.z+.261*haze.g+.156*wisps.r;
    float3 horizon=float3(.417,.564,.746);
    float3 air=mix(float3(.041,.113,.21),float3(.278,.397,.564),smoothstep(.231,.794,density));
    air=mix(horizon,air,smoothstep(-.044,.127,ray.y));
    float2 h=float2(ray.x,ray.z);
    float ridges=.049*(1.-abs(2.*fract(5.93*ray.x+.71)-1.));
    ridges+=.008*sin(68.31*h.x)+.005*sin(143.71*h.x)+.022*cos(13.93*h.x)-.033+.066*exp2(-88.*(h.x+.187)*(h.x+.187))+.013*sin(113.71*h.x)+.004*sin(373.*h.x);
    air=mix(air,float3(.099,.19,.323),.781*(1.-smoothstep(-.002,.003,ray.y-ridges)));
    float3 water=float3(pos.xz*float2(.077,.133)+t*float2(-.173,.247),.419*t);
    float4 current=billows(flow,water);
    float4 swell=field(flow,3.716*water+.71*current.gbr);
    float4 salt=field(flow,13.11*water+swell.rbg*1.682);
    float foam=1.-smoothstep(.002,.032,abs(.73*current.g+.369*swell.b+.171*salt.z-.752));
    float choppy=.687*current.x+.269*swell.y+.173*salt.x;
    float3 ocean=mix(float3(.031,.091,.201),float3(.149,.238,.343),saturate(choppy));
    ocean+=float3(.039,.086,.143)*foam*step(.514,choppy);
    ocean=mix(ocean,float3(.209,.316,.444),.51*smoothstep(97.,267.,-pos.z));
    float3 c=mix(ocean,air,smoothstep(-.003,.001,ray.y));
    float radial=length(pos.xz*.091)+1.33*(current.w-.51)+.172*(salt.z-.51);
    float tide=exp2(-.713*(radial-1.13)*(radial-1.13));
    float frostline=smoothstep(.566,.761,choppy+.127*swell.b)*tide;
    c+=float3(.246,.349,.451)*frostline*smoothstep(2524.,2533.,f);
    float4 bank=reef.read(id);
    float strobe=smoothstep(2523.,2526.,f)*(1.-smoothstep(2529.,2533.,f));
    float pulse=smoothstep(2505.,2508.,f)*(1.-smoothstep(2509.,2514.,f));
    if(strobe+pulse>.0001){
        constexpr sampler s(filter::linear,address::clamp_to_edge);
        float4 smear=0.;
        for(int i=-5;i<=5;i++){
            float k=float(i)*.2;
            float2 offset=(uv-.5)*(.13*strobe+.071*pulse)*k;
            smear+=reef.sample(s,uv+offset);
        }
        bank=mix(bank,smear/11.,.618*(strobe+pulse));
    }
    c=c*(1.-bank.a)+bank.rgb;
    c+=.063*(readCel(tint,float2(.157,.33)+.044*storm.xz,2.79)-float3(.186,.313,.47));
    float2 r=(uv-q.beak.xy)*scale;
    float dist=length(r);
    float glow=(.026+.052*(1.-q.clock.w))*(1.-.781*smoothstep(2523.,2532.,f));
    float flame=exp2(-dot(r,r)/(glow*glow));
    float spark=exp2(-dot(r,r)/(.21*glow*glow));
    c+=float3(.747,.114,.013)*flame+float3(.641,.256,.027)*spark;
    float rush=smoothstep(2523.,2531.,f);
    float sweep=length(pos.xz)-max(0.,f-2523.)*2.77;
    float wave=(1.-smoothstep(-2.,3.,sweep))*rush;
    float freeze=(1.-smoothstep(.39,.931,uv.x))*(1.-smoothstep(.67,.849,uv.y));
    float cold=smoothstep(.018,.073,c.b-c.r);
    float rise=smoothstep(.14,.379,uv.y+.017*wisps.y);
    float3 daylight=float3(.027,.16,.218)*(1.-.361*c.b);
    c+=daylight*rise*cold*wave;
    c+=float3(.013,.031,.039)*wave;
    float crest=exp2(-.02*sweep*sweep)*step(.001,rush);
    c+=float3(.131,.207,.239)*crest*rise*freeze;
    float ring=length(pos.xz)-max(0.,f-2524.)*1.97;
    float surge=exp2(-.183*ring*ring);
    c+=float3(.017,.047,.053)*surge*smoothstep(2522.,2527.,f);
    float scaleFog=1.-smoothstep(2503.,2513.,f);
    c=mix(c,float3(.213,.445,.652),scaleFog*.277);
    c=mix(c,float3(.167,.279,.451),.127);
    c+=float3(.08,.032,.009)*spark;
    float gleam=smoothstep(2489.,2501.,f)*(1.-smoothstep(2501.,2502.,f));
    c=mix(c,float3(.761,.809,.913)+.13*(density-.51),gleam);
    float zoom=smoothstep(2504.,2508.,f)*(1.-smoothstep(2508.,2513.,f));
    float2 vec=r/max(.00001,dist);
    float4 scratches=field(flow,float3(vec*36.794,.547*dist-11.34*t));
    c+=float3(.097,.119,.174)*(scratches.g-.39)*zoom;
    float spread=smoothstep(2582.,2585.,f);
    c=mix(c,float3(.153,.484,.791)+.143*(density-.5),spread*.571);
    return c;
}
