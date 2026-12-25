// Daylight, high cloud deck, soft weather shadows.
inline float3 zenith(float3 d,constant Frame &f) {
    float u=max(d.y,0.);
    float3 edge=f.haze.rgb*.74+f.key.rgb*.05;
    float3 deep=f.sky.rgb*float3(.084,.19,.35);
    float horizon=1.-exp(-sqrt(u)*2.45);
    float3 c=mix(edge,deep,horizon);
    c+=f.sky.rgb*float3(.046,.167,.24)*sm(.0,.24,u);
    return c;
}
inline float3 skyBase(float3 d,constant Frame &f){
    float u=saturate(dot(f.sun.xyz,d));
    float3 c=zenith(d,f);
    float3 plume=f.key.rgb*(.082*pow(u,5.)+.24*pow(u,32.)+.58*pow(u,184.));
    c+=plume;
    return c;
}
inline float cloudFloor(Tex r,float2 xz,float time){
    float2 p=xz*float2(.00068,.00079)+time*float2(-.0091,.0027);
    float h=detail(r,p);
    float rr=ns(r,.000231*xz);
    return .69*h+.19*rr+.12*ns(r,p*4.7+.8);
}
inline float shadeCloud(Tex r,float3 p,constant Frame &f){
    float k=max(.13,f.sun.y);
    float2 sheet=p.xz+f.sun.xz*((1980.-p.y)/k);
    float w=cloudFloor(r,sheet,f.eye.w);
    float reveal=.57-.19*f.key.w;
    return 1.-.41*sm(reveal-.031,reveal+.051,w);
}
inline float3 skyscape(Tex r,float3 d,constant Frame &f){
    float3 ro=f.eye.xyz;
    float time=f.eye.w;
    bool moon=f.lens.x==2.;
    float sunRad=moon?.021:.0125;
    float dist=length(d-f.sun.xyz);
    float curve=dot(f.sun.xyz,d);
    float3 color=skyBase(d,f);
    float disc=sm(sunRad+.00047,sunRad-.00034,dist);
    float3 sunCol=moon?float3(1.47,1.78,2.17):mix(float3(5.,3.4,1.9),float3(17,14,8),sm(.088,.29,d.y));
    if(moon) {
        float3 areas=d*170.;
        sunCol*=.82+.32*ns3(r,areas)+.09*ns3(r,areas*3.4);
        float j=hash(floor(d.xz*2417.));
        color+=sm(.9993,.99992,j)*sm(.09,.42,d.y)*.91;
    }
    color+=sunCol*disc;
    // Bounded projection keeps the high cirrus sampled at grazing angles.
    float height=sqrt(sq(max(.0,d.y))+.035);
    float2 horizon=(3950.-ro.y)*d.xz/height+ro.xz;
    float2 whorl=spin(horizon*float2(.000253,.000641))+float2(-.0076,.003)*time;
    float mist=detail(r,whorl+ns(r,whorl*1.3)*.62);
    float v=sm(.45,.75,mist)*sm(.017,.24,d.y);
    color=mix(color,f.sky.rgb*1.29+f.key.rgb*.35,v*.34);
    if(d.y<.003)return color;
    // Density in a finite slab. A second view of the slab is taken toward the light.
    float base=1910.,cap=3410.;
    float start=max((base-ro.y)/max(.002,d.y+.009),0.);
    float span=min((cap-base)/max(.079,d.y),5980.);
    float3 plump=float3(.001157,.00153,.001231);
    float3 shift=float3(-.0104,.0021,.0026)*time+float3(3.7,0.,1.8);
    float3 p=(ro+start*d)*plump+shift;
    float3 dir=d*plump;
    float3 scatter=f.sky.rgb*float3(.29,.33,.46);
    float3 side=f.key.rgb*float3(.53,.58,.61);
    float phase=pow(max(0.,curve),6.)*.53+.61;
    float3 cl=float3(0);
    float trans=1.;
    float cutoff=.621-f.key.w*.172;
    float tstep=span/36.;
    float3 advance=f.sun.xyz*.228;
    float xi=hash(d.xz*4317.+f.film.zw*251.);
    for (uint i=0;i<36;i++){
        float t=(float(i)+xi)*tstep;
        float3 q=p+t*dir;
        float h=(t*d.y)/(cap-base);
        float mask=.172*(1.-sm(0.,.31,h))+.33*sm(.56,1.,h);
        float a=cloudNoise(r,q)+.062*(ns3(r,q*17.)-.26)+.027*(ns3(r,q*38.)-.5)-cutoff-mask;
        if(a>.0){
            float back=cloudNoise(r,q+advance)-cutoff-mask;
            float coverage=1.-exp(-a*tstep*.023);
            float outline=saturate((a-back)*4.+.6*h+.28);
            float3 lit=scatter*(.46+outline*.54)+side*(.084+.916*outline)*phase;
            lit+=f.key.rgb*(.23*pow(max(curve,0.),28.))*exp(-9.*a);
            cl+=lit*(trans*coverage);
            trans*=1.-coverage;
            if(trans<.014)break;
        }
    }
    float haze=sm(.066,.189,d.y);
    color=mix(color,cl+trans*color,haze);
    return color;
}
fragment float4 skyPass(Canvas s [[stage_in]],constant Frame &f [[buffer(0)]],Tex r [[texture(0)]]){
    float3 d=normalize(unproject(s.uv,f));
    return float4(skyscape(r,d,f),f.chart.z<0.?0.:1.);
}
inline float visAt(float3 p,constant Frame &f,depth2d<float> shadowMap,float4 field){
    float3 uv=solarUV(solar(p,f,field));
    constexpr sampler sh(coord::normalized,address::clamp_to_edge,filter::linear,compare_func::less_equal);
    // Fade outside the far cascade, so the last texel never streaks over open sea.
    float transition=sm(.5,.474,max(abs(uv.x-.5),abs(uv.y-.5)));
    if(transition==0.)return 1.;
    float b=.73/float(shadowMap.get_width());
    float d=uv.z-.77*field.w/float(shadowMap.get_width())/4900.;
    float res=shadowMap.sample_compare(sh,uv.xy+b*float2(.51,-.93),d);
    res+=shadowMap.sample_compare(sh,uv.xy+b*float2(.82,.37),d);
    res+=shadowMap.sample_compare(sh,uv.xy+b*float2(-.29,.75),d);
    res+=shadowMap.sample_compare(sh,uv.xy+b*float2(-.98,-.44),d);
    return mix(1.,res*.25,transition);
}
inline float sunray(float3 p,float3 n,constant Frame &f,depth2d<float> farMap,depth2d<float> localMap){
    float2 uv=solar(p,f,f.nearSun).xy;
    float a=max(abs(uv.x),abs(uv.y));
    float nearVis=0,farVis=1;
    if(a<1.)nearVis=visAt(p+n*(1.13*f.nearSun.w/float(localMap.get_width())),f,localMap,f.nearSun);
    if(a>.86)farVis=visAt(p+n*(.91*f.shadow.w/float(farMap.get_width())),f,farMap,f.shadow);
    return mix(nearVis,farVis,sm(.86,1.,a));
}
