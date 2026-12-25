// Procedural surface lighting in the finishing pass. The volume is periodic,
// with four independent channels. All motion is parameterized in seconds.
using Flow=texture3d<float>;
float4 field(Flow vol,float3 p){
    constexpr sampler repeatLinear(coord::normalized,address::repeat,filter::linear);
    float3 i=floor(p),u=fract(p);
    return vol.sample(repeatLinear,(i+.5+u*u*(3.-2.*u))/64.,level(0.));
}
float4 billows(Flow vol,float3 p){
    float4 a=field(vol,p);
    float4 b=field(vol,p*2.26+.58*a.yzx+float3(2.86,9.15,1.09));
    return a*.554+b*.294+field(vol,p*5.34+.71*b.xyz)*.152;
}
float3 burn(float heat){
    float3 c=float3(.215,.016,.054);
    c=mix(c,float3(.64,.015,.039),smoothstep(.04,.26,heat));
    c=mix(c,float3(.94,.031,.025),smoothstep(.27,.42,heat));
    c=mix(c,float3(1.,.27,.018),smoothstep(.56,.66,heat));
    c=mix(c,float3(1.,.66,.064),smoothstep(.729,.82,heat));
    return mix(c,float3(1.,.97,.54),smoothstep(.88,1.04,heat));
}
// SURGE
// Combustion travels along the motion of each hot subject. Wide masks anchor
// the flame fronts and preserve ink lines, eyes, teeth and the cool silhouettes.
float3 livingMagma(float3 c,float3 base,float3 wide,float2 uv,float f,Flow flow){
    float3 x=saturate(c);
    float2 v=(uv-.5)*float2(1.76,1.);
    float t=f/60.;
    // Moving flame fields advance with the exposed drawing. Preserve a
    // shallow drift between its accents so that the hot cracks keep pulsing.
    if(f>=3848.&&f<3971.){
        float rem=fmod(f-3848.,5.);
        t=(f-.781*rem)/60.;
    }
    if((f>=3772.&&f<3807.)||(f>=3822.&&f<3848.)){
        float hold=fmod(f-3772.,5.);
        t=(f+.933*(2.5*min(hold,2.)-hold))/60.;
    }
    if(f>=1839.&&f<1869.)t=(f-.91*fmod(f-1839.,5.))/60.;
    if(f>=3428.&&f<3473.)t=(f-.961*fmod(f-3428.,5.))/60.;
    if(f>=3486.&&f<3515.)t=(f-.837*fmod(f-3486.,5.))/60.;
    bool mouth=f>=2019.&&f<2080.;
    bool close=f>=4032.&&f<4100.;
    bool punch=f>=3848.&&f<4032.;
    bool wolf=f>=1749.&&f<1869.||f>=3412.&&f<3515.||f>=3635.&&f<3706.||f>=3754.&&f<3848.;
    bool wall=f>=2974.&&f<3066.;
    bool orb=f>=4242.&&f<4314.;
    bool hand=f>=2409.&&f<2485.||f>=1407.&&f<1488.;
    bool shatter=f>=1749.&&f<1784.;
    if(!mouth&&!close&&!punch&&!wolf&&!wall&&!orb&&!hand)return c;
    float temp=base.r-max(.63*base.g+.32*base.b,base.b);
    float blaze=smoothstep(.125,.49,x.r-x.b);
    float layer=smoothstep(.134,.46,temp);
    float plume=smoothstep(.103,.49,wide.r-wide.b);
    float metal=smoothstep(.118,.31,base.r-base.b);
    if(mouth){
        float u=abs(uv.y-.5);
        float spread=.18*envelope(f,2022.,9.)+.17*envelope(f,2079.,6.);
        float tooth=smoothstep(.23-spread,.425-spread,u);
        metal=max(metal,tooth);plume=max(plume,tooth);
    }
    if(plume+metal<.04)return c;
    // Ascending convection and crosswind, specified in screen heights / s.
    float2 dir=close?float2(.06,-.83):punch||wall?float2(-1.21,-.36):
               mouth?float2(.03,.69*sign(v.y)):
               hand?float2(-1.2,-.21):float2(-.62,-.47);
    float spread=close?6.:orb?13.5:wolf?10.:8.;
    float3 p=float3(v*float2(1.,.89)-dir*t,t*.52)*spread;
    float4 q=billows(flow,p);
    float4 fleck=field(flow,p*7.16+q.wyx*2.);
    float curl=dot(q.rgb-.5,float3(.74,.29,.14))+.5;
    float glass=smoothstep(.31,.81,x.g);
    float gap=1.-smoothstep(.022,.12,abs(q.g-q.r*.56-.206));
    float shade=(curl-.49)*1.76+(.4-fleck.g)*.084;
    float3 magma=burn(.42+shade+.23*glass+.12*gap);
    float opacity=.20*layer+.22*metal+.15*plume;
    float strength=saturate(.86*blaze+.42*plume)*smoothstep(.02,.18,x.r);
    if(close){
        // An incandescent hand with a charcoal crust. Dark joints hold
        // their shape against the sky when the camera races underneath.
        float core=.52+1.98*(curl-.46)+.18*glass+.09*gap+.06*(fleck.x-.5);
        float3 rock=burn(core);
        float fracture=smoothstep(.43,.592,q.z-.16*(q.w-.5));
        float3 clinker=mix(float3(.193,.019,.057),float3(.782,.052,.023),fracture);
        float hills=smoothstep(.27,.49,q.x+.019*fleck.x);
        rock=mix(clinker,rock,hills);
        rock+=float3(.28,.158,.014)*glass*gap*hills;
        rock=mix(rock,float3(1.,.1,.01),.43*(1.-glass));
        float mask=blaze*smoothstep(.25,.76,x.r)*(.56+.191*glass);
        return mix(c,rock,mask)+float3(.12,.031,.007)*plume*(1.-mask);
    }
    float leftOver=(1.-blaze)*plume*(.21+.66*smoothstep(.49,.61,curl));
    float halo=leftOver*smoothstep(.47,.68,curl+.29*layer);
    if(wolf){
        float eminence=(.22+.74*metal)*(.77+.91*layer);
        float face=1.-smoothstep(.3,.74,base.b);
        float flash=shatter?envelope(f,1774.,11.):0.;
        opacity=opacity*(.81+.32*face)+.22*flash;
        magma=burn(.44+.92*shade+.11*glass+.057*gap+.12*flash);
        halo*=eminence;
    }
    if(mouth){
        float lip=smoothstep(.15,.41,abs(v.y)+.07*(curl-.5));
        float pulse=envelope(f,2022.,9.)+envelope(f,2079.,6.);
        float cover=smoothstep(.52,.82,base.r+.27*lip);
        float3 hot=burn(.24+shade*.88+.16*lip+.083*pulse);
        float mask=lip*(.58+.36*cover);
        c=mix(c,hot,mask*.46)+lip*float3(.26,.014,.006);
        return mix(c,burn(.19+shade+.11*lip),.48*plume*cover);
    }
    if(orb){opacity*=.63;halo*=.58;}
    if(hand){opacity*=.53;halo*=.62;}
    if(wall){opacity*=.79;}
    if(punch){
        float blinding=envelope(f,4018.,13.);
        opacity+=.05;
        float heat=blinding*smoothstep(.03,.52,wide.r-wide.b);
        c+=float3(.41,.053,.025)*heat;
        strength=max(strength,heat*.58);
    }
    c=mix(c,magma,saturate(opacity*strength));
    c+=float3(.41,.111,.027)*glass*blaze*plume*(.32+.84*smoothstep(.54,.79,curl));
    return mix(c,magma,saturate(halo)*.42);
}


// Breakers are evaluated in ocean coordinates. The apparent longitudinal
// velocity rises towards the near plane and the trailing edge turns to foam.
float3 rollers(float3 c,float3 soft,float2 uv,float f,Flow flow){
    bool cross=f<25.;
    bool crack=f>=3066.&&f<3245.;
    bool skim=f>=3515.&&f<3635.;
    bool shadow=f>=4032.&&f<4100.;
    bool wall=f>=3848.&&f<3971.;
    bool last=f>=4198.&&f<4311.;
    if(!cross&&!crack&&!skim&&!shadow&&!wall&&!last)return c;
    float t=f/60.;
    float x=uv.x,y=uv.y;
    float v=luma(c);
    float b=smoothstep(.086,.36,c.b-c.r);
    float k=1.-smoothstep(.30,.652,luma(soft));
    float4 curl;
    if(crack){
        float time=(f-3066.)/179.;
        if(time<.102||x<.18||x>.79)return c;
        float spread=smoothstep(.079,.483,time);
        float4 swell=billows(flow,float3(x*24.,y*9.6-time*6.4,time*6.5));
        float4 crest=field(flow,float3(x*87.,y*49.-time*27.,time*12.)+.89*swell.gbr);
        float fracture=1.-smoothstep(.17,.268,abs(x-.494)+.052*(swell.r-.5));
        float water=fracture*spread*(1.-smoothstep(.29,.49,luma(soft)))*b;
        float vapor=pow(saturate(.94*swell.y+.45*crest.r-.51+(.51-abs(x-.52))*1.12),2.3);
        float surge=.5+.28*cos(14.*y-4.71*time+1.83*swell.r);
        float white=smoothstep(.583,.695,.68*swell.b+.34*crest.y+.08*surge);
        float3 sea=mix(float3(.023,.189,.37),float3(.39,.721,.92),swell.b);
        sea=mix(sea,float3(.83,.945,1.),white);
        c=mix(c,sea,.64*water);
        return c+vapor*water*float3(.087,.123,.145);
    }
    float phase=skim?smoothstep(3581.,3609.,f):0.;
    float level=skim?.77-.12*phase:cross?.892:shadow?.84:last?.69:.85;
    float scale=skim?1.14:.78;
    float depth=1./(.168+max(0.,y-level+.23));
    float axis=(x-.5)*depth;
    float3 sea=float3(axis*2.37-2.5*t,depth*1.87+t*3.34,t*.94);
    float speed=skim?1.99:1.;
    curl=billows(flow,sea*scale+float3(-t*speed,0.,0.));
    float4 band=field(flow,sea*3.719+.74*curl.xyz);
    float4 mist=field(flow,sea*13.24+band.rgb);
    float h=.39*(curl.g-.5)+.117*(band.g-.48)+.054*(mist.x-.47);
    float wind=.048*sin(11.*x+7.43*t+curl.r*1.4);
    float row=y-level-h+wind;
    float crest=smoothstep(-.037,.007,row)*(1.-smoothstep(.011,.182,row));
    float lace=smoothstep(.425,.674,curl.b+.47*(band.b-.5)+.17*(mist.b-.5));
    float salt=pow(mist.a,4.);
    float3 ocean=mix(float3(.023,.157,.37),float3(.084,.624,.839),curl.y);
    float3 froth=mix(float3(.383,.73,.95),float3(.97,.995,1.),saturate(.57*band.r+lace*.47+salt*.45));
    float cover=1.;
    if(cross){
        cover=.79;
        ocean*=.83;
    }else if(skim){
        if(f<3582.){
            float z=length(uv-float2(.492,.55));
            float warp=(1.-smoothstep(.094,.61,z))*k;
            return c+warp*(.053+.294*lace)*float3(.13,.37,.47);
        }
        // The wake catches the falcon as it descends. Light from the
        // approaching fire travels along the crests on the right.
        float trail=1.-smoothstep(3609.,3629.,f);
        cover=trail*(.91+.077*band.r)*k*(.81+.19*crest);
        float rim=smoothstep(.29,1.,x)*smoothstep(3582.,3622.,f);
        float light=rim*lace*smoothstep(.19,.64,y);
        c=mix(c,float3(.888,.353,.216),light*k*.46);
        c+=float3(.35,.135,.017)*light*smoothstep(.12,.5,v);
        froth=mix(froth,float3(1.,.76,.68),rim*.47);
    }else if(shadow||wall){
        cover=(shadow?.32:.48)*k;
        float volcanic=smoothstep(.07,.54,soft.r-soft.b);
        ocean=mix(ocean,float3(.46,.122,.078),.61*volcanic);
        froth=mix(froth,float3(1.,.741,.44),volcanic);
    }else if(last){
        cover=(1.-smoothstep(.045,.227,abs(x-.5)-.41*(y-.68)))*.48*k;
        cover*=smoothstep(4200.,4228.,f)*(1.-smoothstep(4262.,4308.,f));
    }
    float density=smoothstep(-.046,.007,row);
    c=mix(c,ocean,cover*density*.5);
    return mix(c,froth,cover*saturate(.64*crest+.39*lace*density+.51*crest*lace+salt*.42*density));
}

// Narrow turquoise rim lit from within each feather. Reflections slide across
// the existing feather barbs, without animating the outline of the animal.
float3 crystalline(float3 c,float3 soft,float2 uv,float f,Flow flow){
    bool front=f>=1869.&&f<2080.;
    bool wave=f>=3066.&&f<3412.;
    bool low=f>=3515.&&f<3741.||f>=3754.&&f<3848.;
    bool ice=f>=1577.&&f<1749.||f>=2281.&&f<2372.;
    if(!front&&!wave&&!low&&!ice)return c;
    float a=smoothstep(.031,.205,c.b-c.r+.025);
    float mask=a*smoothstep(.18,.59,luma(c))*(1.-smoothstep(.84,1.,luma(c)));
    if(mask<=.013)return c;
    float t=f/60.;
    float2 pos=uv*float2(1.762,1.);
    float4 facet=field(flow,float3(pos*float2(18.4,28.7)+float2(-3.7*t,2.83*t),t*1.14));
    float ray=dot(pos,float2(.71,.35))-.58*t-.13*facet.b;
    float light=pow(.5+.5*sin(ray*13.42),6.);
    float edge=smoothstep(.013,.216,luma(c)-luma(soft));
    float value=(.48+.27*facet.y)*mask*(ice?.35:f<1947.?.377:(f>=3066.&&f<3245.)? .41:.72);
    float3 hue=float3(-.297,.157,.174)+float3(.22,.181,.144)*edge;
    return c+value*(hue+light*float3(.106,.164,.159));
}

// A tunnel through a fractured ice wall. Shoot through the far rim while
// the two fighters stay on the other side. Distances are in metres. The
// camera backs out of the sleeve and then drives through its axis.
float3 punchHole(float3 c,float2 uv,float f,Flow flow){
    float t=(f-575.)/60.;
    float phase=smoothstep(575.,597.,f)*(1.-smoothstep(598.,614.,f));
    float drive=smoothstep(596.,612.,f);
    float2 p=(uv-.5)*float2(1.76111,1.);
    p+=float2(.074*sin(t*6.),.047*sin(t*8.3))*phase;
    float roll=.176*sin(6.74*t)-drive*.268;
    float2 d=float2(dot(p,float2(cos(roll),sin(roll))),dot(p,float2(-sin(roll),cos(roll))));
    float angle=atan2(d.y,d.x);
    float radius=max(length(d),.004);
    float3 ray=float3(d,1.);
    float3 origin=float3(.083*phase,-.041*phase,-.674-2.27*phase);
    float sector=pen(angle,12.,825.);
    float R=.874+.175*sector+.034*sin(4.*angle+.21)+.051*(pen(angle,35.,57.)-.5);
    float A=dot(d,d);
    float B=dot(d,origin.xy);
    float C=dot(origin.xy,origin.xy)-R*R;
    float exitZ=(-B+sqrt(max(.0001,B*B-A*C)))/max(.00001,A);
    float3 point=origin+ray*exitZ;
    // Perturb the cylindrical wall and intersect a second time. The cracks
    // are tied to the 3D surface, not to the view or to pixel coordinates.
    float4 rough=billows(flow,point*float3(3.17,3.17,1.08));
    float segments=angle*2.54648+.37*sin(4.*angle)+.25*sin(2.*angle);
    float cut=abs(fract(segments+.199*(rough.x-.5))-.5);
    float channel=.161*(rough.b-.5)+.078*(rough.g-.5)+.047*cut;
    exitZ+=channel/radius;
    point=origin+ray*exitZ;
    float3 q=point*float3(4.6,4.6,1.24);
    float4 ice=billows(flow,q);
    float4 cell=field(flow,q*float3(5.9,5.9,1.43)+rough.xyz);
    float bevel=point.z+.24*(ice.w-.5)+.054*(cell.b-.5);
    float lip=smoothstep(-.013,.015,-bevel);
    float shore=1.-smoothstep(.016,.057,abs(bevel)+.053*(ice.z-.5));
    float lift=1.-smoothstep(.056,.67,abs(point.z));
    float path=segments*1.19+.23*(rough.x-.5)+.213*(ice.y-.5)+.20*point.z;
    float chips=abs(fract(path)-.5);
    float wedges=1.-smoothstep(.002,.014+.012*ice.w,chips);
    float seams=(1.-smoothstep(.002,.011,cut))*(.58+.42*cell.a);
    float foil=abs(fract(path*4.73+.11*ice.z)-.5);
    float rimLight=(1.-smoothstep(.002,.018,foil))*smoothstep(.31,.74,cell.b);
    float halfPlane=step(.5,fract(path));
    float polygon=fract(segments+.22*point.z+.102*rough.z);
    float4 pocket=billows(flow,point*float3(7.16,6.15,5.33)+.62*ice.bag);
    float split=fract(1.54*point.z+.76*polygon+.54*rough.z+.133*(pocket.w-.5));
    float vein=(1.-smoothstep(.0,.032,abs(split-.44)))*smoothstep(.46,.71,pocket.r);
    float frostLayer=step(.61,split)*(.24+.76*ice.a);
    float roughness=.531*rough.w+.302*ice.x+.167*cell.g;
    float shine=.62*roughness+.142*halfPlane+.119*lift+.096*sin(6.*angle+2.*rough.r);
    shine+=.255*(pocket.b-.5)+.087*frostLayer+.143*sector+.117*polygon;
    float3 wall=mix(float3(.078,.189,.376),float3(.302,.641,.837),saturate(shine));
    wall+=float3(.22,.27,.313)*smoothstep(.691,1.03,shine);
    wall+=float3(.17,.22,.26)*seams+wedges*float3(.29,.363,.37)+.11*rimLight;
    wall+=vein*float3(.25,.3,.38)+.131*(pocket.zyw-.46);
    wall+=.052*float3(.417,.81,1.)*smoothstep(.73,.93,cell.r);
    wall+=.066*(roughness-.52)+.093*lift;
    // A band of flame travels along the outside of the sleeve and rolls
    // over the crystalline facets before burning out in a patch of steam.
    float4 vapor=billows(flow,q*.79+float3(.43*t,3.8*t,-5.19*t));
    float front=1.-smoothstep(.014,.245,t-.112+.064*point.z+.173*(vapor.z-.52));
    float red=front*(.473+.458*smoothstep(.38,.61,vapor.b));
    float hot=.296*roughness+.37*vapor.x+.266*vapor.y+.17*front+.12*wedges;
    float3 melt=burn(hot)*.891+float3(.124,.167,.183);
    melt+=float3(.8,.513,.361)*(seams*.51+rimLight*.49+.7*wedges);
    wall=mix(wall,melt,red);
    float3 frost=mix(float3(.494,.867,.995),float3(1.,.795,.558),red);
    float glint=shore*(.61+.39*cell.x);
    wall+=frost*.18*lift*ice.z;
    float mist=phase*exp2(-7.1*abs(point.z))*(.52+.48*vapor.x);
    c=mix(c,wall,lip);
    c=mix(c,frost,.281*mist+.721*glint);
    // Condensation momentarily hides the change in point of view.
    float wash=envelope(f,602.55,2.38);
    float4 steam=billows(flow,float3((p+float2(3.74*t,.34*t))*float2(4.,7.),t*1.21));
    c=mix(c,float3(.422,.725,.886),wash*(.117+.473*steam.z));
    return c;
}

// Light passing between the lens and the subjects on selected transitions.
// These affect the current cel only. No neighbouring frame is ever mixed in.
// Droplets form on the low-pressure side of the shock. The cloud moves
// radially away from the impact. Each eddy self-shadows under the crest.
float3 vapour(float3 c,float2 q,float radius,float clock,float strength,
              float3 shade,float3 frost,Flow flow){
    float r=length(q);
    float2 v=q*(.32+1.02/(radius+.633));
    v+=float2(.031,-.037)*clock+.057*float2(-q.y,q.x)*clock;
    float4 n=billows(flow,float3(4.73*v,clock));
    float4 d=billows(flow,float3(18.27*v,clock*2.07)+n.ywx*1.77);
    float4 k=field(flow,float3(v*66.,clock*1.14)+1.87*d.zxy);
    float front=r-radius+.56*(n.r-.49)+.17*(d.w-.57)+.051*(k.y-.55);
    float density=1.-smoothstep(.05,.257,front);
    float roll=smoothstep(.38,.59,n.b+.19*(d.x-.39)+.055*(k.w-.56));
    float edge=(1.-smoothstep(.006,.027,abs(front-.048)))*(.53+.47*roll);
    float sheen=smoothstep(.38,.63,n.a+.14*(d.x-.5));
    float shadeLevel=saturate(.36*roll+.64*sheen-.26*front-.18);
    float3 mist=mix(shade,frost,shadeLevel);
    mist+=float3(.34,.291,.242)*(edge+.43*(d.g-.5)+.16*(k.b-.53));
    float holes=smoothstep(.39,.68,n.g+d.w*.17);
    float alpha=strength*density*(.76+.24*holes);
    return mix(c,mist,saturate(alpha));
}
// When the punch sweeps across camera the black clinker on the forearm
// trails into the reverse shot. Wake lines accelerate along the turn.
float3 counterturn(float3 c,float2 uv,float f,Flow flow){
    bool far=f<2940.;
    float t=far?(f-2903.5)/10.5:(f-2973.75)/9.;
    float2 p=(uv-.5)*float2(1.7611,1.);
    float2 a=float2(p.x+.27*p.y,p.y-.27*p.x);
    float4 n=billows(flow,float3((a+float2(.88,.374)*t)*float2(2.73,6.74),3.31*t));
    float4 d=billows(flow,float3((a+float2(1.42,.061)*t)*float2(7.14,18.26),5.6*t)+.94*n.gbr);
    float pass=abs(a.y-.39*a.x+.905*t-.142)+.54*(n.b-.51)+.211*(d.w-.57);
    float density=(1.-smoothstep(.087,.59,pass))*envelope(t,.0,.461);
    float front=1.-smoothstep(-.06,.037,pass-.25);
    float3 ash=mix(float3(.028,.053,.104),float3(.446,.319,.352),n.r);
    float3 ember=burn(.48+.91*(d.b-.51)+.14*n.g);
    float sparks=smoothstep(.52,.58,d.y+.14*(n.r-.8));
    float3 smoke=far?float3(.413,.61,.73):float3(.374,.328,.387);
    ash=mix(ash,ember,front*(.29+.71*sparks));
    float kelvin=far?.69:.394;
    ash=mix(ash,smoke+.427*(n.y-.529),kelvin);
    c=mix(c,ash,.85*density);
    float3 bounce=far?float3(.012,.074,.146):float3(.057,.116,.107);
    return c+bounce*envelope(t,-.049,.48);
}
// First the air trapped between the fist and the ice compresses. Then an
// annular fracture runs along the surface faster than the shattered blocks.
float3 hammer(float3 c,float2 uv,float f,Flow flow){
    float2 p=(uv-.5)*float2(1.7611,1.);
    if(f>=3065.){
        // Single exposure through the reverse face of an ice platelet.
        float4 n=billows(flow,float3(4.2*p,1.927));
        float3 glass=float3(.729,.724,.913)+.4*(n.r-.5)+.185*(n.b-.63);
        float bend=smoothstep(.165,.84,n.b+.24*(n.g-.74));
        return mix(saturate(c),glass,.473+.306*bend);
    }
    float t=(f-3003.)/12.;
    float2 q=p+float2(.285+.116*smoothstep(3002.,3012.,f),.003);
    float2 ortho=q*float2(1.33,.95);
    float r=length(ortho);
    float4 n=billows(flow,float3(ortho*4.5,t*1.42));
    float4 d=billows(flow,float3(ortho*12.25,t*3.11)+n.rgb*.79);
    float impact=envelope(f,3003.5,4.41);
    float rim=.081+.72*smoothstep(2997.,3008.,f);
    float dist=r-rim-.18*(n.g-.5)-.08*(d.y-.5);
    float pressure=1.-smoothstep(.01,.11,abs(dist));
    float haze=1.-smoothstep(-.062,.196,dist);
    float glaze=smoothstep(.227,.57,n.w+.17*(d.r-.38));
    float3 snow=mix(float3(.074,.124,.23),float3(.398,.701,.893),glaze);
    snow*=.93+.48*(d.z-.56);
    float mask=smoothstep(.074,.141,r+.173*(n.w-.51));
    float3 body=mix(c,snow,impact*haze*(.4+.47*mask));
    body+=float3(.268,.357,.417)*pressure*impact;
    body*=1.-float3(.089,.122,.067)*impact;
    body+=float3(.097,.113,.084)*exp2(-4.67*r)*impact;
    // Scatter from the compressed air reaches the far side of the sheet
    // before the magma does. The knuckles keep the harder silhouette.
    float wide=envelope(f,3002.75,2.33)*(1.-smoothstep(-.07,.34,dist));
    body=mix(body,1.06*snow,.42*wide);
    float torch=smoothstep(3002.,3008.,f)*(1.-smoothstep(3013.,3029.,f));
    float wave=(f-3004.)/13.;
    float a=atan2(ortho.y,ortho.x);
    float stretch=pen(a,83.,13.);
    float contour=abs(r-.37*wave-.169*stretch-.147*(n.x-.49));
    float forks=1.-smoothstep(.005,.041,contour);
    float streak=smoothstep(.561,.69,stretch)*smoothstep(.094,.419,r);
    float3 fire=burn(.37+.67*(d.r-.42)+.36*n.b+.16*streak);
    float trailing=exp2(-abs(contour)*4.47);
    body=mix(body,fire,torch*(.51*trailing+.317*streak));
    body+=float3(.305,.139,.057)*forks*torch;
    body*=1.-float3(.055,.125,.035)*envelope(f,3007.,4.8);
    return body;
}

// Track backwards between two close ice faces. Reconstruct wall points
// from the frustum, including the falling reflection of the lava behind.
// The two views share a visual axis through the runner's eyes.
float3 corridor(float3 c,float2 uv,float f,Flow flow){
    float t=(f-4099.5)/12.;
    float a=envelope(t,0.,.614)*(1.-smoothstep(.97,1.38,abs(t)));
    float2 p=(uv-float2(.498,.445))*float2(1.7611,1.);
    float lateral=abs(p.x);
    float depth=.317/max(.156,lateral);
    float3 world=float3(depth*p.y+3.*sign(p.x),depth-1.12*t,sign(p.x));
    float4 n=billows(flow,world*float3(5.46,4.35,.56));
    float4 d=billows(flow,world*float3(12.,25.5,.819)+1.32*n.yzx);
    float4 k=field(flow,world*float3(62.,86.,2.34)+2.43*d.rba);
    float ray=depth+(n.r-.5)*.18+(d.w-.5)*.058;
    float plane=fract(4.315*ray+.13*n.y+.094*d.z);
    float lip=1.-smoothstep(.002,.034,abs(plane-.39));
    float facet=smoothstep(.39,.44,plane);
    float3 crystal=mix(float3(.023,.244,.49),float3(.479,.824,.923),
                       .24*facet+.31*n.b+.44*d.x);
    crystal+=float3(.366,.287,.191)*(.82*lip+.355*(k.r-.54));
    float seam=1.-smoothstep(.002,.025,abs(n.y-.457+.1*d.r+.039*(k.b-.5)));
    crystal+=float3(.239,.412,.576)*seam;
    float sun=smoothstep(.358,.934,depth+.22*(n.y-.52))*smoothstep(-.57,-.025,-p.y);
    float3 reflection=burn(.412+.213*d.x+.322*(n.g-.63));
    crystal=mix(crystal,reflection,sun*(.63-.207*saturate(t)));
    float b=.79-.48*a+.113*p.y;
    float edge=lateral-b+.073*n.y-.126*d.x;
    float side=smoothstep(-.111,.036,edge);
    c=mix(c,crystal,side*pow(a,.51)*.97);
    float shoulder=exp2(-abs(edge)*12.41);
    c+=float3(.184,.253,.246)*a*shoulder;
    float water=smoothstep(.099,.553,p.y+.157*(d.r-.5));
    float4 surf=billows(flow,float3(5.24*p.x/(.29+abs(p.y)),(p.y-.19*t)*13.2,t*1.4));
    float4 splash=field(flow,float3(p*float2(19.1,55.),t*2.1)+2.*surf.wzy);
    float3 wake=mix(float3(.017,.307,.492),float3(.79,.909,.954),
                    smoothstep(.29,.66,surf.z+.228*(splash.r-.5)));
    c=mix(c,wake,.77*water*a);
    float cheek=1.-smoothstep(.155,.319,length(p*float2(1.,1.07)));
    if(f<4100.)c+=a*cheek*float3(.15,.184,.237);
    else{
        c+=a*float3(.027,.016,-.027)*(1.-.78*cheek);
        c*=1.-cheek*float3(.141,.244,.214)*a;
        c*=1.-float3(.061,.069,.043)*a;
    }
    return c;
}
// The sprint throws a single oblique sheet of water from the heel. The
// broken ridges are evaluated along the sheet, the foam slips across it.
float3 skate(float3 c,float2 uv,float f,Flow flow){
    float2 p=(uv-.5)*float2(1.76111,1.);
    float a=(f-4197.5)/13.;
    float s=dot(p,float2(.825,-.565));
    float b=dot(p,float2(.565,.825));
    float u=s-.366*a;
    float v=b+.108*a;
    float4 n=billows(flow,float3(u*2.31,v*6.37,a*.717));
    float4 d=billows(flow,float3(u*9.3,v*19.27,a*1.38)+n.yzw*1.12);
    float4 fine=field(flow,float3(u*54.,v*98.,a*2.1)+d.xyz*2.11);
    float h=b+.113+.356*a+.441*(n.y-.486)+.147*(d.r-.51)+.062*(fine.x-.493);
    float cold=smoothstep(-.26,.29,h);
    float split=.43+.126*(n.r-.48)+.08*(d.z-.51);
    float facet=smoothstep(.012,.036,abs(fract(v*4.6+n.x+d.z*.48)-.51));
    float3 panel=mix(float3(.007,.14,.252),float3(.165,.498,.741),n.g+.141*facet);
    float salt=smoothstep(.312,.719,d.y+.135*(n.b-.55)+.042*(fine.w-.48));
    float3 crest=mix(float3(.048,.258,.478),float3(.756,.907,1.),salt);
    float3 sea=mix(panel,crest,cold);
    float broken=smoothstep(.32,.58,d.b+.119*(fine.z-.52));
    float streak=1.-smoothstep(.001,.063,abs(fract(7.21*v+.69*n.y+.29*d.z)-.5));
    sea+=float3(.256,.327,.243)*(streak*broken+.59*(fine.r-.5));
    float edge=1.-smoothstep(.031,.197,abs(h-split+.33));
    sea=mix(sea,float3(.802,.919,1.),edge*broken);
    float density=smoothstep(4187.,4197.,f)*(1.-smoothstep(4199.,4209.,f));
    float weight=smoothstep(-.444,.097,h)+.48*envelope(a,.0,.46);
    float back=smoothstep(4199.,4204.,f)*(1.-smoothstep(4205.,4210.,f));
    c=mix(c,sea,.94*density*saturate(weight));
    c*=1.-float3(.087,.145,.115)*back;
    return c;
}

// A column of cooling slag rolls into a three-lobed vortex. Angular
// velocity falls off from the centre. Coherent ridges travel from the
// fireball to the edge of the creature's jaws during the uncoiling.
float3 crucible(float3 c,float2 uv,float f,Flow flow){
    float grow=smoothstep(3432.,3451.,f);
    float open=smoothstep(3448.,3465.,f);
    float2 axis=mix(float2(.364,.53),float2(.471,.501),grow);
    float2 p=(uv-axis)*float2(1.76111,1.);
    p.x*=1.-.37*open;
    p.y+=.049*open;
    float t=(f-3430.)/32.;
    float r=length(p);
    float angle=atan2(p.y,p.x);
    float v=angle+.54*log(r+.103)-t*1.98/(.69+r*r);
    float2 spiral=float2(cos(v),sin(v))*r;
    float4 n=billows(flow,float3(spiral*5.17,t*.779));
    float4 d=billows(flow,float3(spiral*14.89,t*1.387)+n.xyz*1.31);
    float4 fleck=field(flow,float3(spiral*54.6,t*4.36)+d.yzw*2.17);
    float wave=r-.196*t+.056*(n.y-.57);
    float phase=v*3.+wave*13.79+6.28*(n.x-.5)+2.17*(d.y-.47);
    phase+=.41*sin(2.*v-5.*wave)+.18*(fleck.g-.47);
    float rim=.49+.49*sin(phase)+.126*(fleck.x-.52);
    float stream=smoothstep(.023,.122,r)*smoothstep(.267,.527,rim);
    float striation=1.-smoothstep(.063,.251,abs(sin(1.50*phase+3.4*d.w)));
    float gain=smoothstep(3430.,3443.,f)*(1.-smoothstep(3453.,3464.,f));
    float heat=.123+.26*n.z+.22*d.r+.18*striation+.217*rim+.17*stream;
    heat+=.333*exp2(-r*12.)-.216*open;
    float3 slag=burn(heat-.111+.216*(d.w-.57)+.045*n.w);
    float scale=.337+.299*grow+.057*open;
    float distance=r-scale+.167*(n.y-.53)+.093*(d.r-.54);
    float mask=1.-smoothstep(-.104,.045,distance);
    float crust=1.-smoothstep(.037,.503,rim+.46*(d.g-.44));
    float3 coal=mix(float3(.031,.047,.084),float3(.25,.057,.079),n.w);
    slag=mix(slag,coal,.758*crust);
    float emberVein=1.-smoothstep(.011,.082,abs(d.x-.65+.11*rim+.15*(fleck.a-.41)));
    slag+=float3(.182,.327,.076)*emberVein*stream;
    slag+=float3(.102,.064,.058)*(.29+.71*d.g);
    float edge=(1.-smoothstep(.006,.052,abs(distance+.07)))*stream;
    slag+=float3(.943,.206,.027)*edge;
    float aperture=smoothstep(.174,.68,-p.x+.327*open+.11*n.b);
    mask*=1.-open*aperture;
    float face=smoothstep(3452.,3458.,f)*(1.-smoothstep(.046,.46,p.x+.083*(n.g-.49)));
    mask*=1.-face*.852;
    float sparks=smoothstep(.771,.874,fleck.a)*smoothstep(.563,.691,d.y);
    c=mix(c,slag,.916*mask*gain);
    c+=float3(.71,.34,.164)*sparks*gain;
    c*=1.-float3(.105,.039,-.023)*gain;
    return c;
}

// At very close range the lancets splinter in the plane of focus. A
// single set of vanishing points connects the incoming tips and the
// reverse view of the fist. Each sliver has a cool and an amber facet.
float3 lanceShear(float3 c,float2 uv,float f,Flow flow){
    float t=(f-1406.5)/9.;
    float2 p=(uv-float2(.425,.426))*float2(1.7611,1.);
    float r=length(p);
    float a=atan2(p.y,p.x);
    float4 n=billows(flow,float3(p*3.96+float2(1.09,-.58)*t,t*.639));
    float4 k=field(flow,float3(p*13.78,t*.954)+2.21*n.yzw);
    float spoke=(a+.126*t)*4.29718+.714*(n.b-.58)+.13*(k.w-.3)+.78*sin(a*4.);
    float center=floor(spoke);
    float spin=splinterHash(float2(center,13.7));
    float l=.29+.817*spin+.432*t;
    float cut=.17+.701*spin;
    float sector=fract(spoke)-cut;
    float halfWidth=(.232+.196*spin)*(1.-smoothstep(.074,l+.23,r));
    float shard=(1.-smoothstep(halfWidth-.064,halfWidth,abs(sector)))
                *(1.-smoothstep(l-.116,l,r));
    float heat=smoothstep(-.57,.4,p.x+.19*t+.22*(n.b-.47));
    float3 base=mix(float3(.127,.381,.65),float3(.74,.179,.032),heat);
    float3 tip=mix(float3(.85,.965,1.),float3(1.,.736,.385),heat);
    float face=smoothstep(-.04,.01,sector);
    float rim=1.-smoothstep(.012,.068,abs(sector));
    float3 ice=mix(base,tip,.032+.388*face+.249*rim);
    float3 air=mix(float3(.112,.353,.682),float3(.537,.153,.108),heat);
    air+=.198*n.r+.121*(k.b-.5);
    float strength=envelope(t,.023,.438);
    c=mix(c,air,strength*(.692+.154*n.z));
    c=mix(c,ice,.728*shard*strength);
    c+=float3(.49,.32,.281)*strength*exp2(-6.31*r);
    c*=1.-float3(.131,.17,.081)*strength;
    if(f>=1407.)c+=float3(.153,.181,.172)*envelope(t,.06,.423);
    return c;
}
// The second punch reverses the camera axis. A strip of the basalt shell
// glides past the lens before the cold counterforce arrives.
float3 ironGuard(float3 c,float2 uv,float f,Flow flow){
    bool thrust=f<1500.;
    float t=thrust?(f-1487.5)/5.2:(f-1509.5)/6.6;
    float2 p=(uv-.5)*float2(1.76111,1.);
    float u=p.x+.48*t;
    float v=p.y+.13*p.x+.09*t;
    float4 n=billows(flow,float3(u*2.96,v*4.43,t*.713));
    float4 d=billows(flow,float3(u*7.7,v*19.9,t*.857)+n.gbr*1.164);
    float r=length(p+float2(.09,-.016));
    float a=atan2(p.y,p.x);
    float sig=pen(a,74.,31.)+.32*(d.g-.57);
    float flare=exp2(-3.91*r);
    float width=abs(v-.136*(n.w-.5))+.215*(n.y-.52);
    float ridge=1.-smoothstep(.16,.413,width);
    float shell=1.-smoothstep(.002,.027,abs(n.b-.481+.271*(d.g-.48)));
    float3 ore=mix(float3(.103,.061,.136),float3(.457,.094,.062),
                   smoothstep(.251,.71,n.y+.094*d.r));
    ore+=float3(.52,.113,.041)*shell;
    float3 jet=burn(.218+.389*n.z+.071*d.z-.323*width);
    float stream=smoothstep(.258,.57,.774*ridge+.291*(d.r-.52)-.135*n.y);
    float3 coat=mix(ore,jet,stream);
    if(!thrust){
        float3 ice=mix(float3(.017,.144,.353),float3(.458,.75,.91),d.g);
        coat=mix(coat,ice,smoothstep(-.043,.279,p.x-.17*n.r));
        float edge=r-.069*sig-.111-.168*(n.g-.11)+.078*(d.w-.5);
        float crack=1.-smoothstep(.001,.023,abs(edge));
        float tip=smoothstep(.107,.329,abs(p.x)+d.w*.27);
        coat+=float3(.268,.314,.421)*crack*tip;
    }
    float density=thrust?.639:.54;
    float pulse=envelope(t,0.,.713);
    float grain=smoothstep(.53,.721,sig+.151*(d.a-.57));
    c=mix(c,coat,pulse*(density+.065*grain));
    c+=pulse*float3(.609,.431,.269)*flare*(.746+.337*grain);
    return c;
}

float3 transitions(float3 c,float3 soft,float2 uv,float f,Flow flow){
    float2 p=(uv-.5)*float2(1.76,1.);
    float t=f/60.;
    if(f>=304.&&f<327.){
        float e=envelope(f,315.,7.24);
        float a=smoothstep(.74,.94,luma(soft));
        c=mix(c,float3(.57,.806,.91),e*.26*a);
    }
    if(f>=569.&&f<593.){
        float fire=smoothstep(.14,.46,c.r-c.b);
        float bloom=pow(saturate(.71*soft.g+.29*soft.r),2.);
        c*=1.-bloom*fire*float3(.08,.29,.064);
        c+=float3(.027,.071,.17)*fire;
    }
    if(f>=575.&&f<614.)c=punchHole(c,uv,f,flow);
    if(f>=1407.&&f<1454.){
        float e=envelope(f,1424.,8.1);
        float2 r=p+float2(.27,-.016);
        float4 n=billows(flow,float3(4.5*r-2.31*t,2.03*t));
        float burst=exp2(-length(r)*1.58);
        float halo=smoothstep(.31,.77,e*(n.b+.56*burst));
        c+=e*burst*float3(.31,.331,.197)+halo*float3(.123,.099,.061);
        c=mix(c,float3(1.,.861,.62),e*halo*.43);
    }
    if(f>=1488.&&f<1577.){
        if(f==1521.)c+=float3(.082,.104,.112);
        float s=envelope(f,1557.,12.);
        c*=1.-s*float3(.232,.206,.107);
    }
    if(f>=1890.&&f<1942.){
        float impulse=envelope(f,1920.,7.3);
        float radius=length((uv-float2(.64,.42))*float2(1.76,1.));
        c+=impulse*float3(.153,.322,.37)*exp2(-radius*1.6);
    }
    if(f>=2070.&&f<2080.){
        float mask=smoothstep(2070.,2075.,f);
        float r=length(p);
        float angle=atan2(p.y,p.x);
        float edge=ink(angle,22.,61.);
        float interior=1.-smoothstep(.142,.617,r-.111*edge);
        float3 core=c*float3(.48,.49,.61)+float3(.047,.016,.01);
        float3 red=mix(float3(.49,.019,.093),float3(.924,.061,.016),saturate(luma(c)+.63*edge));
        c=mix(c,mix(red,core,interior),mask*.91);
    }
    if(f>=2333.&&f<2356.){
        float shadow=smoothstep(2333.,2343.,f)*(1.-smoothstep(2349.,2356.,f));
        float eye=smoothstep(.034,.23,c.g-c.r)*smoothstep(.34,.72,c.g);
        eye*=1.-smoothstep(.347,.651,luma(c));
        float cold=shadow*(1.-eye);
        c*=1.-float3(.25,.238,.188)*cold;
        c+=eye*shadow*float3(.044,.355,.38);
    }
    if(f>=3607.&&f<3635.){
        float t=smoothstep(3607.,3620.,f);
        float water=smoothstep(.077,.681,luma(soft));
        float heat=smoothstep(.17,1.,uv.x)*smoothstep(.13,.81,uv.y);
        c*=1.-t*water*float3(.237,.266,.195);
        c+=heat*t*float3(.312,.055,.015);
    }
    return c;
}

float3 effects(float3 c,float3 wide,float3 farColor,float2 uv,float2 st,float f,Flow flow){
    c=crystalline(c,wide,uv,f,flow);
    c=rollers(c,wide,uv,f,flow);
    c=livingMagma(c,wide,farColor,uv,f,flow);
    if((f>=2894.&&f<=2914.)||(f>=2965.&&f<2985.))c=counterturn(c,uv,f,flow);
    if((f>=2995.&&f<3031.)||f==3065.)c=hammer(c,uv,f,flow);
    if(f>=3430.&&f<3472.){
        float h=f<3433.?3427.:f<3458.?3430.71+4.063*floor((f-3433.)/5.)+1.874*min(1.,fmod(f-3433.,5.)):
                f<3463.?3451.44:f<3468.?3456.751:3464.;
        c=crucible(c,uv,h,flow);
        float bank=smoothstep(3440.,3454.,f)*(1.-smoothstep(3466.,3475.,f));
        float hot=smoothstep(.041,.591,c.r-c.b);
        float3 ice=float3(.149,.166,.264)*smoothstep(.049,.207,c.b-c.r);
        c=mix(c,c*float3(.771,.797,.886)+ice*.561,bank);
        c+=float3(.051,.014,.013)*(1.-bank)*(1.-hot);
        c+=float3(.041,.079,.122)*bank*(1.-hot);
        // The outside of the rotating slag stays hot for two more
        // drawings as the muzzle comes through the centre.
        float bridge=smoothstep(3456.,3462.,f)*(1.-smoothstep(3466.,3471.,f));
        if(bridge>.001){
            float2 u=(uv-float2(.431,.51))*float2(1.76,1.);
            float r=length(u);
            float4 n=billows(flow,float3(u*float2(4.73,7.91),f*.031));
            float4 ash=field(flow,float3(u*21.17+.873*n.yx,f*.074));
            float angle=atan2(u.y,u.x)+.671*log(.067+r)+.061*(f-3457.);
            float vein=.231*(n.z-.417)+.071*(ash.y-.563);
            float rip=sin(3.*angle+13.79*r+9.17*vein);
            float3 flame=burn(.361+.277*rip+.173*(n.w-.61));
            float3 cloud=mix(float3(.139,.037,.071),flame,smoothstep(-.281,.731,rip)*.911);
            float show=1.-smoothstep(.374,.721,r+vein);
            float fringe=smoothstep(.027,.313,abs(r-.316+vein));
            c=mix(c,cloud,(.217+.146*fringe)*bridge*show);
            c+=float3(.131,.041,.019)*bridge*show;
        }
    }
    if(f>=1407.&&f<1417.)c=lanceShear(c,uv,f,flow);
    if((f>=1479.&&f<1497.)||(f>=1500.&&f<1519.)){
        float2 hit=f>=1488.?float2(1.-uv.x,uv.y):uv;
        float3 pressure=ironGuard(c,hit,f,flow);
        float mask=f<1488.?1.:(f<1500.?.682:.377);
        c=mix(c,pressure,mask);
        if(f>=1488.){
            float rush=1.-smoothstep(1490.,1497.,f);
            c*=1.-float3(.134,.135,.057)*rush;
            c.b+=.057*rush;
        }
    }
    if(f>=1999.&&f<2019.){
        float shadow=smoothstep(2000.,2014.,f);
        float fire=smoothstep(.51,.973,uv.x-.066*uv.y);
        c*=1.-shadow*float3(.063,.164,.222);
        c+=float3(.279,.052,.011)*fire*shadow;
    }
    if(f>=1988.&&f<2007.){
        // Ice crystals in the slipstream are lit from above. The light
        // on the underside of the wing travels with the downstroke.
        float glide=envelope(f,1997.41,4.23);
        float2 p=(uv-.53)*float2(1.7611,1.);
        float shield=smoothstep(.122,.481,length(p));
        float4 n=billows(flow,float3(3.14*p.x+.164*f,13.22*p.y+.107*f,f*.013));
        float t=glide*shield*smoothstep(.077,.54,uv.y);
        float3 air=mix(float3(.014,.188,.434),float3(.419,.674,.81),n.x);
        c=mix(c,air,t*.73);
        c+=float3(.107,.211,.244)*t*smoothstep(.638,.719,n.z+.068*n.w);
        if(f<1998.)c-=float3(.054,.047,.023)*glide;
    }
    return transitions(c,wide,uv,f,flow);
}
