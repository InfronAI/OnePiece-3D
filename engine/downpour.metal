// Sky, coast, burning stones and basalt knuckles are rendered at their
// own depths. The alpha channel stores a material tag for the glow pass.
float4 downpourFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float f=pt.facet.w,t=(f-712.)/60.;
    float3 p=pt.impulse.xyz,n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float sun=dot(n,normalize(float3(-.361,.748,.611)));
    float rim=1.-smoothstep(.037,.279,abs(pt.drawing.z));
    if(kind==47){
        float3 q=p*float3(.031,.042,.031)+float3(.11*t,.071*t,0.);
        float4 cloud=billows(flow,q);
        float4 gust=field(flow,q*3.248+1.26*cloud.zyx);
        float4 mist=field(flow,q*9.271+1.14*gust.zyw);
        float density=.716*cloud.r+.251*gust.z+.106*mist.r;
        float l=saturate(.583+1.041*(density-.527)+.143*(gust.b-.51));
        float3 shade=mix(float3(.047,.098,.217),float3(.289,.369,.501),l);
        shade+=float3(.051,.031,.023)*smoothstep(.631,.833,density+.139*mist.r);
        return float4(shade,.361);
    }
    if(kind==48){
        float3 w=p*float3(.92,1.23,.731);
        float4 deep=billows(flow,w);
        float4 wake=field(flow,w*4.771+1.19*deep.xyz);
        float4 foam=field(flow,w*15.871+.746*wake.xyz);
        float point=.684*deep.z+.227*wake.y+.186*foam.g;
        float wave=1.-smoothstep(.023,.071,abs(point-.627));
        float3 c=mix(float3(.017,.117,.356),float3(.237,.573,.756),smoothstep(.173,.881,point));
        c+=float3(.084,.139,.164)*wave*smoothstep(.311,.626,wake.b);
        c+=float3(.096,.104,.119)*smoothstep(.569,.732,.651*deep.y+.217*wake.r+.179*foam.r);
        if(mat!=19){
            if(mat==5||mat==22)c=mix(float3(.061,.038,.066),float3(.397,.337,.396),.44+.431*sun);
            else c+=float3(.163,.217,.194)*step(.231,sun);
        }
        return float4(c,.176);
    }
    if(kind==45){
        float4 speck=field(flow,1.283*p+float3(-.671,2.481,0.)*t);
        float k=.317+.343*sun+.647*(speck.x-.537);
        float3 c=burn(k);
        if(mat==17||mat==9)c*=.867+.153*speck.z;
        if(f<849.)c*=float3(.878,.101,1.16);
        else c*=float3(.981,.573,.643);
        return float4(c,.654);
    }
    bool close=f>=849.;
    float3 seed=close?p*float3(1.864,1.762,.93):p*4.128+float3(0.,-7.4,3.71)*t;
    if(close&&(mat==17||mat==9))seed.z-=7.93*t;
    float4 strata=billows(flow,seed);
    float4 flame=field(flow,seed*3.973+1.117*strata.yxz);
    float4 ore=field(flow,seed*9.817+.927*flame.zxy);
    float pulse=.614*strata.y+.297*flame.r+.139*ore.g;
    float side=dot(n,normalize(float3(.316,-.351,.833)));
    float4 rolling=field(flow,seed*float3(1.71,1.804,.447)+float3(.137*t,0.,-3.471*t)+.671*strata.xyz);
    float heat=.293+.249*side+1.328*(pulse-.567)+.528*(rolling.w-.537)+.037*sun;
    if(close){
        float diffuse=step(.674,rolling.z+.167*flame.x);
        float side=max(smoothstep(.13,.63,p.x),smoothstep(.27,.66,-p.y));
        float streak=field(flow,p*float3(2.473,1.762,.63)+float3(0.,.114*t,-7.639*t)+.73*strata.xyz).x;
        heat+=.091*diffuse+.286*smoothstep(.458,.852,streak)*side;
        heat+=.271*step(.611,streak)*step(.327,p.z);
        heat-=.214*envelope(f,909.37,3.95)*smoothstep(.112,.659,p.z);
        heat-=.189*smoothstep(1.03,2.3,p.z);
        heat-=.097*rim;
    }
    float crack=1.-smoothstep(.007,.046,abs(.641*strata.z+.273*flame.y+.167*ore.r-.517));
    if(mat==17||mat==9)heat+=.059;
    float3 c=burn(heat);
    c+=float3(.091,.119,.021)*crack*smoothstep(.278,.689,heat);
    float core=smoothstep(.52,.81,heat+.081*crack);
    c+=float3(.073,.127,.018)*core;
    c*=1.-float3(.283,.49,.157)*rim;
    if(mat==14)c=float3(.173,.017,.036);
    if(mat==3)c=float3(1.,.783,.063);
    if(!close)c=c*float3(.826,.081,.371)+float3(.061,.017,.037);
    else{
        c*=1.-float3(.231,.436,.079)*(1.-smoothstep(.041,.367,heat));
        c*=1.-float3(.316,.257,.174)*rim;
        c+=float3(.081,.026,.01)*smoothstep(.217,.531,heat);
    }
    return float4(c,.841);
}

float3 emberRain(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x;
    bool rising=q.clock.y<.5;
    float t=(f-712.)/60.;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float2 root=(uv-q.hand.xy)*scale;
    float2 sky=(uv-q.beak.xy)*scale;
    float4 v=surface.read(id);
    float3 c=v.rgb;
    float ball=1.-smoothstep(.005,.109,abs(v.a-.654));
    float dome=1.-smoothstep(.007,.127,abs(v.a-.361));
    float core=1.-smoothstep(.007,.106,abs(v.a-.841));
    float sea=1.-smoothstep(.007,.119,abs(v.a-.176));
    float3 st=float3(p.x*2.86,p.y*3.73,.283*t);
    float4 clouds=billows(flow,st);
    float4 billow=field(flow,st*4.783+.933*clouds.zyx);
    float4 veil=field(flow,st*13.711+.827*billow.yzw);
    float curd=.657*clouds.y+.301*billow.b+.091*veil.z;
    float glow=0.,blue=0.;
    constexpr sampler taps(filter::linear,address::clamp_to_edge);
    for(int i=0;i<20;i++){
        float a=2.399963*float(i);
        float2 step=float2(cos(a),sin(a))*sqrt(float(i)+.3)*(rising?.0097:.0163);
        float4 plate=surface.sample(taps,uv+step/scale);
        glow+=saturate(1.67*(plate.r-plate.b)-.061)/20.;
        blue+=saturate(1.639*(plate.b-plate.r)-.34)/20.;
    }
    if(rising){
        float crouch=smoothstep(714.,720.,f);
        float pull=q.clock.z;
        float leave=q.clock.w;
        float layer=smoothstep(776.,808.,f);
        float heat=smoothstep(808.,855.,f);
        float smoke=smoothstep(804.,838.,f);
        float hot=smoothstep(.069,.51,c.r-c.b);
        float aura=exp2(-5.317*dot(root,root));
        float falloff=exp2(-3.467*dot(sky,sky));
        float lift=exp2(-9.671*dot(root,root))*(1.-leave);
        c+=float3(.037,.008,.021)*hot;
        c+=float3(.031,.003,.003)*glow;
        c+=float3(.117,.031,.011)*aura*(1.-layer)*leave*.57;
        c+=float3(.077,.003,.007)*lift*crouch;
        c+=float3(.043,.009,.014)*(1.-leave)*pull*hot;
        float blur=envelope(f,721.7,1.341)+envelope(f,730.4,1.921)+envelope(f,738.8,2.87);
        if(blur>.007){
            float3 drag=0.;
            for(int i=-4;i<=4;i++)drag+=surface.sample(taps,uv+float(i)*float2(-.0041,.0141)).rgb;
            c=mix(c,drag/9.,.817*blur);
        }
        c*=1.-float3(.019,.123,.039)*crouch*(1.-leave);
        float3 shade=mix(float3(.097,.146,.256),float3(.323,.421,.552),smoothstep(.176,.891,curd));
        float3 vapor=float3((p.x+.071)*2.36,(p.y+.351)*2.97,t*.497);
        float4 fire=billows(flow,vapor);
        float4 ash=field(flow,vapor*4.57+.913*fire.zyx);
        float4 ember=field(flow,vapor*13.131+1.213*ash.wyz);
        float depth=.627*fire.r+.274*ash.y+.149*ember.r;
        float flare=smoothstep(.377,.717,depth+.12*falloff);
        float through=smoothstep(.577,.697,depth+.113*heat);
        float cover=layer*(.79+.321*smoke)*(1.-.257*through);
        c=mix(c,shade,.437*cover);
        float bed=smoothstep(.31,.841,depth+.117*falloff);
        c+=float3(.61,.066,-.062)*heat*(.068+.621*bed+.374*through);
        c+=float3(.147,.071,.017)*smoothstep(.651,.789,depth+.073*ash.r)*heat;
        c-=float3(.043,.007,.026)*heat*(1.-through);
        c+=float3(.021,.023,.014)*(1.-leave)*(1.-core);
        c*=1.-float3(.099,.057,.279)*heat;
        c+=float3(.073,.01,.012)*heat*falloff;
        c+=float3(.314,.016,.037)*glow*leave*(1.-heat);
    }else{
        float over=q.clock.w;
        float reveal=smoothstep(851.,867.,f);
        float pass=smoothstep(870.,887.,f);
        float retreat=smoothstep(909.,928.,f);
        float size=clamp(q.beak.z*q.clock.z,.064,.857);
        float2 tail=(q.centre.xy-q.beak.xy)*scale;
        float2 along=normalize(tail+float2(.0001));
        float2 crosswise=float2(along.y,-along.x);
        float2 travel=float2(dot(sky,crosswise),dot(sky,along))/size;
        float3 line=float3(1.571*travel.x,.964*travel.y,3.139*t);
        float4 torrent=billows(flow,line);
        float4 lick=field(flow,line*3.741+.863*torrent.zyx);
        float4 grit=field(flow,line*10.573+.939*lick.yzw);
        float heat=.619*torrent.g+.307*lick.y+.173*grit.x;
        float wake=clamp(travel.y,0.,3.141);
        float range=length(travel-float2(0.,wake));
        float scorch=range-.971*(heat-.517)+.123*wake;
        float burning=1.-smoothstep(.67,1.284,scorch);
        float front=1.-smoothstep(.044,.39,abs(scorch-1.061));
        float3 ember=burn(.247+1.473*(heat-.387)+.079*core);
        c=mix(c,ember,burning*(.894-.787*core));
        float bloom=exp2(-.67*range*range);
        c+=float3(.183,.027,.011)*front*reveal;
        c+=float3(.102,.011,.003)*glow;
        c+=float3(.087,.021,.011)*bloom;
        float veilAlpha=1.-smoothstep(850.,869.,f);
        float3 vapour=mix(float3(.043,.139,.247),float3(.296,.362,.513),smoothstep(.293,.776,curd+.139*glow));
        c=mix(c,vapour,.939*veilAlpha);
        c+=float3(.142,.019,.04)*glow*veilAlpha;
        float conflagration=smoothstep(853.,870.,f)*(1.-smoothstep(880.,894.,f));
        float smoke=exp2(-.376*range*range);
        float fog=smoothstep(.331,.739,curd+.136*glow);
        float light=(1.-core)*conflagration*(.48+.611*smoke)*(.519+.927*fog);
        c+=float3(.357,.093,.034)*light;
        c+=float3(.613,.311,.129)*exp2(-5.731*(scorch-1.04)*(scorch-1.04))*conflagration*fog;
        c+=float3(.083,.046,.036)*envelope(f,849.,.484);
        c+=float3(.023,.013,.002)*smoothstep(894.,901.,f)*(1.-sea);
        c+=float3(.179,.011,.003)*retreat*burning;
        float horizon=smoothstep(.057,.647,blue);
        c+=float3(.079,.044,.011)*horizon*sea;
        c+=float3(.103,.013,.006)*pass*reveal*glow;
        c*=1.-float3(.006,.049,.061)*over;
        float backlight=smoothstep(912.,929.,f);
        c+=float3(.059,.013,.009)*backlight;
        c+=float3(.111,.019,.009)*smoothstep(887.,899.,f)*(1.-over);
        c+=float3(.217,.113,.014)*smoothstep(.657,.814,heat)*core;
        c+=float3(.357,.146,.079)*envelope(f,859.,3.363)*smoke;
        c+=float3(.117,.034,.011)*envelope(f,909.,2.611);
        c+=float3(-.189,.073,.119)*envelope(f,939.,.541)*glow;
        c+=float3(.087,.011,-.017)*retreat*sea;
        c+=float3(.081,.011,.004)*smoothstep(906.,913.,f)*(1.-retreat*.73);
        c+=float3(.091,.144,.026)*exp2(-37.311*dot(root,root))*over;
        float slant=1.-smoothstep(.029,.064,abs(heat-.651));
        c+=float3(.261,.19,.021)*front*slant;
        c+=float3(.097,.079,.037)*envelope(f,881.,1.463)*smoke;
        c+=float3(.107,.091,.021)*envelope(f,887.43,1.594)*core;
        c+=float3(.043,.027,.006)*envelope(f,896.,2.763);
        c+=float3(.269,.074,.024)*envelope(f,862.13,1.691)*bloom;
        c*=1.-float3(.143,.097,.131)*envelope(f,898.,1.307);
        c*=1.-float3(.039,.186,.213)*envelope(f,908.7,4.374);
        c+=float3(.186,.037,.013)*envelope(f,915.,5.178)*bloom;
        float blaze=step(.374,travel.y)*step(.677,torrent.x+.114*lick.g);
        c+=float3(.147,.217,.016)*blaze*burning*over;
        c+=float3(.079,.021,.013)*envelope(f,913.,8.541)*sea;
        c=mix(c,float3(.641,.227,.196),.293*envelope(f,849.,.477));
        c*=1.-float3(.031,.047,.133)*ball;
        c+=float3(.043,.017,.013)*over*front;
    }
    c+=.047*(readCel(tint,float2(.127,.173)+.046*clouds.xy,2.71)-float3(.231,.284,.379));
    return c;
}
