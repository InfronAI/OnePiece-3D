struct Skin {
    float3 paint,emission;
    float spec,gloss,ao,ice;
};
inline Skin finish(float3 c){
    return Skin{c,float3(0.),.08,43.,1.,0.};
}
inline float3 faceted(float3 p,float3 n){
    float3 N=safe(cross(dfdx(p),dfdy(p)));
    return dot(N,n)<0?-N:N;
}
inline float3 blaze(float3 p,float3 n,float4 o,float3 light){
    float3 V=o.xyz-p;
    float dist=length(V);
    return light*(o.w*(.26+.74*max(0.,dot(n,V/max(.01,dist))))/(1.+sq(dist*.008)));
}
inline float2 grainSpace(float3 p,float3 n){
    return p.xz+float2(p.y*.77,.22*p.y);
}
inline Skin stone(World v,thread float3 &n,float3 V,Tex r,constant Frame &f){
    float3 p=v.p;float t=f.eye.w;
    float3 N=faceted(p,n);
    float2 uv=grainSpace(p,n);
    float2 q=uv*.043;
    float size=min(14.,length(p-f.eye.xyz)*f.look.w*2./f.film.y);
    float stratum=ns(r,float2(uv.x*.016,p.y*.178+uv.y*.008)+7.);
    float mark=ns(r,float2(q.x+q.y,p.y*.018+uv.y*.004));
    float2 wav=rand2(r,q*2.6);
    float bands=ns(r,float2(uv.x*.217+uv.y*.103,p.y*.018+wav.x*.83));
    float cracks=ridged(r,q*1.3-.76*wav);
    float flakes=ns(r,q*12.);
    float grit=linearNoise(r,q*26.);
    float coarse=cracks*.53+bands*.34+mark*.13;
    float fine=(flakes-.5)*sm(4.,.56,size)*.49+(grit-.5)*sm(1.5,.16,size)*.37;
    n=normalize(mix(n,N,.33)+float3(wav.x-.5,0,wav.y-.5)*.136);
    float h=clamp(n.y,.03,1.);
    float face=sm(.99,.23,h);
    float dirty=mark*.29+wav.y*.17+v.data.z*.39+.22*coarse;
    float3 basalt=mix(float3(.021,.024,.047),float3(.119,.091,.095),saturate(.23+stratum*.54+fine*.39));
    float3 dust=mix(float3(.039,.035,.043),float3(.166,.138,.114),sm(.28,.65,dirty+.21*fine));
    float3 base=mix(dust,basalt,face);
    base*=1.+(coarse-.51)*.77+(stratum-.5)*.192+fine*.54;
    Skin skin=finish(base);
    skin.spec=.037;
    float ice=sm(.04,.63,v.data.x+(dirty-.52)*.39);
    float lava=saturate(v.data.y);
    float cover=sm(.34,.79,h+.21*(cracks-.4)+.13*(mark-.5)+fine*.13);
    if(ice>.002) {
        float3 blue=mix(float3(.054,.194,.347),float3(.211,.576,.791),saturate(.16+.91*dirty+fine));
        blue*=.71+.27*bands+.25*coarse;
        float3 snow=float3(.836,.896,.934)*(.86+.24*mark+.28*fine);
        float powder=saturate(.048+cover*.952+sm(.581,.77,bands)*face*.17);
        skin.paint=mix(base,mix(blue,snow,powder),ice);
        skin.spec+=.42*ice*(1.-powder);
        skin.gloss=72.;skin.ice=ice;
        skin.emission+=float3(.022,.062,.077)*ice*face*(.73+.44*cracks);
    }
    if(lava>.006){
        float flow=detail(r,q*2.06+wav*.374+t*.102);
        float part=sm(.23,.74,flow);
        float temp=saturate(lava*1.047+(part-.5)*.58-.174*sm(.832,.998,grit)*sm(1.4,.3,size));
        // Basalt crust drifts with the flow. Vertical runnels cool before reaching the water.
        float wall=sm(.58,.049,n.y)*sm(185.,77.,p.y);
        float angle=saturate(abs(n.x));
        float2 faceUV=float2(mix(p.x,p.z,angle)*.142,p.y*.059);
        float2 currents=faceUV+float2(0.,t*.634);
        float rill=detail(r,float2(faceUV.x*.61,faceUV.y*.112));
        float skin0=detail(r,currents+float2(rill,0.)*.815);
        float crust=ridged(r,currents*1.68+.764*skin0);
        float fuel=sm(.276,.66,rill*.68+skin0*.32);
        float fill=saturate(lava*(.62+fuel*.55)+.33*(skin0-.48)+.23*(flow-.5));
        float lobe=fill*sm(.27,.74,rill+.28*(skin0-.5));
        float core=sm(.569,.962,lava)*sm(.48,.81,skin0);
        lobe=max(lobe,core)*.92;
        lobe*=1.-sm(.32,.62,crust)*.57;
        temp=mix(temp,lobe,wall);
        temp*=1.-.58*sm(7.,.4,p.y);
        skin.paint*=1.-sm(.0,.41,lava)*.77;
        skin.emission+=fire(temp)*sm(0.,.18,lava);
        skin.emission+=fire(lava*.454)*.17*(1.-.82*wall);
        skin.spec*=1.-lava;
    }
    float nearWater=sm(4.6,1.1,p.y+1.83*(mark-.5));
    skin.paint*=1.-.31*nearWater;
    skin.spec+=.19*nearWater;
    skin.ao=saturate(.40+.41*h+fine*.12+coarse*.27);
    return skin;
}
inline float3 expose(Skin mat,float3 p,float3 n,float3 V,float vis,constant Frame &f){
    float3 L=f.sun.xyz;
    float3 H=normalize(V+L);
    float N=saturate(dot(n,L));
    float fr=pow(saturate(1.-dot(n,V)),3.);
    float amb=saturate(.53+.49*n.y);
    float3 upper=f.sky.rgb*(.5+.49*amb);
    float3 lower=f.haze.rgb*float3(.231,.175,.15);
    float3 fill=mix(lower,upper,amb);
    float day=f.lens.x==2.?1.:0.;
    float3 warmth=float3(1.62,.287,.038);
    float hot=sm(-53.,311.,p.x-seam(p.z))*f.state.y*.61;
    float root=sm(288.,21.,p.y)*(.41+.47*sm(.33,1.,-n.y)+.45*day);
    float3 emanation=warmth*hot*root;
    emanation+=blaze(p,n,f.hit,float3(11.,3.1,.69))+blaze(p,n,f.bright,float3(16.,3.61,.45));
    if(f.eye.w>=44.23 && f.eye.w<54.){
        float event=sm(44.23,44.61,f.eye.w)*sm(52.43,48.44,f.eye.w);
        float4 blue=float4(f.surge.x,122.,191.,event);
        float4 hotSide=float4(f.surge.y,127.,185.,event*sm(45.11,45.45,f.eye.w));
        float4 flash=float4(20.,136.,194.,f.surge.z);
        // Two local area sources behind the frost and the leading basalt charge.
        emanation+=blaze(p,n,blue,float3(.22,2.03,4.71))/(1.+sq(distance(p,blue.xyz)/54.));
        emanation+=blaze(p,n,hotSide,float3(5.4,.82,.13))/(1.+sq(distance(p,hotSide.xyz)/49.));
        emanation+=blaze(p,n,flash,float3(4.1,5.75,6.18));
        emanation+=blaze(p,n,float4(20.,129.,188.,f.surge.w),float3(7.26,1.41,.073));
    }
    float3 direct=f.key.rgb*N*vis;
    float S=pow(saturate(dot(n,H)),mat.gloss)*N;
    float back=pow(saturate(dot(-V,L)),3.);
    float3 ms=f.sky.rgb*(.24*fr+.11*amb)*mat.spec;
    float3 specular=f.key.rgb*vis*mat.spec*S*(.58+1.32*fr);
    float3 scatter=float3(.132,.353,.474)*mat.ice*(.94*fr+back*.69)*(.34+N*.46+.49*vis)*f.sky.rgb;
    float3 radiance=mat.paint*(direct+fill*mat.ao+emanation)+ms+specular+scatter+mat.emission;
    return radiance;
}
vertex World survey(uint i [[vertex_id]],constant Frame &f [[buffer(0)]],device const Vertex *mesh [[buffer(3)]]){
    Vertex a=mesh[i];
    World v;v.p=a.p;v.n=a.n;v.shade=a.shade;v.tag=a.tag&255u;
    v.data=float3(float((a.tag>>8)&255u),float((a.tag>>16)&255u),float(a.tag>>24))*(1./255.);
    v.clip=project(v.p,f);
    return v;
}
vertex float4 surveySun(uint i [[vertex_id]],constant Frame &f [[buffer(0)]],device const Vertex *mesh [[buffer(3)]],constant float4 &field [[buffer(1)]]){
    return solar(mesh[i].p,f,field);
}
inline Skin structure(World v,thread float3 &n,float3 V,Tex r,constant Frame &f){
    float3 p=v.p;float t=f.eye.w;
    uint tag=v.tag;
    if(dot(V,n)<0.)n=-n;
    float pixel=length(f.eye.xyz-p)*f.look.w*2./f.film.y;
    float near=sm(2.4,.071,pixel);
    float micro=sm(.128,.009,pixel);
    float zoom=tag==7u||tag==39u||tag==40u||tag==41u?18.:1.;
    float3 g=p*zoom;
    float2 uv=grainSpace(g,n);
    float3 groove=g*.093;
    float cloud=cloudNoise(r,groove*.41);
    float mottle=cloudNoise(r,groove*1.83);
    float2 wall=float2(dot(g.xz,float2(.73,1)),g.y);
    if(abs(n.y)>.82)wall=g.xz;
    float streak=ns(r,float2(wall.x*1.69,wall.y*.082)+.35*cloud);
    float grit=ns3(r,groove*13.41);
    float small=ns(r,wall*2.654);
    float patina=ns(r,wall*.613-18.);
    float grain=ns(r,uv*39.5);
    float joints=0.;
    if(tag!=7u && tag!=39u && tag!=40u && tag!=41u&&tag!=18u){
        float bands=abs(fract(wall.y*.1+.007*(streak-.5))-.5)*10.;
        float seams=abs(fract(wall.x*.0797)-.5)*12.55;
        joints=1.-sm(.029,.22+pixel*.32,min(bands,seams));
        joints*=sm(4.,.41,pixel);
    }
    float stain=sm(.41,.66,streak*.39+cloud*.46+patina*.15);
    float rust=sm(.567,.641,.183*streak+.278*cloud+.304*mottle+.131*patina+.067*grit+.039*small+.061*joints);
    float3 tint=float3(.26,.29,.31);
    float spec=.21,gloss=66.,wear=.96;
    switch(tag){
      case 1: tint=float3(.674,.683,.674);break;
      case 2: tint=float3(.046,.059,.073);wear=.43;break;
      case 3: tint=float3(.19,.059,.028);spec=.094;break;
      case 4: tint=float3(.622,.064,.024);break;
      case 5: tint=float3(.006,.016,.022)*(.45+.55*streak);spec=.43;wear=.0;gloss=242.;break;
      case 6: tint=float3(.323,.307,.287);spec=.047;wear=.47;break;
      case 7: tint=float3(.096,.104,.113);spec=.59;wear=.74;break;
      case 8: tint=float3(.731,.341,.058);break;
      case 9: tint=float3(.008,.009,.011);wear=0.;spec=0.;break;
      case 10:tint=float3(.62,.1,.027);wear=0.;spec=.81;break;
      case 11:tint=float3(.066,.084,.091)*(.69+.31*sin(wall.x*4.1));wear=.21;break;
      case 12:tint=float3(.295,.356,.41);spec=.38;break;
      case 13:tint=float3(.433,.054,.016);break;
      case 14:tint=float3(.803,.873,.932);wear=0.;break;
      case 15:tint=float3(.406,.448,.456);break;
      case 17:tint=float3(.053,.193,.201);break;
      case 18:tint=float3(.068,.054,.056);wear=.08;spec=.063;break;
      case 23:tint=float3(.054,.034,.045);wear=.0;break;
      case 25:tint=float3(.121,.114,.101);wear=.24;break;
      case 26:tint=float3(.328,.346,.344);wear=.39;break;
      case 31:tint=float3(.75,.81,.84);wear=.298;break;
      case 32:tint=float3(.116,.064,.033);wear=.17;break;
      case 38:tint=float3(.278,.266,.247);wear=.141;spec=.04;break;
      case 39:tint=float3(.062,.068,.078);wear=.49;spec=.62;break;
      case 40:tint=float3(.29,.312,.343);wear=.72;spec=.48;break;
      case 41:tint=float3(.807,.37,.083);wear=.33;spec=.52;break;
      case 44:tint=float3(.021,.024,.029);wear=.07;spec=.09;break;
    }
    if(tag==18u||tag==20u||tag==27u||tag==28u||tag==37u||tag==42u||tag==43u)n=safe(mix(n,faceted(p,n),.76));
    if(tag==7u||tag==39u||tag==40u||tag==2u||tag==3u||tag==1u){
        rust=max(rust,.92*sm(.482,.563,cloud*.246+mottle*.29+grit*.12+patina*.24+streak*.053+.051*grain));
        if(tag==7u||tag==39u||tag==40u) {
            float microMark=ns3(r,p*72.)*.66+.34*ns3(r,p*228.);
            float chip=.152*grit+.26*microMark+.329*mottle+.193*cloud+.125*small;
            rust=max(rust,sm(.533,.581,chip));
            tint=mix(tint,float3(.428,.466,.486),sm(.62,.68,chip)*.94);
            wear=.965;
            spec=.71;
        }
    }
    float3 oxide=mix(float3(.094,.019,.004),float3(.421,.109,.019),saturate((mottle-.33)*2.3))*(.43+1.07*grit);
    float eros=rust*wear;
    tint=mix(tint,oxide,eros);
    float3 scuff=rand2(r,uv*.861).xyx-.5;
    n=normalize(n+scuff*(.074*near+.17*eros)+float3(grain-.5,0,grit-.5)*(.24*micro));
    float modulation=.84+.31*cloud+.33*(mottle-.5)+.078*(streak-.5);
    modulation*=1.-.56*joints-.33*stain;
    modulation*=1.+.44*(grit-.5)*near+.33*(grain-.5)*micro;
    if(tag==38u){
        float grit2=detail(r,p.xz*5.87);
        float stone=sm(.57,.69,grit2*.77+ns(r,p.xz*77.)*.23);
        tint*=mix(float3(.72,.76,.771),float3(1.03,.96,.81),grit2);
        modulation*=1.+(grit2-.5)*.86+0.58*(ns(r,p.xz*102.)-.5)*micro+.52*stone;
        n=safe(n+float3(rand2(r,p.xz*64.)-.5,0.).xzy*.37*micro);
    }
    Skin mat=finish(tint*modulation*v.shade);
    mat.spec=spec*(1.-eros*.88)*(.62+.61*mottle);
    mat.gloss=gloss;
    float terminal=f.state.x;
    float snowBank=sm(10.,-61.,p.x-seam(p.z));
    float front=sm(terminal*2870.+32.,terminal*2870.-26.,distance(p.xz,f.tremor.xz)+76.*(cloud-.5));
    float freeze=front*snowBank*sm(9.,11.,t);
    if (tag==7u || tag==40u || tag==39u || tag==38u)freeze=sm(8.27,9.31,t);
    if(tag==39u||tag==7u){
        float relX=p.x-f.tremor.x;
        float middle=round(relX/.366)*.366;
        float h=sm(54.13,54.48,t)*sm(-2.81+(t-54.22)*2.594,-3.38+(t-54.22)*2.594,mix(relX,middle,.57)+.132*(mottle-.5));
        if(tag==7u)h*=.096;
        freeze*=1.-h;
        float carbon=sm(.403,.71,grit*.34+.26*small+.4*mottle);
        float temp=h*(.39+.259*carbon+.054*cloud-.11*eros+.091*((dot(V,n))));
        temp*=1.-.11*sm(.64,.75,grain);
        mat.emission+=fire(temp)*(.93-.533*eros)*float3(.99,.74,.83);
    }
    if(tag==10u){
        freeze=0.;
        float flash=sm(.84,.97,sin(4.1*t+p.x*.037));
        mat.emission=float3(4.28,.49,.075)*(.42+.86*flash);
    }
    float cap=sm(.17,.86,n.y+.29*(mottle-.5)+.164*stain);
    float shower=sm(.47,.74,.28*cloud+.26*mottle+.35*streak+.11*grit);
    float cover=saturate(.054+cap*.79+.293*shower)*freeze;
    if(tag==38u)cover*=sm(.329,.62,.39*mottle+.29*grit+.13*grain+.19*cloud);
    if(tag==39u)cover*=.386;
    float3 dust=mix(float3(.319,.57,.74),float3(.829,.889,.94),cap*.95);
    mat.paint=mix(mat.paint,dust*(.81+.29*mottle+.074*stain),cover);
    mat.ice=cover*.73;
    mat.ao=.77+.24*saturate(n.y+.31)+.13*(cloud-.5);
    if(pixel<.19){
        float3 rel=p-f.tremor.xyz;
        float heatX=(-2.81+(t-54.22)*2.594);
        float d=length(float2(rel.x-min(rel.x,heatX),rel.z-(.808+.079*rel.x)));
        if(t>=54. && t<58.)mat.emission+=float3(2.41,.39,.012)*sm(54.27,54.73,t)*sm(.629,.044,d)*sm(.83,.12,rel.y)
               * (tag==39u?.057:.253);
        if(tag==38u)mat.ao*=1.-.56*sm(.84,.456,length(rel.xz));
    }
    if(tag==16u||tag==20u||tag==42u||tag==43u){
        mat.paint=float3(.023,.016,.02)*modulation;
        float n1=cloudNoise(r,p*.27+float3(.21,-.58,.14)*t);
        mat.emission=fire(saturate(v.shade*(.58+1.06*(n1-.384)+.24*(mottle-.5))))*(tag==42u?2.63:1.);
    }
    if(tag==21u||tag==24u||tag==29u) {
        float fresnel=pow(saturate(1.-dot(n,V)),2.3);
        mat.paint=mix(float3(.113,.391,.542),float3(.74,.851,.91),saturate(grit*.38+fresnel*.68+.42*streak));
        mat.emission=float3(.039,.069,.14)*mat.paint;
        mat.spec=.79;
        mat.gloss=68.;
    }
    if(tag==19u||tag==22u||tag==28u||tag==37u){
        float3 fracture=faceted(p,n);
        n=safe(mix(n,fracture,.69));
        float line=ridged(r,p.xz*(tag==22u?7.87:.067)+p.y*(tag==22u?3.8:.051));
        float filament=sm(.734,.831,line)*(.71+.11*grit);
        float vein=sm(.58,.91,n.y+(.34*mottle-.15));
        float U=v.data.x,K=v.data.y;
        float fineSize=(tag==22u||tag==28u)?1.:0.;
        float scale=mix(.053,16.,fineSize);
        float facet=1.-sm(.0,.041+min(.09,fwidth(U)*.48),min(U,1.-U));
        float tip=sm(.66,1.,K);
        float2 wallUV=float2(U*.84+K*.182+v.data.z*84.,K*.743+v.data.z*33.);
        float2 q=wallUV*float2(9.,1.82);
        float streakA=ns(r,q);
        float streakB=ns(r,q*float2(3.24,2.2)+3.);
        float fractureMap=ns(r,wallUV*float2(8.2,10.1));
        float2 internal=(refract(-V,n,.765).xz+fracture.xz)*.36;
        float strata=detail(r,(p.xz+p.y*float2(.412,.19))*scale+internal);
        float fleck=ns(r,q*float2(2.05,11.1)+internal);
        float veinMask=abs((fractureMap-.5)*.61+(streakA-.5)*.19+(streakB-.5)*.105);
        float split=sm(.016,.004,veinMask)*sm(.47,.72,streakB);
        float finger=sm(.64,.91,streakB*.55+.22*fleck+.23*streakA);
        float g=sm(.27,.741,streakA*.29+.176*streakB+.114*fleck+.365*strata+.056*tip);
        float mirror=pow(1.-saturate(dot(V,fracture)),4.);
        float mass=1.-exp(-1.78*max(0.,1.-K));
        float3 deep=mix(float3(.008,.041,.122),float3(.042,.221,.381),.32+.68*g);
        float3 film=mix(float3(.036,.246,.437),float3(.57,.824,.952),saturate(.84*g+.27*tip+.12*streakA));
        float hotEdge=saturate(facet*.41+split*.63+.52*tip+.32*finger+.27*mirror);
        float3 pulse=mix(deep,film,saturate(.3+(.76-.64*mass)*g+.143*v.shade));
        mat.paint=mix(pulse,float3(.77,.929,.984),saturate(hotEdge+.61*vein+.119*filament));
        mat.emission=float3(.041,.134,.217)*(hotEdge+g*.372+split*.61+finger*.32);
        mat.emission+=f.sky.rgb*float3(.26,.53,.72)*(.55*mirror+.55*facet+.291*tip);
        mat.spec=.841;mat.ice=.76;
        mat.gloss=110.;
    }
    if(t>=44.23 && t<54. && abs(p.x-20.)<231. && abs(p.z-176.)<51. && p.y<178.){
        float dx=p.x-f.surge.x;
        float edge=sm(7.,-13.,dx+14.*(cloud-.5)+4.*(grain-.5));
        float below=sm(86.,108.,p.y)*sm(148.,129.,p.y)*sm(32.,20.,abs(p.z-176.));
        float coat=edge*below*sm(44.23,44.52,t)*sm(52.84,48.97,t);
        float falloff=sm(52.,2.,-dx)*sm(49.96,48.15,t);
        if(mat.ice>.66 && tag==19u){
            mat.emission+=(.14+.31*mat.paint.g+.51*falloff)*float3(.146,.53,.988)*sm(51.,48.6,t);
            mat.paint=mix(mat.paint,float3(.38,.76,1.),.33*falloff);
        }else if(tag==2u||tag==3u||tag==12u||tag==17u||tag==44u){
            float ridge=sm(.48,.57,mottle*.56+.22*cloud+.22*grit);
            mat.paint=mix(mat.paint,mix(float3(.096,.43,.691),float3(.77,.93,.98),ridge),coat*.83);
            mat.emission+=coat*float3(.086,.366,.769)*(.31+falloff)*(.38+.48*ridge);
            float hotCoat=sm(-11.,7.,p.x-f.surge.y+17.*(mottle-.5))*sm(45.15,45.58,t)*below*sm(53.,48.,t);
            mat.emission+=fire(.187+.32*ridge)*hotCoat*(.36+.641*sm(87.,11.,p.x-f.surge.y));
        }
    }
    return mat;
}
fragment float4 gallery(World v [[stage_in]],constant Frame &f [[buffer(0)]],Tex r [[texture(0)]],Tex land [[texture(1)]],
        depth2d<float> farMap [[texture(2)]],depth2d<float> localMap [[texture(3)]]){
    float3 p=v.p;
    if(f.chart.z<0. && p.y<-.015)discard_fragment();
    float3 view=safe(f.eye.xyz-p);float3 n=safe(v.n);
    Skin m=v.tag==0?stone(v,n,view,r,f):structure(v,n,view,r,f);
    float vis=sunray(p,n,f,farMap,localMap)*shadeCloud(r,p,f);
    float3 c=expose(m,p,n,view,vis,f);
    return float4(vapor(c,p,f),1.);
}
