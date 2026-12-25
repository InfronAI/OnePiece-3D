// The upper jaw opens first. Change the cel under a rolling band of
// heat rather than drawing two full sets of teeth on top of each other.
float3 throatFire(Image image,Image second,float2 pt,float2 uv,float f,Flow flow){
    float2 p=(uv-.5)*float2(1.76111,1.);
    float2 finish=float2(.486,.461+.019*(f-3473.))+p*float2(.506,.899);
    float4 fire=billows(flow,float3(p*float2(4.61,7.17),.27*(f-3473.)));
    float4 dust=field(flow,float3(p*float2(17.39,26.73),.479*(f-3473.))+.619*fire.yzw);
    // Run the seam inside the dark opening of the mouth. Both rows
    // of teeth stay continuous on the two intermediate exposures.
    float phase=.527+.197*(f-3473.)+.349*(uv.x-.367);
    float x=uv.y+.021*(fire.y-.491)+.017*(dust.g-.51)-phase;
    float blend=1.-smoothstep(-.036,.036,x);
    float3 a=readCel(image,pt,.27);
    float3 b=readCel(second,finish,.37);
    float throat=(1.-smoothstep(.267,.354,uv.x))*smoothstep(.43,.576,uv.y);
    float ember=smoothstep(.171,.43,a.r-a.b)*throat;
    blend=mix(blend,.113+.451*(f-3473.),ember);
    blend=mix(blend,.97,smoothstep(.67,.893,uv.y)*smoothstep(3473.,3474.,f));
    blend=mix(blend,smoothstep(-.181,.106,-x+.093*(fire.w-.51)),.771*throat*(1.-ember));
    float3 c=mix(a,b,blend);
    float halo=exp2(-37.*x*x)*exp2(-7.31*(p.x+.293)*(p.x+.293));
    float heat=.617*fire.r+.341*dust.g;
    c=mix(c,burn(.211+.781*heat),halo*.193);
    c+=float3(.109,.037,.009)*halo;
    return c;
}
float4 gustFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float t=pt.facet.w/60.;
    float3 p=pt.impulse.xyz,n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float l=dot(n,normalize(float3(-.357,.823,.441)));
    float rim=1.-smoothstep(.039,.193,abs(pt.drawing.z));
    if(kind==87)return float4(mix(float3(.079,.607,.919),float3(.931,1.,1.),saturate(.639+.51*l)),1.);
    float3 u=float3(p.x*.637+p.y*.713,p.y*.637-p.x*.713,p.z);
    u*=float3(2.61,8.571,3.91);
    u-=float3(6.47,17.83,-3.47)*t;
    float4 a=billows(flow,u);
    float4 b=field(flow,u*3.813+a.zyx*1.351);
    float4 d=field(flow,u*11.319+.931*b.yyx);
    float texture=.637*a.y+.316*b.x+.083*d.g;
    float strength=.171+.457*l+1.511*(texture-.417)+.231*rim;
    float3 c=mix(float3(.009,.226,.664),float3(.043,.817,1.081),saturate(strength));
    float edge=1.-smoothstep(.002,.021,abs(texture-.611));
    c+=float3(.291,.213,.119)*edge;
    c+=float3(.141,.147,.136)*step(.677,strength);
    if(mat==16||mat==3)c=mix(c,float3(.691,.981,1.11),.611);
    return float4(c,1.);
}
float3 beforeForge(float3 painted,Image crystal,uint2 id,float2 uv,Flow flow,constant FlightCues &q){
    float t=q.clock.x,f=q.clock.y;
    float2 p=(uv-.5)*float2(1.76111,1.);
    float3 w=float3((p-float2(.197,-.042)*t)*float2(2.34,3.11),.197*t);
    float4 dye=billows(flow,w);
    float4 b=field(flow,w*4.117+.791*dye.xyz);
    float4 v=crystal.read(id);
    constexpr sampler taps(filter::linear,address::clamp_to_edge);
    float clean=f==3412.||f==3414.||f==3416.||f==3420.||f==3422.||f>=3424.?1.:0.;
    float2 direction=float2(.014,.022)-float2(.0014,.0004)*t;
    float4 blur=0.,wide=0.;
    for(int i=0;i<19;i++){
        float u=float(i-9)/9.;
        float2 r=direction*u;
        blur+=crystal.sample(taps,uv+r*mix(4.717,.61,clean))/19.;
        wide+=crystal.sample(taps,uv+r*7.191)/19.;
    }
    float sharp=.067+.661*clean+.193*envelope(f,3417.7,1.213)+.134*envelope(f,3419.,.74);
    sharp-=.281*envelope(f,3420.,.691);
    float4 ice=mix(blur,v,sharp);
    float hot=smoothstep(.039,.31,painted.r-painted.b);
    float3 deep=mix(float3(.039,.083,.173),float3(.311,.457,.632),saturate(.511*dye.b+.431*b.w));
    float3 sky=mix(deep,float3(.071,.023,.067),.47*hot);
    float3 c=mix(painted,sky,(1.-hot)*.441+.031);
    c*=1.-.24*hot;
    c+=float3(.023,.067,.117)*wide.a;
    ice.rgb*=.864+.103*clean;
    ice.rgb*=1.-.056*envelope(f,3418.17,1.13);
    c=c*(1.-ice.a)+ice.rgb;
    float glaze=.597*dye.z+.284*b.a;
    c+=float3(.081,.13,.097)*glaze*wide.a;
    float front=ice.a*envelope(f,3415.27,1.367);
    c+=float3(.037,.191,.233)*front;
    c+=float3(.066,.097,.126)*envelope(f,3414.19,1.133);
    c*=1.-.071*envelope(f,3419.37,1.673);
    c+=float3(.037,.036,.024)*envelope(f,3420.51,1.051);
    c+=float3(.281,.358,.434)*ice.a*envelope(f,3421.13,1.481);
    float flare=ice.a*envelope(f,3423.27,1.08);
    c+=float3(.339,.267,.173)*flare;
    float free=smoothstep(3421.,3425.,f);
    c+=float3(.061,.034,.033)*free;
    c=mix(c,painted,free*.841*(1.-ice.a));
    c*=1.-.091*envelope(f,3421.,1.773)*(1.-ice.a);
    c=mix(c,float3(.149,.319,.537),.17*(1.-clean)*wide.a);
    return c;
}
