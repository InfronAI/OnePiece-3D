// Echo the red enamel on the distant fist in the raised lips of water.
float4 breakerFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float3 p=pt.impulse.xyz,n=pt.facet.xyz;
    float f=pt.facet.w;
    float time=(f-3893.)/60.;
    if(pt.drawing.z<0.)n=-n;
    float rim=1.-smoothstep(.031,.227,abs(pt.drawing.z));
    float l=dot(n,normalize(float3(-.413,.719,.543)));
    if(kind==98){
        float4 rock=field(flow,p*3.471);
        float4 flame=field(flow,p*7.371+rock.yzx);
        float glow=saturate(.29+.247*l+.611*(rock.r-.359)+.247*rim+.237*flame.g);
        if(mat==9)glow+=.211;
        if(mat==3)glow=1.;
        float3 c=mix(burn(glow),float3(.943,.311,.096),.263);
        return float4(c,.269);
    }
    if(kind==102){
        float4 rock=billows(flow,p*float3(1.847,.661,1.377));
        float4 frost=field(flow,p*4.39+1.72*rock.xzy);
        float strength=.33*l+.716*rock.x+.316*(frost.r-.419)+.091*rim;
        float3 c=mix(float3(.051,.241,.489),float3(.293,.776,.957),saturate(strength));
        c+=float3(.097,.139,.171)*step(.626,strength);
        return float4(c,.949);
    }
    float3 u=p*float3(1.941,1.64,2.643)+float3(1.467,-3.371,-4.096)*time;
    float4 face=billows(flow,u);
    float4 thin=field(flow,u*3.617+1.618*face.yzx);
    float4 lace=field(flow,u*9.714+thin.zxy);
    float density=.569*face.g+.311*thin.b+.171*lace.x;
    float horizon=saturate(.333+.493*l+1.071*(density-.528));
    float heat=smoothstep(-5.17,1.31,p.x+.317*p.y+2.741*(face.x-.61));
    float3 deep=float3(.017,.054,.167);
    float3 clear=float3(.136,.311,.534);
    float3 sea=mix(deep,clear,horizon);
    sea+=float3(.057,.073,.079)*rim;
    float3 white=mix(float3(.651,.828,.997),float3(1.,.626,.481),heat);
    white+=float3(.119,.096,.073)*l;
    if(kind==101)return float4(white,.793);
    if(kind==100){
        if(density<.281+.161*smoothstep(.491,2.74,p.y))discard_fragment();
        float wet=smoothstep(.531,.721,density+.113*l+.153*rim);
        sea=mix(sea,float3(.161,.213,.31),.343*heat);
        if(mat==21)wet=.697+.263*lace.b;
        return float4(mix(sea,white,wet),.587);
    }
    sea+=float3(.347,.067,.021)*heat*max(.0,l);
    return float4(mix(sea,white,smoothstep(.653,.763,density+.04*l)),.413);
}
float3 bowWave(float3 frame,Image plate,Image layer,uint2 id,float2 uv,float2 pt,Flow flow,constant FlightCues& q){
    float f=q.clock.x,live=q.clock.y;
    float4 v=layer.read(id);
    float3 c=frame;
    float2 st=(uv-.5)*float2(1.76111,1.);
    float3 p=float3(st*float2(7.671,9.371),.071*f);
    float4 spray=billows(flow,p);
    float4 curl=field(flow,p*4.793+1.341*spray.yxz);
    if(live<3898.){
        float coverage=smoothstep(.01,.22,v.a)*(1.-smoothstep(.293,.371,v.a));
        float flash=smoothstep(.437,.631,v.r);
        c=mix(c,v.rgb,coverage*(.651+.224*flash)*(1.-smoothstep(3884.,3898.,f)));
        float heat=exp2(-17.*dot(st,st));
        c+=float3(.093,.079,.044)*heat*spray.x*(1.-smoothstep(3879.,3898.,f));
    }
    if(live>=3893.){
        float3 raw=readCel(plate,pt,.617);
        float3 broad=readCel(plate,pt,4.33);
        float lava=smoothstep(-.022,.091,raw.r-raw.b);
        float ember=smoothstep(.03,.231,broad.r-broad.b);
        float matte=min(lava*.573+.527*ember,1.);
        matte=max(matte,smoothstep(.376,.519,pt.x)*smoothstep(.126,.356,pt.y)*(1.-smoothstep(.581,.667,pt.y)));
        // Preserve the dark coal inside the knuckles, even where blue
        // skylight would otherwise key it out of the plate.
        float charcoal=1.-smoothstep(.157,.246,max(raw.r,max(raw.g,raw.b)));
        float leading=mix(.153,.047,smoothstep(3926.,3958.,f));
        float face=smoothstep(leading-.017,leading+.036,pt.x+.063*(.5-pt.y));
        matte=max(matte,charcoal*face);
        matte*=smoothstep(.014,.061,pt.y)*smoothstep(.013,.063,pt.x)*(1.-smoothstep(.683,.793,pt.y));
        float3 loc=float3(st*float2(3.816,5.941)+float2(.317,-.294)*q.wind.z,f*.003);
        float4 skyH=billows(flow,loc);
        float4 mist=field(flow,loc*3.317+skyH.yzx*1.377);
        float3 air=mix(float3(.127,.201,.291),float3(.427,.621,.768),smoothstep(.263,.779,.677*skyH.x+.361*mist.g));
        air+=float3(.117,.081,.083)*smoothstep(.314,.861,uv.y);
        float4 veil=field(flow,loc*14.31+mist.yzw);
        air+=.087*(veil.g-.483)+.024*step(.613,mist.z);
        air+=float3(.127,.056,.037)*smoothstep(.61,.889,uv.y+.169*(skyH.b-.435));
        float amount=smoothstep(3892.,3902.,f);
        float3 background=mix(air,float3(.074,.142,.261),smoothstep(.517,.694,uv.y));
        float3 flame=mix(frame,float3(.207,.026,.06),.51*charcoal);
        float intensity=smoothstep(.291,.761,frame.r);
        flame.g+=.049*intensity;
        flame+=float3(.237,.083,.031)*smoothstep(.093,.671,raw.r-raw.b)*(.397+.681*curl.b);
        float3 crust=float3(pt*float2(19.74,11.13),f*.0312);
        float4 cap=billows(flow,crust);
        float4 rimGlow=field(flow,crust*3.14+1.401*cap.yzw);
        float fresh=.701*cap.g+.346*rimGlow.r;
        float cracks=.252+.387*(raw.r-raw.b)+.741*(fresh-.441)+.347*broad.g;
        cracks+=.097*smoothstep(3934.,3966.,f);
        float3 ash=burn(cracks)+float3(.014,.024,.031)*smoothstep(.672,.827,cracks);
        flame=mix(flame,ash,.471+.312*smoothstep(.324,.643,fresh));
        c=mix(frame,mix(background,flame,matte),amount);
        float sea=1.-smoothstep(.013,.116,abs(v.a-.413));
        float crest=1.-smoothstep(.029,.131,abs(v.a-.587));
        float drop=1.-smoothstep(.031,.149,abs(v.a-.793));
        float bank=smoothstep(.809,.941,v.a);
        float right=smoothstep(.151,.611,uv.x);
        float red=matte*smoothstep(.073,.439,frame.r-frame.b);
        float level=smoothstep(.51,.827,uv.y+.157*(spray.g-.411));
        float opacity=sea*level*(1.-red*.912);
        opacity+=bank*(1.-red)*.887;
        opacity+=crest*(.927+.049*q.clock.w)*(1.-red*right*.379);
        opacity+=drop*.913;
        float onset=smoothstep(3893.,3906.,f);
        float3 fluid=v.rgb;
        float heated=smoothstep(.164,.659,uv.x+spray.g*.21)*(sea+crest+drop);
        float blush=exp2(-23.87*(uv.y-.849)*(uv.y-.849));
        fluid+=float3(.321,.046,.012)*blush*(.311+heated*.717)*curl.y;
        fluid+=float3(.061,.134,.171)*bank;
        c=mix(c,fluid,saturate(opacity)*onset);
        float2 rim=uv-q.hand.xy;
        float ice=exp2(-23.7*dot(rim,rim));
        float wetMist=smoothstep(.419,.797,.717*spray.g+.316*curl.x);
        c+=float3(.136,.212,.313)*ice*wetMist*q.clock.z;
    }
    return c;
}
