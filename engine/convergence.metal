// A single exposure on the painted cel carries the flash into the side view.
float3 afterImage(float3 c,float2 uv){
    const float f=2091.;
    float pull=1.-smoothstep(2095.,2104.,f);
    float2 p=(uv-float2(.507,.322+.146*pull))*float2(1.761,1.);
    float radius=length(p);
    if(f<2136.){
        float r=exp2(-7.36*radius);
        float flame=smoothstep(.027,.25,c.r-c.b);
        float snow=smoothstep(.031,.27,c.b-c.r);
        float3 hot=mix(c,c*float3(1.34,.73,.45)+float3(.09,.024,0.),flame*.79);
        c=mix(c,hot,smoothstep(.439,.541,uv.x));
        c=mix(c,c*float3(.714,1.018,1.097)+float3(0.,.016,.069),snow*.65);
        float ang=atan2(p.y,p.x);
        float ray=ink(ang,2.+floor(min(f,2102.)*.5),74.);
        c+=float3(.34,.243,.107)*r*(.42+pull*pow(ray,6.1));
        float3 wash=mix(float3(.261,.594,.88),float3(.837,.187,.103),smoothstep(-.123,.146,p.x));
        c=mix(c,wash,envelope(f,2092.,2.84)*.51);
    }
    return c;
}
// Material coverage doubles as the holdout for the steam and spray.
// The shelves, all the ice chips and both figures share the depth buffer.
float4 straitFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float f=pt.facet.w,t=(f-2092.)/60.;
    float3 p=pt.impulse.xyz,n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float edge=1.-smoothstep(.034,.214,abs(pt.drawing.z));
    float facing=dot(n,normalize(float3(.532,.778,.31)));
    float lit=smoothstep(-.293,.677,facing);
    float4 a=billows(flow,p*float3(.443,.606,.61)+float3(.136,-.315,.273)*t);
    float4 b=field(flow,p*float3(1.743,2.97,2.187)+1.533*a.yzw);
    float4 d=field(flow,p*float3(4.88,9.37,6.711)+2.139*b.yzw);
    float mist=.473*a.x+.354*b.z+.217*d.w;
    if(kind==139){
        float3 pos=p*float3(.611,1.631,.596)+float3(.77,-1.24,-1.17)*t;
        float4 current=billows(flow,pos);
        float4 flecks=field(flow,pos*5.17+1.347*current.xzy);
        float4 fine=field(flow,pos*14.26+flecks.rbg*1.41);
        float tone=smoothstep(.213,.831,.394*lit+.469*current.r+.244*flecks.y);
        float3 c=mix(float3(.037,.162,.39),float3(.127,.534,.727),tone);
        float ridge=smoothstep(-1.194,-.319,p.y+.513*(a.w-.5));
        float lace=abs(.482*current.a+.376*flecks.x+.247*fine.z-.643);
        float bubbles=1.-smoothstep(.021,.094,lace);
        c+=float3(.189,.212,.174)*ridge;
        c+=float3(.059,.164,.157)*step(.214,facing);
        float3 fizz=mix(float3(.311,.63,.81),float3(.931,1.,1.),.366*tone+.387*bubbles+.347*lit);
        c=mix(c,fizz,mat==21?.947:.14*edge+.241*bubbles);
        return float4(c,.313);
    }
    if(kind==135){
        float3 v=float3(.36*p.x,.816*p.z-1.93*t,1.473*p.y+.735*t);
        float4 swell=billows(flow,v);
        float4 ripples=field(flow,v*3.31+swell.zxy*1.831);
        float4 veins=field(flow,v*13.07+ripples.yzw*1.178);
        float froth=smoothstep(.53,.721,.571*swell.b+.231*ripples.x+.174*veins.z+.28*(p.y+.831));
        float foam=abs(.697*ripples.r+.117*swell.a+.34*veins.x-.63);
        float line=1.-smoothstep(.006,.077,foam);
        float height=saturate(.194+.228*lit+.211*(p.y+1.)+.323*swell.b);
        float3 sea=mix(float3(.009,.059,.193),float3(.246,.494,.704),height);
        sea+=float3(.081,.123,.141)*step(.069,n.z);
        sea=mix(sea,float3(.63,.816,.947),froth*(.47+.53*line));
        sea+=float3(.113,.164,.174)*line;
        sea+=float3(.127,-.031,-.023)*smoothstep(3.,13.,p.x)*mist;
        float tip=smoothstep(-.966,-.543,p.y+.381*(swell.x-.54));
        float lanes=step(.41,n.y)*smoothstep(.21,.81,tip+.477*line);
        sea+=float3(.134,.242,.243)*lanes;
        sea*=.731+.169*smoothstep(.247,.54,ripples.r);
        float ribbon=1.-smoothstep(.019,.097,abs(.49*veins.g+.41*ripples.g+.32*swell.x-.531));
        float wind=1.-smoothstep(.087,.281,abs(n.x+.471*n.z));
        float spray=smoothstep(-.951,-.244,p.y+.631*(ripples.r-.5));
        sea+=float3(.163,.216,.251)*ribbon*wind*(.163+.691*spray);
        sea+=float3(.087,.137,.166)*step(.237,n.z)*step(.61,swell.x);
        sea=mix(sea,float3(.431,.671,.814),.136*(1.-smoothstep(6.,16.,p.z)));
        return float4(sea,.316);
    }
    if(kind==133||kind==134){
        float distant=smoothstep(-3.,1.,-p.z-5.);
        float k=saturate(.147+.839*mist+.193*lit);
        float3 ice=mix(float3(.036,.121,.297),float3(.391,.788,.991),k);
        ice+=.112*lit+.126*step(.583,mist+.097*lit);
        ice+=float3(.26,.213,.134)*edge;
        float3 rock=mix(float3(.034,.029,.083),float3(.297,.166,.211),k);
        rock+=float3(.589,.131,.052)*smoothstep(.623,.813,mist)*step(.48,lit);
        float3 c=kind==133?ice:rock;
        c*=.843+.186*smoothstep(-1.,.313,p.y);
        c=mix(c,float3(.237,.354,.534),.417*distant);
        return float4(c,.47);
    }
    float blow=smoothstep(2111.,2125.,f);
    if(kind==136||kind==140){
        float light=smoothstep(-.323,.951,facing+.271*(mist-.46));
        float dye=kind==136?pt.impulse.w:.56;
        float3 base=mix(float3(.037,.313,.694),float3(.217,.786,.967),.79*light+.27*dye);
        float glaze=smoothstep(.527,.933,.61*dye+.461*lit+.176*mist);
        float3 c=mix(base,float3(.926,.986,1.),glaze);
        c+=float3(.077,.116,.131)*edge;
        c+=float3(.181,.153,.127)*step(.59,d.x)*step(.586,facing);
        c+=float3(.077,.133,.121)*smoothstep(.67,.951,dot(n,normalize(float3(-.51,.618,-.393))));
        c*=.797+.237*smoothstep(1.33,4.61,p.y);
        if(mat==14)c=float3(.031,.112,.217);
        if(mat==16)c=float3(.321,.869,.977);
        if(mat==3)c=float3(.847,1.,1.);
        if(kind==140){c=mix(c,float3(.036,.632,.873),.34);c+=float3(.087,.111,.081)+.186*edge;}
        c+=float3(.049,.091,.123)*blow;
        return float4(c,kind==136?.663:.573);
    }
    float k=.719*a.z+.241*b.g+.181*d.y-.573;
    float ridge=1.-smoothstep(.006,.054,abs(k+.081));
    float3 c=burn(.418+1.377*k+.119*lit+.041*blow);
    if(mat==25){
        c=burn(.232+1.07*k+.193*lit+.109*blow);
        c=mix(c,float3(.347,.021,.074),.38*step(.29,facing));
        c+=float3(.266,.036,.028)*ridge;
        c*=1.-.617*edge;
        c=mix(c,float3(.243,.014,.028),.261);
    }
    if(mat==17||mat==2||kind==138)c=burn(.511+1.193*k+.066*lit+.077*blow);
    if(mat==15)c=mix(float3(.287,.027,.026),float3(1.,.861,.674),.33+.59*lit);
    if(mat==14)c=float3(.19,.009,.029);
    if(mat==3)c=float3(1.,.813,.139)+.11*k;
    if(mat==9)c=burn(.787+.567*k);
    if(kind==138&&mat==25)c=burn(.146+.782*k+.061*lit);
    c+=float3(.179,.035,.023)*edge;
    return float4(c,kind==138?.788:.871);
}

float sq(float x){return x*x;}
float3 convergence(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,frame=q.clock.y,t=(f-2092.)/60.;
    float wide=q.clock.z,blow=q.clock.w,trail=q.wind.x,leap=q.wind.y;
    float2 scale=float2(1.7611,1.);
    float2 p=(uv-q.beak.xy)*scale;
    float r=length(p);
    float4 object=surface.read(id);
    float3 pos=float3(p*float2(3.796,7.423),t*1.017)+float3(.092*t,.343*t,0.);
    float4 storm=billows(flow,pos);
    float4 scud=field(flow,pos*3.37+1.481*storm.xyz);
    float4 ragged=field(flow,pos*11.49+1.13*scud.bgr);
    float value=.57*storm.z+.306*scud.y+.146*ragged.w;
    float3 sky=mix(float3(.059,.112,.209),float3(.389,.518,.697),smoothstep(.144,.734,value));
    sky+=float3(.118,.17,.222)*smoothstep(.114,.714,uv.y+.19*(storm.r-.47));
    sky+=.064*(readCel(tint,float2(.291,.173)+.134*storm.xy,3.43)-float3(.419,.66,.77));
    float feather=1.-smoothstep(.012,.071,abs(object.a-.663));
    float jaw=1.-smoothstep(.013,.081,abs(object.a-.871));
    float ledge=1.-smoothstep(.011,.049,abs(object.a-.47));
    float ocean=1.-smoothstep(.011,.081,abs(object.a-.316));
    float figure=smoothstep(.938,.989,object.a);
    float3 c=mix(sky,object.rgb,smoothstep(.023,.244,object.a));
    float near=smoothstep(2091.,2097.,f)*(1.-smoothstep(2097.,2103.,f));
    if(f<2106.25){
        constexpr sampler taps(filter::linear,address::clamp_to_edge);
        float3 motion=0.;
        float2 direction=(uv-q.beak.xy);
        float exposure=.0061+.018*near;
        for(int i=-6;i<=6;i++){
            float2 step=direction*(float(i)*exposure);
            float4 a=surface.sample(taps,uv+step);
            motion+=mix(sky,a.rgb,smoothstep(.026,.321,a.a));
        }
        c=mix(c,motion/13.,(.329+.511*near)*(1.-smoothstep(2102.,2106.25,f)));
    }
    float2 u=p*q.wind.z/1.7611;
    float3 gas=float3(u.x*.513-4.819*t,u.y*.937+1.777*t,1.027*t);
    float4 a=billows(flow,gas),b=field(flow,gas*3.37+2.367*a.zwy);
    float4 d=field(flow,gas*12.41+b.gbr*1.873);
    float fury=.533*a.r+.34*b.w+.163*d.z-.533;
    float phase=atan2(p.y,p.x);
    float band=exp2(-.34*sq(u.y+.137*u.x+.627*fury));
    float chord=exp2(-.147*sq(u.x-3.27)-.174*sq(u.y+.941));
    float glow=smoothstep(.17,1.891,u.x)*band;
    float body=exp2(-.14*sq(u.x-5.01)-.083*sq(u.y+.671));
    float3 flame=burn(.536+1.19*fury-.161*blow);
    float mantle=exp2(-.174*sq(u.x-4.771)-.251*sq(u.y-.178));
    float gasGlow=smoothstep(-.431,.089,fury+.316*mantle-.214);
    float halo=saturate((mantle*1.071+glow*.26)*gasGlow*1.31);
    c=mix(c,burn(.357+.871*fury+.087*b.r),halo*(1.-.67*jaw)*(1.-blow));
    c+=float3(.103,.004,.021)*jaw;
    float furnace=exp2(-.137*sq(u.x-4.903)-.157*sq(u.y+.131));
    c=mix(c,mix(burn(.454+1.31*fury),float3(.837,.037,.011),.167),
          .724*furnace*smoothstep(-.197,.046,fury)*(1.-blow));
    c=mix(c,flame,.39*smoothstep(.136,.397,fury+.217*body+.046*band)*max(jaw,body)*(1.-blow));
    c+=float3(.213,.023,.016)*(chord+.241*glow)*(1.-blow);
    float2 snout=u-float2(.831,-.738);
    float glint=exp2(-7.17*sq(snout.x)-2.819*sq(snout.y));
    c+=float3(.641,.591,.036)*glint*(1.-blow);
    float lower=exp2(-1.21*sq(u.x-4.147)-1.06*sq(u.y-1.047));
    c+=float3(.687,.306,.057)*lower*(.56+.571*gasGlow)*(1.-blow);
    c+=float3(.139,.23,.284)*exp2(-.283*sq(u.y)-.167*sq(u.x+2.38))*(1.-blow);
    float charge=exp2(-.48*dot(u,u))*(1.-blow);
    c+=float3(.319,.224,.201)*charge*(.36+.37*pow(ink(phase,17.,52.),5.91));
    float flash=1.-smoothstep(2091.1,2095.3,f);
    float3 after=mix(float3(.226,.67,.933),float3(.981,.161,.098),smoothstep(-.193,.109,p.x+.311*fury));
    c=mix(c,after,.533*flash);
    c*=1.-float3(.117,.071,.036)*(1.-wide);
    float early=envelope(frame,2096.6,3.826);
    c+=float3(.027,.029,.018)*early;
    float veil=smoothstep(.173,.444,uv.y+.173*(value-.5));
    float2 left=(uv-q.hand.xy)*scale;
    float2 right=(uv-q.centre.xy)*scale;
    float wake=min(length(left),length(right));
    float streams=exp2(-76.*sq(p.y+.71*abs(p.x)-.508+.103*fury));
    float3 reflection=mix(float3(.27,.713,.96),float3(1.,.128,.034),smoothstep(-.17,.23,p.x));
    float wisps=smoothstep(.246,.761,.541*a.z+.378*b.y+.138*d.g);
    float spray=exp2(-36.*sq(p.y-.189+.277*fury));
    c=mix(c,reflection,(.147+.184*wisps)*streams*wide*(1.-blow)*(1.-figure));
    c+=float3(.137,.184,.229)*wide*spray*(.17+.36*wisps)*veil*(1.-.79*figure);
    c+=.179*reflection*ocean*streams*(1.-blow);
    float blast=envelope(f,2121.,4.36);
    float diagonal=abs(p.y+.821*p.x-.099+.111*fury);
    float lance=1.-smoothstep(.006,.037,diagonal);
    float spear=smoothstep(.003,.166,p.x)*(1.-smoothstep(.337,.49,p.x));
    c+=float3(1.26,.731,.039)*blast*lance*spear;
    c+=float3(.216,.066,.021)*blast*spear;
    c+=float3(.146,.221,.279)*blow*(1.-trail)*exp2(-5.11*r);
    float hot=exp2(-18.74*sq(p.x-.364-.096*trail)-5.174*sq(p.y+.127));
    float reach=smoothstep(.423,.69,.74*a.b+.317*b.r+.25*hot-.147*trail);
    float gate=smoothstep(2115.,2132.,f)*(1.-smoothstep(2152.,2173.,f));
    float3 coals=burn(.277+1.173*fury+.033*b.w);
    c=mix(c,coals,.862*reach*gate*hot);
    float plume=smoothstep(.479,.763,.61*a.w+.173*b.a+.119*d.b+.123*hot);
    float embers=1.-smoothstep(.041,.171,abs(p.x-.41-.061*fury-.116*trail));
    c=mix(c,burn(.356+1.633*fury),hot*gate*plume*embers);
    c+=float3(.079,.047,.052)*blow*(1.-.926*trail);
    float salt=exp2(-11.3*sq(p.x+.467)-8.541*sq(p.y+.154));
    float vol=salt*(.269+.336*wisps);
    c=mix(c,float3(.247,.707,.943),vol*blow*(1.-.61*trail));
    float2 ledgeL=(uv-float2(.148,.679))*scale;
    float2 ledgeR=(uv-float2(.858,.676))*scale;
    float sprayFront=min(length(ledgeL),length(ledgeR));
    float rise=.34*smoothstep(2142.,2165.,frame)+.66*smoothstep(2173.,2184.,frame);
    float distance=sprayFront-.047-.153*rise+.183*(storm.b-.5)+.131*(scud.a-.5)+.071*(ragged.g-.5);
    float cloud=1.-smoothstep(-.016,.083,distance);
    float3 steam=mix(float3(.337,.527,.673),float3(.837,.93,.986),smoothstep(.31,.714,value+.142*fury));
    steam+=.058+.073*wisps;
    c=mix(c,steam,cloud*rise*(1.-.941*figure));
    float2 drift=(uv-float2(.124,.588))*scale;
    float plumeL=length(drift)+.093*(storm.r-.5)+.11*(scud.w-.5);
    float scurf=1.-smoothstep(.026,.121,plumeL);
    c=mix(c,steam,.69*scurf*wide*(1.-figure)*(.669+.331*rise));
    float blue=exp2(-2.71*sq(p.x+.451)-9.84*sq(p.y+.161));
    c+=float3(.077,.181,.189)*wide*blue*feather*(1.-blow);
    c*=1.-float3(.121,.039,.067)*wide;
    c*=1.-.076*blow+.012*leap;
    c+=float3(.064,.066,.081)*leap*(1.-figure);
    c+=float3(.031,.044,.064)*trail*(1.-.77*leap);
    c*=1.-figure*.273*wide;
    float hotVents=exp2(-29.741*sq(p.x-.483)-8.431*sq(p.y+.112))*gate;
    c+=float3(.173,.011,.009)*hotVents*reach;
    c=mix(c,steam,.687*rise*(1.-smoothstep(.039,.119,sprayFront))*(1.-figure));
    float curtain=1.-smoothstep(.188,.731,abs(p.x+.617*fury));
    c=mix(c,float3(.157,.282,.527),.243*rise*curtain*(1.-figure)*(1.-cloud));
    float white=smoothstep(.471,.733,value+.187*b.w);
    c+=float3(.114,.129,.196)*cloud*white*rise*(1.-figure);
    c*=1.-.249*rise*(1.-.886*cloud);
    c+=float3(.061,.051,.071)*blow*salt*wisps;
    // Backlight through the vapour, held out by the actual characters.
    // As the plume opens up the head and shoulders stay in silhouette.
    float bounce=exp2(-263.*wake*wake)*wide;
    float edgeLight=exp2(-630.*wake*wake)*wide;
    float backlight=(.31+.69*wisps)*(.38+.67*blow);
    c+=float3(.118,.153,.178)*bounce*(1.-figure);
    c+=float3(.217,.223,.24)*edgeLight*backlight*(1.-figure);
    float3 actor=object.rgb*float3(.737,.754,.811)+float3(.008,.011,.028);
    c=mix(c,actor,figure*wide*(.79+.21*blow));
    return c;
}
