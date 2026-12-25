// Cliffs, sea and fire share world coordinates with the projected fist.
// At shallow angles the reflection opens into a band along the strait.
float4 narrowsFace(RimePoint v,Flow flow){
    int kind=int(v.drawing.y+.5);
    int mat=int(v.drawing.x+.5);
    float f=v.facet.w,t=(f-4100.)/60.;
    float3 x=v.impulse.xyz,n=v.facet.xyz;
    if(v.drawing.z<0.)n=-n;
    float sun=dot(n,normalize(float3(-.41,.738,.57)));
    float rim=1.-smoothstep(.013,.233,abs(v.drawing.z));
    float3 p=x*float3(.733,.516,.817);
    if(kind==76){
        float3 w=x*float3(2.31,3.17,3.17)-float3(.731*t,1.71*t,1.17*t);
        float4 a=billows(flow,w);
        float4 b=field(flow,3.91*w+.617*a.xyz);
        float salt=.613*a.w+.291*b.y+.16*a.r;
        float l=saturate(.43+.299*sun+.491*(salt-.531)+.187*rim);
        float3 cloud=mix(float3(.204,.491,.777),float3(.91,.949,.977),l);
        float3 steam=mix(float3(.771,.233,.154),float3(1.,.817,.639),l);
        return float4(mix(cloud,steam,smoothstep(4264.,4290.,f)),.292);
    }
    if(kind==74){
        float last=smoothstep(4281.,4297.,f);
        float3 q=(x-float3(1.61*t,.417*t,.77*t))*float3(.99,1.19,1.38);
        float4 l=billows(flow,q);
        float4 a=field(flow,3.487*q+1.119*l.zyx);
        float4 c=field(flow,11.13*q+.883*a.wzy);
        float v=.676*l.x+.227*a.w+.144*c.g;
        float fissure=1.-smoothstep(.008,.077,abs(.613*l.z+.317*a.x+.143*c.w-.53));
        float strength=.284+.173*sun+.813*(v-.534)-.113*rim;
        float updraft=abs(fract(x.z*.439+.239*(l.r-.531)+.147*(a.b-.52))-.5);
        float vein=1.-smoothstep(.017,.094,updraft);
        strength+=.517*vein*last*smoothstep(.314,.711,l.g+.31*a.x);
        strength+=.32*fissure*step(.479,v)+.079*last;
        if(mat==9||mat==17)strength+=.287;
        if(mat==3)strength+=.449;
        if(mat==14)strength=.037+.26*last*(.63*l.x+.37*a.z);
        float3 colour=burn(strength);
        colour*=float3(1.,.341+.571*last,.594+.32*last);
        return float4(colour,.813);
    }
    if(kind==69){
        float3 q=float3(x.x*1.417+.77*t,x.z*3.111-1.78*t,.541*t);
        float4 a=billows(flow,q);
        float4 b=field(flow,q*3.77+.811*a.gbr);
        float4 d=field(flow,q*14.73+.917*b.gra);
        float line=abs(.647*a.w+.267*b.y+.129*d.b-.51);
        float seam=1.-smoothstep(.003,.024,line);
        float chop=.754*a.r+.266*b.z+.094*d.x;
        float l=saturate(.273+.19*sun+.771*(chop-.561)+.247*step(.693,chop));
        float side=smoothstep(4153.,4176.,f);
        float3 c=mix(float3(.043,.187,.362),float3(.31,.627,.92),l);
        c+=float3(.147,.301,.297)*(1.-side);
        c+=float3(.173,.26,.287)*seam*smoothstep(.393,.843,chop);
        c+=float3(.077,.24,.267)*smoothstep(4244.,4260.,f);
        c+=float3(.24,.29,.31)*smoothstep(.69,.931,chop);
        if(mat==21)c=float3(.83,.953,1.);
        if(mat==14)c*=.461;
        return float4(c,.193);
    }
    if(kind==71){
        float4 b=billows(flow,p*.651);
        float4 a=field(flow,p*2.631+.983*b.wxy);
        float4 d=field(flow,p*9.113+.417*a.xyz);
        float l=.613*b.x+.277*a.w+.173*d.y;
        float fissure=1.-smoothstep(.003,.017,abs(.617*b.z+.286*a.x+.117*d.w-.523));
        float hot=smoothstep(.634,.716,l);
        float3 c=mix(float3(.052,.044,.092),float3(.433,.143,.137),saturate(.371+.293*sun+.617*(l-.516)));
        c+=float3(.71,.031,.007)*hot;
        c+=float3(.83,.364,.013)*fissure*smoothstep(.493,.769,l);
        return float4(c,.367);
    }
    if(kind==73||mat==21){
        float3 q=float3(.379,2.343,2.847)*x+float3(.391,-1.981,.713)*t;
        float4 b=billows(flow,q);
        float4 v=field(flow,q*3.747+1.49*b.zyx);
        float4 u=field(flow,q*13.317+1.11*v.xzw);
        float edge=abs(.691*b.x+.317*v.y+.117*u.z-.537);
        float foam=(1.-smoothstep(.017,.053,edge))*smoothstep(.197,.73,b.z+.137*v.w);
        float l=saturate(.294+.19*sun+.14*rim+.63*(.691*b.b+.317*v.x+.173*u.w-.514));
        float3 c=mix(float3(.071,.431,.789),float3(.723,.977,1.),l);
        c+=float3(.26,.27,.246)*foam;
        if(mat==21)c+=float3(.231,.17,.11);
        return float4(c,.674);
    }
    float early=1.-step(4149.,f);
    float side=x.z<-4.46?-1.:1.;
    float dx=x.x-43.;
    float left=4196.94+.243*dx+.526*sqrt(dx*dx+11.);
    float age=f-(side>0.?left:4236.819+.271*x.x);
    float glass=max(early,smoothstep(-.141,8.941,age));
    float3 q=mix(x*float3(1.517,.371,1.944),p,early);
    float4 a=billows(flow,q);
    float4 b=field(flow,q*3.281+.797*a.xzw);
    float4 c=field(flow,q*12.391+.737*b.wxy);
    float frost=.713*a.r+.31*b.w+.161*c.y;
    float seam=1.-smoothstep(.004,.024,abs(fract(x.x*.661+x.y*.093+.67*a.g+.136*b.y+.037*c.z)-.5));
    float ink=1.-smoothstep(.003,.016,abs(.667*a.b+.241*b.r+.127*c.a-.497));
    float fissure=1.-smoothstep(.093,.18,abs(.676*a.y+.361*b.z-.51));
    float bottom=smoothstep(-.517,5.31,x.y);
    float l=saturate(.237+.244*sun+.381*bottom+.76*(frost-.547)+.136*fissure);
    float3 ice=mix(float3(.034,.294,.571),float3(.371,.813,.952),l);
    ice+=float3(.063,.113,.117)*seam+float3(.143,.196,.261)*rim;
    ice+=float3(.151,.216,.238)*ink;
    if(mat==1)ice+=float3(.069,.097,.119)*step(.11,sun);
    float3 wash=mix(float3(.011,.176,.391),float3(.351,.633,.893),l);
    wash+=float3(.249,.274,.286)*(seam+.173*rim)*step(.393,frost);
    float growth=1.-smoothstep(.04,.787,abs(glass-.364)*2.39);
    float3 colour=mix(wash,ice,glass)+float3(.214,.211,.178)*growth;
    if(f<4149.){
        colour*=float3(.834,.876,.967);
    }else{
        float near=smoothstep(4242.,4264.,f);
        float scale=1.-smoothstep(4250.,4269.,f);
        colour+=float3(.117,.144,.143)*scale*glass;
        colour+=float3(.071,.081,.04)*seam*near;
        if(side<0.)colour+=float3(.064,.069,.041);
        float dt=smoothstep(4268.,4295.,f);
        float gap=max(0.,v.impulse.w);
        float reach=2.441+4.697*dt;
        float fire=exp2(-(gap*gap)/(reach*reach));
        float3 u=x*float3(.767,.331,1.24)-float3(1.71,4.13,.619)*t;
        float4 smoke=billows(flow,u);
        float4 jet=field(flow,u*4.317+.851*smoke.yzw);
        float flame=.661*smoke.g+.311*jet.x+.096*c.b;
        float k=.23+.53*flame+.331*step(.569,flame+.117*seam);
        float force=saturate((.397+.49*dt)*fire*(1.211-.317*bottom)+.31*(flame-.55)*dt);
        float3 red=mix(float3(.611,.037,.011),burn(.433+.64*k-.304*bottom),.347+.596*dt);
        colour=mix(colour,red,force);
        colour+=float3(.49,.163,.021)*sqrt(max(.0,force))*k;
    }
    return float4(colour,.516);
}

float3 downChannel(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-4100.)/60.;
    float radius=q.clock.y,turn=q.clock.z,end=q.clock.w;
    float2 scale=float2(1.76111,1.),p=(uv-.5)*scale;
    float2 hot=(uv-q.centre.xy)*scale;
    float3 w=float3(p*float2(3.311,6.14)+float2(.437,.217)*t,.377*t);
    float4 air=billows(flow,w);
    float4 wind=field(flow,w*3.371+.761*air.wxy);
    float4 tail=field(flow,w*11.31+.673*wind.xzw);
    float density=.717*air.b+.24*wind.r+.119*tail.w;
    float3 sky=mix(float3(.036,.094,.193),float3(.347,.477,.611),saturate(.376+1.513*(density-.556)+.437*p.y));
    float4 v=surface.read(id);
    float sea=1.-smoothstep(.017,.098,abs(v.a-.193));
    float vapor=1.-smoothstep(.021,.067,abs(v.a-.292));
    float rock=1.-smoothstep(.017,.069,abs(v.a-.367));
    float ice=1.-smoothstep(.026,.084,abs(v.a-.516));
    float wave=1.-smoothstep(.031,.094,abs(v.a-.674));
    float core=1.-smoothstep(.031,.094,abs(v.a-.813));
    float body=smoothstep(.898,.983,v.a);
    float filled=smoothstep(.043,.158,v.a);
    float3 c=mix(sky,v.rgb,filled);
    float surf=0.,flare=0.,dark=0.;
    float3 smear=0.;
    constexpr sampler taps(filter::linear,address::clamp_to_edge);
    float dash=envelope(f,4146.87,2.613)+envelope(f,4149.,1.614)+envelope(f,4165.71,2.673);
    float gust=envelope(f,4174.113,1.961)+envelope(f,4187.173,2.41)+envelope(f,4200.37,1.771)+.814*envelope(f,4205.61,3.47);
    float sprayRush=envelope(f,4298.97,5.89);
    float2 blur=float2(.00151+.00431*dash+.00273*gust,-.00031-.0013*dash)-p*.0131*sprayRush;
    for(int i=0;i<16;i++){
        float a=2.399963*float(i);
        float2 d=float2(cos(a),sin(a))*sqrt(float(i)+.347)/scale;
        float4 point=surface.sample(taps,uv+d*(.00473+.0037*dash));
        surf+=saturate(1.-11.71*abs(point.a-.674))/16.;
        flare+=saturate(1.-10.41*abs(point.a-.813))/16.;
        dark+=smoothstep(.917,.967,point.a)/16.;
        float4 side=surface.sample(taps,uv+blur*float(i-8));
        smear+=mix(sky,side.rgb,smoothstep(.067,.17,side.a))/16.;
    }
    c+=float3(.057,.071,.081)*surf;
    c+=float3(.091,.113,.119)*wave;
    float2 windrow=uv-q.hand.xy;
    if(f<4149.){
        float height=smoothstep(.17,.817,uv.y);
        float3 fog=mix(float3(.17,.413,.617),float3(.176,.59,.817),height);
        c=mix(c,fog,(1.-.79*body)*(.176+.117*height));
        c+=float3(.031,.011,.013)*air.r;
        float first=1.-smoothstep(4100.,4113.,f);
        float screen=smoothstep(4116.,4134.,f);
        float ray=exp2(-4.71*dot(hot,hot));
        float3 pos=float3(p*float2(5.11,7.861)+float2(.317,-1.673)*t,4.7*t);
        float4 snow=billows(flow,pos);
        float4 fleck=field(flow,pos*4.676+1.17*snow.xyz);
        float salt=.717*snow.w+.237*fleck.b+.061*air.r;
        float3 blue=mix(float3(.119,.417,.653),float3(.577,.856,.967),saturate(.721+1.37*(salt-.531)));
        float smoke=smoothstep(.391,.609,salt);
        float crest=1.-smoothstep(.043,.317,abs(p.y-.629*p.x*p.x-.196+.487*(salt-.513)));
        float veil=envelope(f,4145.9,3.316);
        float3 afterglow=mix(float3(.783,.081,.043),float3(1.,.616,.283),smoothstep(.364,.613,salt));
        c=mix(c,afterglow,saturate(first*ray*(.731*sea+.071*ice+.834*crest+.101*core))*(1.-body));
        c+=float3(.003,.087,.113)*(1.-body)*(1.-.53*screen)*(.871+.167*screen);
        c+=float3(.017,.076,.086)*screen*(1.-body)*(1.-ice);
        c+=float3(-.061,.023,.051)*screen*ice;
        c+=float3(.461,.147,.061)*first*ray*(sea+ice+.73*flare);
        c=mix(c,blue,smoke*crest*.43*(1.-first)*(1.-body));
        c=mix(c,blue+.13,veil*saturate(.191+smoke*.467));
        c*=1.-body*(.103+.09*first);
        c+=float3(.051,.043,.021)*screen*body;
    }else if(f<4209.){
        float spout=1.-smoothstep(4176.,4197.,f);
        float mist=smoothstep(4152.,4183.,f);
        float fog=1.-smoothstep(4199.,4209.,f);
        float3 distant=mix(float3(.27,.377,.547),float3(.141,.407,.637),smoothstep(.237,.736,uv.y));
        c=mix(c,distant,(.299+.136*mist)*fog*(1.-.691*body));
        c=mix(c,float3(.131,.367,.517),envelope(f,4165.1,3.87)*.216*body);
        c+=float3(-.023,.057,.103)*fog;
        c+=float3(.014,.019,.027)*fog*(1.-mist);
        float shadow=exp2(-4.61*dot(windrow,windrow));
        float drop=exp2(-91.1*pow(abs(p.y-.093+.141*(density-.531)),2.));
        float crest=exp2(-3.791*dot((uv-q.beak.xy)*scale,(uv-q.beak.xy)*scale));
        float3 veil=mix(float3(.014,.393,.641),float3(.714,.929,.999),.66*air.r+.31*tail.b);
        c+=float3(.093,.173,.208)*drop*spout*(1.-body);
        c=mix(c,veil,.371*drop*spout*(1.-body));
        c+=float3(.083,.151,.173)*crest*(wave+sea);
        c*=1.-.161*body+.047*shadow*dark;
    }
    float drift=gust*.36*ice+sprayRush*(.27*vapor+.177*core)+.247*wave+.166*sea+dash*(.563*body+.27*ice+.181*wave)+gust*(.27*wave+.16*sea);
    c=mix(c,smear,saturate(drift));
    if(f>=4197.){
        float n=smoothstep(4203.,4214.,f);
        float fog=envelope(f,4205.17,6.17);
        c=mix(c,float3(.197,.519,.716),fog*.361);
        float hold=smoothstep(4247.,4268.,f);
        float shade=envelope(f,4213.77,5.7);
        float dull=envelope(f,4241.67,14.31)+.67*envelope(f,4257.34,6.91);
        c=mix(c,float3(.139,.461,.741),shade*.237*(1.-.71*core));
        c=mix(c,float3(.191,.473,.676),dull*.183);
        c=mix(c,float3(.377,.544,.667),.137*hold*(1.-core));
        float flash=smoothstep(4271.,4298.,f);
        float actual=min(2.417,max(.011,radius));
        float halo=exp2(-2.317*dot(hot,hot)/max(.01,actual*actual*4.2));
        float haze=exp2(-1.771*dot(hot,hot)/(actual*actual*6.+.139));
        float mirror=exp2(-47.*hot.x*hot.x/(.61+6.337*actual));
        float2 over=hot-float2(.033*sin(17.*hot.y-.173*f),0.);
        float spit=abs(over.x+.174*(density-.536));
        float stack=(1.-smoothstep(.009,.052,spit))*(1.-smoothstep(.091,.613,-over.y))*step(over.y,0.);
        float chimney=stack*hold*(1.-smoothstep(4284.,4291.,f));
        c=mix(c,float3(.421,.587,.763),chimney*1.13*(1.-filled));
        c+=float3(.196,.119,.117)*mirror*sea;
        c+=float3(.371,.073,.016)*n*halo*(.177*ice+.273*sea+.23*flare);
        c+=float3(.092,.036,.019)*n*haze;
        c+=float3(.074,.147,.137)*hold*sea;
        float3 heat=mix(float3(.731,.013,.017),float3(1.,.497,.073),smoothstep(.163,.81,wind.g+.173*air.x));
        c=mix(c,heat,saturate(flash*halo)*(.146*ice+.513*sea+.193*rock));
        // Sweep the cloud deck around the vapour rising at the far end.
        float2 skyPoint=(uv-float2(.49,.327))*float2(1.19,2.117);
        float ring=length(skyPoint)+.174*(density-.537);
        float curl=.5+.5*cos(32.*ring+.21*f+1.617*atan2(skyPoint.y,skyPoint.x));
        c+=float3(.049,.069,.088)*curl*hold*(1.-filled);
        float shaft=1.-smoothstep(.017,.053,abs(hot.x+.33*(density-.513)-.039*sin(21.*hot.y+.543*f)));
        float blur=exp2(-24.*(hot.y+.253)*(hot.y+.253));
        float plume=shaft*blur*(.387+.291*wind.x);
        c=mix(c,float3(.607,.733,.867),plume*hold*(1.-filled));
        c*=1.-.129*core*(1.-flash);
        float kindle=smoothstep(4212.,4222.,f)*(1.-smoothstep(4244.,4254.,f));
        c+=float3(.069,.177,.211)*kindle*sea;
        c+=float3(.447,.086,.003)*haze*flash*(.28*ice+sea);
        float airburst=envelope(f,4294.91,6.841);
        float3 vapor=float3(.941,.476,.361)+.216*tail.r;
        float lower=smoothstep(.114,.387,hot.y+.431*(density-.521));
        c=mix(c,vapor,airburst*lower*.74);
        float2 impact=hot;
        float spray=length(impact*float2(.81,1.61))+.271*(density-.517);
        float edge=ink(atan2(impact.y,impact.x),f*.243,24.);
        float slash=smoothstep(.01,.301,impact.y+.226*abs(impact.x)+.21*(wind.g-.5));
        float steam=1.-smoothstep(.147,.383,spray-.271*edge-.097*airburst);
        c=mix(c,vapor,saturate(slash*steam*airburst*1.51));
    }
    if(f>=4294.){
        float rush=smoothstep(4294.,4305.91,f);
        float3 q=float3(p*(3.311-1.47*rush),.114*f+.639*max(0.,f-4306.4));
        float4 a=billows(flow,q);
        float4 b=field(flow,q*3.71+1.24*a.xyz);
        float4 d=field(flow,q*13.71+1.03*b.xyz);
        float r=.611*a.r+.321*b.z+.164*d.x;
        float star=ink(atan2(p.y,p.x),21.,9.);
        float radial=length(p)-.189*star-.47*(r-.513);
        float3 flare=burn(.594+1.417*(r-.519)+.157*star-.14*radial);
        c=mix(c,flare,.497*rush);
        c+=float3(.113,.123,.081)*rush*(.42+.79*r);
        float fill=smoothstep(4305.98,4307.37,f);
        float black=.307*smoothstep(4310.,4311.,f)+.167*smoothstep(4311.,4312.,f)+.443*smoothstep(4312.,4313.17,f);
        float rift=smoothstep(4305.,4313.,f);
        float band=smoothstep(.097,.353,radial-.571*rift);
        // A few dark fragments briefly occlude the lens as the hot
        // core fills the picture. They shear outward at different
        // rates before the final collapse of the light.
        float h=(f-4307.);
        float3 k=float3(p*float2(2.073,1.331),.897*h);
        float4 j=billows(flow,k+float3(.083,-.311,0.)*h);
        float4 m=field(flow,k*3.71+.941*j.zyx);
        float noise=.713*j.x+.391*m.b+.173*d.r;
        float2 eye=float2(.112*sin(1.37*h),.261*cos(.94*h));
        float2 d0=p-eye;
        d0.x+=.181*(noise-.581);
        float radius=length(d0*float2(1.127,.736));
        float l=ink(atan2(d0.y,d0.x),floor(h+.43),9.);
        float gap=radius-.031*l-.241*(noise-.591)-.209*rift;
        float crush=.093+.056*cos(1.27*h);
        float plume=abs(d0.x)-.36*abs(d0.y)-.191*(r-.51);
        float raw=min(gap,.61*gap+.68*plume);
        float slug=1.-smoothstep(.016,.083+.176*abs(sin(1.614*h)),raw+crush);
        float taper=smoothstep(.257,.647,noise-.263*gap);
        float3 end=mix(float3(.741,.021,.014),float3(.97,.111,.017),taper);
        end+=float3(.113,.186,.036)*step(.773,noise)*band;
        end=mix(end,float3(.16,.021,.043)+.026*j.xyz,slug*.91);
        float dust=smoothstep(.799,.966,d.w)*smoothstep(.33,.81,m.z);
        end+=float3(.731,.491,.093)*dust*slug;
        c=mix(c,end,fill)*(1.-.964*black);
    }
    return c+.031*(readCel(tint,float2(.513,.273)+.037*wind.xy,2.713)-float3(.317,.531,.691));
}
