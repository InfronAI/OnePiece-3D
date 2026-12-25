// Two neighbouring crystal cells define both the silver fracture and
// the change of plane across it. Pattern coordinates follow the hand.
float2 silverCell(float2 p,Flow flow){
    float2 k=floor(p),st=p-k;
    float nearest=8.,other=9.,plane=0.;
    for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){
        float2 u=float2(float(i),float(j));
        float4 a=field(flow,float3(k+u,17.));
        float2 r=u+mix(float2(.19),float2(.81),a.xw)-st;
        float d=dot(r,r);
        if(d<nearest){
            other=nearest;nearest=d;
            plane=a.z;
        }else if(d<other)other=d;
    }
    return float2(plane,sqrt(other)-sqrt(nearest));
}
float4 clashSurface(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float3 n=normalize(pt.facet.xyz+float3(0.,0.,.0001));
    if(pt.drawing.z<0.)n=-n;
    float3 p=float3(pt.impulse.w,pt.impulse.yz);
    float tick=pt.facet.w;
    float t=(tick-7.)/60.;
    float grazing=1.-smoothstep(.047,.249,abs(pt.drawing.z));
    float front=smoothstep(6.96,8.1,tick);
    float pressure=smoothstep(9.,16.47,tick);
    if(kind==153){
        if(mat==10)return float4(float3(.612,.861,.936)+.32*n.y,1.);
        return float4(1.,.563,.076,1.);
    }
    if(kind==152){
        float3 v=pt.impulse.xyz;
        float4 a=billows(flow,v*float3(6.11,4.36,5.197)+float3(1.,-1.,2.419)*t);
        float4 ash=field(flow,v*17.317+1.346*a.zyx);
        float heat=.396+.68*a.y+.379*(ash.g-.5)-.308*pressure;
        heat-=.057*n.x+.047*grazing;
        if(mat==9)heat+=.194;
        return float4(burn(heat),.82);
    }
    if(kind==151){
        // The basalt fractures on the leading side. Incandescent pools
        // expand behind the shell after the contact flash.
        float3 q=p*float3(3.72,2.261,3.92)-float3(2.16,4.816,1.436)*t;
        float4 cloud=billows(flow,q);
        float4 veins=field(flow,q*3.19+1.24*cloud.zwx);
        float4 grit=field(flow,q*9.17+1.42*veins.zwx);
        float heat=.554*cloud.x+.174*veins.y+.217*cloud.z+.055*grit.w;
        float rim=.087*n.y+.053*n.z+.086*n.x;
        float fracture=1.-smoothstep(.009,.039,abs(veins.r+.184*cloud.g-.64));
        float value=.467+1.672*(heat-.51)+.146*sin(q.x*1.113+2.81*q.y+2.417*cloud.r)+1.07*rim;
        value+=fracture*.069-.168*grazing;
        float3 base=burn(value*.987);
        base*=float3(.99,.936,.976);
        base-=.072*(1.-smoothstep(.13,.268,value));
        if(mat==17)base=mix(base,burn(.431+.356*value),.661);
        if(mat==14)base*=.413;
        if(mat==3)base+=float3(.279,.174,.021);
        float hill=.508*cloud.g+.413*veins.w+.093*grit.x;
        float x=p.x+.131*(veins.w-.5)+.251*(cloud.z-.5);
        float pool=sq((x-.213)/.099)+sq((p.y+.021+.183*(cloud.w-.5))/.324);
        float head=sq((x-.458-.079*(veins.r-.52))/.186)+sq((p.y-.238+.134*(cloud.g-.5))/.144);
        pool=min(pool,head+.932-1.064*smoothstep(16.,22.4,tick));
        float bend=sin(11.13*p.x-1.54*p.y+1.51*cloud.r+.926*veins.y);
        float edge=min(pool*.498,.82+.413*bend+.327*(cloud.y-.5)-.181*hill);
        float fuel=smoothstep(.04,.166,p.x+.091*(cloud.r-.5));
        float lumen=(-.183+.581*pressure+.08*front-edge+.799*(hill-.487))*fuel;
        float pass=smoothstep(-.11,.136,lumen)*fuel;
        float3 flare=mix(float3(1.,.211,.029),float3(1.,.951,.218),smoothstep(.036,.163,lumen));
        base=mix(base,flare,max(pass,.022*pressure));
        base+=float3(.161,.042,.007)*(.59*front+.41*pressure);
        return float4(saturate(base),.619);
    }
    float3 q=p*float3(3.131,4.673,4.081);
    float4 frost=billows(flow,q);
    float4 vein=field(flow,q*3.14+frost.xzw);
    float4 grain=field(flow,q*11.44+vein.zyx);
    float2 wall=float2(3.631*p.x-2.116*p.y,2.62*p.x+6.38*p.y)+float2(.637,-.217)*p.z;
    float2 plane=silverCell(wall*float2(.667,1.15),flow);
    float2 cell=silverCell(wall+float2(5.,14.),flow);
    float split=smoothstep(.396,.447,vein.w);
    cell.x=mix(plane.x,cell.x,.327+.447*split);
    float crack=1.-smoothstep(.002,.029,plane.y);
    float seam=1.-smoothstep(.001,.023,cell.y);
    float key=dot(n,normalize(float3(.381,.873,.42)));
    float shadow=dot(n,normalize(float3(-.117,-.543,.831)));
    float value=.391+.376*key+.576*(frost.z-.5)+.361*(cell.x-.5);
    float3 ice=mix(float3(.041,.207,.417),float3(.251,.791,.923),smoothstep(.126,.763,value));
    ice=mix(ice,float3(.836,.966,1.),smoothstep(.678,.944,value));
    ice+=float3(.069,.093,.11)*smoothstep(.579,.627,vein.r-.13*(grain.w-.5));
    ice+=float3(.117,.181,.171)*seam;
    ice+=.183*grazing;
    if(kind==150)ice*=float3(.967,.989,.967);
    float reflection=cell.x+.361*key+.419*(vein.y-.5);
    float band=smoothstep(.628,.751,reflection)+.514*smoothstep(.712,.766,shadow+.276*(frost.g-.5));
    float falloff=exp2(-1.64*sq(p.x-.138));
    float3 pearl=mix(float3(.033,.286,.447),float3(.903,.944,.968),saturate(.47*band+.086+value*.296));
    pearl+=.173*seam+.154*crack+.229*smoothstep(.849,.912,reflection);
    float glow=front*falloff;
    pearl+=float3(.393,.14,.037)*glow;
    ice=mix(ice,pearl,front*(.361+.314*pressure+.104*glow));
    return float4(saturate(ice),.891);
}
float3 collideFists(Image image,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    constexpr sampler linear(filter::linear,address::clamp_to_edge);
    float f=q.clock.x,age=q.clock.z,t=q.clock.y/60.;
    float shutter=q.wind.x;
    float2 p=(uv-q.centre.xy)*float2(1.76111,1.);
    float3 w=float3(uv.x*4.17+uv.y*.964,uv.y*6.724+uv.x*1.21,1.124)+float3(-.277,.016,.097)*t;
    float4 air=billows(flow,w);
    float4 rain=field(flow,w*3.297+1.346*air.yzw);
    float layer=.64*air.x+.21*air.y+.15*rain.g;
    float3 sky=mix(float3(.124,.194,.337),float3(.451,.663,.811),smoothstep(.261,.831,layer));
    sky+=float3(.084,.091,.111)*(uv.y-.51);
    sky+=.071*(readCel(image,float2(.497,.571)+.137*rain.wx,4.331)-.5);
    float3 offset=float3(uv.x*11.37,uv.y*13.11,t*4.36);
    float4 heat=billows(flow,offset);
    float4 spine=field(flow,offset*float3(.937,3.071,1.43)+1.737*heat.zwx);
    float4 flick=field(flow,offset*float3(1.134,9.527,1.277)+2.111*spine.zyz);
    float variation=.379*heat.x+.397*spine.y+.224*flick.w-.507;
    float right=smoothstep(q.beak.x-.033,q.beak.x+.027,uv.x);
    float2 d=float2(variation+.313*(spine.w-.47),.287*heat.y-.141);
    float2 lens=uv+d*mix(.014,.031,right);
    float4 obj=surface.sample(linear,lens);
    float3 base=mix(sky,obj.rgb,smoothstep(.05,.511,obj.a));
    // Separate the shutter of the punch from the impending camera push.
    float drive=smoothstep(2454.,2457.3,f);
    float2 track=mix(float2(.088,.005),.271*p,drive)*(.029+shutter);
    float3 sum=0.;
    float weight=0.;
    for(int j=-10;j<=10;j++){
        float r=float(j)/10.;
        float2 uvp=lens+r*track+float2(.006*cos(j*2.43),.021*sin(j*2.113))*shutter;
        float4 obj=surface.sample(linear,uvp);
        float3 tint=mix(sky,obj.rgb,smoothstep(.05,.578,obj.a));
        float a=1.-.86*r*r;
        sum+=tint*a;
        weight+=a;
    }
    float3 c=mix(base,sum/weight,.103+.875*smoothstep(.069,.77,shutter));
    float power=smoothstep(2454.,2457.29,f);
    float3 yellow=float3(1.,.698,.067);
    float cusp=1.-smoothstep(.003,.027,abs(variation+.116));
    float light=exp2(-28.*sq(uv.x-q.beak.x-.214)-36.*sq(uv.y-.508));
    c+=float3(.361,.211,.018)*(1.16+.937*cusp+1.732*variation)*light*(1.-power);
    float fire=smoothstep(.568,.731,c.r-.457*c.b)*right;
    float drift=smoothstep(.047,.064,abs(.462*heat.r+.336*spine.w+.206*flick.y-.631));
    c=mix(c,yellow,fire*.229*(1.-drift)*smoothstep(.069,.189,c.g));
    if(f>=2455.){
        float press=smoothstep(3.,10.,age);
        float3 hot=float3(p.x*5.,p.y*3.,2.574+age*.061);
        float4 gas=billows(flow,hot);
        float4 curls=field(flow,hot*2.731+gas.zwx);
        float4 smoke=field(flow,hot*5.31+1.73*curls.yzx);
        float wiggle=.077*(gas.z-.5)+.041*(curls.x-.5)+.017*(smoke.x-.5);
        float dx=p.x+wiggle+.207*sq(p.y);
        float r=length(p*float2(1.,.663));
        // White steam blows back along the ice as the narrower seam
        // of incandescent gas escapes up and down between the fists.
        float seam=abs(dx+.016);
        float flash=power*exp2(-7.336*r*r)*(1.-.916*press);
        float filament=(1.-smoothstep(.003,.046+.067*(1.-press),seam))*power;
        float3 liquid=mix(float3(.937,.076,.021),float3(1.,.93,.264),smoothstep(.73,.987,filament));
        float fraction=.19+.393*(1.-press);
        c=mix(c,liquid,fraction*filament);
        float boundary=1.-smoothstep(-.046,.013,dx);
        float jet=length(float2((dx+.164)*.96,p.y*1.327));
        float puff=1.-smoothstep(.165,.574,jet+.267*(gas.x-.48)+.197*(curls.y-.47)+.021*smoke.z);
        float ribbon=sin(23.37*p.y+4.413*p.x+6.29*gas.w+3.41*curls.r);
        float vapour=.674*puff+.219*puff*ribbon+.169*(gas.y-.5);
        c=mix(c,float3(1.,.963,.837),saturate(vapour)*power*boundary*(1.-.858*press));
        c+=float3(.443,.309,.051)*flash;
        c+=float3(.35,.183,.026)*filament*(1.-press);
        c+=float3(.129,.039,.011)*press*exp2(-9.31*sq(p.x));
        // Strands of ejecta fan away from the contact over the ice.
        float phi=atan2(p.y,-p.x+.047);
        float streak=pen(phi,64.,23.);
        float smokeLine=pen(phi,107.,39.);
        float pulse=1.-smoothstep(.007,.051,abs(fract(9.4*phi+.49*gas.y+.26*curls.w)-.486));
        float drift=.11+.142*age+.063*smokeLine;
        float trail=1.-smoothstep(.068,.233,abs(r+.24*streak-drift));
        float score=smoothstep(.413,.854,streak-.098*gas.r)*(.34+.43*smokeLine+.33*pulse);
        float shield=(1.-smoothstep(-.033,.014,p.x))*power;
        float light=exp2(-6.617*sq(p.x+.173)-4.173*sq(p.y+.031));
        float spark=shield*score*(trail+.324*press*light);
        c=mix(c,float3(1.,.574,.091),saturate(1.16*spark));
        c+=float3(.154,.043,-.063)*light*shield;
        c+=float3(.583,.219,.026)*pulse*shield*trail;
        float flashback=.301+.53*press;
        c+=float3(.073,.061,.037)*light*press*(1.-shield);
        c=mix(c,float3(.61,.559,.501),.053*press);
        c+=float3(.119,.023,-.046)*shield*flashback;
        float after=smoothstep(2482.318,2484.251,f);
        float rim=smoothstep(.122,.492,p.x+1.075*abs(p.y)+.437*(gas.z-.536));
        float umbra=smoothstep(.334,.614,.647*gas.r+.344*gas.w+.51*rim-.18);
        float vein=uv.y+.173*(gas.w-.47);
        float sweep=exp2(-37.*sq(vein-.53)-4.5*sq(p.x+.213));
        float shade=.194+.529*umbra+.517*sweep;
        c+=after*float3(.19,.21,.232)*exp2(-47.*sq(p.x)+3.911*p.y);
        c*=1.-after*float3(.54,.333,.304)*shade;
        float yellow=smoothstep(.428,.628,c.g-.556*c.b);
        c.r=max(c.r,c.g*yellow*.986);
        c+=yellow*after*float3(.143,.094,.137);
        c-=after*(1.-right)*float3(.124,.112,.061)*(.36+1.037*sweep);
        // Cast the leading rim's shadow back over the facets as the
        // right side opens. Carry the final patch of light into the print.
        float crescent=exp2(-12.14*sq(p.x+.196)-4.137*sq(p.y-.084));
        float back=exp2(-18.291*sq(p.x-.171)-2.13*sq(p.y));
        float glint=exp2(-31.221*sq(p.x+.614)-6.063*sq(p.y+.21));
        c-=float3(.31,.389,.301)*crescent*after;
        c+=float3(.116,.259,.079)*back*after;
        c+=float3(.243,.21,.21)*glint*after;
    }
    return c;
}
