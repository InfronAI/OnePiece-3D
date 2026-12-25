// Bright launch light falls off in the material pass as the shoulder
// rotates past the molten wrist. Frost stays in the carving coordinates.
float4 liftFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float3 n=pt.facet.xyz*(pt.drawing.z<0.?-1.:1.);
    float f=pt.facet.w;
    float3 p=pt.impulse.xyz;
    float warm=1.-smoothstep(204.,226.,f);
    float edge=1.-smoothstep(.039,.217,abs(pt.drawing.z));
    float lit=dot(n,normalize(float3(-.363,.521,.717)));
    if(kind==124||kind==125){
        bool red=kind==125;
        float light=.526+.268*step(-.096,lit)+.241*step(.438,lit);
        float3 c=p*light;
        if(mat==14||mat==16)c=p*.937;
        else{
            if(mat==11)c=mix(c,p,.69);
            if(mat==4||mat==3||mat==1)c+=float3(.129,.173,.214)*step(.193,lit);
            c+=float3(.062,.171,.306)*(1.-light)*.72;
            float side=dot(n,normalize(float3(red?-.483:.618,.31,-.691)));
            c+=float3(.446,.113,.048)*smoothstep(.09,.781,side)*(.731*warm+.269);
            c+=float3(.346,.783,.956)*step(.711,side)*(1.-warm)*.46;
            c*=1.-.647*edge;
        }
        c+=float3(.146,.036,.007)*warm;
        if(!red)c+=float3(.062,.119,.137)*smoothstep(241.,281.,f);
        return float4(c,red?.653:.482);
    }
    if(kind==126){
        // Coordinates follow the wrist. The molten layer scrolls under
        // slower plates of crust, from the cuff towards the knuckles.
        float t=(f-201.)/60.;
        float3 q=p*float3(1.743,.871,1.931)+float3(7.546,2.711*t,1.269);
        float4 flowA=billows(flow,q);
        float4 glass=field(flow,2.486*q+2.613*flowA.wyz);
        float4 fine=field(flow,7.961*q+1.331*glass.yxz);
        float edgeHeat=abs(flowA.g+.233*glass.b+.106*fine.g-.653);
        float ribbon=1.-smoothstep(.018,.071,edgeHeat);
        float core=.337+.264*dot(n,normalize(float3(-.543,-.486,.631)));
        core+=1.13*(flowA.y-.487)+.361*(glass.w-.49)+.187*(flowA.r-.49);
        core+=ribbon*.201-.133*edge-.119*smoothstep(218.,239.,f);
        float3 shade=burn(core);
        float3 crust=mix(float3(.047,.029,.069),float3(.489,.034,.069),smoothstep(.089,.331,core));
        float3 c=mix(crust,shade,smoothstep(.211,.398,core));
        if(mat==14)c=float3(.161,.018,.046);
        if(mat==3)c=float3(1.,.634,.069);
        if(mat==9)c=burn(.436+.461*flowA.z);
        float tip=1.-smoothstep(.078,.26,abs(pt.drawing.z));
        c*=1.-.347*tip;
        c+=float3(.189,.026,.006)*ribbon;
        return float4(c,.841);
    }
    if(kind==128){
        if(mat==9)return float4(burn(.373+.197*lit+.061*sin(p.x*17.)),1.);
        float3 colour=mix(float3(.062,.41,.798),float3(.719,.931,.997),.643+.42*lit);
        colour+=float3(.327,.264,.143)*edge;
        return float4(colour,1.);
    }
    float4 layer=billows(flow,p*float3(.743,.441,.926));
    float4 fleck=field(flow,p*float3(1.731,.994,2.617)+.647*layer.zyx);
    float4 spots=field(flow,p*6.871+.813*fleck.zyx);
    float u=fract(p.y*.264+p.x*.229-p.z*.178+.223*layer.y+.149*fleck.g+.017*spots.x);
    float cut=1.-smoothstep(.002,.013,min(u,1.-u));
    float key=.316+.323*lit+.089*step(.53,lit)+.361*(layer.y-.47)+.186*(fleck.y-.48);
    key+=.071*step(.418,fleck.w)-.223*step(.781,abs(n.x));
    float3 c=mix(float3(.044,.213,.409),float3(.543,.782,.913),saturate(key));
    float split=smoothstep(.4,.587,.41*layer.g+.43*fleck.r+.26*spots.g);
    c+=float3(.121,.227,.166)*(split*.476+cut*1.53);
    c+=float3(.036,.101,.086)*step(.91,lit);
    c*=1.-.149*edge;
    if(mat==19&&p.y<.034){
        float2 sole=p.xz-float2(.659,1.263);
        float2 reach=sole-float2(.837,.524);
        float shadow=exp2(-4.194*dot(sole,sole))+.43*exp2(-55.9*dot(reach,reach));
        c*=1.-.483*shadow*(1.-smoothstep(214.,225.,f));
    }
    float radial=length((p-float3(-1.34,2.142,1.131))*float3(.279,.228,.146));
    float crust=1.-smoothstep(.347,1.44,radial+.128*(layer.y-.5));
    float3 molten=mix(float3(.797,.157,.081),float3(1.,.776,.417),saturate(.371+.249*lit+.648*layer.g-.27*split));
    c=mix(c,molten,crust*warm*(.51+.46*smoothstep(.24,.59,layer.r)));
    c+=float3(.214,.077,.046)*warm;
    c=mix(c,float3(.376,.742,.967),.146*smoothstep(245.,273.,f));
    return float4(c,1.);
}

float3 fromBelow(Image tint,Image plate,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-200.)/60.;
    float radius=q.clock.y,air=q.clock.z,cool=q.clock.w;
    float2 scale=float2(1.76111,1.);
    float2 pos=(uv-.5)*scale;
    float push=smoothstep(238.,252.,f);
    float trail=smoothstep(255.,263.,q.wind.w);
    float3 drift=float3(-.273*t+.572*push,.381*t-1.53*air-.646*push-.539*trail,.126*t);
    float4 cloud=billows(flow,float3(pos*float2(3.24,5.71),.619)+drift);
    float4 wind=field(flow,float3(pos*float2(9.13,16.13),.512)+3.063*drift+1.478*cloud.xyw);
    float4 grain=field(flow,float3(pos*31.861,.604*t)+1.347*wind.yxw);
    float mist=.649*cloud.g+.237*wind.y+.148*grain.b;
    float3 sky=mix(float3(.091,.141,.207),float3(.276,.404,.571),smoothstep(.216,.803,mist));
    sky+=float3(.062,.119,.151)*uv.y;
    sky+=.061*(readCel(tint,float2(.537,.027),5.81)-.513);
    float4 layer=plate.read(id);
    float ice=1.-smoothstep(.017,.041,abs(layer.a-.482));
    float hot=1.-smoothstep(.017,.041,abs(layer.a-.653));
    float lava=1.-smoothstep(.017,.041,abs(layer.a-.841));
    float3 c=layer.rgb+(1.-layer.a)*(1.-hot-ice-lava)*sky;
    float2 rel=(uv-q.beak.xy)*scale;
    float2 shaft=(q.hand.xy-q.beak.xy)*scale;
    float v=saturate(dot(rel,shaft)/max(.0001,dot(shaft,shaft)));
    float d=length(rel-shaft*v)/max(.017,q.beak.z*radius);
    float4 glow=billows(flow,float3(pos*float2(3.713,2.941),1.514)+float3(.367*t,2.349*t,0.));
    float4 puff=field(flow,float3(pos*float2(13.221,8.814),t)+1.21*glow.zyx);
    float vol=.781*glow.g+.391*puff.z+.247*(grain.y-.493);
    float heat=1.-smoothstep(220.,251.,f);
    float halo=exp2(-.971*d*d)*heat;
    float fall=1.-smoothstep(.421,1.921,d+vol-.627);
    c+=float3(.468,.141,.029)*(halo*.258+.423*fall*heat)*(1.-.947*lava);
    float2 cold=(uv-q.centre.xy)*scale;
    float aura=exp2(-7.627*dot(cold,cold));
    float orange=smoothstep(211.,224.,f)*(1.-smoothstep(234.,246.,f));
    float splash=smoothstep(.297,.72,vol+.1*(mist-.5));
    c+=float3(.176,.04,.022)*orange*(.321+.679*splash)*(1.-.77*ice);
    c+=float3(.136,.012,.012)*(1.-cool)*(.21+.389*aura+.719*vol);
    c*=.943+.057*smoothstep(212.,237.,f);
    float steam=smoothstep(.47,.872,vol)*(1.-smoothstep(205.,225.,f));
    c=mix(c,float3(.979,.666,.493),steam*.314*(1.-.716*(ice+hot)));
    float lifted=air*smoothstep(.311,.82,uv.y)*smoothstep(.459,.773,mist);
    c+=float3(.073,.091,.129)*lifted*(1.-.847*hot);
    c+=float3(.114,.143,.197)*smoothstep(217.,246.,f)*aura*(1.-.863*ice);
    // A strip of reflected skylight on the mantle separates the
    // turning silhouette from the glass splinters after the zoom.
    float far=smoothstep(225.,254.,f);
    float rim=0.;
    if(far>.003&&aura>.27){
        uint2 size=uint2(plate.get_width(),plate.get_height());
        for(int i=0;i<4;i++){
            int2 offset=i==0?int2(3,0):i==1?int2(0,3):i==2?int2(-3,0):int2(0,-3);
            float a=plate.read(uint2(clamp(int2(id)+offset,int2(0),int2(size)-1))).a;
            rim=max(rim,1.-smoothstep(.021,.066,abs(a-.482)));
        }
        c*=1.-.42*far*rim*(1.-ice);
        c+=float3(.138,.169,.183)*ice*far*smoothstep(.426,.85,luma(layer.rgb));
    }
    float back=smoothstep(258.,285.,f)*exp2(-4.15*dot(uv-float2(.76,.942),uv-float2(.76,.942)));
    c+=float3(.213,.104,.079)*back*(.537+.743*mist);
    // Vapour rolls up through the foreground on the reverse cut.
    float wipe=smoothstep(288.52,292.24,q.wind.w);
    float front=uv.x-.19*(uv.y-.41)+.379*(mist-.513)+.197*(puff.y-.51);
    c=mix(c,float3(.271,.598,.914)*(.527+.451*mist),smoothstep(.059,.787,front)*wipe*.839);
    return c;
}
