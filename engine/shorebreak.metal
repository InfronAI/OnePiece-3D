// Foam rides the displaced crests. Contacts with the water plane throw
// a longer, rougher reflection parallel to the viewing direction.
float4 surfFace(RimePoint pt,Flow flow){
    int kind=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float f=pt.facet.w,t=(f-940.)/60.;
    float3 p=pt.impulse.xyz-float3(-13.73,0.,23.71);
    float3 n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float sun=dot(n,normalize(float3(-.313,.72,.63)));
    float rim=1.-smoothstep(.051,.367,abs(pt.drawing.z));
    if(kind==52){
        float l=step(.3,sun);
        float3 c=mix(float3(.029,.238,.437),float3(.281,.634,.811),rim*.61+.31*l);
        c+=float3(.11,.24,.277)*step(.827,sun);
        return float4(c,.731);
    }
    if(kind==53){
        float4 b=field(flow,p*6.173);
        float l=.411+.387*sun+.27*(b.w-.51);
        float3 c=mix(float3(.011,.387,.846),float3(.527,.929,1.),saturate(l));
        c+=float3(.373,.271,.213)*(step(.728,l)+.517*rim);
        return float4(c,.873);
    }
    if(kind==51){
        float3 w=p*float3(2.137,.941,2.33)+float3(-.111,-4.613,.313)*t;
        float4 b=billows(flow,w);
        float4 d=field(flow,4.11*w+.718*b.xyz);
        float4 h=field(flow,9.87*w+1.061*d.zxy);
        float crack=1.-smoothstep(.012,.045,abs(.571*b.z+.291*d.r+.178*h.x-.563));
        float roll=1.-smoothstep(.023,1.483,p.y);
        float energy=.204+.261*sun+1.129*(b.w-.513)+.531*(d.r-.5)+.149*(h.g-.49);
        energy+=.357*roll+.097*crack-.214*rim;
        energy-=.121*smoothstep(.717,1.97,p.y);
        energy+=.119*step(.673,d.y+.127*b.z)*roll;
        if(mat==17||mat==9)energy+=.081;
        float3 c=burn(energy);
        c+=float3(.127,.036,.021)*smoothstep(.27,.717,energy);
        c*=1.-float3(.247,.427,.017)*rim;
        if(mat==14)c=float3(.217,.016,.053);
        if(mat==3)c=float3(1.,.829,.071);
        return float4(c,.589);
    }
    if(mat==21||kind==50){
        float4 snow=field(flow,p*7.417+float3(-.44,.17,-5.417)*t);
        float s=.397+.171*sun+.741*(snow.x-.417)+.076*rim;
        float3 c=mix(float3(.116,.361,.616),float3(.86,.98,1.),saturate(s));
        if(kind==50)c+=float3(.061,.064,.084);
        return float4(c,.417);
    }
    if(mat==20){
        float3 w=p*float3(2.17,.687,.817)+float3(.416,-1.373,-.254)*t;
        float4 b=billows(flow,w);
        float4 d=field(flow,w*4.317+.917*b.yzw);
        float4 h=field(flow,12.637*w+.673*d.zxy);
        float slide=fract(.683*p.x-.081*p.y+.239*(b.y-.47)+.083*d.x+.027*h.r+.146*t);
        float white=1.-smoothstep(.004,.026,abs(slide-.58));
        float noise=.617*b.w+.203*d.x+.176*h.z;
        float wisp=step(.587,noise+.099*rim);
        float l=.387+.641*(noise-.41)+.14*sun+.17*rim;
        float3 c=mix(float3(.029,.109,.278),float3(.277,.553,.777),saturate(l));
        c+=float3(.29,.327,.291)*white*smoothstep(.277,.483,noise);
        c+=float3(.134,.193,.209)*wisp;
        return float4(c,.291);
    }
    float3 w=p*float3(1.447,1.537,3.047)+float3(.911,0.,-2.171)*t;
    float4 b=billows(flow,w);
    float4 d=field(flow,w*3.719+.864*b.yzw);
    float4 h=field(flow,w*9.72+.736*d.zxy);
    float m=.684*b.z+.297*d.y+.109*h.r;
    float ridge=1.-smoothstep(.004,.033,abs(.711*b.x+.21*d.z+.117*h.y-.539));
    float l=saturate(.45+1.47*(m-.57)+.21*sun+.247*p.y);
    float3 c=mix(float3(.027,.219,.477),float3(.321,.674,.898),l);
    c+=float3(.107,.193,.194)*ridge*smoothstep(.412,.654,m);
    c+=float3(.062,.097,.129)*step(.589,m+.081*sun);
    c=mix(c,float3(.061,.239,.431),smoothstep(-.51,.371,-n.y)*.461);
    float2 g=p.xz;
    for(int i=0;i<4;i++){
        float age=f-(i==0?955.:i==1?978.:i==2?985.:993.);
        if(age< -13.||age>16.)continue;
        float2 site=i==0?float2(.703,1.13):i==1?float2(-.437,.031):i==2?float2(-1.96,.527):float2(1.326,.447);
        float2 offset=g-site;
        float r=length(offset*float2(.673,.381));
        float alpha=smoothstep(-13.,-4.,age)*(1.-smoothstep(8.,16.,age));
        float disk=1.-smoothstep(.397,1.314,r+.336*(m-.54));
        float ring=1.-smoothstep(.017,.153,abs(length(offset)-.247*age+.291*(m-.517)));
        c=mix(c,float3(.973,.214+.286*m,.143),alpha*disk);
        c+=float3(.293,.094,.043)*alpha*disk*ridge;
        c+=float3(.546,.476,.311)*ring*alpha;
    }
    return float4(c,.146);
}

float3 floodFront(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x,t=(f-940.)/60.,age=q.clock.z;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    constexpr sampler refractSampler(filter::linear,address::clamp_to_edge);
    float4 obj=surface.read(id);
    if(f<950.&&f>942.){
        float k=envelope(f,945.4,4.4)*.0061;
        float4 blur=surface.sample(refractSampler,uv+float2(k,k*.57))+
                    surface.sample(refractSampler,uv-float2(k,k*.571));
        obj.rgb=mix(obj.rgb,.5*blur.rgb,.443);
    }
    float3 c=obj.rgb;
    float3 w=float3(p*float2(2.973,4.731)+float2(-.34,.556)*t,.217*t);
    float4 b=billows(flow,w);
    float4 d=field(flow,4.259*w+.917*b.xyz);
    float4 h=field(flow,12.738*w+1.311*d.yzw);
    float density=.627*b.y+.297*d.r+.116*h.b;
    float body=smoothstep(.922,.982,obj.a);
    if(f<1028.){
        float water=1.-smoothstep(.012,.087,abs(obj.a-.146));
        float crest=1.-smoothstep(.011,.093,abs(obj.a-.291));
        float foam=1.-smoothstep(.017,.103,abs(obj.a-.417));
        float lava=1.-smoothstep(.013,.091,abs(obj.a-.589));
        float l=saturate(.357+.319*uv.y+1.177*(density-.539));
        float3 sky=mix(float3(.057,.124,.239),float3(.426,.551,.757),l);
        sky+=float3(.077,.083,.067)*smoothstep(.614,.837,density+.129*h.x);
        c=mix(sky,c,smoothstep(.017,.108,obj.a));
        float2 centre=(uv-q.centre.xy)*scale;
        float2 hit=(uv-q.beak.xy)*scale;
        float2 heat=(uv-q.hand.xy)*scale;
        float flare=smoothstep(-9.,.19,age)*(1.-smoothstep(6.,12.,age));
        float flash=envelope(age,2.7,6.714);
        float2 hot=hit*float2(.817,1.681);
        float halo=exp2(-4.971*dot(hot,hot))*flare;
        float sun=exp2(-1.379*dot(heat,heat))*flare;
        float3 curl=float3(hit*float2(4.17,3.4)+float2(-1.34,7.61)*t,1.17*t);
        float4 cloud=billows(flow,curl);
        float4 small=field(flow,4.731*curl+.731*cloud.zyw);
        float mist=.63*cloud.x+.271*small.g+.156*d.x;
        float glow=0.,spume=0.;
        constexpr sampler sampleTex(filter::linear,address::clamp_to_edge);
        for(int i=0;i<16;i++){
            float phi=2.399963*float(i);
            float2 v=float2(cos(phi),sin(phi))*sqrt(float(i)+.317)*.01113;
            float4 a=surface.sample(sampleTex,uv+v/scale);
            glow+=saturate(1.783*(a.r-a.b)-.079)/16.;
            spume+=saturate(1.-12.*abs(a.a-.417))/16.;
        }
        c*=1.-body*.14;
        c+=float3(.197,.139,.037)*glow;
        c+=float3(.067,.079,.087)*spume;
        c+=float3(.177,.053,.026)*sun;
        c+=float3(.211,.021,.014)*halo;
        float hotFog=flash*.267+.681*smoothstep(.519,.721,mist)*flare;
        float steam=(.581*halo+.192*sun)*smoothstep(-1.,2.,age)*hotFog;
        c=mix(c,float3(1.,.467,.246),steam);
        c+=float3(.216,.277,.211)*foam*halo;
        c+=float3(.121,.094,.027)*lava*flash;
        c+=float3(.071,.107,.116)*(crest+water)*smoothstep(.463,.81,density)*(.44+.57*spume);
        float2 root=(uv-q.centre.xy-float2(0.,.37*q.centre.z))*scale;
        c*=1.-.29*water*exp2(-16.671*dot(root,root));
        float haze=.297*smoothstep(.416,.719,mist)*(.183+foam*.49+spume);
        c=mix(c,float3(.491,.697,.873),haze*(1.-flare));
        float fog=1.-smoothstep(.13,.79,length(heat*float2(.73,.91)));
        float heatwave=flare*(.376+.214*mist);
        float vapor=smoothstep(-1.,5.,age)*(1.-smoothstep(7.,17.,age));
        float soft=mix(.621,.907,smoothstep(.317,.616,mist));
        float cloudBank=smoothstep(.167,.81,mist+.18*sun);
        float lifted=cloudBank*(1.-smoothstep(.37,1.241,length(hit)));
        float3 torch=mix(float3(.957,.156,.087),float3(1.,.614,.217),smoothstep(.33,.72,mist));
        c=mix(c,torch,heatwave*(.091+.313*sun+.173*lifted)*(1.-.617*lava));
        c=mix(c,torch,.299*vapor*lifted*soft);
        c=mix(c,float3(.31,.499,.68),.21*spume*(1.-flash));
        float broad=envelope(f,958.4,11.841);
        c+=float3(.204,.019,.004)*broad*(1.-.562*lava);
        c*=1.-float3(.207,.173,.161)*envelope(f,952.13,7.17);
        float white=flash*(.173+.61*halo)*smoothstep(.357,.723,mist);
        c+=float3(.411,.419,.167)*white;
        float tail=envelope(f,999.71,9.37);
        c=mix(c,float3(.339,.537,.761),tail*(.291*lava+.117*glow));
        c*=1.-float3(.163,.193,.171)*tail;
        c*=1.-.079*smoothstep(1001.,1009.,f);
        float veil=envelope(f,973.61,6.73);
        c*=1.-float3(.317,.101,.033)*veil;
        c+=float3(.001,.061,.111)*veil*(1.-.693*lava);
        c+=float3(.117,.037,.012)*envelope(f,967.6,1.99)*(1.-smoothstep(.09,.63,uv.x));
        c*=1.-float3(.111,.117,.072)*envelope(f,977.16,4.7);
        c+=float3(.084,.167,.162)*envelope(f,1007.31,6.71)*(.827+spume);
        c+=float3(.077,.077,.183)*envelope(f,1018.13,1.48)*smoothstep(.36,.821,density);
        c+=float3(.066,.123,.143)*envelope(f,1026.83,1.891)*smoothstep(.113,.716,density);
        float zoom=smoothstep(1011.,1032.,f);
        float lip=uv.y-(1.414-zoom*1.766+.381*(density-.49)+.091*sin(2.617*p.x+t*4.97));
        float blend=smoothstep(-.197,.091,lip);
        c=mix(c,float3(.037,.166,.346)+float3(.123,.196,.246)*density,blend);
        c+=float3(.327,.373,.49)*exp2(-77.*lip*lip)*smoothstep(.26,.71,density);
        if(f<1028.)return c+.051*(readCel(tint,float2(.137,.176)+.081*b.xy,2.41)-float3(.244,.387,.431));
    }
    float4 deep=billows(flow,float3(p*float2(3.17,.617)+float2(-.173,-.761)*t,1.73));
    float ray=.747*deep.x+.253*b.w;
    float shaft=smoothstep(.549,.776,ray)*smoothstep(.177,1.34,.931-uv.y);
    float3 waterBlue=mix(float3(.007,.121,.325),float3(.121,.4,.681),
                         saturate(.219+.491*(1.-uv.y)+.761*(density-.53)+.289*shaft));
    float3 lit=c*float3(.441,.674,.816)+float3(.009,.091,.173);
    float glass=1.-smoothstep(.013,.087,abs(obj.a-.731));
    float ice=1.-smoothstep(.014,.091,abs(obj.a-.873));
    float clear=smoothstep(1028.5,1030.,f);
    c=mix(waterBlue,lit,clear*body);
    c=mix(c,obj.rgb,ice+.711*glass);
    float2 a=(uv-q.hand.xy)*scale;
    float reach=smoothstep(1041.,1057.,f);
    float aim=smoothstep(1050.,1066.,f);
    float r=length(a);
    float core=exp2(-31.46*dot(a,a));
    float streak=a.y+.427*a.x;
    float band=exp2(-47.*streak*streak)*(1.-smoothstep(.171,1.42,length(a)*.78));
    float edge=1.-smoothstep(.024,.191,abs(streak+.167*(density-.56)));
    float fog=smoothstep(.361,.703,density+.071*shaft);
    c+=float3(.127,.241,.286)*shaft*(.273+.227*reach);
    c+=float3(.261,.416,.533)*core*reach;
    c+=float3(.133,.241,.267)*aim*band*(.611+.672*fog);
    c+=float3(.132,.237,.287)*edge*aim*fog*smoothstep(-.74,-.16,a.x);
    float4 lift=billows(flow,float3(p.x*3.147,p.y*4.11+t*2.71,t*7.137));
    float fogLight=reach*smoothstep(.313,.713,.613*lift.x+.349*d.z+.207*shaft);
    c=mix(c,waterBlue,.136*(1.-smoothstep(1031.,1042.,f)));
    float roll=envelope(f,1057.61,2.063);
    float3 haze=float3(.204,.264,.293)*(.337+fog)*exp2(-4.176*dot(a,a));
    c+=haze*(roll+.723*envelope(f,1052.4,1.69));
    c+=float3(.147,.221,.307)*envelope(f,1030.06,1.48)*smoothstep(.39,.763,density);
    c+=float3(.034,.094,.119)*fogLight;
    c+=float3(.037,.063,.071)*reach*shaft;
    float caustic=1.-smoothstep(.031,.197,abs(.47*lift.r+.394*b.z+.136*h.x-.437));
    c+=float3(.079,.147,.173)*caustic*reach*pow(max(0.,1.-uv.y),1.73);
    return c+.029*(readCel(tint,float2(.137,.176)+.061*b.xy,2.41)-float3(.244,.387,.431));
}
