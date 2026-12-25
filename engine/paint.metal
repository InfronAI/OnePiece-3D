#include <metal_stdlib>
using namespace metal;
struct View {
    float4 eye, right, up, forward, cold, hot, fx, middle, guardL, guardR, weather, exposure, cage, trim, light, lens, printGrade;
};
struct Vert {float3 p,n; float4 pigment;};
struct Surface {
    float4 clip [[position]];
    float3 p,n;
    float4 ink;
};
struct Plane {float4 pos [[position]];float2 uv;};
using Paint=texture2d<float>;
constexpr sampler repeatNoise(coord::normalized, address::repeat, filter::linear);
constexpr sampler linearSample(coord::normalized, address::clamp_to_edge, filter::linear, mip_filter::linear);
constexpr sampler nearestSample(coord::normalized, address::clamp_to_edge, filter::nearest);
constant float3 ice=float3(.12,.72,1.34), fire=float3(1.42,.23,.026);
float square(float a){return a*a;}
float hash1(float v){v=fract(v*.1031);v*=v+33.33;v*=v+v;return fract(v);}
float n2(Paint lut,float2 p){return lut.sample(repeatNoise,(p+.5)/512.,level(0)).r;}
float2 n22(Paint lut,float2 p){return lut.sample(repeatNoise,(p+.5)/512.,level(0)).gb;}
float2 rot(float2 p){return float2(.8*p.x-.6*p.y,.6*p.x+.8*p.y);}
float clouds(Paint lut,float2 p) {
    float4 c;
    c.x=n2(lut,p);
    p=rot(p)*2.1;c.y=n2(lut,p);
    p=rot(p)*2.23;c.z=n2(lut,p);
    p=rot(p)*2.38;c.w=n2(lut,p);
    return dot(c,float4(.52,.26,.15,.07));
}
float bands(float a,float n){return mix(a,floor(a*n+.5)/n,.62);}
float3 spectrum(float q){
    float3 c=mix(float3(.08,.022,.065),float3(.5,.018,.048),smoothstep(.22,.39,q));
    c=mix(c,float3(1.16,.045,.008),smoothstep(.38,.48,q));
    c=mix(c,float3(1.53,.28,.008),smoothstep(.53,.62,q));
    c=mix(c,float3(1.77,.82,.044),smoothstep(.66,.78,q));
    return mix(c,float3(2.2,1.8,.86),smoothstep(.82,.96,q));
}
vertex Plane screen(uint i [[vertex_id]]){
    float2 uv=float2(i==1?2:0,i==2?2:0);
    return {float4(uv.x*2-1,1-uv.y*2,1,1),uv};
}
vertex Surface project(uint i [[vertex_id]],const device Vert *v [[buffer(0)]],constant View& u [[buffer(1)]]){
    float3 rel=v[i].p-u.eye.xyz;
    float z=dot(rel,u.forward.xyz);
    float4 p=float4(dot(rel,u.right.xyz)*u.eye.w/u.right.w,dot(rel,u.up.xyz)*u.eye.w,z*1.0001-.035,z);
    return {p,v[i].p,v[i].n,v[i].pigment};
}
// Non-uniform wind and the ridgelines are in direction space. Depth matters
// for the sea, the two shores and their reflections under a moving camera.
float3 field(Paint lut,float2 p){
    float2 id=floor(p),f=fract(p);
    float d0=6.,d1=8.,tone=.5;
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
        float2 q=float2(i,j);
        float2 v=n22(lut,id+q);
        float2 r=q+v*.84+.08-f;
        float value=dot(r,r);
        if(value<d0){d1=d0;d0=value;tone=v.y;}
        else d1=min(value,d1);
    }
    return float3(sqrt(d0),sqrt(d1)-sqrt(d0),tone);
}
float3 packIce(Paint lut,float2 p,float3 ambient,float t){
    float2 warp=n22(lut,p*2.73)-.5;
    float2 q=p+.23*warp+.068*(n22(lut,p*10.5)-.5);
    float3 shards=field(lut,q*float2(1.68,2.68));
    float3 plate=field(lut,q*float2(.77,.94));
    float n=clouds(lut,p*1.47+warp*.51);
    float m=bands(.14+.34*plate.z+.32*shards.z+.36*(n-.25),7);
    float3 col=mix(float3(.032,.218,.45),float3(.53,.817,.946),m);
    float ridge=smoothstep(.0,.081,shards.y);
    float crack=1.-smoothstep(.013,.058,plate.y);
    col+=float3(.12,.186,.213)*(1.-ridge)+float3(.073,.099,.121)*crack;
    col+=float3(.21,.25,.27)*step(.73,n*.77+.28*plate.z);
    col+=ambient*(.29+.22*crack);
    return col;
}
float3 crust(Paint lut,float2 p,float t){
    float2 q=p*1.49+(n22(lut,p*2.6)-.5)*.48;
    float3 layers=field(lut,q*float2(.85,1.56));
    float fine=clouds(lut,q*3.);
    float n=clouds(lut,p*.67);
    float3 earth=mix(float3(.052,.062,.105),float3(.261,.195,.23),
                    .18+.46*layers.z+.31*bands(fine,6));
    float exposed=smoothstep(.32,.61,n+.083*sin(3.4*t+q.x));
    float fissure=exp(-layers.y*32.)*smoothstep(.36,.61,fine+.2*n);
    float wire=1.-smoothstep(.012,.071,abs(clouds(lut,q*.83)-.51)+.062*layers.y);
    earth+=float3(.97,.067,.045)*(.18*exposed+.83*fissure+.69*wire)*exposed;
    earth+=float3(.65,.26,.017)*exposed*smoothstep(.39,.86,wire);
    return earth;
}
fragment half4 coast(Plane in [[stage_in]],constant View &u [[buffer(0)]],Paint lut [[texture(0)]]){
    if(u.lens.w<0)return half4(0);
    float t=u.up.w;
    float2 screenPos=(in.uv*2-1)*float2(u.right.w,-1);
    float3 d=normalize(u.forward.xyz*u.eye.w+u.right.xyz*screenPos.x+u.up.xyz*screenPos.y);
    float a=atan2(d.x,-d.z),h=d.y;
    float2 sky=d.xy+float2(.61,.27)*d.z;
    float2 wind=float2(t*.23,.013*t);
    float2 cp=d.xz*5.1/(.46+max(h,0.)) + sky*float2(2.13,6.21) + wind;
    float2 warp=n22(lut,cp*.86)-.5;
    float m=clouds(lut,cp*.77+1.44*warp);
    float n=clouds(lut,cp*2.82+float2(0,t*.21)+warp);
    float c=saturate((.75*m+.28*n-.21)*1.49);
    float3 col=mix(float3(.096,.157,.262),float3(.384,.492,.637),c);
    col+=float3(.148,.224,.29)*exp(-abs(h)*8.);
    col+=float3(.25,.31,.37)*pow(saturate((.62-m)*1.77),4.);
    col+=float3(.054,.081,.124)*smoothstep(.49,.78,n)*smoothstep(.54,.73,m);
    float storm=u.weather.z*smoothstep(.36,.67,.54*m+.53*n);
    col=mix(col,float3(.91,.235,.104)+float3(.104,.15,.116)*n,storm);
    float ridge=.017+.079*n2(lut,float2(a*5.,8.))+.055*n2(lut,float2(a*13.,6.));
    ridge+=.047*n2(lut,float2(a*21.,45.))+.009*n2(lut,float2(a*113.,2.));
    if(h<ridge) {
        float cliff=clouds(lut,float2(a*72+h*32,h*37));
        col=mix(float3(.13,.209,.344),float3(.28,.41,.56),bands(cliff,6));
        col+=float3(.17,.24,.28)*step(ridge-h,.002+cliff*.012)*smoothstep(.062,.17,h);
    }
    float coastH=h+max(0.,u.eye.y)*.0023;
    if(coastH<0. && u.lens.w<.5) {
        float dist=max(.03,u.eye.y)/max(-h,.001);
        float2 p=u.eye.xz+dist*d.xz;
        float2 ripple=p*float2(.46,1.59)+float2(t*.4,-t*.93);
        float2 flow=n22(lut,p*1.58-t*.31)-.5;
        float sea=clouds(lut,ripple+flow*.69);
        float top=n2(lut,ripple*3.+flow*1.2);
        float foam=sea+.18*top;
        float heat=smoothstep(-.3,.3,p.x*.21+clouds(lut,p*.55)-.61);
        float cold=exp(-abs(p.x-u.cold.x+flow.x)*.78)*u.cold.w/(1.+.4*abs(p.y-u.cold.z));
        float hot=exp(-abs(p.x-u.hot.x+flow.y)*.75)*u.hot.w/(1.+.4*abs(p.y-u.hot.z));
        float3 rays=(ice*cold+fire*hot)*(.042+square(foam)*.5);
        float3 water=mix(float3(.024,.107,.272),float3(.115,.49,.753),bands(sea,6));
        water+=float3(.12,.27,.38)*smoothstep(.676,.715,foam);
        water+=float3(.38,.44,.47)*smoothstep(.813,.843,foam);
        water=mix(water,float3(.048,.142,.27),smoothstep(3.,18.,dist)*.57);
        float iceAmount=max(u.weather.x,(.13+.59*saturate(u.fx.w))*(1.-heat)*smoothstep(.27,1.,abs(p.x)*.36));
        float lavaAmount=max(u.weather.y,(.08+.76*saturate(u.fx.w))*heat*smoothstep(.34,1.,abs(p.x)*.36));
        lavaAmount*=1.-u.weather.x;
        iceAmount*=1.-u.weather.y;
        col=water+rays;
        if(iceAmount>.005)col=mix(col,packIce(lut,p*.91,rays,t),iceAmount);
        if(lavaAmount>.005)col=mix(col,crust(lut,p,t)+rays*.42,lavaAmount);
        float2 l=(p-u.guardL.xz)*float2(1.,2.5), r=(p-u.guardR.xz)*float2(1.,2.5);
        float shadow=u.guardL.w*exp(-dot(l,l)*2.52)+u.guardR.w*exp(-dot(r,r)*2.52);
        col*=1.-.64*saturate(shadow);
        col=mix(col,float3(.188,.303,.432),smoothstep(17.,94.,dist)*.89);
    }
    if(u.lens.w>.5){
        float2 p=sky*3.+d.xz*3.;
        float caustic=abs(clouds(lut,p*3.+n22(lut,p*2.-t*.64)*1.9)-.5);
        col=mix(float3(.008,.04,.12),float3(.03,.48,.78),saturate(.48+.5*h+c*.18));
        col+=ice*(.04+.4*exp(-caustic*98.))*saturate(h+.1);
        col+=float3(.11,.24,.32)*pow(n2(lut,float2(a*21.,t*.3)),3.);
    }
    float3 toCold=u.cold.xyz-u.eye.xyz,toHot=u.hot.xyz-u.eye.xyz;
    col+=ice*u.cold.w*.22*pow(max(0.,dot(d,normalize(toCold))),max(9.,length(toCold)*8.));
    col+=fire*u.hot.w*.24*pow(max(0.,dot(d,normalize(toHot))),max(9.,length(toHot)*8.));
    if(u.forward.w>.5)col=mix(float3(.42,.48,.53),float3(.62,.69,.79),saturate(h+.55));
    return half4(half3(col),1);
}

fragment half4 cel(Surface s [[stage_in]],constant View &u [[buffer(0)]],Paint lut [[texture(0)]]){
    float3 p=s.p,N=normalize(s.n),V=normalize(u.eye.xyz-p);
    if(dot(V,N)<0.)N=-N;
    int mat=int(s.ink.w+.5);
    if(p.y<-.015 && u.lens.w<.5 && u.eye.y>.03)discard_fragment();
    float t=u.up.w;
    float2 st=p.xy+float2(.44,-.76)*p.z;
    float3 L=normalize(float3(-.48,.73,.5));
    float l=dot(N,L),rim=1.-abs(dot(N,V));
    float k=.38+.22*step(-.25,l)+.26*step(.18,l)+.16*step(.71,l);
    float3 col=s.ink.rgb;
    float3 b=u.cold.xyz-p,r=u.hot.xyz-p;
    float cold=(.28+.72*saturate(dot(N,normalize(b))))*u.cold.w/(.9+dot(b,b)*.46);
    float hot=(.28+.72*saturate(dot(N,normalize(r))))*u.hot.w/(.9+dot(r,r)*.46);
    float3 spill=cold*ice+hot*fire;
    float3 base=col;
    col*=k*mix(float3(.55,.72,1),float3(1.07,1.02,.93),k);
    col+=spill*(.11+base*.52+square(rim)*.31);
    if(mat==10){
        // Only the first boundary of the enclosing ice is visible. The
        // imprisoned figure in the opaque pass provides the silhouette.
        float3 xyz=(p-u.cage.xyz)/u.cage.w;
        float3 radial=normalize(xyz);
        if(dot(radial,V)<0.)discard_fragment();
        float2 q=s.ink.xy*2.4+s.ink.z*float2(.77,1.57);
        float2 warp=(n22(lut,q*2.1)-.5)*.32+(n22(lut,q*9.1)-.5)*.049;
        float3 cells=field(lut,q+warp);
        float n=clouds(lut,q*1.36+warp);
        float glints=step(.744,n+.139*cells.z+.11*N.y);
        float vein=1.-smoothstep(.006,.047,cells.y);
        float rim=1.-max(0.,dot(radial,V));
        float gloss=smoothstep(.67,.729,dot(N,normalize(V+L))+.263*(n-.5));
        float lit=.26*N.y+.16*l+.23*cells.z+.33*n+.239+rim*.26;
        float3 shell=mix(float3(.041,.285,.59),float3(.427,.81,.95),bands(lit,5));
        float k=glints*(.29+.37*gloss)+vein*.47+.18*gloss;
        shell+=float3(.72,.58,.49)*k+.35*rim*rim;
        float burn=smoothstep(.24,1.54,u.hot.w)*smoothstep(.22,.89,.64*n+.17*cells.z+.21-xyz.x*.57-.43*abs(xyz.y));
        shell=mix(shell,float3(1.38,.31+.58*glints+.51*vein,.07),burn*.79);
        float cover=saturate(.35+.24*n+.58*rim+.41*k);
        if(u.forward.w>.5)shell=float3(.55,.76,.89)*(.49+.54*lit);
        return half4(half3(shell),half(cover));
    }
    if(mat==1||mat==6) {
        float facets=clouds(lut,st*3.+n22(lut,st*1.4)*.8);
        float v=bands(saturate(.48+.23*l+.22*N.y+.31*rim+.44*(facets-.46)),8);
        col=mix(float3(.018,.122,.38),base*v+float3(.118,.29,.39),v);
        col+=float3(.09,.22,.27)*step(.62,facets);
        col+=ice*square(rim)*.28+float3(.31,.37,.38)*step(.91,v)+spill*.19;
        float veins=abs(clouds(lut,st*1.3+n22(lut,st)*.34)-.51);
        col+=float3(.3,.5,.68)*exp(-veins*125.);
        col+=float3(.33,.52,.76)*pow(saturate(dot(reflect(-V,N),L)),18.);
        if(mat==6){
            float2 uv=st*9.+(n22(lut,st*5.)-.5)*.84;
            float3 fracture=field(lut,uv);
            float light=smoothstep(.12,.83,fracture.z*.35+N.y*.29+.36*facets+.11);
            col=mix(float3(.093,.34,.56),float3(.61,.86,.97),light);
            col+=float3(.46,.51,.53)*(step(.53,facets)*.21+smoothstep(.92,.99,rim));
            col+=float3(.41,.53,.62)*exp(-fracture.y*28.);
            col+=.19*spill;
        }
    }else if(mat==2||mat==9){
        float2 uv=st*2.+float2(.17,-t*1.38);
        float2 warp=n22(lut,uv*.66+t*.31)-.5;
        float melt=clouds(lut,uv+warp*2.);
        float magma=bands(melt+.18*(l+.28)+.04*sin(t*6.+p.y)+.17*(base.r-.83),10);
        float crust=clouds(lut,uv*.57+warp*.91);
        float chill=(mat==9?.0:.17)*(1.-smoothstep(.32,.56,crust));
        col=spectrum(magma+(mat==9?.085:-.044)-chill);
        col=mix(col,float3(.091,.027,.062)*(.45+k),.84*step(magma,.57)*step(crust,.36)*float(mat==2));
        col+=float3(1.4,.32,.028)*exp(-abs(melt-.437)*54.);
        col+=fire*(.18*rim+.22*square(rim));
    }else if(mat==3)col=base*1.24;
    else if(mat==4) {
        col+=base*(.33*step(.8,l)+.63*step(.78,rim));
        col+=float3(.34,.48,.54)*pow(saturate(dot(reflect(-V,N),L)),14.);
        col+=spill*.21;
    }else if(mat==5) {
        col*=.37+bands(clouds(lut,st*4.),5);
        col+=spill*.15;
    }else if(mat==7||mat==8) {
        float n=clouds(lut,st*2.-float2(t*.18,t*1.8));
        col=base*(.28+.95*bands(.38+.3*l+.22*N.y+.42*n,5))+spill*.13;
        if(mat==8)col+=float3(.035,.1,.13);
        col+=pow(rim,3.)*float3(.22,.26,.28);
    }
    // Local ink stays solid under backlight. Skin and cloth have a hard
    // shadow terminator and a much narrower reflected edge than steel.
    if(mat>=11){
        float terminator=smoothstep(-.115,-.075,l);
        float shade=.58+terminator*.32+.10*smoothstep(.54,.58,l);
        float3 coolShadow=float3(.72,.81,1.);
        float3 shaded=base*mix(coolShadow,float3(1.03,1.,.97),terminator)*shade;
        if(mat==11){
            col=base*mix(float3(.70,.52,.54),float3(1.,.97,.925),terminator);
            col+=.052*base*smoothstep(.71,.75,l);
            col+=spill*float3(.205,.167,.15)+.13*rim*rim*float3(.93,.61,.52);
        }else if(mat==12){
            col=shaded+float3(.052,.061,.091)*smoothstep(.66,.69,l);
            col+=.24*spill*rim+.087*pow(rim,4.);
        }else if(mat==13||mat==15){
            col=shaded+(.10+.14*square(rim))*spill;
            col+=float3(.09,.125,.16)*smoothstep(.74,.83,rim)*saturate(N.y+.53);
            if(mat==15)col+=.25*base*pow(saturate(dot(reflect(-V,N),L)),10.);
        }else if(mat==14)col=base+.013*spill;
        else col=base+.097*spill;
    }
    if(mat==17){
        float2 flow=st*3.1+float2(.43,-2.7)*t;
        float n=clouds(lut,flow+n22(lut,flow*.41)*1.54);
        float heat=base.g*.66+.23+.54*(n-.36);
        col=spectrum(heat);
    }
    if(mat==18){
        float2 q=st*float2(1.,.61)*(.59+u.weather.w*.29);
        float2 flow=n22(lut,q*2.18)-.5;
        float3 plates=field(lut,q+flow*.28);
        float veinlet=clouds(lut,q*float2(4.91,2.13)+flow*2.11);
        float brush=.39*clouds(lut,q*1.61+flow)+.32*plates.z+.29*veinlet;
        float v=saturate(.32+.19*l+.19*N.y+.19*rim+.59*(brush-.37));
        col=mix(float3(.016,.176,.409),base+.12,bands(v,6));
        float vein=exp(-plates.y*54.);
        float secondary=abs(clouds(lut,q*float2(3.,1.06)+.73*flow)-.48);
        col+=float3(.23,.28,.29)*exp(-secondary*129.)*smoothstep(.38,.64,veinlet);
        col+=float3(.066,.129,.159)*step(.54,veinlet+.032*flow.x);
        col+=float3(.41,.49,.53)*vein*smoothstep(.17,.56,brush);
        col+=float3(.069,.136,.176)*step(.57,brush)+float3(.22,.28,.31)*smoothstep(.68,.95,rim);
        col+=spill*.21;
    }else if(mat==19){
        col=mix(packIce(lut,p.xz+st*.36,spill*.29,t),base,.16)+.062*l+spill*.117;
    }else if(mat==20){
        float2 q=st*float2(1.45,.96)+float2(.24,-.73)*t;
        float2 flow=n22(lut,q*1.83)-.5;
        float n=clouds(lut,q*2.51+flow*.71);
        float v=.23+.24*l+.14*N.y+.41*n;
        col=mix(float3(.012,.126,.341),base,bands(v,6));
        col+=float3(.12,.25,.32)*step(.63,n)+float3(.15,.24,.29)*pow(rim,4.);
        col+=.137*spill;
    }else if(mat==21){
        float n=clouds(lut,st*3.5+float2(.17,-.48)*t);
        float v=smoothstep(.38,.47,n+N.y*.17);
        col=mix(float3(.477,.723,.898),base,.11+.78*v)+spill*.093;
    }else if(mat==22){
        col=crust(lut,p.xz+float2(.63,-1.1)*p.y,t)*(.73+.31*k)+spill*.13;
        if(u.lens.z<-.5){
            float g=u.weather.w*1.35-.41+sin(p.z*.24)*.09+clouds(lut,p.yz*.43)*.39-p.y*.041;
            float3 frost=packIce(lut,p.yz*.42+.09*p.x,spill*.29,t);
            col=mix(col,frost*.76+.21*k+spill*.14,smoothstep(0.,.41,g));
            col+=float3(.21,.32,.37)*exp(-30.*abs(g-.27));
        }
    }
    if(mat==23){
        float2 q=p.xz*float2(.9,.78);
        float2 drift=(n22(lut,q*1.37)-.5)*.52+.11*(n22(lut,4.46*q)-.5);
        float3 slab=field(lut,q*.63+drift*.48);
        float n=clouds(lut,q*1.56+.77*drift);
        float3 glaze=mix(float3(.021,.184,.414),float3(.117,.611,.87),n);
        float3 skyLight=float3(.047,.15,.21)*saturate(.84-n);
        float m=length((p.xz-u.hot.xz)*float2(1.,.81)+drift*.49);
        float heat=u.hot.w;
        float intensity=1.-smoothstep(heat*.43,heat*.77+.57,m);
        float space=smoothstep(0.,.29,heat);
        float3 lit=mix(glaze+skyLight,float3(.99,.167,.017),intensity*space);
        lit+=float3(.41,.27,.06)*space*exp(-abs(m-heat*.66)*2.13);
        float crack=1.-smoothstep(.005,.026+n*.029,slab.y);
        col=lit+mix(float3(.31,.48,.51),float3(.35,.68,.21),intensity*space)*crack;
        col=mix(col,float3(.024,.13,.29),smoothstep(4.3,10.7,length(p))*.72);
    }
    if(mat==24){
        // Striated crystal feathers. The primary shape, rachis and
        // cutouts are mesh geometry, fine refractions are local lighting.
        float r=.49+.37*l+.18*N.y+.13*rim;
        float2 uv=st*float2(3.08,5.1);
        float n=clouds(lut,uv+n22(lut,uv*.83)*.7);
        float v=saturate(.26+r*.62+.23*(n-.5));
        col=mix(float3(.046,.227,.48),base,bands(v,5));
        col+=float3(.066,.144,.215)*step(.61,n);
        col+=float3(.18,.35,.46)*smoothstep(.67,.81,rim);
        col+=float3(.31,.38,.42)*smoothstep(.93,.99,dot(reflect(-V,N),L));
        col+=spill*.16;
    }
    if(mat==25){
        float2 uv=st*1.46;
        float n=clouds(lut,uv*2.8+.81*n22(lut,uv*.8)+float2(0.,-t*.6));
        float r=bands(.26+.24*l+.37*n,5);
        float red=base.r;
        col=base*(.41+.59*r)+float3(.093,.006,.012);
        col+=float3(.43,.012,.002)*step(.61,n)*red+fire*.35*square(rim);
        col+=float3(.81,.061,.019)*smoothstep(.62,.76,n)*red;
        col+=float3(.49,.026,.01)*red*smoothstep(.71,.91,1.-N.y);
    }
    if(mat==26){
        float a=atan2(p.y-3.17,p.x)+p.z*.43+t*1.37;
        float2 q=float2(5.*a,p.z*1.16+a*2.6);
        float n=clouds(lut,q+1.3*n22(lut,q*1.41));
        float v=.19+.43*saturate(.58*l+.26+N.y*.17)+.33*n;
        col=mix(float3(.004,.126,.341),base,bands(v,6));
        col+=float3(.18,.29,.34)*smoothstep(.67,.76,n);
        col+=float3(.074,.229,.249)*smoothstep(.74,.91,rim);
        col+=spill*.22;
    }
    if(mat==27){
        float2 q=s.ink.xy;
        float2 warp=(n22(lut,q*2.7)-.5)*.27;
        float3 cell=field(lut,q*2.69+warp);
        float d=length(q+warp);
        float n=clouds(lut,q*3.1+warp);
        float vein=1.-smoothstep(.011,.058,cell.y);
        float heat=(1.-smoothstep(.44,.89,d))*(.57+.47*u.hot.w);
        float3 color=mix(float3(.071,.326,.566),float3(.58,.82,.97),n*.69+.21*N.y+.26*cell.z);
        col=mix(color,float3(.93,.19,.11),heat);
        col+=float3(.64,.63,.55)*vein+.136*step(.66,n);
        col+=float3(.42,.56,.61)*pow(saturate(dot(N,normalize(V+L))),14.);
        float alpha=.38+.27*n+.51*vein+.29*rim+.39*smoothstep(.6,1.04,d);
        alpha*=smoothstep(u.weather.w*.91-.24,u.weather.w*.91+.09,d);
        if(u.forward.w>.5)col=float3(.54,.76,.89)*k;
        return half4(half3(col),half(saturate(alpha)));
    }
    if(u.cage.w>.0&&distance(p,u.cage.xyz)<u.cage.w+.009&&mat!=10){
        float3 silhouette=float3(.026,.103,.224)+.088*col;
        float3 ember=float3(.39,.034,.017)+.16*col;
        col=mix(silhouette,ember,smoothstep(.14,1.3,u.hot.w));
    }
    if(u.lens.w>.5&&mat>=11&&mat<=16){
        col=mix(col*float3(.35,.55,.71),float3(.05,.21,.39),.39);
    }
    if(u.forward.w>.5){
        float3 c=mat==1||mat==6||mat==10||mat==24||mat==26||(mat>=18&&mat<=21)?float3(.51,.8,.94):
            (mat==2||mat==9||mat==17||mat==25?float3(.94,.51,.34):float3(.79,.8,.82));
        col=c*k+rim*.05;
    }
    float fog=smoothstep(6.,66.,length(p-u.eye.xyz));
    col=mix(col,float3(.19,.31,.46),fog*.82);
    return half4(half3(col),half(mat==3||mat==7||mat==8||mat==14||mat==16||mat==17?.0:1.));
}
fragment half4 grade(Plane s [[stage_in]],constant View &u [[buffer(0)]],Paint lut [[texture(0)]],
                    Paint frame [[texture(1)]],depth2d<float> zbuf [[texture(2)]]){
    if(u.lens.w<0)return half4(0,0,0,1);
    float t=u.up.w;
    float2 uv=s.uv,span=1./float2(frame.get_width(),frame.get_height());
    float4 paint=frame.sample(linearSample,uv,level(0));
    float3 col=paint.rgb;
    float2 ray=uv-.5-u.lens.xy;
    float2 p=ray*float2(u.right.w,1);
    float radius=length(p);
    float z=zbuf.sample(nearestSample,uv);
    float2 dx=float2(max(span.x,.00067),0),dy=float2(0,max(span.y,.0012));
    float4 dz=float4(zbuf.sample(nearestSample,uv-dx),zbuf.sample(nearestSample,uv+dx),
                     zbuf.sample(nearestSample,uv-dy),zbuf.sample(nearestSample,uv+dy));
    float edge=max(max(dz.x,dz.y),max(dz.z,dz.w))-z;
    float line=smoothstep(.022,.08,edge/max(1.-z,.00001))*paint.a;
    float y=dot(col,float3(.27,.61,.12));
    col=mix(col,float3(.016,.024,.057),line*(1.-smoothstep(.55,1.4,y))*.88);
    if(u.forward.w>.5)return half4(half3(saturate(col)),1);
    float speed=u.fx.x;
    if(speed>.01){
        float2 shift=ray*radius*.012*speed;
        col=.68*col+.12*frame.sample(linearSample,uv-shift,level(0)).rgb
            +.12*frame.sample(linearSample,uv-shift*2.,level(0)).rgb
            +.08*frame.sample(linearSample,uv-shift*4.,level(1)).rgb;
        float angle=atan2(p.y,p.x);
        float2 motion=float2(angle*126.,radius*2.-t*15.);
        float lines=smoothstep(.84,.976,n2(lut,motion));
        col+=(float3(.32,.42,.52)*lines-.029)*speed*smoothstep(.22,.84,radius);
    }
    float blurAmount=u.exposure.x;
    if(abs(blurAmount)>.001){
        float2 offset=mix(float2(0.061,.007),ray*.138,step(0.,blurAmount));
        offset*=abs(blurAmount);
        float3 smear=0.;
        for(int i=0;i<8;i++){
            float k=(float(i)+.6)/8.-.34;
            smear+=frame.sample(linearSample,uv+offset*k,level(1.+abs(blurAmount))).rgb;
        }
        col=mix(col,smear*.125,min(.91,abs(blurAmount)*1.23));
    }
    float3 blur=frame.sample(linearSample,uv,level(3.3)).rgb;
    float3 halo=frame.sample(linearSample,uv,level(5.7)).rgb;
    col+=max(blur-.71,0.)*.22+max(halo-.57,0.)*.29;
    float vignette=1.-.167*dot((uv-.5)*1.54,(uv-.5)*1.54);
    // Roll off highlights without bleaching the local hue.
    col=(col-.36)*.997+.348;
    float3 highlight=max(col-.74,0.);
    col=min(col,.74)+highlight/(1.+highlight*2.24);
    col=col*vignette+u.fx.z*float3(1.,.965,.87);
    if(abs(u.fx.y)>.01){
        float3 paintedColor=col;
        float shade=step(.48,y+line*.29);
        float spoke=pow(n2(lut,float2(atan2(p.y,p.x)*65.,1.)),6.);
        shade=max(shade,step(radius,.08+spoke*.44));
        if(u.fx.y<0)shade=1.-shade;
        col=mix(float3(.005,.008,.017),float3(1.,.976,.78),shade);
        if(u.exposure.y>.001){
            col=collisionInk(uv,paintedColor,round(t*60.),u.exposure.y,u.exposure.z,u.trim.w,u.fx.y);
        }
    }
    // Blend a short kernel across high-contrast ink edges.
    if(line>.05 && u.fx.y==0 && u.fx.z==0){
        float3 nb=.25*(frame.sample(linearSample,uv+dx,level(0)).rgb+
                        frame.sample(linearSample,uv-dx,level(0)).rgb+
                        frame.sample(linearSample,uv+dy,level(0)).rgb+
                        frame.sample(linearSample,uv-dy,level(0)).rgb);
        col=mix(col,saturate(nb)*vignette,.21*line);
    }
    float3 mid=saturate(col);
    if(u.fx.y==0.){
        col=timedLight(develop(mid+u.middle.xyz*4.*mid*(1.-mid),u.trim),u.light);
        col=trimPrint(col,u.printGrade);
    }
    if(u.exposure.w>0.)col*=1.-u.exposure.w;
    float grain=n2(lut,s.pos.xy+floor(t*30.)*51.)-.5;
    return half4(half3(saturate(col+grain*.015)),1);
}

struct Vapour {float4 center,style,wind;};
struct Moisture {float4 position [[position]];float2 uv;float4 style;float4 wind;float3 p;};
vertex Moisture vapourQuad(uint i [[vertex_id]],uint id [[instance_id]],
                const device Vapour *items [[buffer(0)]],constant View& u [[buffer(1)]]){
    Vapour v=items[id];
    float2 uv=float2((i&1u)*2,(i>>1)*2)-1.;
    float a=v.style.z;
    float2 disp=uv*float2(1.,v.style.y)*v.center.w;
    disp=disp*cos(a)+float2(-disp.y,disp.x)*sin(a);
    float3 rel=v.center.xyz-u.eye.xyz;
    float z=dot(rel,u.forward.xyz);
    float4 clip=float4((dot(rel,u.right.xyz)+disp.x)*u.eye.w/u.right.w,
                       (dot(rel,u.up.xyz)+disp.y)*u.eye.w,z*1.0001-.035,z);
    return {clip,uv,v.style,v.wind,v.center.xyz};
}
fragment half4 atmosphere(Moisture s [[stage_in]],constant View &u [[buffer(0)]],Paint lut [[texture(0)]]){
    float2 uv=s.uv;
    float r2=dot(uv,uv);
    if(r2>1.)discard_fragment();
    int type=int(s.style.x+.5);
    float opacity=s.style.w;
    float heat=s.wind.y;
    float3 cold=u.cold.xyz-s.p,hot=u.hot.xyz-s.p;
    float3 light=ice*u.cold.w/(1.+.63*dot(cold,cold))+fire*u.hot.w/(1.+.71*dot(hot,hot));
    float t=u.up.w;
    float2 seed=fract(s.wind.x*float2(.0163,.00417))*483.;
    float3 c=0;
    float a=0;
    if(type==4){
        c=mix(float3(.18,.76,1.22),float3(1.73,.24,.022),heat);
        a=square(1.-r2)*(.63+.31*exp(-r2*6.));
    }else{
        float2 w=uv*1.95+seed+float2(.1,-.23)*t;
        float2 twist=n22(lut,w*1.42)-.5;
        float2 flow=rot(w)+twist*.71;
        float base=clouds(lut,flow);
        float detail=n2(lut,flow*4.3+float2(.1,.52)*t);
        float k=base+.18*(detail-.5);
        float cloud=.61-r2+.77*(k-.51)+.22*dot(uv,twist);
        if(type==0||type==1){
            float edge=.21+uv.y*.29+.14*uv.x+base*.43-r2*.12;
            float l=bands(edge,5);
            a=smoothstep(.0,.087,cloud)*(.91+.09*detail);
            if(type==0){
                c=mix(float3(.27,.47,.69),float3(.95,1.,1.),.22+l*.88);
                c+=.097*light+.064*(1.-smoothstep(0.,.25,cloud));
            }else{
                c=mix(float3(.062,.056,.093),float3(.31,.275,.36),l);
                c+=heat*float3(.41,.096,.027)*(1.-l)*(.64+.44*step(cloud,.116));
                c+=light*.096;
            }
        }else if(type==2){
            float thin=cloud+detail*.27-.107;
            a=smoothstep(.016,.052,thin)*(.89+.11*step(.51,base));
            c=mix(float3(.43,.71,.91),float3(.87,.954,.994),
                  .19+.64*step(.46,base+.24*uv.y)+.16*step(cloud,.15));
            c+=light*.051;
        }else if(type==3){
            float flicker=clouds(lut,w*1.34+twist*1.73-float2(.21,t*1.74));
            float edge=cloud+.69*(flicker-.5);
            a=smoothstep(.0,.077,edge);
            c=spectrum(.29+.43*heat+.51*(flicker-.57)+.13*cloud);
        }else{
            c=mix(float3(.37,.57,.79),float3(.87,.84,.89),heat)+light*.073;
            a=square(1.-r2)*(.56+.58*k);
        }
    }
    return half4(half3(c),half(saturate(a*opacity)));
}
