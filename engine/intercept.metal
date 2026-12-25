// The same engraved network is visible from above the ridge and from the
// reverse angle, where heat propagates along the load-bearing seams.
float4 chaseIce(RimePoint pt,Flow flow){
    int type=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float f=pt.facet.w;
    float t=(f-2904.)/60.;
    float3 p=pt.impulse.xyz;
    float3 n=pt.facet.xyz;
    float light=dot(n,normalize(float3(-.437,.841,.249)));
    float rim=1.-smoothstep(.017,.211,abs(pt.drawing.z));
    if(type==19){
        float3 seed=p*float3(1.976,2.827,3.182)+float3(2.91,-1.718,.091)*t;
        float4 ore=billows(flow,seed);
        float4 k=field(flow,seed*3.991+ore.xzw*1.341);
        float4 rock=field(flow,seed*12.617+k.bgr*.889);
        float contrast=.331+.241*light+.962*(ore.g-.491)+.531*(k.x-.491)+.167*(rock.z-.513);
        float core=abs(.643*ore.x+.273*k.r+.091*rock.y-.511);
        float crack=1.-smoothstep(.009,.049,core);
        float3 c=mix(float3(.094,.006,.027),float3(.834,.023,.026),smoothstep(.134,.367,contrast));
        c=mix(c,float3(1.,.164,.018),smoothstep(.317,.715,contrast));
        c+=float3(.921,.193,.008)*crack;
        c+=float3(.337,.57,.091)*crack*smoothstep(.376,.619,contrast);
        c*=1.-.497*rim;
        if(mat==17)c=mix(float3(.454,.007,.017),float3(.981,.249,.023),.37*k.w+.636*crack);
        if(mat==9)c=float3(1.,.296,.043);
        if(mat==14)c=float3(.267,.018,.011);
        if(mat==3)c=float3(1.,.879,.143);
        return float4(c,1.);
    }
    float3 map=p*float3(.936,1.472,1.373);
    float4 a=billows(flow,map);
    float4 b=field(flow,map*4.871+a.rgb*.98);
    float4 grit=field(flow,map*12.816+1.17*b.zwy);
    float seam=abs(fract(.342*p.x+.519*p.y-.437*p.z+.34*a.g+.081*b.w)-.5);
    float lode=1.-smoothstep(.003,.026,seam+.006*(grit.b-.592));
    float contrast=.281+.414*abs(light)+.562*(a.b-.481)+.237*(b.z-.481)+.12*grit.w;
    float3 c=mix(float3(.026,.321,.647),float3(.441,.871,.997),smoothstep(-.131,.927,contrast));
    if(type==17){
        c+=float3(.092,.083,.032)*step(.764,contrast);
        c=mix(c,float3(.027,.462,.801),.21*smoothstep(.327,.637,a.y));
        if(mat==18)c*=float3(.61,.762,.87);
        return float4(c+float3(.169,.156,.127)*lode,1.);
    }
    float2 st=p.zy-float2(.183,1.469);
    float r=length(st);
    float angle=atan2(st.y,st.x);
    float spoke=angle*5.092958+.994*a.r+.31*b.y+.328*sin(5.0*angle+.899*r);
    float length=.487+1.727*random1(floor(spoke)+197.);
    float wave=.04+smoothstep(3001.,3029.,f)*2.4+.3*smoothstep(3029.,3061.,f);
    float reach=1.-smoothstep(-.116,.026,r-min(length,wave));
    float mark=abs(fract(spoke)-.591)*r;
    float split=(1.-smoothstep(.003,.023,mark))*reach;
    float branch=abs(fract(.29*r+.087*angle+.127*a.z+.026*b.w)-.468);
    split=max(split,(1.-smoothstep(.001,.008,branch))*reach*.698);
    float warm=smoothstep(3001.,3018.,f);
    float channel=abs(fract(.416*p.z+.129*p.y+.097*a.y+.023*b.g)-.45);
    float cut=1.-smoothstep(.006,.027,channel);
    float3 ore=mix(float3(.021,.005,.026),float3(1.,.319,.181),
                   saturate(.113+.846*a.x+.364*light-.314*cut));
    float shade=.713+.287*smoothstep(-1.94,.37,p.y);
    c=mix(c,ore,warm*.968);
    c+=float3(.28,.235,.169)*lode*(1.-warm);
    c+=float3(1.,.683,.384)*split;
    c+=float3(.681,.249,.071)*warm*(1.-smoothstep(.012,.142,mark))*reach;
    if(mat==18)c+=float3(.217,.192,.107);
    if(mat==1)c+=float3(.107,.106,.075);
    c+=float3(.113,.223,.213)*rim*(1.-warm);
    return float4(c*shade,1.);
}

float3 intercept(Image plate,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-2904.)/60.;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float2 hand=(uv-q.hand.xy)*scale;
    float2 centre=(uv-q.centre.xy)*scale;
    float4 layer=surface.read(id);
    float3 loc=float3(p*float2(1.313,2.519)+float2(.673,.326)*t,t*.281);
    float4 sky=billows(flow,loc);
    float4 cloud=field(flow,loc*4.323+1.362*sky.rbg);
    float4 detail=field(flow,loc*14.557+cloud.bgr);
    float3 shade=readCel(plate,float2(.171,.127)+.017*sky.rg,2.19);
    float a=.58*sky.z+.297*cloud.g+.144*detail.b;
    float3 air=mix(float3(.081,.192,.361),float3(.346,.491,.683),smoothstep(.254,.813,a));
    air+=.097*(shade-float3(.312,.519,.719));
    bool dive=f<2945.;
    float distance=length(hand);
    float flare=exp2(-5.674*distance*distance);
    float land=.413*envelope(f,2968.37,.891)+.213*envelope(f,2972.29,1.32);
    float join=envelope(f,3003.2,1.74);
    float lift=.687*envelope(f,2909.41,1.426)+.66*envelope(f,2919.23,1.33)
               +.631*envelope(f,2925.13,.793)+.518*envelope(f,2928.81,1.241)+.722*envelope(f,2932.1,1.623);
    float pivot=.937*envelope(f,2945.,.377)+.711*envelope(f,2953.1,.477)+.519*envelope(f,2960.87,1.641);
    float pass=.317*envelope(f,2975.,2.27)+.473*envelope(f,2983.35,1.226)
              +.326*envelope(f,2988.13,.876)+.926*envelope(f,2993.,.571);
    float drive=.851*envelope(f,3009.41,1.809)+.684*envelope(f,3016.24,1.264);
    float shake=land+join*.42+lift+pivot+pass+drive;
    if(shake>.013){
        float2 v=float2(.067,.036)*lift+float2(.063,.009)*(land+pass)+float2(.051,.088)*pivot+p*(.047*join+.126*drive);
        float4 sum=0.;
        for(int i=-8;i<=8;i++)sum+=surface.sample(linearSampler,uv+float(i)*v/8.);
        layer=mix(layer,sum/17.,min(.976,shake));
    }
    float3 mist=float3(p*float2(5.371,7.258)+t*float2(3.591,1.361),t*1.468);
    float4 fog=billows(flow,mist);
    float4 ink=field(flow,mist*3.633+1.437*fog.xzy);
    float density=smoothstep(.236,.674,.567*fog.w+.298*fog.x+.167*ink.b);
    if(dive){
        float close=q.clock.w;
        float water=.421*sky.y+.486*cloud.x+.093*detail.z;
        float3 deep=mix(float3(.018,.213,.427),float3(.229,.748,.956),water);
        deep+=.21*smoothstep(.573,.726,water);
        deep+=.047*(shade-float3(.32,.57,.71));
        float3 c=layer.rgb+deep*(1.-layer.a);
        float radius=(.145+.171*close);
        float light=exp2(-1.517*dot(hand,hand)/(radius*radius));
        c+=float3(.463,.083,.026)*light;
        c=mix(c,float3(.47,.861,.988),.142*density);
        float ash=density*exp2(-3.91*dot(centre,centre))*smoothstep(2920.,2929.,f);
        c=mix(c,float3(.334,.189,.251),.341*ash);
        c+=float3(.153,.027,.013)*close*flare;
        float breeze=smoothstep(2905.,2924.,f)*(1.-smoothstep(2930.,2938.,f));
        float area=.321+.618*breeze;
        c+=float3(.033,.173,.187)*area;
        c=mix(c,float3(.194,.767,.966),.149*breeze*(1.-ash));
        float billow=(.22+.78*ink.x)*exp2(-6.*dot(hand*float2(.731,1.61),hand*float2(.731,1.61)));
        c=mix(c,float3(.359,.187,.283),.346*billow*density);
        return c*(1.-.119*dot(p,p));
    }
    float3 c=layer.rgb+air*(1.-layer.a);
    float heat=smoothstep(2950.,2969.,f);
    float core=envelope(f,3013.,7.213);
    float shock=q.wind.x,reveal=q.wind.y;
    
    float3 smoke=mix(float3(.154,.318,.429),float3(.754,.841,.896),density);
    float spray=exp2(-4.138*dot(hand,hand))*envelope(f,2970.,5.131);
    c=mix(c,smoke,.511*spray*density);
    c+=float3(.106,.024,.012)*flare*heat;
    c+=float3(.123,.023,.009)*land;
    float blue=exp2(-3.74*dot(p+float2(.271,-.073),p+float2(.271,-.073)));
    c+=float3(.036,.133,.177)*blue*(1.-smoothstep(2967.,2974.,f));
    float transition=envelope(f,2945.,.417);
    c=mix(c,float3(.791,.494,.376),.551*transition);
    float wallHeat=exp2(-1.591*dot(centre,centre));
    c+=float3(.249,.163,.077)*join*wallHeat;
    c+=float3(.309,.127,.041)*core*(.313+wallHeat*.718);
    float pulse=1.-smoothstep(.353,.837,density+sin(14.76*t)*.083);
    float glow=.131+.179*pulse;
    c+=float3(.873,.111,.021)*glow*shock*wallHeat;
    c+=float3(.187,.026,.011)*reveal;
    float rubble=smoothstep(.365,.775,.369*fog.r+.367*fog.g+.321*ink.z);
    float after=smoothstep(3001.,3016.,f);
    c=mix(c,float3(.083,.018,.036),after*.392*rubble);
    c+=float3(.331,.193,.111)*after*wallHeat*pulse;
    float track=smoothstep(2973.,2991.,f)*(1.-smoothstep(2998.,3003.,f));
    c=mix(c,air,.194*track*density);
    c+=float3(.026,.052,.071)*track;
    float anticipation=envelope(f,2963.,8.913);
    c+=float3(.142,.018,.009)*anticipation*flare;
    c*=1.-float3(.278,.284,.211)*envelope(f,3001.,2.443);
    c+=float3(.106,.004,.002)*envelope(f,3009.,5.221);
    c+=float3(.089,.032,.041)*envelope(f,2978.,5.716);
    float hotPulse=envelope(f,3006.03,.871)+.67*envelope(f,3011.,.953)+.81*envelope(f,3015.72,.74);
    float rebound=envelope(f,3021.4,1.71)+.61*envelope(f,3031.32,1.39);
    float fissure=smoothstep(3002.,3011.,f);
    float halo=exp2(-1.76*dot(centre,centre));
    c+=float3(.218,.129,.062)*hotPulse*(.416+halo*.883);
    c+=float3(.224,.108,.041)*rebound*halo;
    c+=float3(.071,.049,.031)*fissure*halo;
    c=(c-.377)*(1.+.164*after)+.377;
    c*=1.-.149*dot(p,p);
    float stop=smoothstep(3064.33,3065.,f);
    c=mix(c,float3(.186,.661,.916),.527*stop);
    return c;
}
