struct ShelfCues {float4 cold,hot,icePalm,hotPalm,view,camera;};
float4 shelfFace(RimePoint pt,Image drawing,Flow flow,constant ShelfCues& q){
    float3 n=pt.facet.xyz;
    float4 d=pt.drawing;
    int type=int(d.w+.5);
    float tau=q.view.y;
    if(type==5){
        // Cel diffuse with a narrow cool sky rim. Darken only the near
        // grazing angles, keeping the markings on the face unbroken.
        float3 pigment=pt.impulse.xyz;
        float3 nd=normalize(n);
        float3 view=normalize(float3(0.,q.camera.y,q.camera.z));
        float exposure=dot(nd,normalize(float3(-.714,.926,.581)));
        float fill=.581+.276*step(-.04,exposure)+.146*step(.53,exposure);
        bool fire=d.y>.5;
        float3 sky=float3(.123,.243,.399);
        float3 edge=fire?float3(.859,.217,.039):float3(.54,.919,.999);
        float3 c=pigment*fill;
        c+=sky*(1.-fill)*.669;
        float back=dot(nd,normalize(float3(fire?.318:-.318,.427,-.863)));
        c+=edge*.381*smoothstep(.58,.91,back);
        float ink=1.-smoothstep(.05,.186,abs(dot(nd,view)));
        if(d.x!=3.)c*=1.-.574*ink;
        if(d.x==3.||d.x==1.||d.x==2.)c+=edge*.384;
        return float4(c,1.);
    }
    float3 pos=pt.impulse.xyz;
    float4 ridge=billows(flow,pos*float3(.743,.642,.51));
    float4 vein=field(flow,pos*float3(2.17,1.76,2.91)+1.39*ridge.gbr);
    float4 salt=field(flow,pos*11.46+1.49*vein.rbg+.476*ridge.bgr);
    float seam=abs(fract((pos.x*.512+.74*abs(.584*pos.z+.473*pos.y-.15*pos.x)
                      +.132*ridge.x+.041*vein.b-.005*salt.y))-.5);
    float line=1.-smoothstep(.001,.012,seam);
    float crease=1.-smoothstep(.012,.035,abs(ridge.x-.446+.114*(vein.y-.5)));
    float stratum=smoothstep(.48,.509,.672*ridge.z+.328*vein.r);
    if(type==9){
        if(pos.y< -2.578)discard_fragment();
        float4 twist=field(flow,pos*float3(2.67,1.783,3.131)+
                            float3(0.,-.079*q.view.x,0.)+ridge.wyx);
        float spray=.681*twist.y+.231*vein.g+.128*salt.x;
        float facing=dot(n,normalize(float3(.361,1.,.097)));
        float foot=smoothstep(-2.62,-1.811,pos.y);
        float value=.69*spray+.201*d.x+.136*facing+.077*foot;
        float3 c=mix(float3(.016,.238,.529),float3(.381,.678,.877),smoothstep(.21,.432,value));
        c=mix(c,float3(.697,.883,.978),smoothstep(.507,.542,value));
        c+=float3(.093,.102,.132)*smoothstep(.679,.733,value);
        c*=.71+.29*foot;
        return float4(c,1.);
    }
    if(type==8){
        float phase=q.view.x/60.;
        float melt=smoothstep(34.,129.,q.view.x);
        float brittle=pos.x+.067*pos.z-.145*pos.y+.423*ridge.y+.179*vein.b;
        // The fissure starts in the lower-right corner. Shade the
        // unbroken cap independently until the dark shelf shows through.
        float depth=q.view.z-dot(pos.yz,q.camera.yz);
        float2 screen=float2((pos.x-q.view.w)/q.camera.w,
                             pos.z*q.camera.y-pos.y*q.camera.z)*q.camera.x/max(.001,depth)+.5;
        float front=screen.x+.216*screen.y+.167*(ridge.b-.52)+.071*(vein.b-.5);
        float lip=1.322-.604*pow(melt,.679);
        float opens=1.-smoothstep(lip-.016,lip+.01,front);
        float water=1.-smoothstep(-.42,.21,n.y);
        float3 ledge=mix(float3(.012,.262,.751),float3(.268,.764,1.),
                         smoothstep(.33,.667,ridge.g+.193*vein.w));
        ledge+=float3(.114,.158,.139)*line+.17*crease*salt.x;
        ledge*=1.-.382*water;
        float lake=smoothstep(3.61,5.432,brittle-.736*ridge.w-.36*vein.z);
        if(opens>.998){
            if(lake>.521)discard_fragment();
            return float4(ledge,1.);
        }
        float4 crust=billows(flow,pos*float3(2.47,1.6,4.13)+float3(.127,.61,.056)*phase);
        float4 cinder=field(flow,pos*float3(5.99,4.,17.5)+2.46*crust.zyx);
        float slab=abs(fract(pos.z*1.12-.29*abs(pos.x+.531*pos.z)+.287*ridge.w+.274*crust.r+.099*cinder.w)-.5);
        float fissure=1.-smoothstep(.003,.062,slab);
        float dross=smoothstep(.343,.571,crust.r-.27*vein.g+.071*salt.y);
        float slag=.27*salt.x+.58*crust.b+.25*vein.y;
        float intensity=1.067*dross*fissure+.416*crease*slag+.077*line;
        float3 rock=mix(float3(.047,.056,.115),float3(.214,.172,.216),smoothstep(.42,.77,slag));
        rock+=float3(.043,.022,.014)*stratum;
        rock+=float3(.75,.046,.006)*intensity;
        rock=mix(rock,burn(.29+.421*intensity+.13*cinder.y),smoothstep(.451,.965,intensity));
        return float4(mix(rock,ledge,opens),1.);
    }
    if(pos.y< -2.578)discard_fragment();
    float3 l=normalize(float3(-.37,.781,-.16));
    float light=saturate(.43+.566*dot(n,l)+.127*(ridge.g-.5));
    // Small paint samples from the clear corner of Art29b tint the
    // facets. They follow metric space across the entire camera move.
    float2 tap=float2(.083,.173)+.075*sin(pos.xz*float2(3.38,4.22)+ridge.zy);
    float3 wash=readCel(drawing,tap,2.17);
    float v=dot(wash,float3(.14,.673,.187));
    float3 c;
    if(type==6){
        float level=light*.26+.36*ridge.b+.13*d.x+.131*stratum+.116*vein.w;
        c=mix(float3(.006,.484,.943),float3(.346,.878,1.),saturate(level));
        c+=float3(.019,.113,.122)*(v-.5);
        c+=float3(.24,.267,.33)*line*(.32+.68*vein.r);
        c+=float3(.164,.154,.239)*crease*smoothstep(.382,.62,salt.z);
        c-=float3(.039,.091,.047)*smoothstep(.365,.49,vein.z+.079*salt.x-.27*ridge.x);
        float lens=smoothstep(.16,.94,abs(n.x)+abs(n.z));
        c*=1.-lens*.23;
        c+=float3(.049,.079,.094)*smoothstep(.42,.81,ridge.y);
    }else{
        float4 growth=field(flow,pos*float3(2.82,.546,1.92)+ridge.gbr);
        float k=.25*light+.392*ridge.g+.229*growth.r+.154*stratum;
        c=mix(float3(.009,.139,.439),float3(.153,.748,1.),k);
        float slice=smoothstep(.497,.521,.14*vein.x+.677*growth.b+.163*salt.y);
        c+=float3(.161,.157,.189)*slice;
        c=mix(c,float3(.741,.941,.996),.413*line+.11*crease);
        c+=float3(.106,.204,.233)*smoothstep(-.49,.099,pos.y+.08*(ridge.g-.5));
        c*=.632+.368*smoothstep(-2.,-.01,pos.y);
    }
    float3 rim=mix(float3(.017,.514,.841),float3(.196,.718,.941),saturate(n.y));
    c=mix(c,rim,smoothstep(.27,.936,tau)*.335);
    return float4(c,1.);
}

// Reconstruct the sea-plane intersection from the same virtual camera as
// the opaque pass and let a vertical surge kick through the central chasm.
float3 brokenShelf(Image layer,uint2 id,float2 uv,float frame,Flow flow,constant ShelfCues& q){
    float x=uv.x,y=uv.y;
    float tick=q.view.x;
    float f=frame-3066.;
    float s=q.camera.y,h=q.camera.z;
    float focal=q.camera.x;
    float aspect=q.camera.w;
    float shift=q.view.w;
    float distance=q.view.z;
    float v=(y-.5)/focal;
    float depth=(distance*s+2.578)/(s+h*v);
    float2 p=float2(shift+(x-.5)*aspect*depth/focal,distance*h-depth*(h-s*v));
    float time=.0067*f+.01*tick;
    float3 water=float3(p*float2(.718,.532)-float2(1.026,1.617)*time,time*.819);
    float4 sea=billows(flow,water);
    float4 crest=field(flow,water*3.717+1.214*sea.bgr);
    float4 froth=field(flow,water*13.61+1.888*crest.xyz);
    float flowLine=abs(.54*sea.z+.48*crest.r+.093*froth.x-.624);
    float shine=1.-smoothstep(.002,.042,flowLine);
    float swell=.591*sea.y+.263*crest.x+.089*froth.r+.158*shine;
    float3 ocean=mix(float3(.012,.081,.229),float3(.057,.399,.671),saturate(swell));
    ocean=mix(ocean,float3(.697,.912,1.),smoothstep(.574,.803,swell)*.686);
    float high=1.-smoothstep(.261,.834,q.view.y);
    float3 bright=mix(float3(.012,.27,.656),float3(.237,.802,.953),
                      smoothstep(.217,.554,swell));
    bright+=float3(.143,.173,.189)*smoothstep(.57,.728,swell);
    ocean=mix(ocean,bright,high);
    float4 cell=layer.read(id);
    float3 c=cell.rgb+(1.-cell.a)*ocean;
    // Broken water rings on the true sea plane, around the jet bases.
    float2 channel=p-float2(.08,-.86);
    float inner=0.;
    for(int i=0;i<4;i++){
        float age=(tick-79.-14.3*float(i))/60.;
        float2 r=channel-float2(.67,-2.83)*(1.-float(i)/3.);
        float orbital=length(r*float2(.976,.79))-.48-1.57*age-.332*(crest.x-.5);
        inner=max(inner,smoothstep(.031,.217,age)*(1.-smoothstep(.01,.33,abs(orbital))));
    }
    c=mix(c,float3(.589,.837,.968),inner*(.31+.63*froth.y)*(1.-cell.a));
    float cold=smoothstep(65.,99.,tick);
    float hot=smoothstep(74.,140.,tick);
    float2 ground=uv-q.cold.xy;
    float g=length(ground*float2(1.336,5.7));
    float shade=exp2(-47.*g*g)*cold;
    c*=1.-.327*shade;
    float r=length((uv-q.hot.xy)*float2(1.52,5.61));
    c*=1.-.38*hot*exp2(-143.*r*r);
    float k=.112*(crest.z-.51)+.043*(froth.z-.513);
    float white=sea.x;
    float2 flame=(uv-q.hotPalm.xy)*float2(1.76,1.);
    float2 glow=(uv-q.icePalm.xy)*float2(1.76,1.);
    float heat=.476+.34*hot+.15*sin(time*6.44);
    float power=1.-smoothstep(.006,.066,length(glow)+.271*k);
    c+=float3(.04,.497,.831)*exp2(-23.*length(glow));
    c+=power*float3(.569,.873,1.)*(.36+.386*white);
    c=furnace(c,-flame,q.hotPalm.z*.266,.029,time*1.44,heat,flow);
    c+=float3(.482,.076,.027)*exp2(-19.*length(flame));
    if(tick>139.){
        float thrust=smoothstep(139.,171.,tick);
        float dir=glow.y-.386*glow.x;
        float width=.01+.027*(1.-thrust);
        float fan=1.-smoothstep(width+.076*k,width+.027+.076*k,abs(dir));
        float lead=smoothstep(-.047,.007,glow.x)*(1.-smoothstep(.063*thrust,.429*thrust+.001,glow.x));
        c=mix(c,float3(.811,.988,1.),fan*lead*thrust);
        c+=float3(.018,.136,.209)*exp2(-31.*abs(dir))*lead*thrust;
    }
    return c;
}
