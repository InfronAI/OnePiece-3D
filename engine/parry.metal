// The shell of the magma glove chills at the moment it enters the
// blue vapour. The creases between the fingers carry the hottest seams.
float4 gauntletFace(RimePoint pt,Flow flow){
    int material=int(pt.drawing.x+.5);
    if(material==14)return float4(.147,.006,.048,1.);
    if(material==3)return float4(.992,.348,.021,1.);
    float time=(pt.facet.w-301.)/60.;
    float3 pos=pt.impulse.xyz*float3(1.47,2.51,2.12)+float3(-2.13,.11,.04)*time;
    float4 a=billows(flow,pos);
    float4 b=field(flow,pos*2.92+1.06*a.yzx);
    float4 detail=field(flow,pos*9.31+.617*b.zyx);
    float light=dot(pt.facet.xyz,normalize(float3(.31,.826,.543)));
    float ridge=abs(.635*a.y+.247*b.r+.118*detail.x-.496);
    float hot=1.-smoothstep(.001,.027,ridge);
    float n=.591*a.z+.348*b.y+.114*detail.w+.077*light;
    float3 c=mix(float3(.088,.011,.045),float3(.766,.029,.036),smoothstep(.399,.533,n));
    c=mix(c,float3(.99,.118,.032),smoothstep(.532,.695,n));
    c+=float3(.717,.257,.021)*hot;
    if(material==17){
        float a=smoothstep(.346,.607,n);
        c=mix(float3(.994,.193,.039),float3(1.,.531,.053),a);
        return float4(c,1.);
    }
    c*=.512+.488*smoothstep(.012,.247,abs(pt.drawing.z));
    return float4(c,1.);
}

float3 iceParry(Image image, Image surface, uint2 id, float2 uv, Flow flow, constant FlightCues &q){
    float age=q.clock.x, grow=q.clock.y, push=q.clock.z, swing=q.clock.w;
    float2 span=float2(1.76111,1.);
    float dash=1.-q.wind.z;
    float left=1.-smoothstep(.415,.605,uv.x);
    float2 ice=q.hand.xy,flame=q.beak.xy;
    float brace=smoothstep(8.,15.,age);
    float follow=smoothstep(21.,28.,age);
    float zoom=.993-.074*brace-.047*push;
    float2 offset=float2(mix(-.223*dash-.004*push,.154*dash+q.wind.w-.004*follow,left),
                         -.083*dash-.015*brace+.049*push*(1.-left));
    float2 tap=(uv-.5)*zoom+.5+offset;
    float smear=.037*envelope(age,4.71,1.9)+.013*envelope(age,20.,.72)
                 +.047*envelope(age,28.74,1.29);
    float3 base=readCel(image,tap);
    float blue=smoothstep(.222,.285,base.b-base.r)*smoothstep(.097,.166,base.b-base.g);
    float3 sampleSky=readCel(image,float2(.498,tap.y),2.21);
    float plain=1.-smoothstep(.091,.183,length(base-sampleSky));
    float sky=max(plain,blue);
    float clear=smoothstep(.239,.428,base.b)*smoothstep(.011,.102,base.b-base.r);
    float region=smoothstep(.534,.615,tap.x);
    float fireMask=smoothstep(.15,.35,base.r-base.g);
    float heat=smoothstep(.369,.621,base.r)*smoothstep(.041,.141,base.b-base.g);
    sky=mix(sky,max(sky,max(clear,heat*(1.-fireMask))),region);
    float3 actor=base;
    if(smear>.0005){
        float3 shutter=0.;
        for(int i=-8;i<=8;i++){
            float2 drift=float2(.125*float(i)*smear,.043*float(i)*smear);
            shutter+=readCel(image,tap+drift,1.23);
        }
        actor=mix(base,shutter/17.,min(1.,21.*smear));
    }
    // Parallax across the sloping ice pillars beyond both fighters.
    float2 bg=(uv-.5)*(.931+.139*dash-.17*grow)+.5;
    bg+=float2(.039*dash-.118*push,.218*dash-.077*follow);
    float3 wall=mix(float3(.122,.372,.552),float3(.527,.853,.986),.48+.19*bg.y);
    wall=serac(wall,bg,float3(1.07,-.053,3.56),.486,2.433,-.327,.064,flow);
    wall=serac(wall,bg,float3(.593,-.268,3.46),.581,3.067,-.396,.035,flow);
    wall=serac(wall,bg,float3(.108,-.119,2.837),.332,1.467,.26,.018,flow);
    wall=serac(wall,bg,float3(-.229,-.159,2.61),.283,2.354,.301,.009,flow);
    wall=wall*.741+float3(.063,.182,.183);
    wall*=1.-.196*dash;
    wall*=float3(.867,.983,1.067);
    wall+=float3(.027,.056,.065)*swing;
    float2 fireEdge=(tap-float2(.754,.576))*float2(1.76111,1.);
    float flank=smoothstep(.047,.133,base.r-base.g)*(1.-smoothstep(.229,.362,base.r-base.b));
    float burnOff=(1.-smoothstep(.141,.216,length(fireEdge)))*region;
    float peel=burnOff*smoothstep(.436,.579,base.b)*smoothstep(.036,.113,base.b-base.g);
    float opacity=saturate(1.-sky);
    opacity=mix(opacity,max(.0,opacity-.91*peel),.92);
    float3 c=mix(wall,actor,opacity);
    float outer=smoothstep(.79,.916,tap.x)*(1.-smoothstep(.19,.319,abs(tap.y-.306)));
    float embers=smoothstep(.107,.458,base.g);
    float active=smoothstep(17.,22.,age);
    c=mix(c,float3(.607,.108,.099)+base*.154,outer*active*embers*.786);
    c+=float3(.189,.064,.021)*exp2(-69.*dot(fireEdge,fireEdge))*(1.-active*.41);
    c=mix(c,wall,.523*flank*burnOff*smoothstep(.203,.307,base.g));
    float translucency=smoothstep(.191,.46,base.b)*(1.-smoothstep(.19,.39,base.g-base.b));
    float lower=region*smoothstep(.067,.231,tap.y-.247);
    float grade=max(.0,base.r-base.g);
    float ember=.53*grade+.81*smoothstep(.441,.661,base.r);
    float flameRim=lower*translucency*(1.-smoothstep(.12,.237,base.r-base.b));
    float3 emberSky=wall+float3(.421,.106,.011)*ember;
    c=mix(c,emberSky,flameRim*(.79+.18*(1.-active)));
    float2 icy=(uv-ice)*span;
    float2 red=(uv-flame)*span;
    float2 axis=float2(1.,-.226+.091*push);
    float around=length(icy*float2(1.,.57));
    float show=smoothstep(8.,17.,age);
    float airborne=smoothstep(28.,32.,age);
    float4 vapour=billows(flow,float3(icy*10.6+float2(1.,4.)*age/60.,.713*age/60.));
    float4 noise=field(flow,float3(icy*37.,.015*age)+1.74*vapour.yzw);
    float halo=1.-smoothstep(.021,.269,around+.169*(vapour.w-.5)+.08*(noise.w-.5));
    c=mix(c,float3(.56,.894,1.),show*halo*.613);
    float d=length(red-axis*clamp(dot(axis,red),.091,1.13));
    float glow=exp2(-29.7*d*d)*smoothstep(4.,11.,age);
    c+=float3(.38,.107,.023)*glow;
    float4 layer=surface.read(id);
    float shutterHeat=.021*envelope(age,20.,.71)+.089*envelope(age,28.7,.639)+.047*envelope(age,31.,.801);
    float4 combined=layer;
    if(shutterHeat>.0008){
        float4 acc=0.;
        for(int i=0;i<17;i++){
            float z=(float(i)-6.)*.0833*shutterHeat;
            acc+=surface.sample(linearSampler,uv+float2(z,-.164*z));
        }
        float intensity=min(1.,shutterHeat*14.2);
        combined=mix(layer,acc/17.,intensity*mix(.411,.943,smoothstep(.32,.64,uv.x)));
    }
    c=c*(1.-combined.a)+combined.rgb;
    float frosty=1.-smoothstep(.012,.243+.133*airborne,around+.316*(vapour.z-.5)+.174*(noise.x-.43));
    float dust=smoothstep(.509,.758,.723*vapour.r+.302*noise.w);
    float lum=smoothstep(.187,.779,vapour.g);
    float3 mist=mix(float3(.23,.569,.862),float3(.937,.986,1.),lum);
    float cold=smoothstep(.043,.489,combined.b-combined.r);
    c=mix(c,mist,show*frosty*dust*(.54+.282*grow)*(1.-combined.a+.639*cold));
    c+=float3(.119,.188,.212)*frosty*cold;
    float strike=exp2(-29.4*dot(icy,icy))*envelope(age,29.71,1.433);
    c+=float3(.521,.473,.352)*strike;
    float glare=exp2(-33.1*dot(red,red))*airborne;
    c+=float3(.237,.017,.012)*glare;
    c+=float3(.036,.069,.089)*(.72*grow+.722*push)*(.389+.72*sky);
    if(age>33.)c=mix(c,float3(.41,.402,.406),.22);
    return c;
}
