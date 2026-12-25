// Backlight the fingers against the pressure at the wrist. Steam
// follows the contact instead of staying at the centre of the image.
float3 gripView(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x, t=(f-1488.)/60.;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float2 wrist=(uv-q.hand.xy)*scale;
    float2 flame=(uv-q.beak.xy)*scale;
    float2 face=(uv-q.centre.xy)*scale;
    float2 eye=(uv-q.wind.xy)*scale;
    float hit=smoothstep(1495.,1499.,f);
    float snap=envelope(f,1497.,2.61);
    float chill=smoothstep(1512.,1521.,f);
    float orbit=smoothstep(1487.,1507.,f);
    float3 skypos=float3(2.78*p.x-.76*orbit,5.323*p.y+.419*orbit,t*.261);
    float4 cloud=billows(flow,skypos);
    float4 flakes=field(flow,skypos*4.173+.791*cloud.zyw);
    float4 tone=field(flow,skypos*14.43+1.16*flakes.xzy);
    float depth=.67*cloud.x+.213*flakes.z+.154*tone.g;
    float3 sky=mix(float3(.074,.078,.161),float3(.371,.517,.694),smoothstep(.277,.821,depth));
    float rim=smoothstep(.541,.817,depth+.097*tone.y);
    sky+=float3(.081,.114,.119)*rim;
    sky+=.053*(readCel(tint,float2(.071,.129)+.044*tone.xy,2.46)-.354);
    float4 obj=surface.read(id);
    float3 c=(1.-obj.a)*sky+obj.rgb;
    float lit=1.-smoothstep(.041,.211,abs(c.r-c.b));
    c*=float3(.779,.627,.611);
    c+=float3(.074,.016,.011)*lit;
    float heat=exp2(-9.361*dot(flame,flame));
    float glare=exp2(-22.19*dot(wrist,wrist));
    float centre=exp2(-3.64*dot(wrist,wrist));
    float band=1.-smoothstep(.03,.17,abs(wrist.x+.161*wrist.y+.311*(depth-.51)));
    float3 wind=float3(wrist*float2(4.819,3.27)+float2(.71*t,3.579*t),t*1.491);
    float4 gas=billows(flow,wind);
    float4 curls=field(flow,wind*3.83+gas.yzx*1.441);
    float4 wisps=field(flow,wind*12.47+1.719*curls.zyx);
    float flux=.631*gas.w+.281*curls.r+.149*wisps.z;
    float bubble=length(wrist)+.436*(flux-.518);
    float wave=1.-smoothstep(.031,.146,abs(bubble-.27*hit));
    float mist=smoothstep(.417,.687,flux);
    float3 cold=mix(float3(.349,.641,.853),float3(.973,.953,.899),smoothstep(.347,.631,flux));
    float plume=mist*(.511*band+.571*wave+.23*centre)*hit;
    float vis=smoothstep(.033,.191,min(length(eye),length(face)));
    float rise=1.-smoothstep(-.127,.253,wrist.y);
    c=mix(c,cold,plume*rise*vis*.647);
    c*=1.-.107*(1.-centre);
    c+=float3(.254,.026,.007)*heat;
    c+=float3(.129,.031,.026)*(1.-chill)*centre;
    c+=float3(.213,.061,.017)*exp2(-4.61*dot(eye,eye));
    c+=float3(.033,.034,.063)*exp2(-3.87*dot(face,face));
    c+=float3(.47,.151,.059)*snap*glare;
    c+=float3(.131,.181,.219)*(wave*.351+glare*.419)*hit;
    c+=float3(.024,.033,.069)*chill;
    float press=smoothstep(1493.,1502.,f)*(1.-smoothstep(1506.,1514.,f));
    float frost=1.-smoothstep(.018,.178,abs(wrist.x+.237*wrist.y+.312*(flux-.523)));
    c+=(c-.4)*(.237*press+.153*chill);
    float shade=smoothstep(-.411,.325,p.x);
    c+=float3(.007,.041,.067)*press;
    c+=float3(.033,.041,.079)*envelope(f,1515.,4.617);
    float drag=envelope(f,1507.,3.616);
    if(drag>.007){
        float3 sum=0.;
        for(int i=-6;i<=6;i++){
            float4 b=surface.sample(linearSampler,uv+float2(.001831,-.000811)*float(i)*drag);
            sum+=b.rgb+sky*(1.-b.a);
        }
        float soft=smoothstep(.127,.551,length(wrist));
        c=mix(c,sum/13.*float3(.93,.79,.72),drag*soft*.334);
    }
    c+=float3(.104,.173,.196)*press*frost*vis*rise;
    c+=float3(.123,.136,.197)*frost*.57*shade*chill;
    float release=envelope(f,1495.,1.269);
    c+=float3(.357,.237,.169)*release*exp2(-13.713*dot(wrist,wrist));
    return c;
}
