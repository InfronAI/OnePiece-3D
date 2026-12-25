// The barrel's principal streaks follow the rotating 3D surface. Finer
// foam is transported along its length at a second speed. A thin sheet
// at the mouth refracts the view and cracks from the point of contact.
float4 boreMaterial(RimePoint pt,Flow flow){
    float3 p=pt.impulse.xyz;
    float3 n=pt.facet.xyz;if(pt.drawing.z<0.)n=-n;
    int type=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float f=pt.facet.w,t=(f-2585.)/60.;
    float3 c;
    if(type==32){
        float a=atan2(p.y,p.x)+.145*p.z+.22*t;
        float2 twist=float2(cos(a),sin(a));
        float3 uvw=float3(twist*3.16,.167*p.z+1.041*t);
        float4 deep=billows(flow,uvw);
        float4 ripple=field(flow,uvw*3.21+1.157*deep.wyz);
        float4 spume=field(flow,uvw*8.31+1.173*ripple.yzw);
        float band=sin(5.*a+.193*p.z+1.41*(deep.x-.5));
        float valley=sin(12.*a+.121*p.z+1.717*(ripple.x-.41));
        float foam=.617*deep.r+.361*ripple.b+.121*spume.z+.11*band+.038*valley;
        float scatter=1.-smoothstep(.007,.047,abs(foam-.704));
        float sky=smoothstep(2625.,2652.,f);
        float age=1.-smoothstep(2588.,2625.,f);
        float flood=smoothstep(2643.,2667.,f);
        float sun=dot(n,normalize(float3(.317,.661,-.371)));
        float rim=exp2(-.561*abs(p.z));
        float grade=saturate(.389+.576*(foam-.566)+.061*sun+.223*sky+.173*age+.064*rim);
        c=mix(float3(.004,.094,.292),float3(.009,.551,.948),grade);
        c+=float3(.013,.067,.077)*step(.674,foam);
        c+=float3(.077,.146,.166)*scatter;
        float white=smoothstep(.743,.872,foam+.129*rim+.052*age);
        c=mix(c,float3(.239,.757,.97),white*(.313+.367*sky));
        float crystal=smoothstep(.481,.762,deep.z+.137*valley+.119*ripple.g+.12*spume.x);
        c=mix(c,mix(float3(.107,.54,.827),float3(.692,.937,1.),crystal),flood*.751);
    }else if(type==33){
        float4 curls=field(flow,p*float3(4.317,3.361,.816)+float3(.781,-.476,2.751)*t);
        float detail=.583*curls.x+.433*curls.b+.071*n.y;
        if(detail<.434&&mat==21)discard_fragment();
        c=mix(float3(.023,.261,.536),float3(.411,.726,.959),smoothstep(.217,.931,detail));
        if(mat!=21)c+=float3(.103,.134,.119);
        c=mix(c,float3(.016,.287,.556),.213);
    }else if(type==34){
        float3 direction=normalize(float3(.316,.793,.497));
        float side=dot(n,direction);
        float value=saturate(.433+.271*side+.136*step(.26,side)+.117*abs(n.x));
        c=mix(float3(.053,.449,.823),float3(.831,.947,1.),value);
        c+=float3(.313,.198,.132)*step(.613,side);
        float edge=1.-smoothstep(.043,.413,abs(pt.drawing.z));
        c+=float3(.237,.173,.147)*edge;
        c+=float3(.211,.059,-.031)*smoothstep(2726.,2739.,f);
        if(mat==19){
            float4 fjord=billows(flow,p*float3(1.131,.37,2.318));
            float4 chip=field(flow,p*float3(1.34,.31,6.733)+.971*fjord.zyx);
            float val=.713*fjord.x+.424*chip.b;
            c=mix(float3(.164,.447,.713),float3(.821,.916,.959),smoothstep(.14,.783,val));
            c+=float3(.431,.096,.013)*exp2(-.927*p.x*p.x);
        }
    }else{
        float3 seed=float3(p.xy*float2(2.173,2.13),1.834*p.z+4.751*t);
        float4 fire=billows(flow,seed);
        float4 vein=field(flow,seed*4.135+.917*fire.xzw);
        float4 grit=field(flow,seed*12.41+1.13*vein.zyx);
        float front=dot(n,normalize(float3(-.741,.113,.652)));
        float heat=.382+.217*front+.914*(fire.y-.54)+.381*(vein.r-.449)+.192*(grit.b-.551);
        if(mat==9||mat==17)heat+=.17;
        if(mat==3)heat+=.393;
        float crust=1.-smoothstep(.003,.047,abs(.717*fire.x+.224*vein.b+.131*grit.r-.578));
        c=burn(heat);
        c+=float3(.518,.436,.053)*crust;
        c*=1.-.271*(1.-smoothstep(.002,.153,abs(pt.drawing.z)));
        c+=float3(.131,.011,.013);
    }
    return float4(c,1.);
}
float3 insideBarrel(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-2585.)/60.;
    bool outside=q.clock.y>=2706.;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float2 ice=(uv-q.beak.xy)*scale;
    float2 nose=(uv-q.centre.xy)*scale;
    float radius=length(ice);
    float arrival=smoothstep(2661.,2685.,f);
    float advance=smoothstep(2686.,2704.,f);
    float fall=smoothstep(2721.,2733.,f);
    float punch=smoothstep(2725.,2737.,f);
    float flash=smoothstep(2729.,2736.,f);
    float leave=smoothstep(2743.,2756.,f);
    float2 plate=ice*2.*q.wind.z/q.wind.w;
    float3 wall=float3(plate*float2(.344,.157),.126*t);
    float4 fault=billows(flow,wall);
    float4 ridge=field(flow,wall*4.713+.972*fault.rbg);
    float4 frost=field(flow,wall*11.381+1.371*ridge.yzw);
    float grit=.714*fault.y+.229*ridge.g+.099*frost.r;
    float line=1.-smoothstep(.003,.037,abs(.731*fault.r+.231*ridge.b+.169*frost.z-.519));
    float3 airPos=float3(p.x*2.31,p.y*5.371,.071*t);
    float4 cloud=billows(flow,airPos);
    float4 curds=field(flow,airPos*6.41+1.37*cloud.xyz);
    float4 drops=field(flow,airPos*12.6+.771*curds.grb);
    float density=.617*cloud.g+.313*curds.b+.154*drops.z;
    float3 sky=mix(float3(.029,.049,.157),float3(.411,.564,.761),smoothstep(.213,.812,density));
    float h=ice.y+.136+.14*ice.x;
    float3 seaRay=float3(ice.x*1.417,-.093,1.)/max(.016,h)+float3(.031*t,.17*t,.681*t);
    float4 tide=billows(flow,seaRay);
    float4 foam=field(flow,seaRay*4.171+1.147*tide.xyz);
    float caps=smoothstep(.217,.813,.729*tide.z+.269*foam.g+.161*drops.x);
    float3 water=mix(float3(.037,.183,.452),float3(.327,.799,.953),caps);
    water+=float3(.207,.19,.166)*step(.671,caps+.071*cloud.g);
    float sea=smoothstep(-.007,.013,h+.074*(cloud.r-.457));
    float3 view=mix(sky,water,sea);
    view+=.067*(readCel(tint,float2(.683,.171)+.042*cloud.rg,2.75)-float3(.213,.538,.779));
    float4 object=surface.read(id);
    float3 c=object.rgb+view*(1.-object.a);
    if(!outside){
        float lip=radius-(2.37+.316*(density-.5))*q.beak.z;
        float blow=1.-smoothstep(2585.,2621.,f);
        float spout=1.-smoothstep(.07,.166,abs(ice.y+.267*min(ice.x,0.)+.186*(cloud.g-.5)));
        float peak=smoothstep(.163,.717,-ice.x+.671*(cloud.w-.5));
        float wake=spout*blow*peak*(.567+.488*density);
        c=mix(c,float3(.246,.599,.851)+.657*(density-.411),wake*.923);
        c+=float3(.049,.159,.253)*exp2(-87.3*lip*lip)*(1.-arrival);
        float wash=exp2(-18.44*dot(ice,ice));
        c+=float3(.031,.091,.111)*wash*(1.-smoothstep(2627.,2641.,f));
        c+=float3(.021,.052,.031)*smoothstep(2638.,2654.,f);
        c+=float3(.101,.026,.013)*smoothstep(2629.,2637.,f)*exp2(-dot(nose,nose)*117.);
    }
    float freeze=outside?1.:smoothstep(2671.,2682.,f);
    float etched=abs(plate.x+.513*plate.y+.24*fault.y-.071*frost.w);
    float rim=1.-smoothstep(.027,.209,abs(fract(etched*.923)-.69));
    float sheen=smoothstep(.551,.803,grit+.131*ridge.b)+.341*line;
    float3 shell=mix(float3(.006,.536,.827),float3(.336,.871,.988),smoothstep(.251,.678,grit));
    shell+=float3(.237,.141,.117)*sheen+float3(.071,.053,.083)*rim;
    float4 column=field(flow,float3(plate*float2(.892,.117),.31)+.234*ridge.wzy);
    float shard=smoothstep(.192,.549,.686*column.g+.347*ridge.y-.229*p.x);
    shell+=float3(.107,.159,.149)*(shard-.46);
    float seal=freeze*smoothstep(-.047,.163,radius+.141*(fault.x-.41)+.197*(ridge.w-.473)+1.873*freeze-1.563);
    float dist=length(nose);
    float glow=outside?.087+.298*fall:.047+.064*arrival+.361*advance;
    float warmth=exp2(-dot(nose,nose)/(glow*glow));
    float2 warp=((fault.xz-.5)*.053+(ridge.rg-.5)*.026+(frost.yw-.5)*.006);
    constexpr sampler linearSampler(filter::linear,address::clamp_to_edge);
    float4 refraction=surface.sample(linearSampler,uv+warp*(1.-punch));
    if(outside&&q.clock.y<2731.){
        float4 blur=refraction;
        for(int i=0;i<12;i++){
            float a=2.399963*float(i);
            float2 shift=float2(cos(a),sin(a))*sqrt(float(i)+.5)*.013/scale;
            blur+=surface.sample(linearSampler,uv+warp+shift);
        }
        refraction=mix(refraction,blur/13.,.947-.431*fall);
    }
    float3 through=refraction.rgb+view*(1.-refraction.a);
    float hot=smoothstep(.021,.529,through.r-through.b);
    float3 buried=mix(shell,through,.039+.574*hot+.136*advance);
    buried+=float3(.26,.059,.047)*hot;
    float red=outside?.621:advance;
    c=mix(c,buried,seal*(1.-flash));
    c+=float3(.103,.014,.027)*red*warmth;
    if(!outside){
        float2 a=normalize(ice+float2(.0001));
        float2 radial=float2(dot(a,float2(.77,.636)),dot(a,float2(-.636,.77)));
        float4 traces=field(flow,float3(radial*12.731+.491*ridge.rb,t*2.13));
        float streak=smoothstep(.54,.84,traces.y+.093*frost.g);
        float cold=smoothstep(2673.,2681.,f)*(1.-smoothstep(2684.,2694.,f));
        c+=float3(.181,.101,.044)*cold*(.577+.834*streak);
        float flaring=advance*warmth;
        float3 eruption=burn(.376+1.381*(grit-.516)+.387*(cloud.r-.43));
        float burnCore=hot*advance;
        c=mix(c,eruption,.474*burnCore);
        c+=float3(.389,.124,.073)*flaring;
        float molten=smoothstep(2695.,2703.,f);
        c=mix(c,c*float3(1.317,.769,.438)+float3(.413,.026,.009),molten*.859);
        c+=float3(.241,.069,.012)*line*molten;
        c+=float3(.216,.093,.076)*envelope(f,2681.67,1.641);
        c+=float3(.281,.017,.008)*envelope(f,2694.,5.61)*(.669+.291*warmth);
        c+=float3(.034,.044,.041)*envelope(f,2689.1,4.81);
        float scratch=1.-smoothstep(.009,.024,abs(fract((p.x+.71*p.y)*1.381+.021*grit)-.261));
        c+=float3(.386,.477,.254)*scratch*advance;
        if(q.clock.y==2705.)c=mix(c,float3(.384,.819,.634)+.193*(density-.464),.693);
    }else{
        float3 plume=float3(p*float2(3.716,4.33),4.71*t);
        float iceColumn=abs(fract(plate.x*.893+.037*plate.y+.317*(column.y-.473))-.5);
        float fissure=1.-smoothstep(.0,.017,iceColumn);
        float icicle=step(.651,column.r+.172*frost.w);
        c+=float3(.197,.176,.173)*fissure*(1.-flash)*icicle;
        c*=1.-.253*(1.-flash)*smoothstep(.21,.667,abs(p.x-.071))*icicle;
        float strike=smoothstep(2724.,2726.1,f);
        c+=float3(.33,.091,.044)*strike*warmth;
        c-=float3(.038,.149,.139)*strike*warmth*(1.-punch);
        c+=float3(.023,.061,.04)*(1.-fall);
        float fracture=smoothstep(2717.,2727.,f);
        float2 normal=ice/max(.0001,radius);
        float4 cuts=field(flow,float3(normal*8.156,1.47*radius)+.271*ridge.zyx);
        float faultLine=1.-smoothstep(.003,.041,abs(cuts.x-.521));
        float phase=abs(radius-(.091+.194*fracture)-.039*(grit-.43));
        float wave=1.-smoothstep(.007,.038,phase);
        c+=float3(.39,.321,.247)*(wave+faultLine)*fracture*(1.-punch)*warmth;
        c+=float3(.044,.073,.071)*exp2(-32.38*dot(nose,nose))*(1.-fracture);
        c*=1.-float3(.063,.047,.011)*smoothstep(.21,.667,radius);
        float4 fire=billows(flow,plume);
        float4 coal=field(flow,plume*4.471+1.357*fire.wzy);
        float4 ember=field(flow,plume*14.21+.781*coal.yzw);
        float burnRate=.681*fire.g+.337*coal.r+.111*ember.z;
        float pressure=dist-.582*(burnRate-.569);
        float mouth= .067+.264*fall+.367*flash+.067*leave;
        float heat=1.-smoothstep(mouth-.154,mouth+.091,pressure);
        float core=exp2(-dist*dist/(.014+.15*fall));
        float3 magma=burn(.296+1.761*(burnRate-.47)+.487*core);
        c=mix(c,magma,heat*fall*.83);
        c+=float3(.261,.061,.041)*heat*flash;
        float jolt=envelope(f,2731.6,1.13)+envelope(f,2736.3,.827)+envelope(f,2746.93,.941)+envelope(f,2752.1,.971);
        c+=float3(.113,.059,.029)*jolt*heat;
        float hot=smoothstep(.153,.496,object.r-object.b);
        float3 ash=mix(float3(.173,.117,.186),float3(.987,.953,.903),saturate(1.143*coal.x+.397*fire.w+.241*ember.g-.236));
        float steam=smoothstep(.169,.497,dist+.411*(fire.y-.417));
        c=mix(c,ash,steam*flash*(.246+.361*leave));
        c*=1.-.316*flash*smoothstep(.381,.843,burnRate)*steam;
        c=mix(c,object.rgb,object.a*flash*(.686+.266*hot)*(.834-.253*leave));
        c+=float3(.216,.211,.127)*flash*core;
        float dust=smoothstep(.314,.716,coal.x*.6+ember.x*.377+fire.b*.221);
        float puff=.961*flash*exp2(-13.*dot(p,p))*(.829+.431*dust)*(1.-.671*leave);
        c=mix(c,float3(1.,.934,.851),puff);
        c+=float3(.034,.121,.137)*flash*(1.-smoothstep(.14,.317,dist));
        float halo=exp2(-11.431*(dist-.417)*(dist-.417));
        float edge=halo*flash*(1.-smoothstep(.737,.871,dist));
        float shell=frost.z+.079*grit+.107*coal.x;
        c=mix(c,ash,smoothstep(.569,.871,shell)*edge*.791);
        float hotrim=1.-smoothstep(.007,.061,abs(pressure-.473));
        c+=float3(.517,.163,.021)*hotrim*flash*(1.-leave*.71);
        float iceBank=smoothstep(.187,.69,-p.x+.227*(burnRate-.51));
        c=mix(c,float3(.171,.598,.891)+.376*(grit-.467),iceBank*flash*.887);
        float warm=flash*smoothstep(-.4,.267,p.x);
        c+=float3(.269,.047,.017)*warm;
        c*=1.-float3(.011,.061,.227)*warm;
        c+=float3(.048,.039,.011)*fall;
        c*=1.-float3(.014,.096,.089)*flash*(1.-leave);
        if(q.clock.y>=2743.){
            float reveal=smoothstep(2742.,2750.,f);
            float figure=exp2(-6.63*dot(p,p))*object.a;
            c=mix(c,object.rgb,(.586+.613*reveal)*figure);
            c+=float3(.191,.123,.061)*warmth*(1.-reveal);
            c+=float3(.073,.031,.007)*figure*reveal;
            float ground=smoothstep(.131,.343,p.y+.211*p.x);
            c=mix(c,object.rgb,ground*object.a*reveal*.817);
        }
    }
    return c;
}
