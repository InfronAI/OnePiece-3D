// The same volcanic material is seen wet on the glove and cold under
// the boots. Warmer veins advance along the stone as the glove turns.
float4 lavaShell(RimePoint pt,Flow flow){
    float f=pt.facet.w;
    float3 p=pt.impulse.xyz;
    int mat=int(pt.drawing.x+.5);
    float3 n=pt.facet.xyz;
    if(pt.drawing.y>11.5){
        float4 a=billows(flow,p*4.63);
        float4 b=field(flow,p*12.02+1.411*a.xzy);
        float4 grain=field(flow,p*54.13+b.zxy);
        float val=.095*n.y+.057*n.z+.034+(a.y-.5)*.097+(b.r-.5)*.073;
        float3 c=float3(.091,.064,.088)+val+.045*grain.r;
        float seam=abs(fract(.474*p.z+.374*p.x+.225*a.y+.069*b.w)-.5);
        c+=float3(.573,.089,.023)*(1.-smoothstep(.001,.013,seam))*smoothstep(2381.,2390.,f);
        if(mat==14)c*=.504;
        float length=distance(p.xz,float2(.53,.077));
        c*=1.-.566*exp2(-5.11*length*length);
        return float4(c,1.);
    }
    float t=(f-2383.)/60.;
    float3 seed=p*float3(2.331,3.117,3.562)+float3(3.91,-.81,.64)*t;
    float4 a=billows(flow,seed);
    float4 b=field(flow,seed*4.113+a.ywx*1.32);
    float4 detail=field(flow,seed*12.63+b.zyw);
    float lambert=dot(n,normalize(float3(.411,.781,.312)));
    float ridge=abs(.761*a.z+.281*b.r-.509);
    float hot=1.-smoothstep(.001,.041,ridge+.023*(detail.x-.5));
    float value=.303+.233*lambert+1.671*(a.r-.487)+.527*(b.z-.491)+.109*(detail.w-.5);
    float3 c=mix(float3(.038,.006,.043),float3(.854,.009,.024),smoothstep(.213,.389,value));
    c=mix(c,float3(1.,.359,.044),smoothstep(.444,.911,value));
    c+=float3(.889,.361,.037)*hot*smoothstep(.15,.471,value);
    float line=1.-smoothstep(.005,.058,abs(.317*a.x+.783*b.y-.672));
    c+=float3(.767,.641,.094)*line*smoothstep(.395,.856,value);
    // Shallow lava shines yellow through the drifting crust.
    c+=float3(.491,.468,.049)*smoothstep(.671,.914,value);
    c+=float3(.11,.059,.08)*(detail.rgb-.5);
    if(mat==9)c=float3(1.,.484,.039);
    if(mat==14)c*=.31;
    if(mat==17)c=mix(float3(.372,.009,.027),float3(1.,.293,.023),smoothstep(.246,.547,value));
    if(mat==3)c=float3(1.,.711,.079);
#ifdef PERFORMANCE_PASS
    // Preserve the knuckle planes in a hot close-up. An occluding finger
    // has a basalt rim and a thinner, bright inner rim.
    float facing=abs(pt.drawing.z);
    if(mat!=17&&mat!=3&&mat!=9){
        float edge=smoothstep(.096,.171,facing)*(1.-smoothstep(.17,.296,facing));
        c+=float3(.227,.143,.037)*edge*(.54+.58*detail.z);
        c=mix(float3(.061,.009,.027),c,.389+.611*smoothstep(.005,.145,facing));
        c*=.75+.25*smoothstep(-.666,.177,lambert);
    }
#endif
    c*=1.-.422*(1.-smoothstep(.003,.161,abs(pt.drawing.z)));
    return float4(c,1.);
}
float3 powerDelivery(Image plate,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,heat=q.clock.y,aim=q.clock.z,thrust=q.clock.w;
    float t=(f-2372.)/60.;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float cs=cos(q.wind.z),sn=sin(q.wind.z);
    float2 view=float2(p.x*cs+p.y*sn,p.y*cs-p.x*sn);
    float3 pos=float3(view*float2(2.17,4.991)+q.wind.xy*float2(2.911,-1.491),.491*t+2.31);
    float4 sky=billows(flow,pos);
    float4 cloud=field(flow,pos*3.316+1.437*sky.rgb);
    float4 grain=field(flow,pos*14.667+1.517*cloud.xyz);
    float3 tint=readCel(plate,float2(.334,.061)+.041*sin(2.61*pos.xy),2.167);
    float density=.581*sky.g+.396*cloud.x+.071*grain.x;
    float3 air=mix(float3(.147,.232,.41),float3(.418,.62,.816),smoothstep(.21,.81,density));
    air+=.083*(tint-float3(.357,.461,.671));
    float4 layer=surface.read(id);
    // The vertical shutter follows the landing, then follows the arm.
    float land=envelope(f,2377.17,1.403)+.684*envelope(f,2384.89,1.791);
    float draw=.401*envelope(f,2394.26,.714)+.711*envelope(f,2401.75,1.731)
              +.998*envelope(f,2408.58,1.484)+.481*envelope(f,2414.52,1.233);
    float pass=envelope(f,2417.,1.423)+.641*envelope(f,2422.34,.852)
               +.883*envelope(f,2427.53,.843)+.382*envelope(f,2440.,1.37)+.419*envelope(f,2434.21,1.73);
    float stop=envelope(f,2447.,.524);
    float weight=land+draw+pass+.994*stop;
    float2 hot=(uv-q.centre.xy)*scale;
    float2 ice=(uv-q.beak.xy)*scale;
    if(weight>.01){
        float2 v=float2(-.013,.068)*land+float2(.046,-.114)*draw+
                 float2(.061,.018)*pass+float2(.128,.01)*stop;
        v+=float2(.034,.022)*p*pass;
#ifdef PERFORMANCE_PASS
        // The pan streaks the background, while the near knuckles and
        // the other fighter's face remain readable on consecutive frames.
        float detail=max(exp2(-5.04*dot(hot,hot)),exp2(-8.83*dot(ice,ice)));
        v*=.592-.419*detail;
        weight*=.567-.173*detail;
#endif
        float4 sum=0.;
        for(int i=-9;i<=9;i++){
            float k=float(i)/9.;
            sum+=surface.sample(linearSampler,uv+k*v);
        }
        layer=mix(layer,sum/19.,min(.969,weight*1.14));
    }
    float3 c=layer.rgb+air*(1.-layer.a);
    float daylight=1.-smoothstep(2381.,2392.,f);
    c+=float3(.041,.103,.113)*daylight*(1.-layer.a)*smoothstep(.17,.673,uv.y);
    float coal=smoothstep(.497,.816,c.r-.461*c.g);
    c+=float3(.183,.021,.011)*coal;
    c-=float3(.041,.037,.016)*smoothstep(.071,.529,heat)*(1.-coal);
    float iceRim=1.-smoothstep(.026,.229,uv.x-.27);
    float gale=(1.-smoothstep(2397.,2409.,f))*iceRim;
    c+=float3(.006,.061,.089)*gale*smoothstep(.41,.711,c.b);
    float4 vol=billows(flow,float3(view*float2(8.881,4.661)+float2(-t*4.33,t*1.693),t*2.437));
    float4 grit=field(flow,float3(view*17.141+1.637*vol.xy,t*1.621));
    float ash=1.-smoothstep(.426,.764,1.-uv.y+.247*vol.w+.319*grit.b);
    float blow=smoothstep(2380.,2385.,f)*(1.-smoothstep(2394.,2416.,f));
    c=mix(c,float3(.368,.31,.381)+.271*vol.y,ash*blow*.38);
    float radius=.103+.213*heat+.393*aim-.077*thrust;
    float power=exp2(-1.77*dot(hot,hot)/(radius*radius))*heat;
    c+=float3(.169,.023,.013)*power*(1.-aim*.856);
    c+=float3(.117,.301,.391)*exp2(-32.8*dot(ice,ice))*thrust;
    float warm=smoothstep(2391.,2417.,f);
    float turbulence=smoothstep(.199,.719,.523*vol.g+.471*grit.x);
    float halo=exp2(-1.13*dot(hot,hot));
    c=mix(c,float3(.956,.101,.036),.12*warm*halo*turbulence);
    float spray=envelope(f,2411.,6.317);
    float slant=.513*vol.x+.487*grit.w+.397*uv.x;
    float cloudlet=smoothstep(.187,.884,slant);
    float arc=exp2(-2.657*hot.y*hot.y*(hot.x+1.819)*(hot.x+1.819));
    float ashFall=smoothstep(.09,.302,uv.y-.251+.28*vol.y-.07*grit.x);
    c=mix(c,float3(.126,.031,.063)+.138*vol.y,ashFall*spray*.389);
    c+=float3(.074,.014,.013)*warm*halo;
    c+=float3(.177,.021,.008)*spray*cloudlet*arc;
    float flare=smoothstep(2404.,2411.,f)*(1.-smoothstep(2414.,2422.,f));
    float burst=envelope(f,2429.4,1.81);
    float2 nose=(uv-q.centre.xy)*scale;
    float torch=exp2(-2.317*dot(nose,nose));
    c+=float3(.091,.016,.006)*flare*(.517+torch*.883);
    c+=float3(.135,.105,.073)*burst*torch;
    // The key sweeps forward along the basalt. Keep hot seams bright
    // against the shaded shoulder and the back of the fist.
    float furnace=smoothstep(2386.,2402.,f)*(1.-smoothstep(2441.,2447.,f));
    float edge=exp2(-3.622*dot(hot,hot));
    float shroud=smoothstep(.509,.721,c.r-.303*c.b);
    c+=float3(.136,.057,.048)*(1.-shroud)*edge*furnace;
    c=(c-.366)*(1.+.159*furnace+.071*envelope(f,2410.,4.36)+.064*blow-.147*smoothstep(2430.,2440.,f))+.366;
    c*=1.-float3(.04,.035,.071)*aim;
    // Flare in the wake as the shutter grazes the edge of the glove.
    float flash=envelope(f,2427.47,3.017);
    c+=float3(.183,.011,.004)*flash*(.518+.975*edge)*(.482+turbulence);
    c*=mix(float3(1.),float3(.521,.642,.961),.85*stop);
    c*=1.-.117*dot(p,p);
    return c;
}
