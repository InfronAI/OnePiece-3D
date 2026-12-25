// Light travels down the grooves of the ice column, in its own
// moving coordinate frame. The narrow white core spins with the shell.
float4 iceJet(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float3 p=pt.impulse.xyz,n=normalize(pt.facet.xyz);
    if(pt.drawing.z<0.)n=-n;
    
    float rim=1.-smoothstep(.094,.29,abs(pt.drawing.z));
    float3 q=float3(p.x*59.,p.y*67.,p.z*11.);
    float4 wave=billows(flow,q);
    float4 crack=field(flow,q*3.117+1.471*wave.yzw);
    float4 grain=field(flow,q*7.946+.73*crack.xyz);
    float key=dot(n,normalize(float3(-.16,.813,.537)));
    float density=.44*wave.x+.317*crack.r+.119*grain.z+.127*wave.g;
    float k=.514+.411*key+.716*(density-.52);
    float3 c=mix(float3(.013,.203,.467),float3(.184,.681,.869),smoothstep(.107,.814,k));
    c+=float3(.083,.108,.106)*smoothstep(.561,.623,k);
    float crease=1.-smoothstep(.0,.051,abs(.391*density+.431*wave.g+.19*grain.x-.542));
    c+=float3(.089,.142,.167)*crease;
    float phase=sin(137.*q.z*.037+6.*atan2(p.y,p.x)+wave.g*1.73);
    float halo=key*.527+.211*phase+.441*density;
    c=mix(c,float3(.631,.89,.947),.781*smoothstep(.613,.817,halo));
    float band=smoothstep(.716,.867,key)*step(.581,wave.y+.266*crack.r);
    c+=float3(.362,.151,.099)*band;
    c+=float3(.071,.121,.143)*rim;
    if(mat==6)c*=float3(1.217,1.116,1.087);
    if(kind==148)c+=float3(.167,.317,.176);
    return float4(c,kind==148?.979:.634);
}
// The face holds on the horizon and leaves the picture on the same
// shoulder turn that carries the fist past the lens.
float3 overShoulder(Image image,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    constexpr sampler linear(filter::linear,address::clamp_to_edge);
    float f=q.clock.x,hit=q.clock.z,shutter=q.wind.w;
    float power=smoothstep(2351.,2358.2,f);
    float t=(f-2352.)/60.;
    float2 p=(uv-q.hand.xy)*float2(1.76111,1.);
    float3 w=float3(2.495*uv.x-4.41*t,7.317*uv.y+.247*t,2.371*t);
    float4 air=billows(flow,w);
    float4 mist=field(flow,w*2.864+1.371*air.xyz);
    float value=.611*air.z+.377*mist.w;
    float3 sky=mix(float3(.046,.094,.191),float3(.317,.49,.681),smoothstep(.24,.836,value));
    sky+=float3(.051,.077,.117)*uv.y;
    float3 scene=sky;
    if(f<2360.){
        float2 anchor=float2(.585,.404);
        float2 art=anchor+(uv-q.wind.xy)*q.wind.z;
        float2 back=float2(1.-art.x,art.y);
        float lod=.353+3.846*shutter;
        float3 face=readCel(image,back,lod);
        float3 edge=face-readCel(image,back,lod+.936);
        face+=edge*.18;
        face=face*float3(.931,1.063,1.112)-float3(.096,.073,.033);
        float shadow=1.-smoothstep(.52,.811,uv.x);
        face+=float3(.061,.181,.176)*power*shadow;
        face=mix(face,sky,.341*power*shadow);
        float inside=smoothstep(.027,.14,art.x);
        scene=mix(sky,face,inside);
        // The near eye stays fixed while the lens opens. The foreground
        // is the only part already in motion on the first exposure.
        if(f==2352.){
            float2 eye=anchor+(uv-float2(.716,.389))*.346;
            float3 follow=readCel(image,float2(1.-eye.x,eye.y),2.619);
            follow=follow*float3(.813,.917,.996)-float3(.054,.081,.067);
            scene=mix(scene,follow,.174*(1.-smoothstep(.06,.91,uv.x)));
        }
    }else{
        scene+=.081*(readCel(image,float2(.481,.526)+.147*mist.wz,4.336)-float3(.396,.557,.671));
    }
    float4 obj=surface.read(id);
    float3 c=mix(scene,obj.rgb,smoothstep(.071,.479,obj.a));
    float opening=smoothstep(2353.,2359.,f);
    float trail=.017+.121*shutter;
    float2 sweep=float2(.36+.64*power,.013+.051*(1.-hit));
    float3 sum=0.;
    float weight=0.;
    for(int j=-9;j<=9;j++){
        float r=float(j)/9.;
        float2 step=r*trail*sweep;
        step.y+=.0161*shutter*sin(2.4*j);
        float4 sample=surface.sample(linear,uv+step);
        float3 tint=mix(scene,sample.rgb,smoothstep(.019,.436,sample.a));
        float a=1.-.914*r*r;
        sum+=tint*a;
        weight+=a;
    }
    c=mix(c,sum/weight,.437+.551*shutter);
    float dawn=smoothstep(2356.,2362.,f);
    float3 hue=float3(.297,.596,.774);
    c=mix(c,hue,(.192+.121*shutter)*dawn);
    c-=float3(.066,.039,.011)*dawn;
    c+=float3(.151,.154,.096)*envelope(f,2360.,.643)*exp2(-8.41*sq(uv.x-.833));
    c+=float3(.027,.071,.066)*power*(1.-dawn);
    c+=float3(.014,.026,.058)*smoothstep(.46,.916,uv.y);
    float r=length(p);
    float heat=exp2(-1.813*r*r);
    float stream=exp2(-1.917*abs(p.y));
    float match=.47*heat+.231*stream;
    c+=float3(.009,.087,.149)*match*opening;
    float tr=smoothstep(.27,.798,.371*mist.w+.527*air.y+.191*air.x);
    float fog=shutter*heat*tr;
    c=mix(c,float3(.401,.741,.911),.29*fog);
    float streak=smoothstep(.369,.781,field(flow,w*float3(1.266,7.17,2.7)+float3(-3.12*t,.04*t,0.)).x);
    c+=float3(.011,.043,.055)*streak*opening;
    return c;
}
