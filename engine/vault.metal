// A side view just above the water. The glacier peaks are independently
// occluded by the ledge as it rolls under the defender's feet.
float4 vaultFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float3 p=pt.impulse.xyz,n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float light=dot(n,normalize(float3(-.58,.751,.427)));
    float rim=1.-smoothstep(.019,.143,abs(pt.drawing.z));
    if(kind==44&&mat!=22&&mat!=5){
        float3 c=mix(float3(.176,.546,.813),float3(.89,.991,1.),.561+.423*light);
        return float4(c+.313*rim,1.);
    }
    float3 q=p*float3(1.412,2.312,1.773);
    float4 cliff=billows(flow,q);
    float4 chip=field(flow,q*3.439+.82*cliff.zyw);
    float4 grit=field(flow,q*9.71+1.373*chip.wxy);
    float l=.372*light+.363*cliff.y+.184*chip.r+.083*grit.b;
    if(kind==43){
        if(mat!=6){
            float3 cold=mix(float3(.052,.251,.483),float3(.391,.681,.872),saturate(l+.27));
            return float4(mix(float3(.167,.369,.579),cold,.451)+rim*.087,1.);
        }
        float3 salt=float3(q.x*.817+3.917*q.y,q.y*1.417,q.z*.731);
        float4 frost=field(flow,salt*3.101+.613*cliff.zxy);
        float4 grain=field(flow,salt*11.91+.972*frost.wyx);
        float coast=.54*cliff.r+.303*chip.g+.184*grit.w+.083*(frost.b-.5);
        float shelf=step(.527,coast+.13*light);
        float3 c=mix(float3(.037,.173,.389),float3(.173,.476,.773),
                     saturate(.176+.311*shelf+.377*light+.631*(coast-.399)));
        float raised=.521*p.y+.371*light+.421*frost.y+.351*grain.g;
        float snow=.271*step(.973,raised)+.567*smoothstep(1.126,1.274,raised);
        float crest=1.-smoothstep(.013,.044,abs(coast-.624));
        c=mix(c,float3(.647,.841,.939),snow*.791);
        c+=float3(.161,.183,.174)*rim+float3(.073,.146,.111)*crest;
        float haze=smoothstep(5.,16.,-p.z);
        c=mix(c,float3(.403,.641,.841),.339*haze);
        return float4(c,1.);
    }
    float3 c=mix(float3(.029,.027,.076),float3(.241,.259,.363),saturate(l));
    c+=float3(.077,.091,.101)*rim;
    c+=float3(.173,.171,.214)*step(.41,light)*smoothstep(.481,.91,chip.b+.113*grit.r);
    return float4(c*.681,1.);
}

float3 overRocks(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-429.)/60.;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float2 fist=(uv-q.hand.xy)*scale;
    float2 hit=(uv-q.beak.xy)*scale;
    float2 soles=(uv-q.centre.xy)*scale;
    float2 body=soles+float2(0.,.86*q.centre.z);
    float camera=.037*(q.wind.x-19.83);
    float glide=smoothstep(454.,476.,f);
    float rise=smoothstep(477.,491.,f);
    float release=smoothstep(503.,517.,f);
    float3 skypos=float3(p.x*2.531+camera,p.y*5.991+.173*q.wind.y,t*.121);
    float4 sheet=billows(flow,skypos);
    float4 breeze=field(flow,skypos*4.261+1.123*sheet.zyx);
    float4 edge=field(flow,skypos*11.33+.987*breeze.wxy);
    float density=.694*sheet.r+.237*breeze.w+.121*edge.g;
    float gloom=saturate(.29+.71*smoothstep(.181,.773,density)+.26*p.y);
    float3 sky=mix(float3(.031,.057,.151),float3(.351,.479,.686),gloom);
    sky+=float3(.063,.089,.128)*smoothstep(.061,.447,p.y);
    sky+=float3(.081,.071,.049)*smoothstep(.641,.873,density+.117*edge.w);
    float dawn=exp2(-9.131*(p.y-.38)*(p.y-.38));
    sky+=float3(.021,.063,.071)*dawn;
    float4 obj=surface.read(id);
    float spear=1.-smoothstep(.008,.163,abs(obj.a-.754));
    float3 c=obj.rgb+(1.-obj.a)*(1.-spear)*sky;
    c=mix(c,sky,(1.-spear)*.033);
    float hot=smoothstep(.063,.374,c.r-c.b);
    float blow=smoothstep(444.,449.,f)*(1.-smoothstep(450.,461.,f));
    float flash=envelope(f,449.,2.047);
    float burst=smoothstep(445.,450.,f);
    float3 magmaPoint=float3(fist*float2(4.786,6.469),t*4.317);
    float4 plume=billows(flow,magmaPoint);
    float4 clinker=field(flow,magmaPoint*4.293+1.17*plume.zyx);
    float4 dust=field(flow,magmaPoint*12.346+.793*clinker.zyx);
    float heat=.649*plume.r+.267*clinker.y+.171*dust.z;
    float r=length(fist);
    float arc=length(hit)-.594*(heat-.53);
    float pressure=smoothstep(.597,.811,heat+.128*dust.y);
    float spark=1.-smoothstep(.002,.063,abs(arc-.257*burst));
    float core=(1.-smoothstep(.071,.246,r+.289*(heat-.539)))*blow;
    float hook=1.-smoothstep(.014,.063,abs(length(fist+float2(.241,.017))-.327-.081*(plume.y-.51)));
    core+=.514*hook*blow*smoothstep(-.317,-.041,fist.x)*smoothstep(.384,.703,heat);
    float3 fire=burn(.469+1.617*(heat-.549));
    c=mix(c,fire,core*(.517+.141*hot));
    c+=float3(.174,.027,.011)*hot;
    c+=float3(.364,.086,.047)*blow*exp2(-6.311*dot(body,body));
    c+=float3(.481,.274,.137)*flash*(spark+.561*pressure)*exp2(-4.671*dot(hit,hit));
    c+=float3(.139,.034,.019)*exp2(-77.*dot(fist,fist))*(1.-glide);
    // The glancing blow throws a tongue of flame around the shards.
    // The red wake at the back of the arm fades as it pulls forward.
    float recoil=smoothstep(445.,450.7,f)*(1.-smoothstep(453.,461.,f));
    float2 arm=mix(hit,fist,.47);
    float2 pivot=arm+float2(.063,-.117*recoil-.04);
    float theta=atan2(pivot.y,pivot.x);
    float mag=length(pivot);
    float3 curl=float3(pivot*float2(3.69,4.117),t*4.971);
    curl.xy+=float2(-pivot.y,pivot.x)*(.67-.43*recoil);
    float4 aureole=billows(flow,curl);
    float4 wisps=field(flow,curl*4.571+.791*aureole.zyx);
    float4 flint=field(flow,curl*10.173+1.637*wisps.zyx);
    float pyro=.617*aureole.y+.311*wisps.r+.119*flint.z;
    float edgeFlame=mag+.319*(pyro-.547)+.051*sin(4.7*theta+1.01*f);
    float radius=.131+.177*recoil;
    float ember=(1.-smoothstep(.029,.147,abs(edgeFlame-radius)))*
                smoothstep(-.193,.103,-pivot.x+.046)*smoothstep(.224,.559,pyro);
    float glow=exp2(-8.77*dot(pivot,pivot))*smoothstep(.341,.713,pyro);
    float vapor=smoothstep(436.,445.,f)*(1.-smoothstep(446.,454.,f));
    float2 trail=body-float2(.214,-.171-.147*pyro);
    float ignited=(1.-smoothstep(.018,.19,abs(trail.y+.24*trail.x+.311*(heat-.51))))*
                  smoothstep(-.213,.026,trail.x)*smoothstep(.38,.619,pyro);
    float3 torch=burn(.147+.713*smoothstep(.31,.71,pyro));
    c=mix(c,float3(.936,.057,.029),saturate(.77*vapor*ignited));
    c=mix(c,torch,recoil*saturate(.647*ember+.399*glow));
    c+=float3(.929,.339,.177)*flash*(.673*glow+.491*ember);
    c+=float3(.27,.049,.013)*blow*exp2(-12.3*dot(trail,trail));
    float haze=smoothstep(455.,463.,f)*(1.-smoothstep(477.,487.,f));
    float3 drift=float3((soles+float2(-.19,-.17))*float2(3.251,5.317),1.673*t);
    float4 wave=billows(flow,drift);
    float4 spray=field(flow,4.171*drift+.893*wave.zyw);
    float4 salt=field(flow,12.361*drift+1.134*spray.xzy);
    float tide=.649*wave.y+.331*spray.g+.089*salt.z;
    float lift=smoothstep(466.,472.,f)*(1.-smoothstep(477.,482.,f));
    float foam=(1.-smoothstep(.127,.381+.163*lift,abs(soles.y+.13+.089*lift+.491*(tide-.54))));
    float border=smoothstep(-.861,.194,soles.x);
    float3 fog=mix(float3(.131,.421,.633),float3(.897,.928,.976),smoothstep(.271,.773,tide));
    c=mix(c,fog,saturate(haze*foam*(.051+.687*border)*(.731+.649*lift)*smoothstep(-.482,-.181,soles.y)));
    float sprayRing=envelope(f,439.,2.27)+envelope(f,461.76,2.784)+envelope(f,474.3,2.451);
    c+=float3(.117,.166,.209)*foam*sprayRing*pressure;
    float dash=.67*envelope(f,438.,1.191)+.613*envelope(f,459.61,1.617)+.834*envelope(f,478.173,1.33);
    float exit=envelope(f,506.5,2.773);
    float cut=1.-smoothstep(429.,430.21,f);
    float swing=envelope(f,433.33,1.176)+envelope(f,444.46,1.913)+envelope(f,453.6,2.214);
    float strike=envelope(f,463.931,1.447)+envelope(f,474.381,1.413)+envelope(f,489.8,3.51);
    float pass=envelope(f,437.,1.773)+envelope(f,442.63,1.61)+.83*envelope(f,486.11,2.43);
    float smear=.487*dash+.47*exit+.241*flash+.919*cut+.522*swing+.53*strike+.236*pass;
    if(smear>.021){
        constexpr sampler taps(filter::linear,address::clamp_to_edge);
        float3 sum=0.;
        float2 span=float2(.067*smear+.161*cut,.024*exit+.019*dash+.017*pass);
        for(int i=-8;i<=8;i++){
            float4 b=surface.sample(taps,uv+span*(float(i)*.125));
            sum+=b.rgb+sky*(1.-b.a);
        }
        c=mix(c,sum/17.,saturate(smear*.887));
    }
    float edgeLight=smoothstep(.29,.76,p.y+.22*edge.w);
    c+=float3(.013,.024,.039)*edgeLight;
    float landing=1.-smoothstep(478.,481.,f)+smoothstep(489.,492.,f)-smoothstep(503.,505.,f);
    float2 boot=soles+float2(-.153,.041)*q.centre.z;
    float shadow=exp2(-19.*boot.x*boot.x-341.*boot.y*boot.y);
    c*=1.-float3(.34,.306,.267)*obj.a*(1.-hot)*landing*shadow;
    c+=float3(.219,.036,.011)*envelope(f,448.8,3.771)*exp2(-9.372*dot(hit,hit));
    c+=float3(.011,.033,.051)*envelope(f,519.,.641);
    c-=float3(.034,.047,.061)*envelope(f,459.,9.751);
    c*=1.-.019*rise;
    c*=1.-.063*glide;
    c+=float3(.024,.044,.06)*(1.-glide);
    c+=float3(-.013,-.013,-.023)*release;
    c+=.083*(readCel(tint,float2(.134,.153)+.061*sheet.rg,2.37)-float3(.166,.214,.356));
    return c;
}
