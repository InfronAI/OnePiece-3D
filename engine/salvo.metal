// The fissures are fixed to the basalt. Only the molten layer flows.
float3 furnaceSkin(float3 p,float3 n,float t,float shade,int mat,Flow flow){
    float3 place=p*float3(.591,.477,.694);
    float4 plate=billows(flow,place*.51);
    float4 broad=field(flow,place*2.031+1.436*plate.rbg);
    float4 flakes=field(flow,place*7.197+1.677*broad.yxy);
    float3 stream=place+float3(.491,-1.351,1.647)*t+.33*broad.zwx;
    float4 lava=billows(flow,stream*1.071);
    float4 dust=field(flow,stream*6.17+.649*lava.zxw);
    float roughness=.519*plate.z+.349*broad.r+.148*flakes.z;
    float shell=.573*plate.g+.347*broad.b+.129*flakes.g;
    float joint=1.-smoothstep(.002,.04,abs(shell-.568));
    float slit=1.-smoothstep(.003,.051,abs(.721*lava.w+.231*lava.x+.113*dust.b-.583));
    float edges=1.-smoothstep(.023,.387,abs(shade));
    float light=dot(n,normalize(float3(.129,-.76,.641)));
    float core=.371+.234*light+1.171*(roughness-.531)-.139*edges;
    core+=.407*(lava.b-.531)+.279*(dust.y-.483);
    core+=.171*joint+.136*slit+.137*step(.63,broad.g)-.211*step(.69,plate.r);
    if(mat==14)core*=.461;
    if(mat==9)core+=.211;
    if(mat==3)core+=.317;
    float side=1.-smoothstep(.33,.927,length(p.xy*float2(.279,.311)));
    core+=.091*side-.181*smoothstep(.037,3.21,p.y);
    if(mat==17)core+=.148;
    float channel=abs(fract((p.x+.271)/1.897+.053*(dust.y-.51))-.5);
    float lavaRim=1.-smoothstep(.038,.164,channel);
    core+=.11*lavaRim+.251*(1.-smoothstep(.03,.741,p.z+1.361))+.123*joint;
    core-=.117*smoothstep(1.17,2.519,p.y);
    core+=.074*smoothstep(.24,.78,plate.y)+.17*smoothstep(.619,.73,broad.y);
    float3 c=burn(core)*float3(1.,.853,.814);
    c+=float3(.061,.009,.011)*shell;
    c+=float3(.117,.036,.017)*edges*step(.473,shell);
    c+=float3(.182,.143,.017)*slit*step(.423,core);
    return c;
}
float4 salvoFace(RimePoint pt,Flow flow){
    int mat=int(pt.drawing.x+.5),kind=int(pt.drawing.y+.5);
    float3 p=pt.impulse.xyz,n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float t=(pt.facet.w-3971.)/60.;
    if(kind==93)return float4(furnaceSkin(p,n,t,pt.drawing.z,mat,flow),1.);
    if(kind==97)return float4(1.,.814,.254,1.);
    float tone=dot(n,normalize(float3(-.421,.639,.611)));
    float3 u=p*float3(2.717,2.441,3.161)+t*float3(1.371,-4.417,1.);
    float4 air=billows(flow,u);
    float4 dust=field(flow,u*3.17+air.yzx);
    float q=.567*air.y+.347*dust.g+.121*dust.x;
    if(kind==96){
        float4 flecks=field(flow,11.793*u+1.413*dust.rbg);
        float weft=q+.143*(flecks.g-.497);
        if(weft<.291+.113*(1.-abs(pt.drawing.z)))discard_fragment();
        float3 cloud=mix(float3(1.,.574,.423),float3(1.,1.,.974),saturate(.481+.089*tone+.711*(weft-.453)));
        float outline=1.-smoothstep(.013,.361,abs(pt.drawing.z));
        cloud-=float3(.007,.069,.083)*outline;
        cloud+=.116*step(.719,q);
        return float4(cloud,.689);
    }
    float light=saturate(.413+.45*tone+.343*q);
    float3 c=mix(float3(.319,.558,.863),float3(1.,1.,1.),light);
    float hot=1.-smoothstep(-.261,.943,p.z);
    c=mix(c,float3(1.,.559,.314),hot*.711);
    if(kind==95)c=mix(c,float3(1.,.924,.879),.381);
    if(mat==3)c=float3(1.,.961,.727);
    return float4(c,.429);
}
float3 knuckles(float3 sky,float2 uv,float clock,Flow flow);
float3 iceSalvo(Image plate,Image layer,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,k=q.clock.y,age=(f-3971.)/60.;
    float2 size=float2(1.76111,1.),p=(uv-.5)*size;
    float3 u=float3(p*float2(3.83,5.71)+age*float2(1.227,.814),age);
    float4 a=billows(flow,u);
    float4 b=field(flow,u*3.67+1.217*a.bgr);
    float3 sky=mix(float3(.083,.146,.244),float3(.247,.329,.461),smoothstep(.19,.86,.67*a.g+.317*b.r));
    sky+=.047*(readCel(plate,float2(.074,.12)+.041*b.wy,4.3)-float3(.293,.437,.651));
    float warm=smoothstep(.371,.681,uv.x+.177*uv.y+.219*(a.z-.57))
               *(.217+.74*smoothstep(3971.,4006.,f));
    sky=mix(sky,burn(.114+.411*a.x+.21*b.y),warm*.87);
    float4 v=layer.read(id);
    float coverage=smoothstep(.048,.343,v.a);
    float3 c=mix(sky,v.rgb,coverage);
    float mist=smoothstep(4006.,4019.,f);
    float2 advect=float2(.003,.001)+.021*(a.rg-.41)+.014*(b.xz-.553);
    if(mist>.001){
        float vapor=0.;
        for(int i=0;i<12;i++){
            float rad=1.739*float(i);
            float2 offset=advect*1.614+float2(cos(rad),sin(rad))*(.006+.052*fract(.413*float(i)));
            float4 tap=layer.sample(linearSampler,uv+offset);
            vapor+=1.-smoothstep(.023,.087,abs(tap.a-.689));
        }
        float soft=1.-smoothstep(.037,.131,abs(v.a-.689));
        float crest=smoothstep(.259,.618,vapor/12.+.411*(a.r-.517)+.177*(b.g-.516));
        float3 air=mix(float3(.986,.547,.467),float3(1.,1.,.957),.59*a.g+.327*b.x+.143*soft);
        c=mix(c,air,mist*saturate(.66*crest+.24*soft));
    }
    float2 blast=(uv-q.beak.xy)*size;
    float pulse=exp2(-43.47*dot(blast,blast))*q.clock.z;
    c+=float3(.532,.251,.121)*pulse;
    float2 focus=(uv-q.centre.xy)*size;
    float glow=exp2(-1.93*dot(focus,focus));
    c+=float3(.131,.017,.007)*glow;
    float smear=.917*envelope(k,3971.,.447)+.581*envelope(k,3982.,.677)+.381*envelope(k,3990.,.623)+.593*envelope(k,3992.,.631)
               +.581*envelope(k,3997.,.717)+.567*envelope(k,4004.,1.13)+.491*envelope(k,4014.,.647)+.451*envelope(k,4011.7,2.71)
               +.467*envelope(k,4019.,.64)+.217*envelope(k,4024.,.513)+.941*envelope(k,4031.,.739);
    if(smear>.01){
        float3 sum=0.;
        float2 direction=k>4029.?float2(.069,.043):float2(.036,.071);
        for(int j=-8;j<=8;j++){
            float2 d=uv+float(j)*(direction+p*.043)*smear/8.;
            float4 tap=layer.sample(linearSampler,d);
            sum+=mix(sky,tap.rgb,smoothstep(.076,.367,tap.a));
        }
        c=mix(c,sum/17.,smear);
    }
    float humidity=smoothstep(.263,.647,uv.y*.413+.433*a.z+.173*b.y);
    c+=float3(.111,.018,.009)*humidity;
    if(k==3971.)c=mix(c,sky+.271*float3(.313,.153,.091),.341);
    c+=float3(.137,.048,.009)*smoothstep(3982.,3994.,f)*(1.-smoothstep(4019.,4027.,f))*(1.-coverage);
    float ebb=smoothstep(4008.,4019.,f);
    float light=smoothstep(.251,.691,b.g+.147*a.b);
    c+=float3(.197,.057,.027)*light*ebb*(1.-v.g);
    if(k==4031.){
        float3 next=knuckles(sky,uv,.0,flow);
        float cold=smoothstep(.217,.841,uv.y+.387*(a.r-.427));
        next=mix(next,float3(.397,.79,.923),cold*.917);
        c=mix(c,next,.371);
    }
    return c*(1.-.141*dot(p,p));
}
