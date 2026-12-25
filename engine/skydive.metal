// The underlayer is the empty channel from the roar take, at a different
// focal length. The near water uses the very same surface as the cut in.
float4 diveFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5);
    if(kind==91||kind==92){
        float3 p=pt.impulse.xyz;
        if(p.y<-.01)discard_fragment();
        float cold=kind==91?1.:0.;
        float3 place=p*float3(.773,.338,.419);
        float4 rock=billows(flow,place);
        float4 groove=field(flow,4.821*place+rock.yzx);
        float4 chips=field(flow,14.43*place+groove.gbr);
        float tone=.639*rock.r+.247*groove.w+.133*chips.z;
        float n=dot(pt.facet.xyz,normalize(float3(-.317,.813,.443)));
        float d=saturate(.41+.31*n+.633*(tone-.39));
        float3 c=mix(float3(.031,.037,.071),float3(.231,.187,.239),d);
        float vein=1.-smoothstep(.003,.021,abs(tone-.671));
        c+=float3(.481,.049,.031)*vein*smoothstep(.41,1.34,p.y);
        if(cold>.5){
            c=mix(float3(.016,.119,.241),float3(.231,.541,.791),d);
            c+=float3(.179,.154,.197)*vein;
            if(pt.drawing.x>18.5)c+=.133;
        }
        c+=float3(.021,.067,.147)*(1.-smoothstep(.09,.281,abs(pt.drawing.z)));
        c=mix(c,float3(.143,.226,.338),smoothstep(12.,42.,-p.z)*.49);
        return float4(c,1.);
    }
    float4 c=skimmingFace(pt,flow);
    if(kind==88){
        float distance=smoothstep(2.,23.46,pt.clip.w>0.?1./pt.clip.w:80.);
        float low=smoothstep(3550.,3582.,pt.facet.w);
        float3 sea=mix(c.rgb*float3(.741,.763,.817),float3(.076,.233,.464),.297);
        c.rgb=mix(sea,c.rgb,.73*low);
        c.a=.391+.157*distance;
    }else c.a=.885;
    return c;
}
float3 downToSea(Image plate,Image last,Image layer,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-3582.)/60.;
    float2 scale=float2(1.76111,1.),p=(uv-.5)*scale;
    float u=q.clock.w;
    float cs=cos(q.clock.z),sn=sin(q.clock.z);
    float2 ray=float2(p.x*cs+p.y*sn,p.y*cs-p.x*sn);
    float2 eye=ray/scale;
    float2 shift=float2(.491,.391)+float2(.042,.063)*u+float2(.011,.139)*smoothstep(3567.,3582.,f);
    float2 samplePos=eye*float2(.924-.411*u,.849-.314*u)+shift;
    float3 sky=readCel(plate,saturate(samplePos),.48);
    float3 airPos=float3(ray*float2(3.536,6.437)+float2(.627*t,-.228*t),.737*t);
    float4 cloud=billows(flow,airPos);
    float4 detail=field(flow,airPos*3.766+1.318*cloud.yxz);
    float a=.623*cloud.z+.177*cloud.g+.211*detail.x;
    float3 grey=mix(float3(.092,.181,.29),float3(.372,.519,.686),smoothstep(.239,.838,a));
    float fall=smoothstep(3565.,3582.,f);
    sky=mix(sky*float3(.918,1.015,.992),grey,.443+.542*fall);
    float2 hot=(uv-q.hand.xy)*scale;
    float2 cold=(uv-q.beak.xy)*scale;
    float3 plume=float3(hot*float2(5.174,4.903)+float2(-t*2.413,t*1.911),.761*t);
    float4 ash=billows(flow,plume);
    float4 smoke=field(flow,plume*3.643+1.934*ash.zwy);
    float2 shape=hot-float2(.319,-.137)+.19*(ash.rg-.51)+.061*(smoke.zw-.46);
    float smokeShape=1.-smoothstep(.06,.209,length(shape*float2(1.943,.627)));
    float soot=smoothstep(.161,.639,ash.w*.661+.372*smoke.z);
    sky=mix(sky,float3(.059,.032,.073)+.197*smoke.b,smokeShape*soot*.87);
    float glow=smoothstep(.431,.783,.68*ash.y+.392*smoke.x);
    float heat=exp2(-43.78*dot(hot-float2(.119,-.021),hot-float2(.119,-.021)));
    sky+=glow*heat*float3(.711,.021,.013);
    float4 value=layer.read(id);
    float onSea=1.-smoothstep(.089,.182,abs(value.a-.469));
    float feathers=1.-smoothstep(.042,.141,abs(value.a-.713));
    float3 colour=value.rgb;
    colour*=1.-feathers*float3(.16,.089,.046)*(1.-fall);
    float2 offset=cold+float2(.089,.09);
    float rim=exp2(-11.17*dot(offset,offset));
    float sea=smoothstep(.589,.913,uv.y+.13*(cloud.g-.41));
    float3 c=mix(sky,colour,smoothstep(.029,.311,value.a)*(1.-onSea*(1.-sea)*(.713-.48*fall)));
    float blur=.579*envelope(f,3564.31,.61)+.396*envelope(f,3568.48,.75)
               +.472*envelope(f,3573.74,.83)+.919*envelope(f,3579.39,2.17);
    if(blur>.017){
        float2 span=.096*blur*float2(-.291,1.);
        float4 sum=0.;
        for(int j=-7;j<=7;j++)sum+=layer.sample(linearSampler,uv+float(j)*span/7.);
        sum/=15.;
        float3 light=sum.rgb+sky*(1.-smoothstep(.017,.921,sum.a));
        light+=float3(-.061,.016,.094)*rim;
        c=mix(c,light,blur*(.371+.617*rim));
    }
    c+=float3(.017,.097,.157)*rim;
    c+=float3(.217,.021,.009)*heat;
    float spray=smoothstep(.431,.761,.529*cloud.y+.381*detail.x+.117*detail.w);
    c=mix(c,float3(.578,.777,.921),.11*spray*smoothstep(.359,.798,uv.y));
    c*=1.-.136*dot(p,p);
    if(q.clock.y==3515.){
        float3 head=readCel(last,float2(.482,.499)+(uv-.5)*float2(.861,.87),1.49);
        head=mix(head,float3(.681,.017,.011),.311*smoothstep(.106,.691,head.r-head.b));
        c=mix(c,head*float3(1.,.73,.81),.457);
    }
    return c;
}
