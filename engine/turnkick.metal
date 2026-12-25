// The edge of the hole glows white as the hot cuff passes it. The ice
// behind it stays blue even when the vapour and soot get in front of the lens.
float4 hotCuff(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.x+.5);
    if(kind==3)return float4(1.,.78,.26,1.);
    if(kind==17)return float4(1.,.47,.11,1.);
    float3 p=pt.impulse.xyz;
    if(pt.facet.w>610.){
        float d=saturate(.551+.43*pt.facet.y-.26*pt.facet.z);
        return float4(mix(float3(.57,.026,.019),float3(1.,.661,.13),d*d),1.);
    }
    float4 heat=billows(flow,float3(p.x*2.11+.047*pt.facet.w,p.yz*3.976));
    float4 detail=field(flow,p*16.42+heat.xyz*.831);
    float3 n=pt.facet.xyz;
    float b=smoothstep(.223,.782,.762*heat.y+.211*detail.w+.144*n.y);
    float3 c=mix(float3(.222,.041,.072),float3(.969,.183,.069),b);
    float seam=abs(.701*heat.w+.247*detail.z-.42);
    float crack=1.-smoothstep(.013,.049,seam);
    c+=float3(.653,.421,.087)*crack;
    c*=.506+.494*smoothstep(.04,.167,abs(pt.drawing.z));
    if(kind==14)c=float3(.124,.038,.072);
    return float4(c,1.);
}
float4 apertureIce(RimePoint pt,Flow flow){
    float3 v=pt.impulse.xyz;
    float f=pt.facet.w;
    float radius=length(v.yz-float2(1.338,.109));
    float3 n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float4 a=billows(flow,v*6.19);
    float4 b=field(flow,v*17.21+a.yzw*1.51);
    float4 z=field(flow,v*57.29+b.zxy);
    float jitter=.063*a.z+.037*b.y;
    float rim=1.-smoothstep(.458,.524,radius+jitter-.049);
    float hot=(1.-smoothstep(580.,596.,f))*(.59+.38*a.x+.21*rim);
    float band=smoothstep(.681,.756,.63*a.y+.311*b.g+.108*z.x);
    float glaze=.471+.274*n.z-.228*n.x+.291*(a.y-.5)+.163*(b.z-.52);
    float3 c=mix(float3(.017,.127,.318),float3(.201,.591,.855),saturate(glaze));
    c+=float3(.21,.267,.313)*band;
    c+=float3(.174,.103,.023)*rim;
    c*=1.-.379*smoothstep(.486,1.,n.y);
    float d=1.-smoothstep(.0,.053,abs(pt.drawing.z));
    c+=float3(.021,.127,.175)*d;
    float3 haze=float3(.811,.379,.186)+.178*glaze+.148*b.g+.124*rim;
    c=mix(c,haze,hot);
    c+=.332*float3(.174,.236,.279)*smoothstep(597.,607.,f);
    return float4(c,1.);
}

float3 counterKick(Image image,Image crystal,uint2 id,float2 uv, Flow flow,constant FlightCues &q){
    float f=q.clock.x,peel=q.clock.y,swing=q.clock.z,give=q.clock.w;
    float t=(f-568.)/60.;
    float2 screen=(uv-.5)*float2(1.76111,1.);
    float3 dir=normalize(float3(screen*2./q.wind.w,1.));
    float cs=cos(q.wind.z),sn=sin(q.wind.z);
    float2 loc=float2(cs*dir.x+sn*dir.y,-sn*dir.x+cs*dir.y);
    float3 wind=float3(loc*float2(2.13,3.419)+q.wind.xy*float2(2.171,-1.93),1.71+.173*t);
    float4 a=billows(flow,wind+float3(.177*t,0.,0.));
    float4 b=field(flow,wind*3.421+1.193*a.bgr);
    float4 grainy=field(flow,wind*10.07+1.06*b.agr);
    float skyLevel=smoothstep(.224,.72,dot(float3(.55,.32,.13),float3(a.y,b.b,grainy.x)));
    float3 sky=mix(float3(.099,.206,.362),float3(.453,.664,.818),skyLevel);
    // The upper-left sky of the painted plate bounces light onto the clouds.
    float3 bounce=readCel(image,float2(.121,.067)+.039*sin(2.16*wind.xy),3.19);
    sky+=.108*(bounce-float3(.316,.437,.574));
    float3 dusk=float3(.312,.459,.638);
    sky=mix(sky,dusk,.317)+float3(.036,.016,-.016)*swing;
    if(f>627.){
        float h=uv.y-.993+.321*give+.107*screen.x*(1.-give);
        float ridge=.171*abs(a.y-.45)+.051*b.x+.022*grainy.w;
        float3 coast=mix(float3(.14,.214,.31),float3(.349,.421,.507),b.z);
        sky=mix(sky,coast,smoothstep(-ridge,-ridge+.005,h));
        float4 wave=billows(flow,float3(screen.x*5.132,.274*t,57.*h));
        float3 sea=mix(float3(.057,.287,.434),float3(.333,.617,.821),smoothstep(.254,.739,wave.y));
        sky=mix(sky,sea,smoothstep(-.002,.001,h));
    }
    float4 rigid=crystal.read(id);
    float sunset=1.-smoothstep(584.,597.,f);
    float2 cold=(uv-q.hand.xy)*float2(1.76111,1.);
    float2 hot=(uv-q.centre.xy)*float2(1.76111,1.);
    float2 foot=(uv-q.beak.xy)*float2(1.76111,1.);
    float4 blurred=rigid;
    float spin=envelope(f,610.,1.54)+.31*envelope(f,616.61,1.14);
    float whack=.56*envelope(f,622.826,.486)+.467*envelope(f,624.95,.747);
    float aperture=envelope(f,583.27,2.112);
    float spread=.46*aperture+.85*spin+.94*whack;
    if(spread>.011){
        float2 vector=float2(.061,.077)*spin+float2(-.091,.021)*whack
                        +float2(-.116,.024)*aperture;
        float4 acc=0.;
        for(int i=-8;i<=8;i++)
            acc+=crystal.sample(linearSampler,uv+float(i)*vector*.125);
        blurred=mix(rigid,acc/17.,saturate(spread));
    }
    float3 c=blurred.rgb+(1.-blurred.a)*sky;
    c+=float3(.036,.035,.021)*swing;
    c+=float3(.073,.101,.113)*envelope(f,628.,3.6);
    c+=float3(.079,.034,.009)*envelope(f,612.,6.714);
    if(sunset>.001){
        float radial=length(hot);
        float air=smoothstep(.15,.573,radial);
        float streak=field(flow,float3(hot/(radial+.001)*26.536,t*3.701)).g;
        float n=.271*air+.193*streak+.223*b.w+.167*grainy.x;
        float3 flame=mix(float3(1.,.381,.113),float3(.986,.863,.677),saturate(n));
        c=mix(c,flame,sunset*(.052+.132*air+.071*peel));
        c+=sunset*float3(.237,.079,.037)*exp2(-22.1*(radial-.318)*(radial-.318));
    }
    float frost=smoothstep(585.,603.,f)*(1.-smoothstep(622.,629.,f));
    float crystalHand=exp2(-49.*dot(cold,cold))*frost;
    float before=smoothstep(599.,612.,f)*(1.-smoothstep(622.,626.,f));
    float heel=exp2(-37.*dot(foot,foot))*before;
    c*=1.-.103*envelope(f,597.,5.3)-.072*envelope(f,586.,3.85);
    c+=float3(.048,.015,.009)*envelope(f,591.,5.73);
    float4 w=billows(flow,float3(screen*6.63+float2(-t*1.86,t*.414),t*4.91));
    float4 smoke=field(flow,float3(screen*31.21+w.xy*1.66,t*8.612));
    float depth=.081+.311*w.b+.263*smoke.x;
    c+=float3(.066,.493,.613)*(crystalHand+.63*heel)*(.441+depth);
    float foam=pow(saturate(crystalHand+.81*heel),.464);
    c=mix(c,float3(.656,.937,1.),foam*smoothstep(.364,.613,depth)*.51);
    if(f>=622.){
        float impact=(.213+.787*smoothstep(621.7,623.98,f))*(1.-smoothstep(628.,639.,f));
        float limited=length(hot*float2(.844,1.23));
        float signal=exp2(-13.21*limited*limited);
        float soot=1.-smoothstep(.016,.211,limited+.243*(w.b-.5)+.192*(smoke.y-.5));
        c+=float3(.627,.133,.027)*impact*signal;
        c=mix(c,burn(.419+.757*(depth-.316)),soot*impact*.693);
        float bar=abs(hot.y+.375*hot.x-.019);
        float line=exp2(-184.*bar)*exp2(-4.41*abs(hot.x));
        c+=float3(.84,.487,.157)*line*envelope(f,623.9,1.047);
        c=mix(c,float3(.723,.615,.681),.151*whack);
    }
    return c;
}
