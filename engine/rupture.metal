float4 eruptSurface(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float f=pt.facet.w;
    if(kind==119||kind==120){
        bool hot=kind==119;
        float3 n=pt.facet.xyz;
        if(pt.drawing.z<0.)n=-n;
        float3 pigment=pt.impulse.xyz;
        float edge=1.-smoothstep(.039,.183,abs(pt.drawing.z));
        float key=dot(n,normalize(float3(hot?-.591:.591,.788,.483)));
        float lit=.53+.33*step(-.14,key)+.15*step(.513,key);
        float back=smoothstep(.41,.71,dot(n,normalize(float3(hot?.51:-.51,.663,-.479))));
        float3 body=pigment*float3(lit);
        float glow=smoothstep(118.,128.,f);
        if(mat==14||mat==16)body=pigment*.931;
        else{
            body+=float3(.094,.228,.417)*(1.-lit);
            body+=float3(.036,.083,.106)*back;
            body*=1.-.497*edge;
            if(mat==4||mat==9||mat==3||mat==1)body+=float3(.143,.179,.197)*smoothstep(.171,.391,key);
            if(mat==11)body=mix(body,pigment*.981,.391);
        }
        float facing=max(0.,dot(n,normalize(float3(hot?-.621:.621,.331,-.839))));
        body+=float3(.493,.103,.031)*facing*glow;
        body+=float3(.086,.067,.047)*glow;
        return float4(body,hot?.643:.471);
    }
    if(kind==117){
        if(mat==17){
            float heat=.624+.318*field(flow,pt.impulse.xyz*3.617-float3(f*.193,0.,0.)).r;
            return float4(burn(heat),1.);
        }
        pt.drawing.y=5.;pt.facet.w=f-29.;
        float3 melt=basaltFist(pt,flow).rgb;
        float crust=1.-smoothstep(.053,.17,abs(pt.drawing.z));
        float lambert=dot(pt.facet.xyz,normalize(float3(-.37,-.792,.47)));
        float3 hot=burn(.539+.311*lambert+.26*melt.r);
        melt=mix(melt,hot,.044+.217*(1.-smoothstep(121.,137.,f)));
        melt+=float3(.114,.027,.013)*smoothstep(.13,.56,melt.r);
        melt*=1.-.39*crust;
        return float4(melt,1.);
    }
    if(kind==118)return float4(1.,.574,.127,1.);
    float3 n=pt.facet.xyz,p=pt.impulse.xyz;
    if(pt.drawing.z<0.)n=-n;
    float light=dot(n,normalize(float3(.43,.733,.614)));
    float rim=1.-smoothstep(.07,.211,abs(pt.drawing.z));
    if(kind==116){
        float3 loc=p*float3(1.221,.493,1.637);
        float4 a=billows(flow,loc);
        float4 b=field(flow,loc*5.417+.973*a.yzw);
        float4 v=field(flow,loc*15.117+.67*b.yxz);
        float crack=.671*a.g+.253*b.r+.106*v.z;
        float vein=1.-smoothstep(.009,.036,abs(crack-.507));
        float value=.33+.263*light+.707*(crack-.461)+.06*p.y;
        float3 c=mix(float3(.009,.161,.411),float3(.357,.791,.943),saturate(value));
        c+=float3(.139,.136,.168)*(step(.617,value)+.447*step(.614,a.x));
        c+=float3(.096,.14,.117)*vein;
        c+=float3(.138,.113,.091)*rim;
        c+=float3(.063,.053,.037)*smoothstep(1.,7.,-p.z);
        return float4(c,1.);
    }
    float4 a=billows(flow,p*float3(9.73,16.9,5.833));
    float t=.547+.48*light+.341*(a.g-.513);
    float3 c=mix(float3(.041,.387,.727),float3(.841,.981,1.),saturate(t));
    c+=float3(.226,.247,.279)*rim;
    if(kind==115){
        c+=float3(.091,.171,.201);
        c+=float3(.273,.081,.049)*smoothstep(119.,133.,f);
    }else{
        float4 b=field(flow,p*44.73+1.437*a.gbr);
        float crack=1.-smoothstep(.007,.043,abs(.73*a.x+.337*b.r-.54));
        c+=float3(.217,.263,.367)*crack;
        c=mix(c,float3(1.,.369,.083),.716*crack*smoothstep(104.,121.,f));
        if(mat==6)c*=float3(.66,.79,.76);
    }
    return float4(c,1.);
}
float footShade(float2 p,float2 anchor){
    float2 d=(p-anchor)*float2(13.,39.);
    return exp2(-dot(d,d));
}
float3 burstSleeve(Image tint,Image plate,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-102.)/60.;
    float flight=q.wind.x,span=q.clock.z,blast=q.clock.w;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float2 focal=(uv-q.beak.xy)*scale;
    float2 shaft=(q.hand.xy-q.beak.xy)*scale;
    float u=saturate(dot(focal,shaft)/max(.0001,dot(shaft,shaft)));
    float core=max(.0061,span*q.beak.z);
    float2 direction=shaft/max(.006,length(shaft));
    float2 radial=focal-shaft*u;
    float2 wind=p*float2(2.471,5.791)+float2(.717*flight,.433*flight);
    float4 mass=billows(flow,float3(wind+float2(.319,-.113)*t,.206*t));
    float4 gust=field(flow,float3(wind*4.731,.211*t)+1.381*mass.yzx);
    float4 eddy=field(flow,float3(wind*16.34,.113*t)+.97*gust.gbr);
    float turb=.719*mass.g+.247*gust.r+.086*eddy.z;
    float3 sky=mix(float3(.056,.109,.156),float3(.253,.431,.619),smoothstep(.163,.636,turb));
    sky+=float3(.079,.089,.083)*smoothstep(.57,.761,turb);
    sky+=float3(.036,.048,.067)*step(.533,.65*gust.r+.313*mass.w);
    sky+=float3(.081,.153,.173)*smoothstep(.04,.827,uv.y);
    sky+=.09*(readCel(tint,float2(.559,.066),5.21)-.329);
    float horizon=.779-.091*flight;
    float mist=1.-smoothstep(.043,.341,abs(uv.y-horizon+.097*(gust.w-.51)));
    float4 pixel=plate.read(id);
    float character=1.-smoothstep(.014,.041,min(abs(pixel.a-.471),abs(pixel.a-.643)));
    float3 c=pixel.rgb+(1.-pixel.a)*(1.-character)*sky;
    float edge=0.;
    for(int j=0;j<8;j++){
        float theta=.78539*j;
        float2 sampleAt=uv+float2(cos(theta),sin(theta))*.00261/scale;
        float4 a=plate.sample(linearSampler,sampleAt);
        edge+=step(.09,abs(a.a-pixel.a));
    }
    c*=1.-.137*character*min(edge,5.);
    c+=float3(.109,.137,.191)*mist*(.093+.647*(1.-pixel.a));
    float coals=footShade(uv,q.centre.zw)+footShade(uv,float2(q.beak.w,q.clock.y));
    float frost=footShade(uv,q.hand.zw)+footShade(uv,q.wind.zw);
    c*=1.-.541*(1.-character)*(coals+frost*(1.-smoothstep(126.,131.,f)));
    float reflected=step(.911,pixel.a)*smoothstep(.71,.95,uv.y);
    c+=reflected*(1.-flight)*float3(.087,.21,.237);
    float waterline=.943-.051*flight+.143*(mass.w-.437)+.043*(gust.r-.317);
    float water=smoothstep(-.031,.076,uv.y-waterline);
    float3 wake=mix(float3(.027,.17,.371),float3(.289,.674,.919),turb);
    wake+=float3(.374,.261,.193)*smoothstep(.196,.59,turb+.043)*flight;
    wake+=float3(.349,.363,.417)*step(.617,.659*gust.g+.32*eddy.w);
    c=mix(c,wake,water);
    c+=float3(.011,.021,.037)*(1.-flight);
    c=c*mix(float3(.91,.989,1.016),float3(.916,.786,.741),smoothstep(120.,142.,f));
    c=mix(c,float3(.147,.317,.469),.069*(1.-flight));
    // The first heat pulse tears the ice off the wrist. As the hand is
    // withdrawn, transport heat along the entire length of the extrusion.
    float pre=smoothstep(101.,118.,f);
    float2 grip=(uv-q.centre.xy)*scale;
    float handGlow=exp2(-237.*dot(grip,grip))*(1.-flight);
    c+=float3(.041,.093,.161)*handGlow*(1.-blast);
    c+=float3(.127,.031,.017)*handGlow*pre;
    if(f>=118.){
        float pressure=length(radial)/core;
        float along=dot(focal,direction);
        float side=focal.y*direction.x-focal.x*direction.y;
        float3 domain=float3(along*8.171+9.517*t,side*13.719,3.137*t);
        float4 a=billows(flow,domain);
        float4 b=field(flow,domain*3.861+.93*a.zyw);
        float4 d=field(flow,domain*9.691+1.237*b.yzx);
        float wave=.643*a.g+.283*b.r+.121*d.b;
        float temp=pressure+1.53*(wave-.539);
        float flare=smoothstep(118.,121.27,f);
        float burning=flare*(.52+.467*blast);
        float shroud=1.-smoothstep(.617,1.57,temp);
        float fire=smoothstep(.539,1.079,temp)*(1.-smoothstep(.94,1.541,temp));
        float3 color=burn(.656+.739*(wave-.347)+.227*(1.-temp));
        c=mix(c,color,burning*(.287*fire+.019*shroud));
        float ash=step(.611,wave)*smoothstep(.461,1.53,pressure)*(1.-smoothstep(1.179,2.,pressure));
        c=mix(c,burn(.391+.821*(a.r-.16)),.461*ash*burning);
        float lit=exp2(-1.07*pressure*pressure);
        float halo=exp2(-.336*pressure*pressure);
        c+=float3(.267,.117,.021)*lit*flare+float3(.126,.021,.017)*halo*burning;
        c+=float3(.296,.068,.017)*fire*burning;
        c+=float3(.437,.174,.039)*handGlow*burning*(1.-flight);
        float glow=smoothstep(127.,134.,f)*(1.-smoothstep(137.,149.,f));
        float ring=abs(length(grip)-.059-1.35*max(0.,f-126.)/60.+.067*(wave-.5));
        c+=float3(.144,.219,.274)*glow*(1.-smoothstep(.001,.016,ring));
        float sweep=exp2(-.67*side*side/max(.002,core*core))*smoothstep(.09,.57,along);
        float trail=smoothstep(.52,.749,.68*mass.r+.363*eddy.y);
        c=mix(c,float3(.909,.133,.026),.717*flight*sweep*trail);
    }
    c+=float3(.041,.083,.071)*smoothstep(.371,.81,turb)*(1.-flight);
    float backlight=smoothstep(122.,139.,f)*(1.-smoothstep(141.,149.,f));
    c-=float3(.074,.041,-.011)*backlight;
    c+=float3(.156,.089,.031)*backlight*step(.613,c.r)*smoothstep(.13,.439,c.g);
    c+=float3(.011,.023,.046)*smoothstep(143.,149.,f);
    c+=float3(.051,.013,.046)*flight;
    if(q.wind.y==147.||q.wind.y==149.){
        // Defocus between two fast reframes. Preserve thin strokes on
        // the stills either side of the travelling focal plane.
        float3 blurred=0.;
        float2 slide=(p+float2(.147,-.009))*.027+float2(.009,-.003);
        for(int i=0;i<21;i++){
            float angle=2.4*i;
            float2 duv=float2(cos(angle),sin(angle))*(.00358*sqrt(float(i)))+slide*float(i-10)/10.;
            float4 v=plate.sample(linearSampler,uv+duv/scale);
            blurred+=v.rgb+(1.-smoothstep(.067,.364,v.a))*sky;
        }
        c+=.793*(blurred/21.-pixel.rgb-(1.-pixel.a)*(1.-character)*sky);
    }
    return c;
}
