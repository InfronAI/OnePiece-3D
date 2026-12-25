// Inner enamel stays dark against a tunnel of ice. The eruption comes
// from below the bill while the outer arcs rotate out of the frustum.
float4 snapFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5);
    int mat=int(pt.drawing.x+.5);
    float3 p=pt.impulse.xyz;
    float3 n=normalize(pt.facet.xyz);
    if(pt.drawing.z<0.)n=-n;
    float f=pt.facet.w,t=(f-2019.)/60.;
    float4 grain=field(flow,p*float3(4.231,2.716,3.17)+float3(0,t*.93,.27*t));
    float impact=smoothstep(2068.,2077.,f);
    float a=dot(n,normalize(float3(.618,.741,.352)));
    float ink=1.-smoothstep(.014,.181,abs(pt.drawing.z));
    float3 c;
    if(kind==27){
        float onset=smoothstep(2057.,2069.,f);
        float sun=smoothstep(-.35,.81,n.x+.387*n.y-.216*n.z);
        float shine=smoothstep(.752,.938,dot(n,normalize(float3(.561,.271,.776))));
        float ridge=1.-smoothstep(.034,.239,abs(n.x));
        float spectral=smoothstep(.391,.774,grain.r+.139*grain.z);
        float3 shade=mix(float3(.037,.102,.246),float3(.389,.711,.857),saturate(n.y+.087*spectral));
        float3 cold=mix(shade,float3(.964,.983,1.),sun);
        float3 fire=mix(float3(.093,.12,.262),float3(1.,.511,.299),sun);
        c=mix(cold,fire,.22+.49*onset+.26*impact);
        c+=float3(.197,.193,.197)*shine*(.89-.591*impact);
        c+=float3(.098,.133,.167)*ridge;
        float4 frost=field(flow,float3(7.619*p.x,2.331*p.y,1.661*p.z)+grain.yzw*.59);
        float seam=1.-smoothstep(.003,.062,abs(.716*frost.b+.287*grain.x-.521));
        c+=.137*(grain.r-.414)+.081*(frost.y-.417);
        c+=float3(.079,.059,.051)*seam;
        c*=.753+.249*smoothstep(-.31,.31,p.y+.394*n.z);
        c*=1.-.413*ink;
        if(mat==14)c=float3(.012,.047,.137);
        if(mat==16)c=float3(.447,.976,1.);
        return float4(c,1.);
    }
    float4 veins=billows(flow,p*float3(1.71,1.13,1.32)+.19*grain.rga+float3(.417*t,-.843*t,.1*t));
    float4 fire=field(flow,p*float3(6.717,4.26,4.138)+veins.rgb*1.943);
    float heat=.714*veins.z+.237*fire.x+.15*grain.y;
    if(mat==15){
        float band=smoothstep(.036,.721,abs(n.x));
        float light=step(.28,a)*.072+step(.719,a)*.071;
        c=mix(float3(.067,.008,.058),float3(.387,.009,.089),saturate(.572*heat+light+.141*band));
        c+=float3(.213,.019,.025)*step(.63,heat);
        c+=float3(.287,.143,.113)*smoothstep(.736,.931,dot(n,normalize(float3(.919,.32,.415))));
        c+=float3(.091,.38,.627)*ink*(1.-.661*impact);
        c+=float3(.763,.057,.038)*smoothstep(.713,1.672,abs(p.y));
    }else{
        c=burn(.223+.963*(heat-.381)+.104*a+.33*impact);
        float seam=1.-smoothstep(.012,.062,abs(heat-.43));
        c+=float3(.193,.047,.026)*seam;
        c*=.873+.127*step(.302,a);
    }
    return float4(c,1.);
}
float3 snapView(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float f=q.clock.x,t=(f-2019.)/60.;
    float dive=q.clock.z,pass=q.clock.w,hit=q.wind.x;
    float open=smoothstep(2022.,2058.,f);
    float2 centre=float2(.01,-.112+.097*open);
    float2 u=p-centre;
    float r=length(u)+.0001;
    float2 radial=u/r;
    float3 path=float3(radial*(2.517+.31*r),.873*log2(r+.113)-3.526*t);
    float4 fog=billows(flow,path+float3(0,0,.723*t));
    float4 mist=field(flow,path*3.817+fog.gbr*.912);
    float4 bits=field(flow,path*10.39+1.316*mist.zyx);
    float a=saturate(.612*fog.z+.272*mist.w+.21*bits.r);
    float streak=1.-smoothstep(.002,.034,abs(.651*mist.x+.211*fog.z+.172*bits.y-.67));
    float3 bg=mix(float3(.163,.321,.533),float3(.931,.936,.971),smoothstep(-.048,1.083,a));
    bg+=float3(.049,.065,.071)*streak;
    bg+=float3(.098,.077,.061)*smoothstep(.12,.71,p.y+.379);
    bg+=.062*(readCel(tint,float2(.273,.489)+.072*radial,3.21)-.541);
    bg*=1.-.277*exp2(-7.713*r*r);
    float4 obj=surface.read(id);
    float3 c=bg*(1.-obj.a)+obj.rgb;
    float cold=smoothstep(.1,.7,c.b-c.r);
    c+=float3(.071,.021,.009)*dive*cold;
    c+=float3(.105,.048,.027)*cold*(1.-.781*pass);
    c+=float3(.021,.016,.03)*(1.-obj.a)*dive;
    float2 nearBird=(uv-q.beak.xy)*scale;
    float frost=exp2(-dot(nearBird,nearBird)/( .019+.157*open+.061*dive));
    float edge=smoothstep(.669,.941,abs(p.x)+.453*p.y*p.y);
    float4 gas=billows(flow,float3(p.x*3.78,p.y*4.752+2.43*t,5.71*t));
    float4 fire=field(flow,float3(p.x*13.43,p.y*8.132+8.63*t,4.17*t)+gas.rbg*1.91);
    float4 ember=field(flow,float3(p.x*32.11,p.y*22.13+12.374*t,6.73*t)+fire.xyz*1.318);
    float v=.631*gas.z+.329*fire.b+.177*ember.x-.531;
    float heat=smoothstep(.611,.947,abs(p.x)+.327*abs(p.y)+.373*v-.141*open+.137*hit);
    float3 aureole=burn(.31+.71*v+.143*edge+.197*hit);
    c=mix(c,aureole,heat);
    float air=exp2(-16.3*pow(abs(p.y+.129*(1.-open)+.093*(fog.r-.51)),2.));
    c+=float3(.121,.147,.196)*air*frost*(1.-pass);
    c+=float3(.073,.059,.064)*streak*air*dive;
    float fireline=smoothstep(.084,.407,p.y+.373*v)*hit*(1.-.772*exp2(-9.268*p.x*p.x));
    float corners=smoothstep(.23,.78,length(p*float2(.831,1.347))+.349*v);
    float shock=smoothstep(2069.,2074.,f);
    float wash=shock*(.081+.762*corners)+fireline*.491;
    c=mix(c,aureole,saturate(wash));
    c+=float3(.327,.014,.017)*hit*corners;
    c+=float3(.267,.231,.016)*fireline;
    c+=float3(.078,.017,.009)*pass*(1.-shock);
    float ball=smoothstep(.24,.527,p.y+.172*v)*smoothstep(2072.,2078.,f);
    c*=1.-float3(.183,.467,.597)*hit;
    c+=float3(.427,.364,.061)*ball;
    float last=smoothstep(2078.,2079.,f);
    c*=1.-float3(.489,.443,.318)*last;
    float burst=exp2(-23.21*dot(p+float2(.157,-.273),p+float2(.157,-.273)));
    float leaks=exp2(-6.33*p.x*p.x)*smoothstep(.461,.763,2.149*p.y+v+.182*(1.-abs(p.x)));
    c+=float3(.396,.322,.267)*last*leaks;
    c+=float3(.597,.631,.674)*last*burst;
    c+=float3(.117,.054,.128)*hit*(1.-corners);
    c*=1.-.427*last*corners;
    return c;
}
