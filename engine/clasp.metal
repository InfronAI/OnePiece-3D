// Fracture lines are attached to the axis of the sleeve. Project the
// small internal scratches at a different depth from the long hot seams.
float2 claspRidges(Flow flow,float2 p){
    float2 base=floor(p),inside=p-base;
    float nearest=5.,next=5.;
    for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){
        float2 cell=float2(i,j);
        float2 point=field(flow,float3(base+cell,2.)).xz;
        float2 offset=cell+.147+.711*point-inside;
        float d=dot(offset,offset);
        next=min(next,max(d,nearest));
        nearest=min(nearest,d);
    }
    return float2(sqrt(next)-sqrt(nearest),nearest);
}
float4 claspFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float3 n=normalize(pt.facet.xyz),p=pt.impulse.xyz;
    float f=pt.facet.w;
    float chill=smoothstep(36.,50.,f);
    float heat=saturate((f-75.73)/23.51);
    float rim=1.-smoothstep(.045,.135,abs(pt.drawing.z));
    if(pt.drawing.z<0.)n=-n;
    float key=dot(n,normalize(float3(-.321,.631,.71)));
    float reflected=smoothstep(.71,.819,dot(n,normalize(float3(.733,.43,.523))));
    if(kind==109||kind>=112){
        float lit=smoothstep(.141,.193,key);
        float3 shade=mix(float3(.531,.457,.542),float3(.969,.979,1.),lit);
        float3 base=p*shade;
        float alpha=.747;
        if(kind==109){
            float broad=smoothstep(.293,.883,key);
            base=p*mix(float3(.591,.471,.511),float3(.926,.909,.921),lit);
            base+=float3(.082,.093,.119)*(broad-.51);
            if(mat==14||mat==16||mat==15)base=p*.857;
            else base-=float3(.077,.083,.079)*(1.-smoothstep(.291,.394,key));
            if(mat==11)base*=1.-rim*.261;
            base+=float3(.033,.099,.137)*chill*(.147+.83*abs(n.x)+.3*reflected);
            base+=float3(.273,.121,.063)*heat*(.259+.731*abs(n.x));
            base-=float3(.031,.114,.156)*heat;
        }else if(kind==112){
            alpha=.321;
            base*=float3(.91,.976,.99);
            base+=float3(.036,.079,.11)*(.84-.81*lit);
            if(mat==4){
                float h=step(.479,key)+.41*step(.77,key)+.329*reflected;
                base=mix(float3(.421,.213,.132),float3(.961,.747,.423),.51*h+.27);
                base+=float3(.131,.11,.127)*step(.961,h);
            }
            if(mat==14||mat==7)base=p*.65;
            else base=mix(base,float3(.116,.077,.112),rim*.647);
            base+=float3(.099,.151,.174)*chill;
            if(mat==13||mat==15){
                float crease=step(.42,key)+step(.645,key);
                base=base*float3(.779,.86,.896)+float3(.029,.034,.043)*crease;
            }
            base+=float3(.034,.061,.071)*step(4.1,float(mat));
        }else{
            alpha=.601;
            if(mat==13){
                float cloth=.43*lit+.427*smoothstep(.265,.871,key)+.157*step(.521,key);
                base=mix(float3(.256,.399,.576),float3(.661,.743,.847),cloth);
            }
            if(mat==16)base=p*.877;
            if(mat==4)base+=float3(.067,.187,.26)*reflected;
            if(mat==15)base+=float3(.059,.147,.191);
            base*=1.-rim*.53;
            base+=float3(.063,.117,.159)*chill*lit;
            base+=float3(.239,.069,.023)*heat;
        }
        return float4(base,alpha);
    }
    if(kind==111){
        float3 dust=mix(float3(.237,.73,1.),float3(1.),saturate(.731*key+.7));
        return float4(dust,.983);
    }
    float angle=atan2(p.y,p.z);
    float2 flat=float2(p.x,.117*angle);
    float3 loc=float3(flat*float2(13.721,18.271),p.z*16.13);
    float4 ice=billows(flow,loc);
    float4 a=field(flow,loc*4.117+.636*ice.xyz);
    float4 b=field(flow,loc*14.717+1.11*a.yzw);
    float threads=dot(float3(.619,.281,.129),float3(ice.g,a.r,b.w));
    float2 woven=flat*float2(11.391,16.713)+.83;
    woven.x+=.367*woven.y;
    woven+=.166*(ice.xz-.517)+.052*(a.gb-.47)+.023*(b.xy-.53);
    float2 crack=claspRidges(flow,woven);
    float vein=1.-smoothstep(.009,.029,crack.x);
    float halo=1.-smoothstep(.009,.217,crack.x);
    float frost=1.-smoothstep(.003,.017,abs(threads-.505));
    float value=.423+.153*key+.054*step(.36,key)+.736*(threads-.517)+.113*reflected;
    float3 c=mix(float3(.069,.267,.454),float3(.421,.718,.821),smoothstep(.139,.711,value));
    c=mix(c,float3(.88,.98,1.063),.731*smoothstep(.633,.889,value));
    c+=float3(.047,.052,.057)*(frost+.43*step(.623,b.r));
    c+=float3(.36,.307,.241)*vein+float3(.098,.083,.083)*halo;
    c+=float3(.121,.136,.157)*rim;
    if(mat==3)c=float3(.887,1.,1.);
    if(kind==108){
        float bands=smoothstep(.287,.331,key);
        float fold=.7*bands+.3*smoothstep(.41,.897,key);
        float3 silk=mix(float3(.191,.121,.184),float3(.429,.169,.239),fold);
        float light=sin(61.*flat.y+sin(p.x*25.73)+.97*a.x);
        float seam=1.-smoothstep(.0004,.0011,abs(flat.y+.031+.024*sin(p.x*21.5)));
        silk+=float3(.037,.039,.037)*(light*.51+.61*step(.676,ice.g));
        silk-=float3(.103,.099,.03)*(seam+.861*rim);
        silk+=float3(.093,.076,.079)*reflected;
        float speed=(f-37.41)*.0142;
        float farSide=abs(p.x+.057)+abs(p.y)*.401-.057+.109*(ice.g-.5)+.039*(a.b-.5);
        // A second front races from the cooled elbow back to the hand.
        float elbow=p.x+.242-.031*(f-38.)+.035*cos(12.*angle)+.053*(a.b-.46);
        farSide=min(farSide,elbow+speed);
        float coverage=step(37.91,f)*smoothstep(-.029,.027,speed-farSide);
#ifdef PERFORMANCE_PASS
        float gap=max(pt.impulse.w,0.);
        float shadow=exp2(-118.*gap)*smoothstep(26.,31.,f);
        float pull=sin(126.*p.x-62.*flat.y+3.8*sin(49.*flat.y)+.53*a.x);
        float foldLine=1.-smoothstep(.02,.26,abs(pull));
        float ripple=exp2(-51.*abs(gap-.011))*smoothstep(29.2,37.7,f);
        silk-=float3(.144,.048,.043)*ripple*foldLine;
        silk+=float3(.071,.017,.009)*ripple*step(.13,pull);
        silk*=1.-.624*shadow;
        c=mix(c,c*float3(.27,.47,.72),shadow*.817);
        c+=float3(.021,.123,.139)*ripple*(.55+.45*pull);
#endif
        c=mix(silk,c,coverage);
        c+=float3(.237,.481,.639)*step(37.91,f)*envelope(farSide,speed,.0151);
    }
    float travel=.31+1.139*abs(flat.x-.07)+1.13*abs(flat.y-.013)+.393*(ice.b-.49);
    float tip=heat-travel+.073*(a.y-.51);
    float warm=smoothstep(-.489,.392,tip)*smoothstep(0.,.677,heat);
    float width=.012+.047*heat;
    float fire=1.-smoothstep(.011,width+.031,crack.x);
    float rimFire=1.-smoothstep(.023,.289+.196*heat,crack.x);
    float glimmer=smoothstep(-.3,.328,tip);
    float3 hot=mix(float3(.317,.196,.269),float3(.894,.399,.201),smoothstep(.317,.763,value));
    float3 glow=burn(.537+.219*glimmer+.66*(threads-.416)+.273*fire);
    float3 melt=mix(c,hot,.747*(.24+glimmer));
    melt+=float3(.397,.061,-.083)*rimFire;
    melt=mix(melt,glow,fire);
    c=mix(c,glow,(.88*fire+.117*rimFire)*smoothstep(-.359,.113,tip)*smoothstep(0.,.424,heat));
    melt+=float3(.187,.14,.119)*vein;
    c=mix(c,melt,warm);
    float soften=smoothstep(43.,58.,f);
    float3 iceTint=mix(float3(.081,-.073,-.138),float3(.141,.063,.019),soften);
    c+=iceTint*chill*(1.-heat)*(.641+.371*key);
    c+=float3(-.026,.14,.171)*heat*(1.-.824*rimFire);
    c+=float3(.071,.163,.113)*heat*step(.91,fire);
    c+=float3(.046,.041,.031)*step(.623,threads)*chill;
    return float4(c,.921);
}
float3 freezeSleeve(Image plate,Image layer,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,heat=q.clock.w,bite=q.wind.z;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-q.hand.xy)*scale;
    float2 mapped=p/float2(q.hand.z)+float2(.5);
    float4 a=billows(flow,float3(mapped*float2(4.31,9.31),.0131*f));
    float4 b=field(flow,float3(mapped*float2(26.1,61.3),-.0731*f)+.97*a.xyw);
    float cloud=.761*a.g+.261*b.x;
    float3 sky=mix(float3(.119,.241,.364),float3(.269,.462,.611),smoothstep(.287,.69,cloud));
    sky+=float3(.037,.043,.087)*step(.573,cloud);
    sky+=float3(.117,.157,.171)*smoothstep(.357,.97,uv.y);
    float4 pixel=layer.read(id);
    float3 c=pixel.rgb;
    if(pixel.a<.079)c=sky;
    bool palm=pixel.a>.696&&pixel.a<.821;
    bool cuff=pixel.a>.548&&pixel.a<.644;
    bool shoulder=pixel.a>.264&&pixel.a<.387;
    float dist=length(p);
    if(!palm&&!cuff){
        float spread=(f-38.)*.0371+.437*(a.g-.5)+.172*(b.r-.5);
        float cloak=smoothstep(.24,.518,spread-.286*dist);
        if(!shoulder&&pixel.a<.079){
            float fog=smoothstep(39.,49.,f);
            float vapor=.78*a.g+.36*b.r+.217*uv.y;
            float base=smoothstep(.263,.821,vapor);
            c=mix(c,mix(float3(.039,.327,.564),float3(.593,.793,.931),base),fog);
        }
        if(shoulder||pixel.a<.079){
            float v=.367+cloud*.473+.107*b.g+.08*step(.61,a.b);
            float3 ice=mix(float3(.117,.467,.76),float3(.943,1.,1.),smoothstep(.404,.906,v));
            ice+=float3(.211,.25,.279)*(1.-smoothstep(.003,.036,abs(cloud-.526)));
            ice+=float3(.334,.11,-.166)*heat;
            c=mix(c,ice,cloak*(shoulder?.319:.689));
        }
        float front=step(37.67,f)*envelope(f,39.,2.74);
        float side=1.-smoothstep(q.clock.z*.761+.043,q.clock.z*1.371+.167,dist/q.hand.z);
        c+=float3(.049,.069,.097)*(front*side+.101*bite*(1.-heat)*side);
        float trace=0.;
        for(int j=1;j<=7;j++){
            float4 v=layer.sample(linearSampler,uv+(q.hand.xy-uv)*(.00213*float(j)));
            trace+=smoothstep(.823,.994,luma(v.rgb));
        }
        c+=float3(.077,.071,.069)*trace/7.;
    }
    if(f<30.991){
        // The shutter trails along the approach, then closes at contact.
        float3 integrated=c;
        for(int i=1;i<=14;i++){
            float2 d=float2(.021,.053)*(float(i)/14.);
            float4 v=layer.sample(linearSampler,uv+d);
            if(v.a<.081)v.rgb=sky;
            if((v.a<.548||v.a>.811)&&!palm&&!cuff)v.rgb=c;
            integrated+=v.rgb;
        }
        c=mix(c,integrated/15.,.886-.317*smoothstep(27.4,30.6,f));
    }else{
        float edge=0.,shadow=0.,blur=0.;
        float3 bloom=0.;
        float4 scatter=0.;
        float focus=smoothstep(.097,.57,length(p*float2(.61,1.)));
        float radius=.0026+.0061*focus;
        for(int i=0;i<12;i++){
            float t=2.4*i;
            float2 d=float2(cos(t),sin(t))/scale;
            float4 fine=layer.sample(linearSampler,uv+d*.00243);
            edge+=step(.052,abs(pixel.a-fine.a));
            float4 near=layer.sample(linearSampler,uv+float2(-.0041,-.013)+d*.0117);
            float4 tissue=layer.sample(linearSampler,uv+d*(radius*sqrt((.5+i)/12.)));
            scatter+=float4(tissue.rgb,1.)*step(.877,tissue.a);
            shadow+=1.-smoothstep(.041,.059,abs(near.a-.747));
            float4 outlier=layer.sample(linearSampler,uv+d*(.0067+.00339*i));
            float hot=smoothstep(.183,.634,outlier.r-outlier.b)*smoothstep(.513,.829,outlier.g);
            bloom+=hot*outlier.rgb;
            blur+=step(.913,outlier.a)*smoothstep(.69,.939,luma(outlier.rgb));
        }
        if(palm||cuff)c=mix(c,float3(.117,.067,.116),saturate(edge*.103));
        if(pixel.a>.897){
            float3 refraction=(scatter.rgb+pixel.rgb)/(1.+scatter.a);
            c+=mix(.534,.938,focus)*step(37.9,f)*(refraction-pixel.rgb);
        }
        if(!palm&&!cuff)c*=1.-shadow*.0319;
        c+=float3(.053,.071,.093)*(blur/12.)*(1.-heat);
        c+=bloom*float3(.247,.229,.091)*(heat/12.);
    }
    float3 air=readCel(plate,float2(.617,.078),5.1)-.413;
    float shoulderLight=smoothstep(.041,.417,p.x)*envelope(p.x,.566,.241);
    float deep=1.-smoothstep(-.694,-.053,p.x);
    if(!palm&&!cuff){
        float press=step(38.,f)*envelope(f,39.193,2.017);
        float swept=smoothstep(.173,.623,a.g+.132*b.x);
        float3 pale=mix(float3(.14,.463,.716),float3(.929,1.,1.),swept);
        c=mix(c,pale,.267*deep*press);
        float3 rim=mix(float3(.931,.941,.973),float3(.957,.321,.161),heat);
        float thinIce=shoulderLight*smoothstep(39.,61.,f);
        c=mix(c,rim,.431*thinIce);
        c+=float3(.069,.094,.148)*shoulderLight*(1.-bite);
        c-=float3(.164,.089,.039)*deep*bite*(1.-heat);
        c+=float3(.134,.169,.213)*smoothstep(37.,51.,f)*smoothstep(.269,.447,p.y)*
           (1.-.74*heat)*smoothstep(.407,.811,cloud);
        c+=(c-.621)*.116*bite;
    }
    c+=air*.021+float3(.007,.014,.023);
    c+=float3(.001,.031,-.014)*(1.-bite);
    c+=(c-.423)*.129*(1.-smoothstep(37.,41.,f));
    c+=float3(.023,.007,.003)*envelope(f,38.33,1.73)*step(37.91,f);
    if(palm)c*=float3(.789,.747,.756)+.056*smoothstep(.091,.426,abs(p.x));
    if(palm||cuff)c+=float3(.061,.031,-.037)*heat;
    return c;
}
