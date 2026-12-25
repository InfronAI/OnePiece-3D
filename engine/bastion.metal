// Basalt stays dark on the knuckles. Incandescent seams run underneath
// the crust. A second field carries heat upstream towards the cuff.
float4 basaltFist(RimePoint pt,Flow flow){
    float3 local=pt.impulse.xyz;
    float t=(pt.facet.w-121.)/60.;
    int mat=int(pt.drawing.x+.5);
    if(mat==14)return float4(.218,.028,.074,1.);
    if(mat==3)return float4(1.,.771,.164,1.);
    if(pt.drawing.y>5.5){
        float3 pos=local*float3(1.291,.71,1.327);
        float4 a=billows(flow,pos);
        float4 b=field(flow,pos*3.77+a.zyw*1.237);
        float3 c=mix(float3(.027,.032,.063),float3(.283,.121,.135),
                     smoothstep(.39,.673,.718*a.w+.276*b.x));
        float fault=fract(local.x*.794+1.14*local.z+.311*a.z+.151*b.x);
        float seam=1.-smoothstep(.002,.033,min(fault,1.-fault));
        c+=float3(.776,.146,.019)*seam*(.42+.73*a.r);
        float shade=exp2(-4.47*length(local.xz-float2(3.67,-.38)));
        c*=1.-.417*shade;
        return float4(c,1.);
    }
    float3 p=local*float3(1.38,1.87,1.69)+float3(1.61,-.33,.172)*t;
    float4 lava=billows(flow,p);
    float4 skin=field(flow,p*3.19+1.61*lava.yxz);
    float4 ash=field(flow,p*10.41+1.771*skin.xyz);
    float lambert=dot(pt.facet.xyz,normalize(float3(-.32,-.943,.174)));
    float temp=.374+.243*lambert+.234*(skin.x-.5)+1.128*(lava.y-.536)+.114*(ash.w-.42);
    float line=abs(.751*lava.g+.258*skin.w+.136*ash.y-.561);
    float crack=1.-smoothstep(.004,.044,line);
    float3 melt=burn(temp+.421*crack);
    float3 crust=mix(float3(.018,.029,.047),float3(.296,.037,.054),smoothstep(.167,.421,temp));
    float3 c=mix(crust,melt,smoothstep(.319,.431,temp+.339*crack));
    if(pt.drawing.w==14.){
        float3 n=pt.facet.xyz*(pt.drawing.z<0.?-1.:1.);
        float pool=.437+.297*dot(n,normalize(float3(-.476,-.825,.309)));
        pool+=.714*(lava.g-.516)+.261*(skin.r-.471)+.071*crack;
        float plates=smoothstep(.16,.34,pool);
        float3 black=mix(float3(.096,.034,.064),float3(.413,.036,.056),smoothstep(.06,.284,temp));
        float3 mass=mix(black,burn(pool),plates);
        c=mix(c,mass,.73*smoothstep(.0,4.,t));
    }
    c*=1.-.47*(1.-smoothstep(.01,.193,abs(pt.drawing.z)));
    return float4(c,1.);
}

float3 blockade(Image image,Image geometry,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float t=q.clock.x,sec=t/60.;
    float hit=q.clock.y,recoil=q.clock.z,lift=q.clock.w;
    float2 scale=float2(1.7611,1.);
    float2 pos=(uv-.5)*scale;
    float first=1.-smoothstep(.0,5.,t);
    float horizon=.872+.017*(uv.x-.31)-.021*lift;
    float2 tap=float2(.554,.049)+float2(pos.x*.411,uv.y*.258);
    tap.x+=first*.057;
    float3 sky=readCel(image,tap,1.531)*float3(.956,.988,1.073);
    float4 broad=billows(flow,float3(pos*float2(3.51,4.41)+float2(1.201,-.357)*sec,.669*sec));
    float4 wind=field(flow,float3(pos*float2(7.131,23.01)+float2(1.904,.517)*sec,sec)+1.231*broad.zyx);
    float4 windlet=field(flow,float3(pos*float2(21.123,64.13),2.671*sec)+1.69*wind.xyw);
    float roll=.526*broad.y+.318*wind.r+.18*windlet.z;
    sky=mix(sky,float3(.105,.211,.312),.717);
    sky+=float3(.136,.139,.173)*smoothstep(.23,.72,roll);
    float3 wake=readCel(image,float2(.5+.61*pos.x,.897+.23*(uv.y-.86)),.71);
    float rippled=uv.y-.014*wind.y+.009*windlet.z;
    float salt=field(flow,float3(pos.x*8.,rippled*92.-2.731*sec,1.74*sec)).y;
    float3 sea=mix(float3(.102,.302,.606),float3(.372,.715,.853),saturate(roll+.626*(salt-.51)));
    sea+=float3(.23,.25,.21)*smoothstep(.687,.797,.58*salt+.53*roll);
    wake=mix(wake,sea,.691)+float3(.096,.131,.175)*smoothstep(.459,.613,roll);
    float rim=uv.y-horizon+.095*(wind.w-.53);
    float mist=1.-smoothstep(.009,.071,abs(rim));
    sky+=float3(.081,.049,.032)*lift*(.41+.677*roll);
    float3 c=mix(sky,wake,smoothstep(-.039,.021,rim));
    float4 surface=geometry.read(id);
    c=surface.rgb+(1.-surface.a)*c;
    c+=float3(.156,.239,.289)*mist*(.267+.621*wind.b);
    float waterline=uv.y-.941-.064*(wind.g-.31)-.036*(broad.x-.524);
    c=mix(c,wake,smoothstep(-.037,.023,waterline));
    c+=float3(.374,.413,.417)*mist*smoothstep(.491,.613,roll)*.39;
    // A pulse propagates into the ice. After the arm is retracted the
    // hot cavity stays visible through the streaming fragments.
    float2 scar=(uv-q.centre.xy)*scale;
    float2 front=(uv-q.beak.xy)*scale;
    float2 shaft=(q.hand.xy-q.beak.xy)*scale;
    float u=saturate(dot(front,shaft)/max(.0001,dot(shaft,shaft)));
    float core=q.wind.y*q.beak.z;
    float pressure=length(front-shaft*u)/max(.01,core);
    float2 warped=scar*float2(.82,.983);
    float3 q0=float3(warped*(4.91-1.842*hit),1.316*sec);
    float4 fog=billows(flow,q0*3.51+float3(.78,2.847,1.316)*sec);
    float4 curl=field(flow,q0*9.31+fog.bgr*2.771);
    float4 grain=field(flow,3.76*q0*9.31+curl.gbr*1.24);
    float wave=(.697*roll+.303*fog.b-.49);
    float bright=.076*smoothstep(1.,8.,t)+.159*hit+.041*recoil;
    float dist=length(warped)-bright+.237*(fog.g-.49)+.086*(curl.y-.5);
    float edge=1.-smoothstep(.008,.089,abs(dist));
    float base=1.-smoothstep(-.106,.097,dist);
    float heat=smoothstep(3.,19.,t);
    c+=float3(.086,.043,.019)*smoothstep(.184,.744,roll);
    float intensity=.47+.536*(fog.r-.443)+.227*(curl.z-.5)+.13*(grain.b-.5)-1.533*dist;
    float3 flame=burn(intensity);
    float3 steam=mix(float3(.492,.452,.471),float3(.963,.818,.634),
                     smoothstep(.227,.693,roll+wave));
    float3 explosion=mix(flame,steam,.381+.517*saturate(edge)*curl.y);
    float burst=heat*(.239+.314*recoil)*base;
    float protect=smoothstep(.642,1.28,pressure);
    c=mix(c,explosion,burst*(.216+.784*protect));
    float halo=exp2(-59.*dot(scar,scar));
    c+=float3(.741,.348,.117)*(halo*.684+.191*edge)*heat*(.281+.719*protect);
    c+=float3(.341,.053,.014)*exp2(-1.913*pressure);
    float flare=1.-smoothstep(.19,1.36,abs(pressure-1.13)+wave);
    c+=float3(.136,.037,.016)*flare*smoothstep(.1,.61,roll);
    float3 trail=burn(.46+.45*(roll-.526)+.223*wave);
    float ash=smoothstep(.51,.691,.563*wind.r+.411*windlet.w+.183*wind.y);
    c=mix(c,trail,ash*flare*protect*.431);
    float shine=exp2(-2.3*dot(pos,pos));
    c+=float3(.116,.076,.027)*shine*(1.-smoothstep(1.,8.,t));
    c+=float3(.067,.018,.005)*hit*(1.-lift);
    return c;
}

// Fracture heat is evaluated in the rest coordinates of the slab. After
// the fracture passes, each broken lip goes from yellow glass to cyan.
float4 hewnIce(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5);
    int mat=int(pt.drawing.x+.5);
    float f=pt.facet.w+29.;
    float3 n=pt.drawing.z<0.?-pt.facet.xyz:pt.facet.xyz;
    float3 p=pt.impulse.xyz-float3(-1.607,1.579,.076);
    float4 shear=billows(flow,p*float3(1.34,.79,1.46)+float3(7.22,6.19,.57));
    float4 line=field(flow,p*float3(5.51,2.064,3.712)+1.123*shear.yxw);
    float4 branches=field(flow,p*16.1+.719*line.zyw);
    float d=length(p.yz*float2(.859,1.))+.183*(shear.x-.48)+.081*(line.b-.52);
    float3 warm=float3(1.,.752,.304);
    if(kind==123){
        float4 coal=billows(flow,p*4.161+float3(.01,-.076,.018)*(f-177.));
        float k=.911+.448*(coal.y-.49)-.196*d+.194*(branches.g-.47);
        float3 c=burn(k);
        if(mat!=2)c=mix(float3(.271,.078,.093),c,.26+.536*step(.58,coal.w));
        return float4(c,1.);
    }
    float face=dot(n,normalize(float3(.224,.651,.764)));
    float edge=1.-smoothstep(.029,.22,abs(pt.drawing.z));
    float l=.263*step(.41,face)+.177*step(.82,face)+.628*shear.b+.261*(line.x-.49);
    float3 ice=mix(float3(.031,.351,.64),float3(.521,.936,1.),saturate(l));
    float line1=fract(.521*p.z+1.331*p.y+1.786*p.x+.241*shear.w+.119*line.g+.034*branches.x);
    float vein=1.-smoothstep(.002,.023,min(line1,1.-line1));
    float hot=smoothstep(159.,163.,f)*(1.-smoothstep(-.17,.27,d-.206-1.314*smoothstep(163.,178.,f)));
    float lip=float(mat==18);
    float age=max(0.,pt.impulse.w);
    float strength=hot*(1.-smoothstep(1.2,17.2,age));
    float3 c=ice*(.993-.27*lip)+float3(.193,.164,.169)*vein;
    float3 core=mix(warm,float3(1.,.277,.087),smoothstep(.27,.63,line.z)*.53+lip*.41);
    c=mix(c,core,strength*(.742+.218*shear.b));
    c+=float3(.422,.236,.077)*strength*(.366+.627*vein+lip*.274+.48*step(.625,face));
    c+=float3(.68,.731,.807)*(edge*.197+.171*step(.93,face));
    c*=1.-.338*edge*(1.-strength);
    return float4(c,1.);
}

// Light crosses the intact slab before the pressure front. It also
// colours the outcrop that is in front of the core in the side view.
float3 transmitted(float3 c,RimePoint pt,Flow flow,float4 shear,float4 crack,float vein,float facet){
    float f=pt.facet.w+29.;
    if(f<159.)return c;
    float3 p=pt.impulse.xyz-float3(-1.431,1.871,1.73);
    float4 grit=field(flow,p*float3(9.284,7.216,4.691)+1.371*crack.xzy);
    float radius=length(p*float3(1.123,1.038,.317));
    radius+=.236*(shear.b-.48)+.251*(crack.g-.41)+.113*(grit.w-.512);
    float lit=fract(.72*p.x+.219*p.z-.53*abs(p.y)+.214*shear.y+.061*crack.w);
    float dark=smoothstep(.73,.91,lit)*smoothstep(.13,.67,radius);
    float path=.311+.59*smoothstep(161.,172.,f)+.57*smoothstep(176.,179.,f);
    float reach=(1.-smoothstep(-.274,.133,radius-path))*smoothstep(159.,165.,f);
    reach*=.94-.667*smoothstep(2.83,3.41,pt.impulse.y)*smoothstep(181.,190.,f);
    float bloom=(1.-smoothstep(-.19,.639,radius-path));
    float4 core=field(flow,p*float3(3.617,2.914,2.79)+float3(.17,-.036*f,1.33)+shear.gbr*.433);
    float ash=smoothstep(.46,.593,.536*grit.b+.228*core.y+.249*crack.g-.151*facet);
    float hue=.916-.199*ash+.167*(core.x-.51)-.117*radius+.044*vein;
    float3 light=burn(hue);
    light+=float3(.137,.131,.122)+float3(.071,.293,.153)*vein;
    light=mix(light,float3(.562,.117,.073),dark*(.397+.47*ash));
    light=mix(light,float3(.481,.216,.201),.761*step(.876,core.x)*ash);
    float ignite=smoothstep(163.,178.,f);
    float3 fire=mix(float3(.953,.724,.517),light,ignite);
    c=mix(c,fire,reach*(.76+.235*ignite));
    c+=float3(.174,.069,.023)*bloom*smoothstep(157.,168.,f);
    return c;
}
