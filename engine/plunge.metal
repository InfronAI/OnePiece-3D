// Differently scaled bands of foam stay registered to the sea, including
// on the last steep turn when the formations fly past the viewing plane.
float4 plungeFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float3 n=pt.facet.xyz,p=pt.impulse.xyz;
    if(pt.drawing.z<0.)n=-n;
    float f=pt.facet.w,t=(f-292.)/60.;
    float side=dot(n,normalize(float3(.413,.683,-.397)));
    float rim=1.-smoothstep(.02,.272,abs(pt.drawing.z));
    if(kind==129){
        float l=dot(n,normalize(float3(-.38,.827,.45)));
        float tone=.439+.243*step(-.219,l)+.194*step(.29,l)+.129*step(.73,l);
        float3 coat=p*tone;
        if(mat==14||mat==16)coat=p*.966;
        else{
            if(mat==11)coat=mix(coat,p,.53);
            coat+=float3(.151,.249,.303)*(1.-tone);
            coat+=float3(.076,.123,.184)*smoothstep(.12,.659,dot(n,normalize(float3(.809,-.314,-.431))));
            float gloss=smoothstep(.683,.827,l);
            if(mat==1||mat==3||mat==4)coat+=float3(.163,.247,.314)*gloss;
            coat*=1.-.659*rim;
        }
        return float4(coat,.553);
    }
    if(kind==40){
        float v=.456+.463*side+.167*step(.176,side)+.071*step(.481,side);
        float3 c=mix(float3(.018,.231,.683),float3(.136,.907,.977),saturate(v));
        c+=float3(.31,.271,.145)*step(.577,side);
        c+=float3(.739,.473,.24)*rim;
        if(mat==3)c=float3(.973,1.,1.);
        return float4(c,.754);
    }
    if(kind==41){
        if(p.z< -2.5){
            float l=saturate(.52+.387*side+.139*step(.173,side));
            float3 c=mix(float3(.071,.502,.783),float3(.469,.883,.991),l);
            float4 v=field(flow,p*float3(1.411,.391,1.961));
            c+=float3(.147,.096,.073)*step(.641,v.y);
            c+=float3(.317,.247,.167)*rim;
            return float4(c,1.);
        }
        float3 q=(p-float3(19.83,0.,0.))*float3(2.161,3.581,2.779);
        float4 ore=billows(flow,q);
        float4 grit=field(flow,q*3.531+.927*ore.xyz);
        float o=saturate(.19+.239*side+.713*(ore.z-.511)+.217*grit.b);
        float3 c=mix(float3(.039,.033,.071),float3(.367,.442,.574),o);
        c+=float3(.177,.261,.374)*rim;
        return float4(mix(c,float3(.253,.534,.729),.757),1.);
    }
    {
        // Small overlapping patches of paint on the world-space water.
        // Long axes run across the swells. Keep the larger shadow still
        // as the overhead camera banks from one side to the other.
        float2 current=p.xz+float2(-.23,.171)*t;
        float3 chart=float3(.358*current.x+.327*current.y,
                           .81*current.x-.364*current.y,.181*t);
        float4 body=billows(flow,chart*.247+float3(.147,2.731,6.12));
        float4 ripple=field(flow,chart+.641*body.zxy);
        float4 chop=field(flow,chart*1.837+.721*ripple.xzw);
        float4 foam=field(flow,chart*3.74+.391*chop.yzx);
        float4 speck=field(flow,chart*9.113+.787*foam.xyz);
        float depth=.673*body.y+.17*ripple.w+.163*chop.g;
        float bias=smoothstep(.381,.609,depth);
        float d=.383*ripple.x+.481*chop.b+.176*foam.y+.046*speck.w;
        float fill=smoothstep(.387,.462,d)+.674*smoothstep(.542,.626,d);
        float3 c=mix(float3(.101,.371,.631),float3(.247,.591,.836),bias);
        c+=float3(.044,.069,.073)*(fill-.517);
        float edge=1.-smoothstep(.012,.061,abs(d-.474));
        c+=float3(.056,.076,.082)*edge*(.37+.892*foam.r);
        c+=float3(.133,.161,.164)*smoothstep(.674,.873,foam.r+.316*(chop.w-.39)+.112*(speck.y-.34));
        float2 cast=(p.xz-float2(7.41,-2.313))*float2(.944,.769);
        float shadow=1.-smoothstep(2.866,4.316,length(cast)+.781*(d-.51)+.961*(depth-.42));
        c=mix(c,float3(.081,.296,.539)+.211*(c-.392),.937*shadow);
        float bank=length(p.xz-float2(19.83,0.));
        float shore=.36*exp2(-.055*bank*bank)+.81*exp2(-.033*(bank+.319*body.w)*(bank+.319*body.w));
        c*=1.-float3(.269,.298,.254)*shore;
        float wave=1.-smoothstep(.126,.55,abs(bank+.343*(foam.r-.48)-1.736-.249*sin(4.17*t+body.z)));
        c+=float3(.161,.197,.213)*wave*(.247+.68*ripple.z);
        float crest=smoothstep(371.,416.,f);
        float edgeLight=(1.-smoothstep(.44,2.741,abs(bank+.87*body.w-1.661)));
        c+=float3(.137,.207,.19)*edgeLight*crest;
        c+=float3(.081,.126,.151)*shore*crest;
        float2 current2=p.xz+float2(.23,-.073)*t;
        float4 deep=billows(flow,float3(current2*.208,.166*t)+.663*body.wxz);
        c+=float3(.161,.232,.149)*(.227+.692*crest)*(deep.b-.457);
        c+=.09*crest*(chop.y-.52);
        return float4(c,.386);
    }
}

float3 aerialDive(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-292.)/60.;
    bool first=q.clock.y<.5;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float2 palm=(uv-q.hand.xy)*scale;
    float2 toward=(uv-q.centre.xy)*scale;
    float close=q.clock.w;
    float4 material=surface.read(id);
    float3 c=material.rgb;
    float water=1.-smoothstep(.006,.091,abs(material.a-.386));
    float spear=1.-smoothstep(.009,.124,abs(material.a-.754));
    float figure=smoothstep(.892,.997,material.a);
    float3 wind=float3(p*float2(2.211,3.113),t*.521);
    float4 cloud=billows(flow,wind);
    float4 ice=field(flow,wind*4.727+1.317*cloud.xyz);
    float4 drops=field(flow,wind*14.391+1.413*ice.zxy);
    float l=.691*cloud.b+.264*ice.r+.129*drops.z;
    float3 air=mix(float3(.101,.376,.619),float3(.261,.613,.789),smoothstep(.22,.786,l));
    c+=air*(1.-smoothstep(.031,.364,material.a));
    float glow=0.;
    constexpr sampler taps(filter::linear,address::clamp_to_edge);
    if(first||f<424.){
        float3 bloom=0.;
        for(int j=0;j<12;j++){
            float a=float(j)*2.399963;
            float2 cut=uv+.014*sqrt(float(j)+.42)*float2(cos(a),sin(a))/scale;
            float4 v=surface.sample(taps,cut);
            float w=(1.-smoothstep(.007,.114,abs(v.a-.754)))/12.;
            bloom+=v.rgb*w;
            glow+=w;
        }
        c+=float3(.11,.08,.06)*glow+.113*bloom;
    }
    float2 axis=normalize(toward+float2(.0002,.0001));
    float distance=length(toward);
    float3 column=float3(11.241*axis,(distance+.871*t)*1.782);
    float4 wash=field(flow,column);
    float4 streaks=field(flow,column*float3(4.13,4.13,1.16)+.681*wash.zwx);
    float streak=smoothstep(.569,.824,.707*wash.y+.273*streaks.z+.094*drops.g);
    float narrow=smoothstep(.162,.811,distance);
    c+=float3(.081,.087,.094)*streak*narrow;
    if(first){
        figure=1.-smoothstep(.02,.049,abs(material.a-.553));
        c=mix(c,float3(.281,.549,.746),water*.091);
        c+=water*float3(.016,-.013,-.023);
        c+=.013*(readCel(tint,float2(.784,.498),6.5)-float3(.38,.651,.814));
        float flash=smoothstep(298.,312.,f)*(1.-smoothstep(311.,329.,f));
        float fan=smoothstep(305.,318.,f);
        float turn=smoothstep(338.,345.,f);
        float fade=smoothstep(345.,357.,f);
        float2 a=palm*float2(1.,.87);
        float radius=length(a);
        float2 vec=normalize(a+float2(.00001));
        float3 noise=float3(a*3.481+vec*(.413-1.331*flash),t*.734);
        float4 blast=billows(flow,noise);
        float4 roll=field(flow,noise*3.877+1.138*blast.xzy);
        float4 steam=field(flow,noise*10.731+1.212*roll.zyx);
        float smoke=.661*blast.g+.281*roll.b+.143*steam.g;
        float d=radius+.68*(smoke-.533);
        float front=1.-smoothstep(.093,.511,abs(d-.231-.412*flash));
        float mist=smoothstep(.243,.807,smoke+.097*steam.w);
        float fadeLeft=smoothstep(-.134,.693,-p.x+.167*(l-.49));
        float3 fog=mix(float3(.19,.576,.831),float3(1.,1.,1.),mist);
        float haze=flash*(.261*front+.052*fadeLeft+.036*mist);
        c=mix(c,fog,saturate(haze*(1.-.807*figure)*(1.-.237*spear)));
        c+=float3(.024,.067,.093)*flash*front;
                // Water curls up into the gap under the cuff. Advect the
        // lobes from the palm, then trail off along the shoulder.
        float2 spool=(uv-q.hand.xy)*scale+float2(.172,.036);
        float lead=smoothstep(298.,316.,f);
        float2 orbit=float2(.34,.04)*lead;
        float envelope1=length(spool*.94-orbit*float2(.23,1.));
        float3 ringPoint=float3(2.32*spool+float2(.036,-.91*lead),.413*t);
        float4 puff=billows(flow,ringPoint+.266*cloud.zxy);
        float4 wisp=field(flow,3.517*ringPoint+.911*puff.zyx);
        float veil=.513*puff.x+.369*wisp.y+.121*ice.b+.06*drops.z;
        float fa=.681*(veil-.534);
        float halo=(1.-smoothstep(.016,.213,abs(envelope1+.56*fa-(.123+.323*lead))));
        float occlude=1.-smoothstep(.15,.471,length((uv-float2(.266,.817))*float2(1.39,1.))+.637*fa);
        float curl=smoothstep(.366,.646,veil+.031*steam.w);
        float3 fogColor=mix(float3(.341,.651,.843),float3(.956,.979,1.),.13+.87*curl);
        float plume=(.777*halo+.173*front+.692*occlude)*smoothstep(297.,311.,f)*(1.-smoothstep(313.4,326.,f));
        c=mix(c,fogColor,saturate(plume*(1.-.219*figure)*(1.-.309*spear)));
        c+=float3(.043,.048,.031)*plume*curl;
        float flint=exp2(-28.813*radius*radius);
        float pin=field(flow,float3(vec*15.73,t*1.793)).b;
        float spoke=smoothstep(.676,.857,pin+.127*roll.w)*exp2(-1.79*radius);
        c+=float3(.081,.171,.211)*flint*(flash+.51*fan*(1.-turn));
        c+=float3(.087,.087,.097)*spoke*flash;
        c+=float3(.013,.077,.056)*spear*fan;
        c+=float3(.131,.156,.171)*fade*streak*water;
        c+=float3(.007,.019,.023)*figure;
        float mount=1.-smoothstep(302.,311.,f);
        float strong=smoothstep(339.,348.,f);
        c+=float3(.041,.041,.047)*mount;
        c+=float3(.065,.062,.056)*fan;
        c+=float3(.077,.069,.061)*strong;
        c*=1.-.021*(1.-fan)-.037*fan;
        float2 recede=(uv-q.hand.xy)*scale;
        float recoil=1.-smoothstep(.061,.466,length(recede));
        c+=float3(.117,.112,.076)*recoil*fan*(1.-turn);
        c+=float3(.027,.017,.013)*envelope(f,306.,3.64);
        c+=float3(.059,.069,.055)*envelope(f,325.,3.413);
    }else{
        float zoom=smoothstep(380.,414.,f);
        float approach=smoothstep(403.,428.,f);
        float tide=envelope(f,360.7,1.49)+.61*envelope(f,378.16,2.13)+.74*envelope(f,400.1,3.083);
        float rim=exp2(-2.417*distance*distance);
        c+=float3(.017,.032,.043)*water*(.414+.36*zoom);
        c+=float3(.017,.023,.019)*rim*approach*water;
        c*=1.-float3(.029,.053,.041)*zoom;
        c+=float3(.023,.017,.027)*(1.-approach);
        c+=float3(.007,.032,.021)+float3(-.016,.031,.033)*smoothstep(374.,407.,f);
        c+=float3(.013,.017,.016)*envelope(f,390.,7.21);
        c+=float3(.08,.091,.113)*streak*tide;
        c+=float3(.027,.087,.099)*figure;
        if(f>=397.){
            float blur=.009*approach+.057*close;
            float3 spill=0.;
            float weight=0.;
            for(int j=0;j<9;j++){
                float k=float(j-4)*.25;
                float4 v=surface.sample(taps,uv+toward*blur*k);
                spill+=v.rgb;
                weight+=1.;
            }
            c=mix(c,spill/weight,(.227+.669*narrow)*close);
            c+=float3(.049,.003,.007)*approach;
            c+=float3(.096,.033,.017)*figure*close;
        }
    }
    float frame=q.wind.w;
    if(frame>=314.&&frame<429.){
        // The wake is photographed through the same lens as the tips.
        // Integrate back toward the vanishing point in diminishing steps.
        float trail=0.,sum=0.;
        float reach=.364+.207*smoothstep(357.,396.,f);
        float active=smoothstep(314.,323.,f)*(1.-smoothstep(422.,429.,f));
        float seek=smoothstep(342.,360.,f);
        float2 wake=(uv-q.centre.xy)*reach;
        float2 across=float2(-axis.y,axis.x)/scale;
        float jitter=.923*(grain(float2(id),floor(frame*.511))-.5);
        for(int j=0;j<20;j++){
            float u=(.515+j+jitter)/20.;
            float w=1.-.821*u;
            float2 a=uv-wake*(u*(.71+.29*u))+across*(.007*u*(wash.g-.517));
            float4 hit=surface.sample(taps,a);
            float icicle=1.-smoothstep(.008,.141,abs(hit.a-.754));
            trail+=w*icicle;
            sum+=w;
        }
        float cut=1.-smoothstep(.031,.057,abs(material.a-.553));
        float fog=saturate(trail/sum);
        float hot=smoothstep(.93,.992,material.a);
        float slice=active*(.73+.26*streaks.w)*(.446+.681*seek)*(1.-.67*cut)*(1.-.731*hot);
        float3 wakeInk=mix(float3(.012,.333,.651),float3(.719,.959,1.),smoothstep(.081,.68,fog));
        c=mix(c,wakeInk,saturate(fog*slice*(1.-.923*spear)));
        c+=float3(.061,.191,.185)*slice*smoothstep(.01,.46,fog)*(1.-.73*spear);
        float smear=.299*envelope(frame,318.,1.13)+.254*envelope(frame,338.,.816);
        smear+=.817*envelope(frame,348.,.606)+.691*envelope(frame,355.,.752);
        smear+=.713*envelope(frame,357.,.63)+.784*envelope(frame,359.,.617);
        smear+=.439*envelope(frame,361.2,.694)+.587*envelope(frame,397.,.855);
        smear+=.58*envelope(frame,411.7,1.38)+.94*envelope(frame,424.9,.942)+.87*envelope(frame,427.,.707);
        if(smear>.022){
            float2 blur=(uv-q.centre.xy)*(.06+.089*smear);
            blur+=float2(-.044,.019)*(1.-seek);
            float3 blurColor=0.;
            float heat=0.;
            for(int j=-15;j<=15;j++){
                float u=(float(j)+jitter)/15.;
                float4 tap=surface.sample(taps,uv+blur*u);
                float w=.96-.371*abs(u);
                blurColor+=tap.xyz*w;
                heat+=w;
            }
            blurColor=blurColor/heat+float3(.071,.071,.063);
            float amount=.662*(.437+smoothstep(.041,.541,distance));
            c=mix(c,blurColor,saturate(smear*amount));
        }
    }
    c*=1.-float3(.026,.081,.071)*water;
    if(!first)c+=.064*(readCel(tint,float2(.746,.349)+.063*cloud.xy,2.63)-float3(.171,.614,.877));
    return c;
}
