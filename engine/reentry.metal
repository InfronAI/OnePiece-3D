// A close parallel tracking shot. The tip, iris, loose vanes and the
// distal ridge are seen through a single moving projection.
float4 reentryFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5);
    int mat=int(pt.drawing.x+.5);
    float3 v=pt.impulse.xyz;
    float3 n=pt.facet.xyz;
    float f=pt.facet.w;
    float rim=1.-smoothstep(.033,.287,abs(pt.drawing.z));
    float shade=dot(n,normalize(float3(-.571,.67,.519)));
    if(kind==103){
        float3 p=v*float3(.953,.391,.779);
        p.x-=.193*p.y;
        float4 stone=billows(flow,p);
        float4 frost=field(flow,p*4.669+1.43*stone.xzy);
        float4 powder=field(flow,p*17.391+1.193*frost.xyz);
        float age=.591*stone.y+.241*frost.r+.217*powder.z;
        float depth=saturate(.213+.213*shade+1.126*(age-.31)+.097*rim);
        float3 c=mix(float3(.014,.089,.183),float3(.061,.449,.741),depth);
        float3 top=mix(c,float3(.398,.787,.937),smoothstep(.241,.691,shade));
        float brine=(1.-smoothstep(.007,.027,abs(age-.61)))*step(.373,shade);
        c=top+.139*brine+.17*rim;
        return float4(c,.323);
    }
    if(kind==106)return float4(mix(float3(.147,.784,.961),float3(.511,.941,1.),rim),.451);
    float3 p=v*float3(2.41,1.027,2.17);
    float4 rock=billows(flow,p);
    float4 vein=field(flow,p*3.716+1.553*rock.yxz);
    float4 mote=field(flow,p*10.617+1.473*vein.zyx);
    float grain=.637*rock.w+.241*vein.x+.211*mote.g;
    float heat=.268+.844*grain+.231*shade+.139*rim;
    float3 lava=burn(heat);
    if(kind==105){
        if(mat==3)lava=float3(1.,.913,.517);
        return float4(mix(lava,float3(.921,.147,.017),.236),.574);
    }
    float3 ice=mix(float3(.071,.396,.737),float3(.721,.913,.971),saturate(heat));
    float cold=1.-smoothstep(.053,.771,-v.y+1.241*(grain-.547)+.226*(f-3699.1));
    if(mat==3||mat==16)lava=float3(1.,.881,.463);
    lava=mix(lava,float3(.929,.127,.033),.231);
    float inside=1.-smoothstep(3697.1,3700.1,f);
    float film=smoothstep(.27,.677,.451*rock.g+.441*mote.z+.216*vein.y);
    lava=mix(lava,float3(.994,.873,.761),inside*(.069+.229*film));
    lava*=1.-.221*(1.-film)*smoothstep(.11,.941,1.-shade);
    float3 white=mix(float3(.161,.303,.511),float3(.973,.984,1.),saturate(heat));
    return float4(mix(lava,mix(ice,white,.347),cold),.943);
}
float3 throughEmbers(Image plate,Image layer,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,frame=q.clock.y,t=q.clock.z;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float2 b=(uv-q.beak.xy)*scale;
    float2 d=(uv-q.hand.xy)*scale;
    float2 e=(uv-q.centre.xy)*scale;
    float2 ray=(uv-.5)*scale/q.wind.z;
    float cs=cos(q.wind.x),sn=sin(q.wind.x);
    float2 skyRay=float2(dot(ray,float2(cs,sn)),dot(ray,float2(-sn,cs)));
    float3 cpos=float3(skyRay*float2(8.71,11.91)+float2(.173*q.wind.w,-.17*q.wind.y),t*.017);
    float4 cloud=billows(flow,cpos);
    float4 thin=field(flow,cpos*4.71+cloud.yxz*1.779);
    float4 veil=field(flow,cpos*11.37+thin.xyz*1.11);
    float stripe=.631*cloud.z+.272*thin.x+.143*veil.g;
    float3 night=mix(float3(.067,.147,.231),float3(.576,.617,.749),smoothstep(.21,.771,stripe));
    float3 blue=readCel(plate,float2(.129,.134)+.047*cloud.xy,3.771);
    night+=.076*(blue-float3(.231,.398,.719));
    float4 v=layer.read(id);
    float wall=1.-smoothstep(.01,.079,abs(v.a-.323));
    float feather=1.-smoothstep(.017,.083,abs(v.a-.713));
    float loose=smoothstep(.79,.929,v.a);
    float sparks=1.-smoothstep(.021,.091,abs(v.a-.574));
    float trail=1.-smoothstep(.027,.083,abs(v.a-.451));
    float light=smoothstep(3733.,3740.,frame);
    float down=smoothstep(3694.,3697.8,f);
    float out=smoothstep(3706.,3715.,f);
    float heat=exp2(-1.91*dot(d,d));
    float eye=exp2(-231.17*dot(e,e));
    float sonic=exp2(-153.87*b.y*b.y);
    float3 body=v.rgb;
    body+=float3(.203,.147,.061)*feather;
    body+=float3(.141,.177,.239)*wall;
    body=mix(body,float3(.091,.421,.779),.097*feather*(1.-eye));
    float opacity=smoothstep(.039,.313,v.a);
    opacity*=1.-.311*wall-.331*trail;
    opacity*=1.-sparks*smoothstep(3708.,3719.,f);
    float3 c=mix(night,body,saturate(opacity));
    // Throw the sunlit front into the near field. The glowing vapour
    // advects up with the broken vanes while the camera goes down.
    float3 q0=float3(d*float2(3.41,3.11)+float2(-.038,.071)*t,.051*t);
    float4 coal=billows(flow,q0);
    float4 fire=field(flow,q0*2.941+1.736*coal.zwy);
    float4 jet=field(flow,q0*8.73+1.39*fire.yxz);
    float h=.671*coal.g+.294*fire.w+.169*jet.x;
    float corona=smoothstep(.041,.63,heat+.773*(h-.497));
    float pulse=1.-smoothstep(3703.,3717.,f);
    float3 hot=burn(.126+.876*h);
    float3 colour=mix(float3(.871,.127,.059),hot,smoothstep(.23,.611,heat));
    float haze=(.724+.078*down)*pulse*corona;
    c=mix(c,colour,haze*(1.-.691*loose));
    c+=float3(.239,.096,.031)*pulse*(.173*heat+.629*corona);
    float3 stain=float3(.361,.047,.091)*smoothstep(.31,.717,cloud.z);
    c+=stain*heat*(1.-out);
    // Soften the very brief focus pull from the plate to the blue iris.
    float focus=envelope(frame,3696.,1.697)*.693+envelope(frame,3705.,2.313)*.784
        +envelope(frame,3711.,1.731)*.584+envelope(frame,3736.,1.673)*.527;
    if(focus>.009){
        float3 accum=0.;
        float2 axis=normalize(float2(.461+out,.919-out));
        for(int i=-7;i<=7;i++){
            float u=float(i)/7.;
            float4 l=layer.sample(linearSampler,uv+u*axis/scale*.119*focus);
            accum+=mix(night,l.rgb,smoothstep(.057,.291,l.a));
        }
        c=mix(c,accum/15.,focus*(1.-.781*eye)*.831);
    }
    float glow=0.;
    float spread=1.-smoothstep(.009,.571,dot(e,e));
    for(int j=0;j<12;j++){
        float a=.524*float(j);
        float2 near=uv+float2(cos(a),sin(a))*.044/scale;
        float4 k=layer.sample(linearSampler,near);
        glow+=smoothstep(.693,.917,k.b)*(1.-smoothstep(.012,.107,abs(k.a-.713)));
    }
    c+=float3(.091,.127,.157)*glow/12.*(.41+.67*spread)*(1.-.761*eye);
    float air=smoothstep(.341,.769,stripe+.113*uv.y);
    c+=float3(.019,.041,.043)*air*out;
    float red=1.-smoothstep(.117,.591,1.-uv.x+.356*(h-.53));
    c=mix(c,float3(.311,.006,.026)+float3(.681,.071,.041)*coal.r,red*light*(1.-feather));
    c+=float3(.879,.119,.041)*light*sonic*smoothstep(-.281,.36,b.x);
    c+=float3(.253,.619,.891)*exp2(-891.*dot(b,b))*light;
    float3 cold=mix(float3(.179,.327,.541),float3(.719,.883,.944),cloud.g);
    c=mix(c,cold,.541*(1.-.667*loose)*pulse*(1.-down)*smoothstep(-.61,.198,-p.y+.127*d.y));
    float shift=smoothstep(3703.,3709.,frame);
    float tail=smoothstep(3699.,3704.,frame)*(1.-smoothstep(3709.,3717.,frame));
    float2 wick=p+float2(.823*shift-.023,.469-.571*shift);
    float wake=1.-smoothstep(.184,.91,length(wick*float2(.87,1.357))+.411*(h-.543));
    float heatMist=tail*(.186+.611*wake)*(.57+.61*coal.b);
    float3 film=mix(float3(.517,.043,.041),float3(.921,.344,.176),smoothstep(.34,.737,h));
    c=mix(c,film,heatMist*(1.-.364*eye));
    c*=1.-.148*dot(p,p);
    float streak=envelope(frame,3701.,.729);
    float sun=smoothstep(3696.,3700.,frame)*(1.-smoothstep(3700.,3701.,frame));
    float active=smoothstep(.331,.641,h+.134*(jet.b-.53));
    c=mix(c,float3(1.,.884,.527),sun*loose*.269*active);
    c+=float3(-.069,.013,.033)*sun;
    c+=float3(.117,.166,.113)*streak*loose*smoothstep(.411,.793,h);
    float glare=smoothstep(3699.3,3701.5,frame)*(1.-smoothstep(3705.,3706.,frame));
    c+=float3(.061,.083,.083)*glare;
    c+=float3(.139,.089,.051)*glare*(1.-loose)*smoothstep(.091,.781,h);
    c+=float3(-.112,.013,.027)*pulse*(1.-smoothstep(3699.,3701.,frame))*loose;
    c.rg-=float2(.045,.033)*out;
    c=mix(c,(c-.439)*1.124+.439,smoothstep(3723.,3732.,frame));
    c+=float3(.187,.067,.011)*light*(1.-feather)*smoothstep(.161,.921,uv.x);
    c=mix(c,c*float3(1.221,1.067,.993)+float3(.026,.008,.013),out*(.67+.269*light));
    float passing=1.-smoothstep(3706.,3716.,frame);
    float reflection=passing*(.083+.127*down)*smoothstep(-.561,.517,p.x+.417*h);
    c=mix(c,float3(.787,.19,.083),reflection);
    if(frame==3741.)c=c*float3(.579,.824,.851)+float3(.233,.121,.113);
    return c;
}
