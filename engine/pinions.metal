// Heat comes into the quill through its thick root and recedes in flight.
float4 quillFace(RimePoint pt){
    float3 n=normalize(pt.facet.xyz);
    float4 t=pt.impulse;
    float seed=pt.facet.w;
    float shine=dot(n,normalize(float3(.173,-.47,-.84)));
    float3 c=mix(float3(.026,.322,.723),float3(.754,.951,1.),smoothstep(-.31,.939,shine));
    float edge=1.-smoothstep(.018,.062,t.y);
    float value=.272+.35*shine+.21*seed-.329*t.x;
    float3 lava=burn(value+.273*pt.drawing.y);
    float k=.417*pt.drawing.x+.411*pt.drawing.y+.174*(1.-t.x);
    c=mix(c,lava,smoothstep(.367,.521,k));
    c+=float3(.22,.227,.248)*edge;
    c*=1.-.47*smoothstep(.831,.98,t.y);
    if(pt.drawing.w>10.5){
        float u=pt.drawing.y;
        float melt=.23+.404*u+.296*(seed-.5);
        float skew=sin(t.x*27.+t.y*13.+t.w)*.038+.03*cos(61.*t.x+t.y*34.+seed*12.);
        float cut=t.x+skew-melt-.176*abs(.54-t.y);
        float heat=1.-smoothstep(-.006,.013,cut);
        float light=.268+.36*shine+.235*seed+.126*edge;
        float3 ice=mix(float3(.014,.265,.642),float3(.81,.973,1.),smoothstep(.23,.813,light+.074*skew));
        ice+=float3(.252,.377,.36)*smoothstep(.12,.53,t.x)*seed;
        float3 blaze=burn(light-.136+.29*(1.-t.y));
        c=mix(ice,blaze,heat);
        float line=1.-smoothstep(.004,.062,abs(cut));
        c+=float3(.417,.211,.076)*line;
        c*=1.-.392*smoothstep(.924,.985,t.y);
        c+=float3(.17,.173,.169)*edge;
    }
    float alpha=pt.drawing.z;
    return float4(c*alpha,alpha);
}
float3 burningWing(Image image,Image crystal,uint2 id,float2 uv,float2 pt,float2 jaw,float f,Flow flow){
    // The low-pressure wake carries fire in a radial fan. Its origin
    // follows the tooth in take coordinates, before lens motion. The two
    // pauses in the head movement briefly arrest the larger eddies.
    float clock=f-3635.-3.68*saturate((f-3676.)*.25)-1.81*saturate((f-3682.)*.5);
    clock-=4.221*saturate((f-3686.)/6.);
    clock-=1.46*saturate((f-3666.)*.36);
    float t=clock/60.;
    float2 p=(pt-jaw)*float2(1.777778,1.);
    float dist=length(p);
    float2 ray=(p+float2(.008,.018))/max(.105,dist+.04);
    float closing=smoothstep(3646.,3652.,f);
    float snap=envelope(f,3648.,4.457);
    float press=smoothstep(3649.,3687.,f);
    float twist=smoothstep(3676.,3696.,f);
    float plume=smoothstep(3691.,3701.,f);
    float recoil=envelope(f,3696.,1.64);
    float3 h=float3(ray*2.16+p*float2(3.01,3.13),dist*3.394-4.56*t);
    float4 rolls=billows(flow,h);
    float4 rip=field(flow,h*3.21+float3(1.34*rolls.r,1.63*rolls.w,.173*rolls.g));
    float4 scale=field(flow,h*9.43+1.93*rip.xzy);
    float4 wakes=billows(flow,float3(5.142*pt+float2(1.003,1.632)*t,.8*t));
    float wave=.586*(rolls.x-.481)+.141*(rip.g-.48)+.063*(scale.z-.469);
    float falloff=.114*ray.y-.057*ray.x;
    float boundary=dist-.114-.136*press-.172*twist-.219*plume-falloff-wave;
    float heat=(1.-smoothstep(-.043,.144,boundary))*closing*(1.-.31*envelope(f,3649.,3.6));
    // Streaks occur on the closing and twist only. Protect the ink at
    // the centre of the shot by accumulating along the local ejection ray.
    float shift=envelope(f,3654.81,2.17)*.591+.547*envelope(f,3681.69,1.516);
    float sweep=min(1.,.99*snap+.932*recoil+shift);
    float3 c=readCel(image,pt,.114+envelope(f,3654.,3.91)*.81);
    if(sweep>.01){
        float3 echo=0.;
        float len=.129*snap+.149*recoil+.153*shift;
        float2 blur=mix(ray*float2(.61,1.),float2(-.266,.988),.238+.633*recoil);
        for(int i=-4;i<=4;i++)echo+=readCel(image,pt+blur*(float(i)*.131*len),1.23+sweep);
        c=mix(c,echo/9.,sweep);
    }
    float value=luma(c);
    float hot=smoothstep(.007,.148,c.r-c.b);
    float blue=smoothstep(.051,.194,c.b-c.r);
    float wing=blue*smoothstep(.38,.73,value);
    float ink=smoothstep(.041,.309,value);
    float3 fur=float3(c.r*1.168+.096*ink,c.g*.647,c.b*.475);
    float tone=.291*rolls.g+.57*c.r+.273*value-.097;
    float3 lacquer=burn(tone+.216*(rip.z-.47));
    float active=smoothstep(.391,.865,c.r+.361*wave);
    fur=mix(fur,lacquer,.443*active);
    c=mix(c,fur,hot);
    float3 cold=float3(.534*c.r,c.g*1.037,c.b*1.192);
    cold=mix(cold,float3(.011,.532,.913)+.382*wakes.g,.269*wing);
    c=mix(c,cold,blue);
    float d=dot(c,float3(.23,.68,.09));
    c=mix(float3(d),c,1.036);
    // Directional cracks reach the flight feathers before the orange veil.
    float longTip=abs(rolls.z*.591+rip.w*.346+scale.g*.074-.488);
    float seam=1.-smoothstep(.001,.031,longTip);
    float flood=smoothstep(.429,.554,.416*rolls.b+.482*rip.z+.141*scale.b-.2*boundary);
    float a=.558+.477*wave+.228*(rip.r-.5)+.228*flood-.414*boundary;
    float3 blade=burn(a-.145);
    float3 stuff=mix(float3(.752,.048,.023),blade,.671+.279*flood);
    float flicker=smoothstep(.174,.81,heat+.364*wave);
    float gleam=exp2(-12.3*dist)*closing;
    float under=smoothstep(-.043,.083,p.y+.22*wave+.031*plume);
    float coating=(.4+.53*flood)*heat*(.136+.864*under);
    float preserve=1.-.913*(1.-plume)*(1.-under)*smoothstep(.17,.52,1.-value);
    c=mix(c,stuff,coating*preserve);
    float ring=1.-smoothstep(.021,.089,abs(boundary-.073));
    float edge=seam*flicker*(.287+.713*flood)+.116*ring*heat;
    c+=float3(.452,.217,.033)*edge*(.18+.82*under);
    c+=float3(.44,.23,.09)*gleam*under;
    c+=float3(.181,.061,.026)*exp2(-4.2*dist)*closing*under;
    // A hot front rolls past the camera at the end of the draw. Its
    // cool leading tips stay blue, exposing the inner orange spines.
    if(f<3658.){
        float touch=envelope(f,3648.5,2.581);
        float haze=envelope(f,3648.,1.909);
        float3 vapor=mix(float3(.914,.212,.119),float3(.117,.636,.928),
                         smoothstep(.127,.742,1.-uv.x+.18*(wakes.r-.5)));
        c=mix(c,vapor,.259*haze*(.327+.673*wakes.b));
        float3 ice=float3(.074,.612,.928)+.139*wakes.b;
        float scale=1.-smoothstep(.194,.681,uv.x+.226*(wakes.r-.439));
        float shade=smoothstep(.43,.67,uv.y+.516*(wakes.r-.48)+.073*uv.x);
        float wipe=(.181+.457*scale)*shade*touch;
        wipe+=.343*envelope(f,3647.87,1.61)*smoothstep(-.251,.69,.741-uv.x+.197*(wakes.y-.437));
        c=mix(c,ice,wipe);
    }
    float2 u=(uv-.5)*float2(1.761,1.);
    float screenWave=smoothstep(3684.,3696.,f);
    float2 flameField=float2(u.x-.29*u.y,u.y+.147*u.x);
    float clock2=f+4.77*(1.-saturate((f-3686.)/6.));
    float2 slant=flameField+float2(.014,.091)*(clock2-3699.);
    float4 outer=field(flow,float3(slant*float2(5.4,1.89),.059*clock));
    float4 flame=billows(flow,float3(slant.x*8.71+.831*outer.z,slant.y*2.13,2.37*t));
    float4 teeth=field(flow,float3(slant.x*34.,slant.y*6.,3.11*t)+1.538*flame.rbg);
    float corona=.879*(flame.r-.49)+.519*(teeth.z-.5)+.354*(outer.y-.5);
    float shelf=flameField.y-.409+twist*.31+corona;
    float sheet=1.-smoothstep(.113,.268,abs(shelf)+.053*wave);
    if(f>3683.){
        float wake=smoothstep(-.409,.332,-shelf);
        float3 front=burn(.64+.709*corona+.194*sheet);
        float3 cool=mix(float3(.014,.179,.479),float3(.676,.929,.999),
                        smoothstep(.127,.804,outer.y+.311*(teeth.g-.37)));
        float frost=1.-smoothstep(-.041,.393,shelf-.241);
        float3 crown=mix(front,cool,frost);
        float fill=.617+.136*sheet+.109*wake;
        c=mix(c,crown,screenWave*fill);
    }
    if(f>=3646.){
        float4 quill=crystal.read(id);
        float opacity=.588+.21*screenWave-.31*snap-.241*recoil;
        float group=clamp(.763+.551*(flame.y-.492)+.223*(teeth.w-.5),.43,1.);
        opacity*=mix(1.,group,screenWave);
        c=mix(c,c*(1.-quill.a)+quill.rgb,opacity);
    }
    if(f>3683.){
        float ridge=1.-smoothstep(.019,.09,abs(corona-.051)+.084*abs(shelf));
        float tongues=smoothstep(-.07,.14,shelf+.502*corona);
        float3 fire=burn(.673+.85*corona+.17*sheet+.195*ridge);
        float cast=screenWave*(.353+.363*teeth.z)*tongues;
        c=mix(c,fire,cast);
        c+=float3(.24,.132,.028)*ridge*cast;
    }
    // Preserve a dark cast at the near side of the muzzle.
    float mask=1.-smoothstep(.104,.553,p.x-.48*p.y);
    float shadow=smoothstep(3684.,3692.,f)*(1.-smoothstep(3691.,3699.,f));
    c*=1.-.467*shadow*(1.-mask);
    c*=1.-.207*dot(uv-.5,uv-.5);
    return c;
}
