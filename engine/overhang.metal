// A long lens looking down an ice shelf, below the line of the knuckles.
// Keep the magma, the runner and the projecting plane at different depths.
struct MagmaSurface {float t;float3 normal;float3 local;float id;};
void intersectRock(thread MagmaSurface& h,float3 eye,float3 ray,float3 center,
                   float3 size,float tilt,float id){
    float c=cos(tilt),s=sin(tilt);
    float3 o=eye-center,d=ray;
    o.xy=float2(o.x*c+o.y*s,-o.x*s+o.y*c);
    d.xy=float2(d.x*c+d.y*s,-d.x*s+d.y*c);
    o/=size;d/=size;
    float a=dot(d,d),b=dot(o,d),k=dot(o,o)-1.;
    float delta=b*b-a*k;
    if(delta<0.)return;
    float t=(-b-sqrt(delta))/a;
    if(t<=.001||t>=h.t)return;
    float3 q=o+t*d;
    float3 n=normalize(q/size);
    n.xy=float2(n.x*c-n.y*s,n.x*s+n.y*c);
    h=MagmaSurface{t,n,q,id};
}

float3 knuckles(float3 sky,float2 uv,float clock,Flow flow){
    float time=clock/60.;
    float run=smoothstep(-.23,1.07,time);
    float land=smoothstep(.92,1.121,time);
    float depth=.973+1.041*run+.063*land;
    float cant=.192-.306*run-.134*land+.036*sin(.347*clock);
    float yaw=-.087-.144*run;
    float2 centre=float2(.682-.209*run-.076*land,.591+.081*run+.123*land-.454/depth);
    centre.x+=.071*sin(time*13.13)*exp2(-2.64*time);
    // A short sideways recoil, followed by the slower recovery as the
    // weight moves from the two outer knuckles to the centre of the fist.
    centre.x+=.073*envelope(clock,9.17,1.746)-.033*envelope(clock,19.06,2.217);
    cant+=.11*envelope(clock,9.26,1.771)+.087*envelope(clock,18.57,2.03);
    float2 p=(uv-centre)*float2(1.7611,1.);
    float2 arm=float2(p.x*cos(cant)+p.y*sin(cant),p.y*cos(cant)-p.x*sin(cant));
    float3 plume=float3(arm*float2(4.2,3.25)-float2(.715,-.736)*clock*.034,2.65*time);
    float4 roll=billows(flow,plume);
    float4 chip=field(flow,plume*4.36+roll.rbg);
    float4 grain=field(flow,plume*11.17+chip.bgr);
    float2 jitter=(roll.xy-.5)*.027+(chip.zw-.5)*.012+(grain.yx-.5)*.005;
    float3 eye=float3(yaw,.083,-1.)*depth;
    float3 ray=float3(arm+jitter-float2(yaw,.083),1.);
    MagmaSurface hit={999.,float3(0.),float3(0.),-1.};
    // Metacarpus, curled thumb, proximal and middle phalanges.
    intersectRock(hit,eye,ray,float3(.06,-.426,.343),float3(.993,.84,.694),-.137,6.);
    intersectRock(hit,eye,ray,float3(.37,-1.001,.832),float3(.78,1.1,.79),.42,7.);
    intersectRock(hit,eye,ray,float3(-.673,-.378,.071),float3(.259,.603,.342),.853,5.);
    for(int j=0;j<4;j++){
        float i=float(j);
        float w=j==0?.337:j==1?.338:j==2?.321:.273;
        float k=i-1.37;
        float x=.506*i-.728-.017*k*k;
        float y=-.023*k*k+.034;
        float z=.043*k*k-.024;
        float tilt=.046*k;
        intersectRock(hit,eye,ray,float3(x,y-.366,z+.041),
                      float3(w*.939,.554,w*.965),tilt-.067,i);
        intersectRock(hit,eye,ray,float3(x,y,z),
                      float3(w,w*1.14,w*1.12),tilt,i);
        intersectRock(hit,eye,ray,float3(x-.05,y+.092,z+.326),
                      float3(w*.86,w*.903,w*1.26),tilt,i+.25);
    }
    float debris=1.-smoothstep(.433,.986,abs(arm.x)*depth);
    float trailing=1.-smoothstep(-.08,.013,arm.y+.317-.486*arm.x+.653*(roll.y-.5));
    float edge=.268+.214*land+.134*arm.x+.36*(roll.y-.5);
    float fume=saturate(debris+trailing)*smoothstep(.36,.634,roll.z+.17*(chip.r-.636));
    fume*=1.-smoothstep(edge-.031,edge+.056,arm.y*depth);
    float convect=1.-smoothstep(.263,.537,arm.y*depth);
    float ash=smoothstep(.714,.81,.603*chip.r+.41*grain.b)*convect;
    sky+=float3(.339,.076,.017)*ash;
    float3 behind=mix(sky,burn(.146+.46*roll.x+.189*chip.z),.81*fume);
    if(hit.id<0.)return behind;
    float3 n=hit.normal;
    float3 v=eye+hit.t*ray;
    // Hot convection follows the back of the hand, splitting around the
    // joints. Occluded seams stay dark under the advancing lip.
    float3 shroud=v*float3(4.11,2.65,3.04)+float3(-1.21,2.14,1.02)*time;
    float4 a=billows(flow,shroud);
    float4 b=field(flow,shroud*2.87+2.27*a.yzx);
    float4 c=field(flow,shroud*8.19+1.84*b.zxy+.71*a.xyz);
    float curve=hit.local.y+.236*hit.local.x*hit.local.x+.142*hit.local.z;
    float curl=sin(7.243*curve+2.71*a.b+.372*b.z+2.14*time)*.116;
    float grip=smoothstep(.311,.982,abs(hit.local.x));
    float ridge=pow(saturate(1.+dot(n,normalize(ray))),1.71);
    float joint=smoothstep(.049,.277,abs(curve+.493-.213*a.x));
    float furnace=.429+(a.x-.479)*1.63+(b.x-.482)*.637+.211*(c.x-.5)
                 +curl+.167*n.x-.129*n.y+.076*joint-.248*grip-.253*ridge;
    float river=abs(a.z-.672*b.y-.161+.067*(c.x-.58));
    float crack=1.-smoothstep(.008,.057,river);
    float facing=saturate(dot(n,normalize(float3(.451,-.58,-.7))));
    float fill=.11+.317*joint+.274*facing;
    float3 lava=burn(furnace+.106*crack+.079*fill);
    float dark=1.-smoothstep(.037,.294,furnace+.029*b.r);
    float3 coal=mix(float3(.145,.004,.036),float3(.587,.026,.011),smoothstep(.31,.73,b.y));
    lava=mix(lava,coal,.86*dark);
    lava+=float3(.124,.023,.012)*fill+.166*float3(.975,.44,.083)*crack;
    float warm=smoothstep(.42,.742,a.r);
    lava+=warm*float3(.139,.112,.042)*smoothstep(.31,.723,c.y);
    float spots=smoothstep(.41,.72,abs(a.x-.319*b.b+.136*c.b));
    lava+=float3(.211,.114,.011)*spots;
    float dissolve=land*smoothstep(.22,.721,roll.y+.273*chip.r);
    float3 collapse=burn(.416+.971*(roll.r-.38)+.163*(chip.g-.53));
    return mix(lava,collapse,dissolve*.854);
}

// Project a sample of the actual running pose onto the receding plane.
// Only the original take is keyed. No motion is inferred from the target.
float4 runnerMatte(Image image,float2 st,float progress){
    if(st.y<.548||st.y>1.)return float4(0.);
    float limit=.055+.049*progress;
    if(abs(st.x-.5)>limit+.014)return float4(0.);
    float3 c=readCel(image,st,.138);
    float red=1.-smoothstep(.498,.699,c.r);
    float value=1.-smoothstep(.411,.573,luma(c));
    float width=1.-smoothstep(limit-.005,limit+.006,abs(st.x-.5));
    float bottom=1.-smoothstep(.765,.802,st.y);
    float leg=1.-smoothstep(.017+.019*progress,.026+.027*progress,abs(st.x-.5));
    float foot=.828+.048*progress+.074*pow(progress,3.76);
    float key=saturate(red*(.46+.54*value))*width*max(leg,bottom);
    key*=1.-smoothstep(foot-.003,foot+.015,st.y);
    key*=smoothstep(.639-.069*progress,.666-.068*progress,st.y);
    c=(c-.36)*1.236+.35;
    c+=float3(.111,.033,.017)*saturate(.036+(st.x-.5)*14.);
    return float4(c,key);
}

float3 overhang(Image image,Image shore,float2 uv,float f,Flow flow){
    float dt=f-4032.;
    // Key drawings on twos at the impact, drifting slightly in their holds.
    float rest=max(0.,dt-1.);
    float hold=fmod(rest,5.);
    float tick=dt+.845*(2.5*min(hold,2.)-hold);
    if(dt<=6.)tick=.223*dt+2.331*min(2.,dt);
    if(hold==1.&&dt>6.&&dt<61.){
        tick+=.637-.53*envelope(dt,37.,5.747)-1.17*envelope(dt,42.,2.471);
    }
    tick=mix(tick,dt,smoothstep(62.,66.,dt));
    float time=dt/60.;
    float p=saturate(tick/67.);
    float3 bg=readCel(shore,float2(.692*uv.x+.046+.167*p,.646*uv.y+.067));
    float3 sky=mix(float3(.054,.258,.462),float3(.731,.917,.984),luma(bg));
    float x=uv.x,y=uv.y;
    float horizon=.577+.092*exp2(-(2.71*p)*(2.71*p))-.079*p;
    float rise=smoothstep(4082.,4097.,f);
    float3 outside=serac(sky,uv,float3(.084-.065*p,.483+.059*rise,4.72),.138,.473,-.411,0.,flow);
    outside=serac(outside,uv,float3(.839+.074*p,.46-.164*p,4.12),.213,1.291,.317,.263,flow);
    outside=serac(outside,uv,float3(1.085-.08*rise,.321-.161*p,2.72),.253,1.61,-.573,.237,flow);
    outside=serac(outside,uv,float3(.325-.376*p,.57-.137*rise,5.5),.172,1.83,.92,.119,flow);
    outside=serac(outside,uv,float3(.176-.286*p,.561-.336*rise,3.82),.227,2.421,-.736,.181,flow);
    float v=max(.0,y-horizon);
    float tunnel=1./(.58+2.36*v);
    float2 lake=float2((x-.38)*tunnel,tunnel);
    float4 ice=billows(flow,float3(lake*3.46-float2(0.,time*.651),.177*time));
    float4 river=field(flow,float3(lake*16.1+ice.gr,1.29*time));
    float split=.053*(ice.x-.5)+.019*(river.z-.51);
    float line=abs(fract((lake.y-.9*lake.x)*1.76+.127*ice.z+.073*river.g)-.5);
    float cross=abs(fract((lake.y+1.96*lake.x)*1.334+.23*abs(ice.z-.5)+.038*river.z)-.5);
    line=min(line,cross);
    float crack=(1.-smoothstep(.001,.012,line))*smoothstep(.23,.81,ice.b);
    float3 floorLight=mix(float3(.088,.349,.641),float3(.584,.874,.998),
                smoothstep(.14,.81,.68*ice.z+.32*river.g));
    float incoming=smoothstep(.076,.264,p);
    float axis=.811-.316*p+.161*split;
    float mirror=exp2(-4.05*(x-axis)*(x-axis))*smoothstep(-.044,.251,v+split);
    float3 lava=mix(float3(.987,.432,.147),float3(1.,.861,.63),
                     smoothstep(.256,.63,ice.y+.173*(river.y-.56)));
    float heat=mirror*(.061+.983*incoming);
    float3 plane=mix(floorLight,lava,saturate(heat));
    float shine=1.-smoothstep(.003,.053,line);
    plane=mix(plane,float3(.376,.163,.191),shine*.31*heat);
    plane+=float3(.248,.273,.304)*(.17+crack+.32*rise);
    float cloud=smoothstep(horizon-.056,horizon+.046,y+split);
    float3 c=mix(outside,plane,cloud);
    c=knuckles(c,uv,tick,flow);
    if(dt>5.){
        float2 w=uv-float2(.693-.147*p,.628+.0031*sin(.78*dt));
        float a=smoothstep(4.,16.,tick)*(1.-smoothstep(42.,59.,tick));
        float3 dart=float3(w*float2(4.116,37.03)+float2(.24,.16)*dt,.081*dt);
        float4 foamy=billows(flow,dart);
        float4 ash=field(flow,dart*2.63+foamy.rbg);
        float fall=abs(w.y-.113*w.x-.158*w.x*w.x+.133*(foamy.z-.537)+.036*(ash.r-.39));
        float lengthwise=abs(w.x)+.041*(ash.x-.643);
        float wave=smoothstep(.22,.74,.712*foamy.x+.288*ash.y);
        float band=1.-smoothstep(.003,.029,fall);
        float fringe=1.-smoothstep(.087,.36,lengthwise);
        c=mix(c,burn(.126+wave*.56),band*a*wave*fringe*.912);
        c+=float3(.392,.073,.017)*a*fringe*exp2(-24.*fall);
    }
    // See the runner cross the shelf, then track the figure before impact.
    float move=smoothstep(.236,.924,p);
    float centre=.251+.092*move+.027*sin(9.73*p)*move;
    float sole=.80-.164*smoothstep(-.36,.42,p)+.128*smoothstep(.734,1.,p);
    float scale=.551+.346*move+.032*sin(4.71*p);
    float stage=.823+.062*p+.074*pow(p,3.43);
    float2 pos=float2(x-centre,y-sole);
    float2 st=pos/scale+float2(.5,stage);
    float4 actor=runnerMatte(image,st,p);
    float shadowing=smoothstep(.357,.619,p);
    float axisShadow=-.304+.248*p;
    float2 projection=float2((pos.x-pos.y*axisShadow)/(.92+1.63*pos.y),-pos.y*.673);
    float4 shade=runnerMatte(image,float2(.5,stage)+projection,p);
    float body=1.-smoothstep(.005+.128*pos.y,.014+.169*pos.y,abs(pos.x-pos.y*axisShadow));
    float shadow=max(shade.a,body*.814)*step(0.,pos.y)*(1.-smoothstep(.447,.61,pos.y));
    c=mix(c,float3(.057,.082,.191),shadow*(.123+.57*shadowing));
    float lengthwise=length(pos*float2(1.2,.474));
    float footfall=exp2(-377.*dot(pos*float2(1.59,4.),pos*float2(1.59,4.)));
    c*=1.-.537*footfall;
    float burst=smoothstep(4090.,4097.,f);
    float2 contact=uv-float2(.419,.693);
    float4 haze=billows(flow,float3(contact*float2(13.8,12.44)+float2(0.,time*4.61),7.*time));
    float4 lace=field(flow,float3(contact*float2(39.,26.),time*3.4)+haze.bgr);
    float steam=1.-smoothstep(.048,.415,length(contact*float2(1.04,1.29))+.338*(haze.y-.52)+.129*(lace.b-.52));
    float3 bow=mix(float3(.776,.089,.019),float3(1.,.641,.379),smoothstep(.426,.579,haze.z));
    float crash=smoothstep(4093.,4101.,f);
    float flank=abs(uv.x-.422);
    float skirt=abs(uv.y-.723+.69*flank*flank+.167*(haze.y-.526)+.081*(lace.y-.533));
    float rail=1.-smoothstep(.015,.21,skirt);
    float ground=1.-smoothstep(.098,.48+.17*crash,flank+.14*(haze.x-.46));
    float density=rail*ground*burst;
    c=mix(c,bow,saturate(burst*steam*.851+density));
    c+=float3(.34,.138,.013)*density*lace.r;
    float3 vapor=mix(float3(.213,.328,.501),float3(.926,.947,1.),smoothstep(.327,.636,haze.g));
    c=mix(c,vapor,saturate(crash*2.31*smoothstep(.099,.314,flank)*rail));
    float glow=exp2(-41.*lengthwise*lengthwise);
    c+=glow*float3(.128,.092,.087)*(.391+burst);
    c=mix(c,actor.rgb,actor.a);
    c+=float3(.037,.056,.104)*burst;
    return c;
}
