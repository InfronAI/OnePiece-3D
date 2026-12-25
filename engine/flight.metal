// The same lens sees the moving cliff, the silver guard, the ice and
// the bird. Use hard diffuse bands offset by a narrow reflected sky rim.
struct FlightCues {float4 hand,beak,centre,clock,wind;};
// BASTION
// PARRY
// DELIVERY
// RICOCHET
// CONVERGENCE
// TURNKICK
// SPLINTERS
// HAMMERBLOW
// OUTRUSH
// ENCASE
// TAKEOFF
// RUPTURE
// CLASP
// REENTRY
// SALVO
// BOWSPRAY
// GUST
// GLIDE
// LANDFALL
// NARROWS
// UPHILL
// BREAKOFF
// SUBGLACIAL
// WHITECAP
// SHOREBREAK
// DOWNPOUR
// VAULT
// PLUNGE
// RIDGERUN
// BORE
// BREAKLINE
// SNAP
// DESCENT
// GRIP
// COUNTERTURN
// UPLIFT
// HATCH
// INTERCEPT
// SKIMMING
// SKYDIVE
float4 flightFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5);
    int mat=int(pt.drawing.x+.5);
    if(kind==7)return gauntletFace(pt,flow);
    if(kind==8)return apertureIce(pt,flow);
    if(kind==9)return hotCuff(pt,flow);
    if(kind==10)return looseIce(pt,flow);
    if(kind==13)return spearGlass(pt,flow);
    if(kind==14)return spearLava(pt,flow);
    if(kind==15||kind==16)return skimmingFace(pt,flow);
    if(kind>=17&&kind<=19)return chaseIce(pt,flow);
    if(kind==20)return turnShelf(pt,flow);
    if(kind>=21&&kind<=23)return descentFace(pt,flow);
    if(kind==24)return hatchIce(pt,flow);
    if(kind==25)return columnIce(pt,flow);
    if(kind==26||kind==27)return snapFace(pt,flow);
    if(kind>=28&&kind<=31)return coastMaterial(pt,flow);
    if(kind>=32&&kind<=35)return boreMaterial(pt,flow);
    if(kind>=36&&kind<=38)return sprintFace(pt,flow);
    if(kind==129)return plungeFace(pt,flow);
    if(kind>=39&&kind<=41)return plungeFace(pt,flow);
    if(kind>=42&&kind<=44)return vaultFace(pt,flow);
    if(kind>=45&&kind<=48)return downpourFace(pt,flow);
    if(kind>=49&&kind<=53)return surfFace(pt,flow);
    if(kind>=54&&kind<=56)return saltFace(pt,flow);
    if(kind>=57&&kind<=59)return driftFace(pt,flow);
    if(kind>=60&&kind<=64)return bergFace(pt,flow);
    if(kind>=65&&kind<=68)return shaftFace(pt,flow);
    if(kind>=69&&kind<=76)return narrowsFace(pt,flow);
    if(kind>=77&&kind<=81)return basaltShore(pt,flow);
    if(kind>=82&&kind<=85)return glacialFace(pt,flow);
    if(kind==86||kind==87)return gustFace(pt,flow);
    if(kind>=88&&kind<=92)return diveFace(pt,flow);
    if(kind>=93&&kind<=97)return salvoFace(pt,flow);
    if(kind>=98&&kind<=102)return breakerFace(pt,flow);
    if(kind>=103&&kind<=106)return reentryFace(pt,flow);
    if(kind>=108&&kind<=113)return claspFace(pt,flow);
    if(kind>=114&&kind<=120)return eruptSurface(pt,flow);
    if(kind>=121&&kind<=123)return hewnIce(pt,flow);
    if(kind>=124&&kind<=128)return liftFace(pt,flow);
    if(kind==130)return columnIce(pt,flow);
    if(kind==131)return float4(.763,.974,1.,1.);
    if(kind>=132&&kind<=140)return straitFace(pt,flow);
    if(kind>=141&&kind<=146)return encaseFace(pt,flow);
    if(kind==147||kind==148)return iceJet(pt,flow);
    if(kind>=149&&kind<=153)return clashSurface(pt,flow);
    if(kind==154)return parryIce(pt,flow);
    if(kind>=11)return lavaShell(pt,flow);
    if(kind>=5)return basaltFist(pt,flow);
    float3 n=pt.facet.xyz;
    float3 c=pt.impulse.xyz;
    float nd=abs(pt.drawing.z);
    float light=dot(n,normalize(float3(-.528,.729,.427)));
    float value=.632+.197*step(-.14,light)+.198*step(.433,light);
    float edge=1.-smoothstep(.013,.174,nd);
    float rim=dot(n,normalize(float3(.66,.193,-.645)));
    if(kind==0){
        c=c*value+float3(.131,.243,.443)*(1.-value);
        c+=float3(.089,.317,.376)*smoothstep(.44,.76,rim);
        if(mat!=3&&mat!=16)c*=1.-edge*.661;
        if(mat==1||mat==3)c+=float3(.07,.295,.45);
#ifdef PERFORMANCE_PASS
        if(mat==0||mat==4||(mat>=11&&mat<=16)){
            // Split the key, bounce and rim so the face survives the coat's shadow.
            float3 dye=pt.impulse.xyz;
            float3 u=normalize(n*(pt.drawing.z<0.?-1.:1.)+float3(.001));
            float lambert=dot(u,normalize(float3(-.414,.771,.481)));
            float k=smoothstep(.118,.187,lambert);
            float backlight=smoothstep(.591,.716,abs(u.x)+.18*u.y-.26*abs(u.z));
            float3 shadow=mix(float3(.137,.213,.339),float3(.298,.093,.153),
                              smoothstep(.03,.53,dye.r-dye.b));
            float3 base=dye*(.557+.403*k+.108*step(.724,lambert))+shadow*(.364-.233*k);
            if(mat==11)base=dye*mix(float3(.683,.527,.543),float3(1.018,.989,.921),k)
                +float3(.071,.074,.126)*(1.-k);
            if(mat==12)base+=float3(.053,.061,.081)*step(.667,lambert);
            if(mat==14||mat==16)base=dye;
            else{
                float3 rimDye=mix(float3(.17,.277,.394),float3(.44,.187,.073),
                                   smoothstep(.018,.41,dye.r-dye.b));
                base+=rimDye*backlight*(.60+.24*lambert);
                base*=1.-edge*.51;
            }
            c=mix(c,base,.78);
        }
#endif
    }else if(kind==2){
        if(mat==14||mat==16||mat==3){
            c=c*(.781+.256*value)+float3(.031,.059,.089);
        }else{
            float k=.338+.532*light+.117*(value-.55);
            c=mix(c*float3(.136,.738,.989),c*float3(.946,1.09,1.213),saturate(k));
            c=mix(c,float3(.011,.351,.792),saturate(.421-.37*light));
            c+=float3(.211,.221,.242)*smoothstep(.617,.943,rim);
            c*=1.-edge*.253;
            c+=float3(.146,.226,.258)*step(.61,light);
        }
    }else if(kind==3){
        float3 pos=pt.impulse.xyz;
        if(pt.drawing.z<0.)n=-n;
        float4 shear=billows(flow,pos*float3(.57,.263,.716));
        float4 crack=field(flow,pos*float3(1.921,.977,2.7)+shear.zyx*1.617);
        float4 fleck=field(flow,pos*8.41+.573*shear.bgr+.792*crack.xyw);
        float band=abs(fract(pos.x*.582+pos.z*.241-.317*pos.y+
                       .153*shear.x+.144*crack.z-.012*fleck.g)-.5);
        float vein=1.-smoothstep(.001,.017,band);
        float slit=smoothstep(.425,.492,.451*crack.y+.473*shear.y+.132*fleck.b);
        float facet=dot(n,normalize(float3(-.313,.781,.446)));
        float plate=mat==19?.187:.046;
        float depth=.119*pos.y;
        float sky=saturate(.089+.21*facet+.414*shear.g+.243*crack.r+.151*slit+plate+depth);
        c=mix(float3(.008,.197,.517),float3(.39,.847,.97),saturate(sky));
        c=mix(c,float3(.079,.671,1.),.37*slit);
        c+=float3(.174,.254,.219)*vein;
        c+=float3(.161,.257,.217)*step(.643,crack.y+.126*fleck.g)*.37;
        if(mat==19){
            float2 sole=pos.xz-float2(.331,.282)*sign(pos.x);
            float shade=exp2(-54.2*dot(sole*float2(.734,1.21),sole*float2(.734,1.21)));
            float2 roll=pos.xz*float2(.83,1.71);
            float shadow=exp2(-4.816*dot(roll,roll));
            c*=1.-.237*shadow-.399*shade;
        }
        if(mat==16)c+=float3(.53,.354,.31);
        c*=1.-.168*(1.-smoothstep(17.,38.,pt.facet.w));
        c*=.744+.256*smoothstep(-2.,-.03,pos.y);
        if(pt.facet.w>120.)c*=float3(.921,.936,.926);
        if(pt.drawing.w==13.)c=transmitted(c,pt,flow,shear,crack,vein,facet);
    }else{
        float f=light+.283*c.g;
        c=mix(float3(.017,.217,.67),float3(.327,.867,1.),smoothstep(-.41,.643,f));
        c+=float3(.299,.231,.226)*step(.779,f);
        c+=float3(.191,.337,.382)*smoothstep(.381,.83,rim);
        if(mat==3||mat==16)c+=float3(.457,.437,.39);
    }
    return float4(c,1.);
}
float3 wingRelease(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues &q){
    float2 scale=float2(1.76111,1.);
    float f=q.clock.x,t=f/60.,punch=q.clock.y,birth=q.clock.z,fly=q.clock.w;
    float2 screen=(uv-.5)*scale;
    float2 loc=screen;
    float3 optic=normalize(float3(loc*2./q.wind.w,1.));
    float cs=cos(q.wind.z),sn=sin(q.wind.z);
    float3 ray=float3(optic.x*cs+optic.y*sn,optic.y*cs-optic.x*sn,optic.z);
    cs=cos(q.wind.y);sn=sin(q.wind.y);
    ray=float3(ray.x,ray.y*cs-ray.z*sn,ray.z*cs+ray.y*sn);
    cs=cos(q.wind.x);sn=sin(q.wind.x);
    ray=float3(ray.x*cs-ray.z*sn,ray.y,ray.z*cs+ray.x*sn);
    float3 air=ray*float3(2.673,4.614,3.141)+float3(.21,-.24,.109)*t;
    float4 dome=billows(flow,air);
    float4 cloud=field(flow,air*3.61+1.19*dome.rbg);
    float4 cloudlet=field(flow,air*11.76+2.21*cloud.zxy);
    float top=.691*dome.y+.269*cloud.b+.118*cloudlet.x-.085*ray.y;
    float3 sky=mix(float3(.014,.137,.289),float3(.396,.647,.827),smoothstep(.251,.669,top));
    float2 patch=float2(.292,.104)+.065*sin(1.34*air.xy+dome.zw);
    sky+=float3(.213,.25,.276)*smoothstep(.601,.841,top);
    float line=smoothstep(.449,.498,.531*dome.b+.282*cloud.y+.195*cloudlet.g);
    sky+=float3(.034,.058,.079)*line;
    float drift=smoothstep(.286,.827,top)*smoothstep(.1,.616,ray.y);
    sky=mix(sky,float3(.692,.861,.937),.314*drift);
    sky+=.075*(readCel(tint,patch,2.36)-float3(.287,.507,.711));
    float cloudTint=smoothstep(25.,39.,f)*(1.-smoothstep(49.,68.,f));
    sky+=float3(.033,.124,.116)*cloudTint;
    float2 wingMask=(uv-q.centre.xy)*float2(1.027,1.);
    float underwing=exp2(-5.776*dot(wingMask,wingMask));
    float force=smoothstep(26.,43.,f)*(1.-smoothstep(74.,91.,f));
    sky*=1.-force*underwing*float3(.263,.309,.226);
    float4 cell=surface.read(id);
    float3 c=cell.rgb+sky*(1.-cell.a);
    float2 origin=(uv-q.hand.xy)*scale;
    float2 tip=(uv-q.beak.xy)*scale;
    float2 head=(uv-q.centre.xy)*scale;
    // The wave curls around the thrown arm. The streaks at its edge are
    // carried along the ejection axis, leaving the frozen knuckles sharp.
    float2 spine=(q.beak.xy-q.hand.xy)*scale;
    float length2=max(.00001,dot(spine,spine));
    float u=dot(origin,spine)/length2;
    float v=(origin.x*spine.y-origin.y*spine.x)/sqrt(length2);
    float along=clamp(u,0.,1.);
    float2 delta=origin-spine*along;
    float dist=length(delta);
    float size=.217*q.hand.z+.08*punch+.029+sin(3.14159*along)*.107;
    float r=length(origin);
    float z=saturate(u);
    float spiral=sin(6.183*z-10.127*t);
    float lift=.019*spiral*sin(z*3.14);
    float3 phase=float3((u*.83-t*3.62)*2.4,(v+lift)*13.8,3.861*t);
    float4 track=billows(flow,phase);
    float4 blade=field(flow,phase*float3(2.16,3.63,3.19)+track.gbr*1.21);
    float4 grit=field(flow,phase*float3(5.9,10.3,9.4)+blade.wyz*1.81);
    float wave=.322*(track.z-.497)+.144*(blade.x-.536)+.043*(grit.y-.46);
    float mask=dist-size*(1.03+wave*2.)+.061*(track.x-.49);
    float mist=1.-smoothstep(-.099,.111,mask);
    float rise=smoothstep(6.,27.,f)*(1.-smoothstep(43.,68.,f));
    float cast=.613*rise+.309*(1.-birth);
    float roll=smoothstep(-.316,.171,u)*(1.-smoothstep(.79,1.181,u));
    roll*=smoothstep(.042,.264,length(spine));
    float halo=exp2(-4.*dist*dist/(size*size));
    float shell=1.-smoothstep(.009,.058,abs(mask));
    float line2=smoothstep(.256,.73,.68*track.r+.28*blade.z+.183*grit.y);
    float ice=smoothstep(.417,.512,.252*track.x+.521*blade.b+.169*grit.r);
    float3 steam=mix(float3(.024,.454,.962),float3(.627,.997,1.),line2);
    steam+=float3(.219,.258,.286)*ice;
    float fog=mist*(.063+.463*ice+.131*line2)+.33*shell;
    c=mix(c,steam,saturate(fog*cast*roll*.894));
    c+=float3(.009,.112,.166)*halo*roll*cast;
    float energy=exp2(-3.7*r*r/(size*size))*(.529-.393*birth);
    c+=float3(.134,.374,.541)*energy;
    float wing=exp2(-4.331*length(head));
    c+=float3(.016,.108,.212)*birth*wing;
    c+=float3(.087,.261,.327)*exp2(-29.*length(tip))*birth;
    // The hand clears the lens during the opening change of direction.
    if(f<14.){
        float impulse=1.-smoothstep(1.,12.,f);
        float2 inlet=screen-float2(-.47,-.57+f*.186);
        float3 vector=float3(inlet*float2(7.,2.98),1.792*t);
        float4 vortex=billows(flow,vector);
        float4 droplets=field(flow,vector*4.03+1.514*vortex.bgr);
        float ripple=.616*(vortex.y-.491)+.187*(droplets.x-.5);
        float rim=abs(length(inlet)+ripple-.47);
        float opacity=1.-smoothstep(.009,.291,rim);
        float3 chill=mix(float3(.013,.383,.812),float3(.597,.914,.991),
                         smoothstep(.267,.618,.381*vortex.w+.613*droplets.z));
        c=mix(c,chill,opacity*impulse*.847);
    }
    float2 lead=screen-float2(.42,.022);
    float speed=smoothstep(79.,92.,f);
    float3 wind=float3(lead*float2(3.11,5.716)+float2(-6.47,4.32)*t,7.31*t);
    float4 gust=billows(flow,wind);
    float4 snow=field(flow,wind*3.74+1.17*gust.gbr);
    float boom=.543*gust.x+.19*snow.b;
    float rush=smoothstep(.32,.643,boom+.137*fly);
    float3 haze=mix(float3(.061,.569,.914),float3(.813,.99,1.),smoothstep(.23,.532,boom));
    float veil=speed*(.057+.577*rush)*(.257+.743*smoothstep(.076,.251,length(head)));
    c=mix(c,haze,veil);
    float atmosphere=smoothstep(4.,22.,f)*(1.-smoothstep(56.,78.,f));
    float close=1.-smoothstep(3.,14.,f);
    c*=1.-close*float3(.126,.109,.062);
    c+=float3(.013,.048,.057)*atmosphere;
    return c;
}
