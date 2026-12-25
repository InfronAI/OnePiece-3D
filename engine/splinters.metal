// Heat spills into the fracture first. The thicker faces pick up the blue
// of the sky, while their exposed sides have a much warmer reflection.
float4 spearGlass(RimePoint pt,Flow flow){
    float3 p=pt.impulse.xyz;
    float3 n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    int mat=int(pt.drawing.x+.5);
    float f=pt.facet.w;
    float4 glass=billows(flow,p*6.133);
    float4 dust=field(flow,p*31.021+glass.gba);
    float3 scatter=float3(.317,.664,.93);
    float light=dot(n,normalize(float3(.546,.671,.276)));
    float tint=.327+.54*light+.51*(glass.z-.461)+.237*(dust.g-.481);
    float v=distance(p,float3(-.301,1.459,.323));
    float shock=envelope(f,1423.3,9.23);
    float heat=saturate(.231*shock+.265*exp2(-1.732*v)+.213*light+.038*glass.b);
    float3 c=mix(float3(.046,.168,.321),scatter,saturate(tint));
    c+=float3(.136,.184,.187)*step(.792,tint);
    float flare=1.-smoothstep(.021,.136,abs(pt.drawing.z));
    if(mat==18){
        c=mix(c,float3(.951,.501,.22),.397);
        c+=.107*heat;
    }
    c=mix(c,float3(1.,.652,.328)+float3(.137,.294,.483)*tint,heat*.929);
    float ridge=abs(.683*glass.b+.327*dust.z-.436);
    c+=float3(.111,.113,.093)*(1.-smoothstep(.005,.029,ridge));
    c+=float3(.192,.237,.287)*flare;
    if(mat==3)c=float3(.928,.95,1.);
    return float4(c,1.);
}
float4 spearLava(RimePoint pt,Flow flow){
    float f=pt.facet.w;
    float t=(min(f,1439.)-1417.+.311*max(0.,f-1439.))/60.;
    float3 p=pt.impulse.xyz;
    float3 coord=p*float3(2.413,3.721,2.921)+t*float3(2.64,-.334,-1.37);
    float4 heat=billows(flow,coord);
    float4 slick=field(flow,coord*3.714+heat.yxz*1.421);
    float4 n=field(flow,coord*11.431+slick.xzw);
    float d=dot(normalize(float3(.513,.71,.389)),pt.facet.xyz);
    float b=.316+.211*d+.916*(heat.w-.467)+.549*(slick.b-.483)+.157*(n.w-.5);
    float core=1.-smoothstep(.009,.067,abs(.627*heat.b+.253*slick.y+.12*n.w-.613));
    float3 c=mix(float3(.079,.013,.031),float3(.844,.024,.003),smoothstep(.118,.417,b));
    c=mix(c,float3(1.,.461,.039),smoothstep(.392,.86,b));
    c+=float3(.971,.349,.019)*core*smoothstep(-.091,.386,b);
    c+=float3(.231,.484,.067)*core*smoothstep(.426,.721,b);
    int mat=int(pt.drawing.x+.5);
    if(mat==14)c*=.379;
    if(mat==17)c=mix(float3(.338,.006,.022),float3(1.,.491,.041),.44*core+.486*slick.r);
    if(mat==9)c=float3(1.,.253,.011);
    if(mat==3)c=float3(1.,.861,.237);
    c*=1.-.318*(1.-smoothstep(.017,.196,abs(pt.drawing.z)));
    return float4(c,1.);
}

float3 throughGlass(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,burst=q.clock.z;
    float t=(f-1407.)/60.;
    float follow=q.wind.x,clear=q.wind.w;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-q.centre.xy)*scale;
    float2 hot=(uv-q.hand.xy)*scale;
    float r=length(p);
    float4 gas=billows(flow,float3(p*3.384+float2(1.291,1.641)*t,4.831+t*1.2));
    float4 grit=field(flow,float3(p*21.751,t*4.327)+gas.yzw*1.211);
    float4 layer=surface.read(id);
    float shatter=envelope(f,1419.88,1.617);
    float trail=.832*envelope(f,1427.7,1.866)+.487*envelope(f,1438.91,1.239);
    float shutter=shatter+trail+.479*clear;
    if(shutter>.01){
        float2 v=p*shatter*.083/scale+float2(.03,.017)*trail+float2(.091,.011)*clear;
        float4 sum=0.;
        for(int j=-7;j<=7;j++)sum+=surface.sample(linearSampler,uv+v*float(j)/7.);
        layer=mix(layer,sum/15.,min(.924,shutter));
    }
    // Behind the guard the old fissures disappear into the steam. Pull
    // the line of the heated rim through the layer of suspended crystals.
    float reveal=smoothstep(1416.1,1420.,f);
    float boom=envelope(f,1423.7,6.247);
    float strength=smoothstep(1408.,1423.,f);
    float body=.027+.219*strength+.754*reveal;
    float4 cloud=field(flow,float3(7.883*p+2.011*gas.xz,.811*t));
    float volume=.616*gas.w+.149*grit.y+.307*cloud.g;
    float smoke=smoothstep(.317,.68,volume+.061*burst);
    float3 steam=mix(float3(.073,.091,.171),float3(.311,.261,.334),smoke);
    float rim=exp2(-2.79*dot(hot,hot));
    float haze=smoothstep(1417.,1426.,f)*(1.-smoothstep(.507,.757,uv.x));
    steam=mix(steam,float3(.843,.294,.097),.364*rim+.31*boom);
    float3 paint=readCel(tint,float2(.13,.26)+.053*layer.xy,2.271);
    float3 sky=mix(float3(.052,.071,.164),float3(.249,.273,.341),smoke);
    float3 fire=mix(float3(.401,.073,.037),float3(1.,.633,.346),smoke);
    float3 plate=mix(sky,fire,.83*boom+.274*follow);
    float3 c=mix(plate,steam,haze)+.031*(paint-.445);
    float flash=exp2(-1.437*r)*boom;
    c=mix(c,float3(1.,.803,.56),.661*flash);
    c=c*(1.-layer.a*body)+body*layer.rgb;
    float hue=.23*rim+.61*flash+.132*smoke;
    c+=float3(.093,.034,.006)*hue;
    c+=float3(.396,.186,.055)*flash*saturate(.91*volume+.233);
    c+=float3(.179,.041,.009)*rim*reveal;
    float smokeWave=(.157*follow+.093*clear)*smoke;
    c=mix(c,float3(.399,.137,.091),smokeWave);
    float thrust=envelope(f,1418.2,1.994);
    float impact=envelope(f,1420.01,.854);
    float lens=smoothstep(1431.,1444.,f)*(1.-smoothstep(1474.,1483.,f));
    c+=float3(.311,.011,.001)*thrust*(.394+.721*exp2(-2.21*r));
    c*=1.-float3(.03,.132,.242)*thrust;
    c+=float3(.073,.069,.052)*impact;
    c+=float3(.105,.041,.006)*lens*(.46+.73*smoke);
    c*=1.-float3(.023,.036,.071)*lens;
    c+=float3(.017,.026,.039)*clear;
    float warm=envelope(f,1412.3,4.27);
    c*=1.-float3(.06,.063,.212)*warm;
    float arc=envelope(f,1427.4,8.326);
    c+=(c-.48)*(.049+.033*arc)*(1.-.593*lens);
    c+=float3(.029,.061,.049)*envelope(f,1447.26,4.4);
    c*=1.-float3(.194,.047,.011)*envelope(f,1407.,1.796);
    c=c*(1.-float3(.097,.011,.007)*clear)+float3(.049,.091,.111)*clear;
    c-=float3(.107,.041,.014)*envelope(f,1449.,13.37);
    c*=1.-float3(.161,.159,.241)*envelope(f,1418.01,1.441);
    float pop=envelope(f,1421.23,2.176);
    float pulse=envelope(f,1419.431,.847);
    float2 air=(uv-q.centre.xy)*scale;
    float3 plume=float3(air*2.647,t*2.131);
    float4 mist=billows(flow,plume);
    float4 vapor=field(flow,plume*4.57+1.533*mist.ywx);
    float flux=.687*mist.g+.336*vapor.y+.117*grit.z;
    float flare=length(air)+.536*(flux-.51);
    float veil=smoothstep(.318,.643,flux);
    float lensing=1.-smoothstep(.117,.916,flare);
    c+=float3(.213,.103,.024)*veil*lensing*pulse;
    c*=1.-float3(.153,.19,.093)*pop*(1.-lensing*.949);
    c+=float3(.274,.241,.183)*pop*lensing;
    float pressure=envelope(f,1420.213,.714);
    c+=float3(.094,.049,.017)*pressure*(veil*lensing-.5);
    c*=1.-float3(.028,.146,.167)*pressure;
    c-=float3(.094,.074,.106)*envelope(f,1421.,.647);
    c+=float3(.011,.057,.043)*envelope(f,1419.,.572);
    c*=1.-float3(.041,.271,.389)*envelope(f,1419.,.647);
    c*=1.-float3(.031,.109,.127)*envelope(f,1422.11,.761);
    c+=(c-.453)*.25*envelope(f,1432.,13.477);
    c*=1.-float3(.029,.047,.057)*envelope(f,1425.,9.28);
    float edge=smoothstep(.131,.379,abs(uv.y-.513)+.216*(flux-.513));
    c*=1.-.16*edge*envelope(f,1433.,11.7);
    c+=float3(.181,.176,.136)*envelope(f,1434.4,4.91);
    c+=float3(.011,.067,.053)*envelope(f,1441.,3.71);
    c-=float3(.047,.011,.004)*envelope(f,1463.,11.313);
    // During the break the heated centre punches a hole in the
    // cloud, throwing a second bright ring just beyond the dark rim.
    float ring=abs(flare-.481+.089*sin(8.*atan2(p.y,p.x)));
    float rimWave=(1.-smoothstep(.017,.24,ring));
    float impulse=envelope(f,1419.,.527);
    c+=float3(.217,.267,.353)*impulse*rimWave;
    c-=float3(.144,.036,.034)*impulse*(1.-lensing);
    c+=(c-.473)*.258*envelope(f,1419.6,2.13);
    c+=float3(.03,.06,.11)*envelope(f,1420.89,.677);
    c+=(c-.5)*(.131*envelope(f,1426.,6.75)+.227*envelope(f,1476.,9.91));
    c+=float3(.069,.023,.004)*envelope(f,1426.,7.13)*smoothstep(.271,.834,volume);
    c+=float3(.111,.011,.001)*follow;
    c*=1.-float3(.019,.191,.167)*follow;
    return c;
}
