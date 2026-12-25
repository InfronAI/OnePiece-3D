// Two light sources cross the breaking water. Thin crests pick up the
// blue sky and the warm underside of the lower jaw. The sea surface and
// the large sheets of spray have independent normals and depths.
float4 skimmingFace(RimePoint pt,Flow flow){
    float3 p=pt.impulse.xyz;
    float t=(pt.facet.w-3582.)/60.;
    int mat=int(pt.drawing.x+.5);
    float3 n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    if(pt.drawing.y<15.5){
        float3 u=p*float3(1.913,2.72,1.816)+t*float3(2.964,-.716,.513);
        float4 core=billows(flow,u);
        float4 veins=field(flow,u*3.476+1.283*core.gbr);
        float4 chips=field(flow,u*11.71+veins.brg);
        float light=dot(n,normalize(float3(-.461,.623,.582)));
        float q=.326+.157*light+.832*(core.z-.518)+.582*(veins.b-.48)+.157*(chips.x-.42);
        float melt=1.-smoothstep(.01,.064,abs(.75*core.x+.221*veins.g-.637+.064*chips.b));
        float3 c=mix(float3(.067,.011,.061),float3(.973,.022,.019),smoothstep(.133,.516,q));
        c=mix(c,float3(1.,.487,.054),smoothstep(.507,.798,q));
        c+=float3(.789,.274,.009)*melt;
        if(mat==17||mat==9)c=mix(float3(.648,.018,.027),float3(1.,.293,.009),veins.x+.318*melt);
        if(mat==3)c=float3(1.,.837,.127);
        if(mat==14)c=float3(.027,.009,.031);
        c*=1.-.437*(1.-smoothstep(.013,.187,abs(pt.drawing.z)));
        return float4(c,1.);
    }
    float3 u=p*float3(1.91,2.763,2.646)+float3(t*1.866,t*3.121,-1.719*t);
    float4 surf=billows(flow,u);
    float4 crest=field(flow,u*3.291+surf.gbr*1.721);
    float4 dust=field(flow,u*11.37+crest.rbg);
    float a=.233*surf.b+.454*surf.g+.313*crest.z+.106*(dust.g-.51);
    float dye=dot(n,normalize(float3(-.372,.736,.461)));
    float high=smoothstep(.06,1.137,p.y+.319*surf.x);
    float3 sea=mix(float3(.027,.101,.236),float3(.083,.347,.609),
                   saturate(.314+.412*dye+(a-.431)*1.091));
    sea+=float3(.112,.263,.193)*high;
    float3 foam=mix(float3(.297,.613,.873),float3(.837,.943,1.),saturate(.281+.316*dye+.43*a));
    float haze=.513*crest.r+.317*dust.z+.17*surf.x;
    float thin=smoothstep(.682,2.63,p.y);
    if(mat==21&&haze<.242+.149*thin)discard_fragment();
    if(mat==19&&haze<.263+.117*thin)discard_fragment();
    float white=smoothstep(.534,.643,a+.114*dye+.148*high-.071);
    white=saturate(white+.294*smoothstep(.379,.561,a)*high);
    float reflected=1.-smoothstep(.013,.221,abs(pt.drawing.z));
    float3 c=mix(sea,foam,mat==21?.641+.241*dust.w:white);
    if(mat==8)c=mix(foam,float3(.826,.883,.964),.47);
    c+=float3(.141,.203,.191)*reflected*.78;
    float light=smoothstep(3596.,3622.,pt.facet.w);
    float hotspot=exp2(-.293*dot(p.xy-float2(1.417,1.43),p.xy-float2(1.417,1.43)));
    c=mix(c,float3(.971,.726,.693),.313*light*hotspot);
    return float4(c,1.);
}
float3 skimming(Image plate,Image layer,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,burst=q.clock.z,rise=q.clock.w;
    float heat=q.wind.y,wing=q.wind.z;
    float2 scale=float2(1.76111,1.),p=(uv-.5)*scale;
    float cs=cos(q.wind.x),sn=sin(q.wind.x),t=(f-3582.)/60.;
    float2 space=float2(p.x*cs+p.y*sn,p.y*cs-p.x*sn);
    float3 skyPos=float3(space*float2(3.462,6.637)+float2(t*1.027,-.468*t),t*.72);
    float4 sky=billows(flow,skyPos);
    float4 detail=field(flow,skyPos*2.746+1.321*sky.rgb);
    float4 grain=field(flow,skyPos*11.757+detail.bgr);
    float density=.649*sky.y+.236*detail.w+.119*grain.z;
    float3 air=mix(float3(.071,.149,.277),float3(.397,.527,.687),smoothstep(.25,.824,density));
    air+=.076*(readCel(plate,float2(.912,.131)+.024*sky.rg,2.7)-float3(.32,.439,.657));
    float4 value=layer.read(id);
    float plumage=1.-smoothstep(.019,.137,abs(value.a-.713));
    value.a=mix(value.a,1.,plumage);
    value.rgb*=1.-plumage*float3(.101,.189,.121)*(1.-rise);
    float2 hot=(uv-q.hand.xy)*scale;
    float2 frost=(uv-q.beak.xy)*scale;
    float fall=.86*envelope(f,3582.82,.445)+.976*envelope(f,3585.13,.534);
    float pull=envelope(f,3589.64,.891);
    float pass=.471*envelope(f,3594.13,1.167)+.41*envelope(f,3608.18,.961);
    if(fall+pull+pass>.024){
        float2 v=float2(.031,-.079)*fall+float2(.032,-.043)*pull+float2(.068,.019)*pass;
        float4 sum=0.;
        for(int i=-7;i<=7;i++)sum+=layer.sample(linearSampler,uv+float(i)*v/7.);
        value=mix(value,sum/15.,saturate(fall+pull+pass));
    }
    float3 c=value.rgb+air*(1.-value.a);
    c-=float3(.051,.061,.053)*(1.-rise)*saturate(value.b-value.r);
    float3 gas=float3(space*float2(8.37,11.761)+float2(-.936*t,2.19*t),t*2.041);
    float4 cloud=billows(flow,gas);
    float4 vapour=field(flow,gas*3.678+1.12*cloud.brg);
    float spray=smoothstep(.117,.71,uv.y-.317*cloud.b+.163*vapour.y);
    float fog=smoothstep(.403,.683,.57*cloud.z+.253*cloud.x+.237*vapour.x);
    c=mix(c,float3(.617,.824,.956),spray*fog*(.156+.228*burst));
    float cold=exp2(-4.68*dot(frost,frost));
    float warmth=exp2(-6.631*dot(hot,hot));
    c+=float3(.026,.167,.273)*cold*(1.-.81*heat);
    c+=float3(.235,.036,.011)*warmth*(.417+.516*rise);
    float arc=abs(frost.y-.552*frost.x+.087*(vapour.z-.395));
    float rim=smoothstep(-.18,.022,frost.x)*(1.-smoothstep(.031,.233,arc));
    c=mix(c,float3(1.,.374,.121),wing*.581*rim);
    c+=float3(.222,.121,.029)*wing*rim;
    float film=smoothstep(.593,.763,.741*cloud.y+.303*vapour.z);
    float curl=exp2(-13.17*(uv.y-.69)*(uv.y-.69));
    c=mix(c,float3(.672,.811,.96),film*curl*burst*.396);
    float reflection=exp2(-1.931*dot(frost*float2(1.,1.61),frost*float2(1.,1.61)));
    float tint=smoothstep(.157,.473,c.b-c.r);
    c=mix(c,float3(.064,.211,.437)+c*.477,rise*reflection*tint*.644);
    c*=1.-float3(.051,.081,.077)*rise;
    float skyBlue=smoothstep(.15,.61,c.b-c.r);
    c+=float3(.019,.039,.062)*skyBlue;
    float cone=smoothstep(.291,.677,-space.x);
    c+=float3(.067,.103,.107)*cone*fog*rise;
    float streak=abs(frost.y-.24*frost.x-.105*(cloud.r-.53));
    float warmth2=exp2(-9.641*dot(hot,hot));
    float flare=(1.-smoothstep(.006,.052,streak))*wing*warmth2;
    c+=float3(.684,.427,.129)*flare;
    float scorch=smoothstep(3611.,3627.,f)*plumage;
    float2 leading=hot-float2(.013,.24);
    float flame=1.-smoothstep(.11,.54,length(leading*float2(1.41,.87))+.153*(vapour.y-.47));
    float heatline=smoothstep(.341,.611,.237*vapour.z+.511*cloud.r+.297*value.y);
    float featherTone=saturate(.74*value.r+.541*value.g-.157);
    float fibre=.16*heatline+.625*featherTone+.117*vapour.g;
    float warmEdge=smoothstep(.13,.907,.61*heatline+.79*featherTone-.237);
    float3 orange=burn(fibre)*float3(.96,.713,.693);
    c=mix(c,orange,scorch*flame*(.293+.541*warmEdge));
    c+=float3(.319,.151,.013)*scorch*flame*featherTone;
    float mist=exp2(-8.89*dot(hot,hot));
    c+=float3(.346,.087,.013)*mist*burst;
    c*=1.-.106*dot(p,p);
    return c;
}
