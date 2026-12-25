// The frozen glove uses positions in the wrist frame for the
// inclusions, and camera normals for the reflections of water and sky.
float4 encaseFace(RimePoint pt,Flow flow){
    int surface=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float3 p=pt.impulse.xyz;
    float3 n=normalize(pt.facet.xyz+float3(0.,0.,.0001));
    if(pt.drawing.z<0.)n=-n;
    float f=pt.facet.w;
    float g=smoothstep(2284.,2303.,f);
    float edge=1.-smoothstep(.03,.173,abs(pt.drawing.z));
    float key=dot(n,normalize(float3(-.497,.738,.393)));
    float3 spec=normalize(float3(.63,.558,.521));
    float reflected=smoothstep(.716,.82,dot(n,spec));
    if(surface==146){
        float4 cloud=billows(flow,p*float3(4.913,4.113,5.762));
        float4 frost=field(flow,p*float3(17.55,8.13,11.37)+1.366*cloud.yzw);
        float4 fly=field(flow,p*float3(25.,83.,54.)+3.7*frost.xwy);
        float vein=.57*cloud.w+.31*frost.w+.12*fly.x;
        float light=.291*n.y-.173*n.x+.211*n.z;
        float h=.761*vein+.417*light+.176;
        float3 rock=mix(float3(.064,.292,.514),float3(.383,.829,.931),smoothstep(.338,.946,h));
        rock+=float3(.066,.108,.147)*step(.578,h);
        rock+=float3(.092,.082,.051)*step(.729,.743*cloud.x+.176*fly.g+.081*frost.y);
        if(mat==16||mat==19)rock+=float3(.136,.186,.176);
        return float4(rock,.179);
    }
    if(surface<=143){
        float lit=smoothstep(.083,.113,key);
        float side=smoothstep(.402,.731,key);
        float3 c=p*(.619+.276*lit+.108*side)+float3(.017,.037,.089)*(1.-lit);
        if(surface==143||mat==11){
            c=p*mix(float3(.707,.573,.621),float3(.877,.943,.963),lit);
            c+=float3(.096,.131,.136)*(side-.51)+.041*reflected;
            c+=float3(.053,.101,.16)*g*(.53-.433*n.y);
            if(mat==14)c=p*.703;
            if(mat==16)c=p*.93;
            c=mix(c,float3(.171,.089,.093),.711*edge*float(mat==11));
            return float4(c,.713);
        }
        c+=float3(.061,.163,.211)*g*(.454-.311*n.x);
        if(mat==4)c=mix(p*.53,float3(.574,.823,.954),smoothstep(.17,.84,key));
        if(mat==15)c+=float3(.063,.087,.119);
        if(mat==14)c=p*.597;
        c=mix(c,float3(.083,.089,.147),edge*.48);
        return float4(c,surface==141?.337:.511);
    }
    float4 vein=billows(flow,p*float3(54.,47.,58.));
    float4 crack=field(flow,p*float3(161.,189.,117.)+.993*vein.xyz);
    float4 flecks=field(flow,p*819.+1.186*crack.zwy);
    float grain=.397*vein.w+.247*vein.g+.287*crack.z+.069*flecks.x;
    float3 r=normalize(n+float3(vein.r-.5,crack.g-.5,0.)*.166);
    float3 bounce=reflect(float3(0.,0.,-1.),r);
    float slit=1.-smoothstep(.002,.023,abs(.47*crack.z+.43*vein.x+.1*flecks.r-.581));
    // Two bright bands and the cool return off the snow. Keep the
    // reflected shapes broken up by the planes of the individual digits.
    float sky=.621*key+.431*n.y+.643*(grain-.471)+.071*bounce.z;
    float below=smoothstep(-.051,.016,p.y+.009*grain);
    float3 c=mix(float3(.037,.159,.327),float3(.109,.49,.688),smoothstep(-.879,.491,sky));
    c=mix(c,float3(.384,.781,.871),smoothstep(.155,1.13,sky));
    c+=float3(.067,.101,.117)*below;
    c=mix(c,float3(.446,.844,.933),step(.931,sky+.643*grain)*.211);
    float rib=cos(6.283185*(p.x+.049*p.y*p.x/.038)/.02631);
    float knuckle=smoothstep(-.012,.031,p.z)*smoothstep(-.039,-.021,p.y);
    float dark=smoothstep(.36,.973,rib);
    c*=1.-knuckle*dark* .308;
    float seam=abs(p.y+.0357-.113*p.x);
    c*=1.-.349*(1.-smoothstep(.0,.009,seam))*smoothstep(-.009,.014,p.x);
    c+=float3(.076,.156,.171)*slit*smoothstep(.377,.831,grain);
    float shine=dot(bounce,normalize(float3(-.474,.717,.513)));
    float column=dot(n,normalize(float3(-.279,-.231,.923)));
    float window=smoothstep(.773,.876,shine+.391*(vein.z-.5));
    float rimLight=smoothstep(.841,.948,dot(n,spec)+.204*(vein.y-.5));
    float flash=max(window,rimLight);
    float frost=smoothstep(.63,.756,.36*crack.w+.341*vein.g+.361*flecks.y);
    float mirror=column+.114*(crack.y-.5)+.219*(vein.g-.5);
    float streak=smoothstep(.799,.871,mirror)+1.21*smoothstep(.911,.96,mirror);
    c+=float3(.146,.172,.189)*frost;
    c+=float3(.053,.107,.13)*streak;
    c=mix(c,float3(.983,1.,1.),smoothstep(.953,1.034,mirror)*.736);
    c=mix(c,float3(.931,.989,1.),.943*flash);
    c+=float3(.093,.133,.147)*smoothstep(.689,.894,shine);
    c=mix(c,float3(.567,.919,.967),edge*.644);
    if(surface==145){
        c+=float3(.129,.197,.251)*smoothstep(-.21,.614,key);
        return float4(c,.989);
    }
    return float4(c,.876);
}
float3 frostFist(Image tint,Image guard,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,frame=q.clock.y,ice=q.clock.z;
    ice=saturate(ice);
    float t=(f-2281.)/60.;
    float2 scale=float2(1.76111,1.);
    float2 v=(uv-q.hand.xy)*scale;
    float spread=smoothstep(2287.,2319.,f);
    float rise=smoothstep(2301.,2332.,f);
    float3 climate=float3(uv*float2(4.411,6.371)+float2(1.23*t,2.139*t),t*.981);
    float4 air=billows(flow,climate);
    float4 puff=field(flow,climate*3.719+1.231*air.yxz);
    float4 drift=field(flow,climate*13.17+1.371*puff.ywz);
    float value=.581*air.x+.221*puff.g+.037*drift.w+.089;
    float3 sky=mix(float3(.059,.113,.222),float3(.379,.487,.61),smoothstep(.173,.734,value));
    sky+=float3(.147,.159,.177)*smoothstep(.21,.981,uv.y);
    sky+=.081*(readCel(tint,float2(.113,.087)+.094*puff.wy,4.)-float3(.42,.639,.762));
    if(frame>=2338.){
        float4 key=q.wind;
        float2 back=key.xy+(uv-.5)*float2(-1.,1.)*key.z;
        float3 base=readCel(guard,back,key.w);
        // Cut the old fist and the navy arm at the sleeve opening.
        // The clean corner of the same drawing supplies the sky.
        float x=1.-back.x;
        float top=.338-.152*smoothstep(.021,.183,x);
        float right=.199-.381*abs(back.y-.39)*abs(back.y-.39);
        float old=(1.-smoothstep(right-.014,right+.005,x))*smoothstep(top-.06,top,back.y);
        float2 sea=float2(1.-.217*x,.015+.156*back.y);
        float3 fill=readCel(guard,sea,2.41);
        fill+=float3(.031,.139,.216)*smoothstep(.329,.621,back.y);
        base=mix(base,fill,old);
        float lift=1.-smoothstep(2338.,2341.,frame);
        sky=base*mix(float3(.807,.864,.911),float3(.927,.946,.964),lift)
            -float3(.136,.161,.157)*(1.-lift);
    }
    float4 obj=surface.read(id);
    float3 c=mix(sky,obj.rgb,smoothstep(.034,.167,obj.a));
    // The focus plane follows the leading knuckles. Highlights just
    // outside it form small discs. The shoulder is appreciably softer.
    if(frame<2338.){
        constexpr sampler taps(filter::linear,address::clamp_to_edge);
        float depth=1.-smoothstep(.316,.731,obj.a);
        float pixel=.00217+.00493*depth;
        float3 bokeh=0.;
        float weight=0.;
        for(int j=0;j<16;j++){
            float2 p=float2(cos(j*2.4),sin(j*2.4))*sqrt(.0625*(j+1))/scale;
            float4 a=surface.sample(taps,uv+p*pixel);
            float w=1.-.032*float(j);
            bokeh+=mix(sky,a.rgb,smoothstep(.063,.174,a.a))*w;
            weight+=w;
        }
        c=mix(c,bokeh/weight,.721+.253*depth);
    }
    float cloud=.647*air.z+.254*puff.w+.056*drift.r+.031;
    float radius=length(v*float2(.861,1.026));
    float halo=radius*q.clock.w-.017*(cloud-.373);
    float white=smoothstep(.393,.758,cloud);
    float edge=1.-smoothstep(.059,.114,halo);
    float fog=ice*(.351+.323*white)*edge;
    float glacier=smoothstep(.74,.8,obj.a);
    float3 steam=mix(float3(.536,.728,.884),float3(.964,.991,1.),.17+.877*white);
    c=mix(c,steam,fog*(1.-.921*glacier)*smoothstep(.41,.627,cloud+.147*spread));
    c+=float3(.044,.071,.097)*edge*ice*(1.-.661*glacier);
    c+=float3(.027,.038,.014)*glacier;
    c+=float3(.114,.094,.116)*glacier*smoothstep(.189,.86,luma(obj.rgb));
    c*=1.-float3(.108,.086,.067)*spread;
    if(f>=2331.){
        constexpr sampler linear(filter::linear,address::clamp_to_edge);
        float blur=smoothstep(2330.,2332.7,f)*(1.-smoothstep(2335.,2337.3,f));
        float blink=smoothstep(2335.,2337.,f)*(1.-.64*step(.5,cos(3.14159265*(frame-2338.)))*step(2338.,frame));
        float3 sum=0.;
        float w=0.;
        for(int j=-7;j<=7;j++){
            float s=float(j)/7.;
            float2 step=(float2(.051,.031)*blink+float2(.026,.035)*blur)*s;
            float4 g=surface.sample(linear,uv+step);
            float3 sample=mix(sky,g.rgb,smoothstep(.021,.294,g.a));
            sum+=sample*(1.-.691*s*s);
            w+=1.-.691*s*s;
        }
        c=mix(c,sum/w,.678*blur+.697*blink);
    }
    return c;
}
