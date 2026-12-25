// Give the suspended ice a matte centre and a narrow reflecting lip. The
// exit shot is in open air, so the lower facets reflect the dark water.
float4 parryIce(RimePoint pt,Flow flow){
    float3 n=normalize(pt.facet.xyz);if(pt.drawing.z<0.)n=-n;
    float3 cell=pt.impulse.xyz;
    float age=pt.impulse.w;
    float shine=dot(n,normalize(float3(-.627,.531,.607)));
    float back=dot(n,normalize(float3(.314,.61,-.59)));
    float band=.132*step(.164,shine)+.443*step(.297,shine)+.253*step(.773,shine);
    float line=1.-smoothstep(.04,.351,abs(pt.drawing.z));
    float blue=saturate(.191+.573*band+.21*shine+.11*back+.13*cell.y+.062*cell.x);
    float3 c=mix(float3(.049,.198,.423),float3(.451,.893,1.),blue);
    int mat=int(pt.drawing.x+.5);
    if(mat==10)c=mix(c,float3(.047,.389,.693),.43);
    if(mat==6)c=mix(c,float3(.873,.967,1.),.362+.341*step(.33,shine));
    // Irregular growth planes cut across the fault network. Tie everything
    // to unbroken ice coordinates, independent of the shot's handheld roll.
    float4 lake=billows(flow,cell*3.182+1.372);
    float4 grain=field(flow,cell*13.94+1.637*lake.xyz);
    float seam=abs(fract(dot(cell,float3(1.5,-2.738,1.173))+.446*lake.x+.058*grain.y)-.5);
    float hairline=1.-smoothstep(.002,.028,seam);
    float shelf=.82*cell.z-.6*cell.x+.37*cell.y+.48*lake.z+.08*grain.y;
    float reflection=smoothstep(.02,.053,shelf)*(1.-smoothstep(.066,.124,shelf));
    float dark=smoothstep(.134,.277,shelf)*(1.-smoothstep(.361,.588,shelf));
    c*=.968+.21*(lake.x-.5)-.27*dark;
    c+=float3(.144,.253,.253)*hairline*(.328+.81*grain.w);
    c=mix(c,float3(.753,.977,1.),.601*reflection);
    if(mat==6)c+=float3(.26,.12,.07)*smoothstep(.366,.892,.7*cell.x+.53*grain.y);
    float glow=exp2(-.18*age*age)*(.17+.83*smoothstep(-.369,.51,cell.x));
    c+=float3(.126,.421,.51)*exp2(-.069*(age+2.91)*(age+2.91))*(mat==6?1.:.23);
    c=mix(c,float3(1.,.427,.17),glow*.681);
    c+=float3(.301,.171,.081)*glow*step(.317,n.y);
    c+=float3(.218,.231,.169)*step(.66,shine)+float3(.214,.36,.291)*line;
    return float4(c,1.);
}
float4 looseIce(RimePoint pt,Flow flow){
    float3 p=pt.impulse.xyz;
    float3 n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float4 cell=billows(flow,p*3.17);
    float4 vein=field(flow,p*13.87+1.167*cell.xyz);
    float4 dust=field(flow,p*31.674+vein.wyz*1.498);
    float value=dot(n,normalize(float3(.331,.819,.23)))*.361+.61;
    float tint=.114*(cell.x-.461)+.082*(vein.y-.571);
    float3 c=mix(float3(.073,.274,.507),float3(.326,.787,.958),saturate(value+tint));
    c+=.161*float3(.819,.956,1.)*smoothstep(.547,.823,value+.086*vein.z);
    float span=abs(fract(.741*p.x-.423*p.y+.487*p.z+.231*cell.g+.044*vein.g)-.5);
    float line=1.-smoothstep(.002,.013,span+.004*(dust.x-.5));
    c+=float3(.193,.216,.233)*line;
    float rim=1.-smoothstep(.041,.207,abs(pt.drawing.z));
    c=mix(c,float3(.617,.946,1.),rim*.579);
    float blue=smoothstep(2245.,2271.,pt.facet.w);
    c*=1.-.223*blue*(1.-smoothstep(.183,1.18,p.y));
    return float4(c,1.);
}

float3 crashThrough(Image plate,Image under,Image layer,uint2 id,float2 uv,float2 pt,bool linked,
                    Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-2191.)/60.;
    float lift=q.clock.y,recoil=q.clock.z,release=q.clock.w;
    float2 scale=float2(1.7611,1.);
    float2 screen=(uv-.5)*scale;
    float3 p=float3(screen*float2(1.861,3.631)+q.wind.xy*2.56,1.94+t*.247);
    float4 steam=billows(flow,p);
    float4 smoke=field(flow,p*3.171+1.065*steam.yzw);
    float4 grit=field(flow,p*11.93+.887*smoke.bgr);
    float density=.627*steam.y+.228*smoke.x+.132*grit.g;
    float3 sky=mix(float3(.079,.159,.289),float3(.327,.497,.733),smoothstep(.313,.753,density));
    float3 tint=readCel(plate,float2(.446,.099)+.048*sin(p.xy*2.49),2.86);
    sky+=.086*(tint-float3(.361,.599,.787));
    float4 body=layer.read(id);
    float2 fog=(uv-q.centre.xy)*scale;
    bool ink=f>=2208.&&f<2221.;
    float3 color;
    float flash=envelope(f,2207.,1.463);
    if(ink){
        float3 source=linked?hookPass(plate,under,pt,f):readCel(plate,pt);
        source=source*float3(.916,.953,1.)+float3(.014,.063,.101);
        float dust=smoothstep(.227,.651,density+.34*(1.-uv.y));
        float a=.838-.371*smoothstep(2208.,2214.,f);
        source*=float3(.801,.803,.814)+.149*smoothstep(2208.,2215.,f);
        float4 glass=0.;
        float drag=.013*envelope(f,2209.,3.819);
        for(int j=-3;j<=3;j++)glass+=layer.sample(linearSampler,uv+float2(.333,-.043)*float(j)*drag);
        glass=glass/7.;
        color=source*(1.-glass.a*a)+glass.rgb*a;
        color=mix(color,sky,(.134+.178*flash)*dust);
    }else{
        float late=smoothstep(2256.,2268.,f);
        sky*=1.-.143*late;
        float bottom=smoothstep(.453,.94,uv.y+.273*(smoke.r-.47));
        float high=1.-smoothstep(.008,.317,uv.y+.31*(smoke.g-.5));
        sky=mix(sky,float3(.324,.697,.912),bottom*(.647-.523*late));
        float3 fogColor=mix(float3(.45,.697,.876),float3(.822,.921,.946),steam.b);
        float reveal=1.-smoothstep(2191.,2194.,f);
        float dust=1.-smoothstep(.193,.441,length(fog)+.537*(steam.y-.49)+.147*(smoke.g-.483));
        float puff=envelope(f,2241.1,3.833);
        float a=.28*lift*(1.-recoil);
        float boundary=high*smoothstep(.19,.652,smoke.b);
        float4 blur=body;
        float whip=.51*envelope(f,2207.32,.826)+.387*envelope(f,2204.41,1.61)+.582*envelope(f,2226.97,1.88)+
              .44*envelope(f,2234.,1.72)+.85*envelope(f,2240.57,1.936)+.431*envelope(f,2265.9,1.68);
#ifdef PERFORMANCE_PASS
        whip*=.479;
        puff*=.61;
        a*=.56;
#endif
        if(whip>.018){
            float2 dir=float2(-.065,.022)*whip;
            float4 accum=0.;
            for(int i=-8;i<=8;i++)accum+=layer.sample(linearSampler,uv+dir*(float(i)/8.));
            blur=mix(body,accum/17.,min(.934,whip*1.213));
        }
        color=sky*(1.-blur.a)+blur.rgb;
        color=mix(color,fogColor,.13*boundary+.133*bottom);
        color=mix(color,float3(.433,.789,.927),dust*(.571*puff+a));
        color=mix(color,fogColor,reveal*(.242+.263*bottom));
        color+=float3(.11,.124,.141)*envelope(f,2197.,5.36);
        color+=float3(.159,.16,.164)*envelope(f,2228.,10.31);
        color+=float3(.068,.074,.086)*release*mix(1.,.14,blur.a);
        color*=1.-.089*release*blur.a;
        color*=1.-.176*envelope(f,2248.,7.88);
        float2 arm=(uv-q.hand.xy)*scale;
        float charge=exp2(-32.*dot(arm,arm))*lift*(1.-recoil);
        color+=float3(.139,.241,.317)*charge;
        float gleam=exp2(-15.*dot(fog,fog))*envelope(f,2247.,1.952);
#ifdef PERFORMANCE_PASS
        color+=float3(.103,.181,.217)*gleam;
        float2 h=(uv-q.beak.xy)*scale;
        float warm=exp2(-81.*dot(h,h))*envelope(f,2242.71,2.173);
        color+=float3(.587,.177,.054)*warm;
#else
        color+=float3(.214,.326,.4)*gleam;
#endif
    }
    // The frost is in front of both views. Use one drawing or one rig
    // at a time so that no limb is exposed twice when the angle changes.
    if(f>=2206.&&f<2210.){
        float front=.877-.271*(f-2206.);
        float edge=uv.x-front+.249*(uv.y-.51)+.256*(steam.y-.50)+.146*(smoke.g-.5);
        float translucent=1.-smoothstep(.009,.493,abs(edge));
        float belt=1.-smoothstep(.021,.211,abs(edge)+.066*(grit.b-.5));
        float3 crystal=mix(float3(.173,.468,.767),float3(.659,.854,.989),smoke.y);
        float frost=smoothstep(.23,.681,.651*steam.w+.461*grit.b);
        float v=envelope(f,2207.575,1.084);
        color=mix(color,crystal,v*(.481*translucent+.518*belt*frost));
    }
    color+=float3(.11,.171,.273)*flash*exp2(-16.64*dot(fog-float2(.229,0.),fog-float2(.229,0.)));
    return color;
}
