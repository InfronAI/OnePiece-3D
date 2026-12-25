// Give the shore one third coverage in the auxiliary channel. It is
// opaque in the camera pass, but absent from the transmitted silhouette.
float4 descentFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5);
    float f=pt.facet.w;
    float t=(f-1630.)/60.;
    float3 p=pt.impulse.xyz;
    float3 n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float l=dot(n,normalize(float3(-.581,.764,.379)));
    float3 w=p*float3(.826,1.384,.818);
    if(kind==23)w+=float3(.167,1.41,-.228)*t;
    float4 a=billows(flow,w);
    float4 b=field(flow,w*4.831+1.647*a.xyz);
    float4 grain=field(flow,w*16.173+.793*a.wyz+.916*b.xzy);
    float k=.617*a.r+.271*b.z+.123*grain.y;
    float level=.314+.329*l+k-.41;
    float heat=smoothstep(1721.,1748.,f);
    float3 c;
    if(kind==21){
        float ridges=smoothstep(.424,.613,.247*k+.743*b.y);
        float wave=abs(fract((p.x-.631*p.z)*.563+.316*a.g+.161*b.z)-.5);
        float line=1.-smoothstep(.002,.018,wave+.027*(grain.y-.531));
        c=mix(float3(.064,.226,.461),float3(.319,.653,.891),saturate(level));
        c+=float3(.086,.153,.219)*ridges+.171*line;
        if(int(pt.drawing.x+.5)==16)c=float3(.571,.856,.964);
        float foot=length((p.xz-float2(-1.083,-2.449))*float2(.814,1.437));
        c*=1.-.432*exp2(-2.49*foot*foot)*smoothstep(1677.,1683.,f);
        c+=.039*heat*float3(1.,.393,.067);
        if(p.z< -7.){
            float fog=.331+.463*smoothstep(8.,31.,-p.z);
            float up=saturate(.433+.383*dot(n,normalize(float3(.614,.779,-.11)))+.291*(a.r-.5));
            float top=smoothstep(-4.56,-1.38,p.y);
            float snow=smoothstep(.431,.612,.034+up*.287+k*.337+top*.247);
            float3 bluff=mix(float3(.041,.157,.329),float3(.271,.528,.783),.161+.964*up);
            c=bluff+snow*float3(.287,.321,.372)+line*.087;
            c=mix(c,float3(.216,.382,.527),fog*.947);
            c+=float3(.101,.13,.167)*(1.-smoothstep(-4.7,-2.1,p.y));
        }
    }else if(kind==22){
        float spot=abs(k-.495);
        float hot=1.-smoothstep(.002,.024,spot);
        float2 center=p.xz-float2(3.161,-.263);
        float shade=exp2(-1.934*dot(center,center));
        c=mix(float3(.047,.064,.106),float3(.194,.161,.193),smoothstep(.127,.83,level));
        c+=float3(.247,.061,.019)*hot*(.26+.714*heat);
        c+=float3(.791,.267,.022)*exp2(-1.46*length(center))*heat;
        c*=1.-.641*shade*smoothstep(1653.,1660.,f);
    }else{
        float bank=smoothstep(.539,.628,k+.071*grain.x);
        c=mix(float3(.003,.143,.336),float3(.279,.616,.861),smoothstep(.174,.762,k));
        c+=float3(.414,.348,.219)*bank;
        c+=float3(.518,.156,.021)*smoothstep(.1,1.,p.x)*heat*a.r;
    }
    return float4(c,1./3.);
}

float3 ashAndDust(float3 c,Flow flow,float2 uv,float2 centre,float2 toe,float f){
    float t=(f-1660.)/60.;
    float2 scale=float2(1.76111,1.);
    float2 x=(uv-float2(.614,.824))*scale;
    float2 stretch=float2(2.481,4.893);
    float3 at=float3(stretch*x-float2(.531,-1.644)*t,t*1.092);
    float4 a=billows(flow,at);
    float4 b=field(flow,at*4.61+1.761*a.zxy);
    float4 dust=field(flow,at*13.93+b.zxy*1.371);
    float shift=.321*(a.g-.49)+.14*(b.b-.56)+.051*(dust.r-.47);
    float age=clamp(t,0.,1.71);
    float spread=smoothstep(-.043,.002,t)*exp2(-age*1.173);
    float side=.547+.067*age;
    float2 w=(x+float2(-.036*age,.216*age))*float2(.631,1.641);
    float band=abs(length(w)-.31*age);
    float ground=1.-smoothstep(.001,.216,band+shift);
    float heel=length((uv-toe)*scale*float2(.796,1.831));
    float land=(1.-smoothstep(.036,.247,heel+shift))*envelope(f,1685.,6.21);
    float cloud=ground*spread*(1.-smoothstep(side,.91,abs(x.x)));
    float3 gray=mix(float3(.113,.099,.126),float3(.447,.429,.464),a.g+.212*dust.z);
    c=mix(c,gray,clamp(cloud*(.506+.264*b.r),0.,.987));
    c=mix(c,float3(.654,.843,.941),.661*land);
    float l=length(centre+float2(.04,.017));
    c+=float3(.179,.064,.012)*smoothstep(1729.,1749.,f)*exp2(-4.193*l*l);
    float trail=smoothstep(1660.,1688.,f)*(1.-smoothstep(1722.,1746.,f));
    float2 bank=uv-float2(.383,.818);
    float spray=1.-smoothstep(.012,.249,abs(bank.y-.046*sin(19.886*bank.x)+.529*shift)+.286*abs(bank.x));
    c=mix(c,float3(.457,.716,.846),trail*spray*.255);
    return c;
}
