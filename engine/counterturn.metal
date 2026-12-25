// The tangent cracks follow the rocks, including the half that pitches
// away from the leading boot. Its material cools away from the edge.
float4 turnShelf(RimePoint pt,Flow flow){
    float3 p=pt.impulse.xyz;
    float3 n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float f=pt.facet.w;
    float seam=.283+.176*sin(p.z*2.71)+.094*cos(p.z*6.43)+.064*p.z;
    float edge=abs(p.x-seam);
    bool underside=int(pt.drawing.x+.5)==18;
    float3 m=p*float3(.619,1.912,.751);
    float4 rock=billows(flow,m);
    float4 inclusions=field(flow,m*6.194+.93*rock.bga);
    float4 grain=field(flow,m*14.966+.887*inclusions.bra);
    float wave=.224*rock.x+.106*inclusions.y+.047*grain.z;
    float cut=abs(fract(p.z*.534+.161*p.x+wave)-.5);
    float ice=1.-smoothstep(.002,.023,cut);
    float plane=dot(n,normalize(float3(-.452,.893,.43)));
    float val=.237+.35*plane+.672*(rock.z-.49)+.299*(inclusions.r-.44)+.091*grain.g;
    float3 c=mix(float3(.116,.389,.693),float3(.477,.875,.997),saturate(val));
    c+=ice*float3(.159,.182,.193);
    float milky=smoothstep(.32,.58,.69*rock.g+.387*inclusions.b+.051*grain.r-.118);
    c+=float3(.159,.197,.163)*milky;
    float2 heel=p.xz-float2(-.773,.163);
    float2 toe=p.xz-float2(.812,-.093);
    float dark=exp2(-1.87*dot(heel,heel));
    dark+=exp2(-2.14*dot(toe,toe))*(1.-smoothstep(1537.,1544.,f));
    c*=1.-.292*dark;
    if(underside)c*=float3(.47,.626,.797);
    c*=1.-.42*smoothstep(1532.,1547.,f);
    c+=float3(.147,.184,.191)*exp2(-edge*18.)*(.29+envelope(f,1537.,3.14));
    return float4(c,1.);
}

// Move the incoming ray and the shell normal back into world space.
// This keeps reflections on the outside and the prisoner behind the ice.
float3 turnWorld(float3 d,float4 camera){
    float a=camera.x,e=camera.y,b=camera.z;
    float3 r=float3(cos(a),0.,-sin(a));
    float3 u=float3(-sin(a)*sin(e),cos(e),-cos(a)*sin(e));
    float3 front=-cross(r,u);
    return r*(d.x*cos(b)+d.y*sin(b))+u*(d.y*cos(b)-d.x*sin(b))+front*d.z;
}
float2 fissures(float3 p){
    // Spherical Voronoi diagram. Its two closest sites define a seam,
    // without pole distortion or a texture join on the back of the ball.
    float best=-2.,second=-2.,plate=0.;
    for(int i=0;i<23;i++){
        float h=(float(i)+.5)*(2./23.)-1.;
        float a=float(i)*2.3999632;
        float rho=sqrt(1.-h*h);
        float3 n=float3(rho*cos(a),h,rho*sin(a));
        float v=dot(n,p)+.026*sin(a*5.49);
        if(v>best){second=best;best=v;plate=.5+.5*sin(a*3.164);}
        else second=max(second,v);
    }
    return float2(best-second,plate);
}

float3 counterturn(Image plate,Image layer,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x;
    float clock=mix(f,q.clock.y,.191);
    float t=(clock-1522.)/60.;
    float bind=q.clock.z;
    float radius=q.clock.w;
    float focal=q.wind.w;
    float2 scale=float2(1.76111,1.);
    float3 cam=float3((uv-.5)*scale*float2(2.,-2.),focal);
    float3 d=normalize(cam);
    float3 rd=turnWorld(d,q.wind);
    float3 domain=rd*float3(1.857,4.146,1.93)+float3(.426,-.33,.092)*t;
    float4 a=billows(flow,domain);
    float4 b=field(flow,domain*4.37+1.476*a.gbr);
    float4 dust=field(flow,domain*11.09+1.092*b.yzw);
    float4 tufts=field(flow,domain*float3(27.,16.,19.)+.914*dust.bgr);
    float wisp=.613*a.x+.195*b.g+.088*dust.y+.067*tufts.y;
    float3 sky=mix(float3(.046,.098,.201),float3(.347,.489,.634),
                   smoothstep(.247,.641,wisp+.094*rd.y));
    float light=smoothstep(.56,.672,wisp+.174*rd.y);
    float fringe=1.-smoothstep(.002,.031,abs(wisp+.114*rd.y-.628));
    sky+=float3(.087,.134,.197)*light+float3(.046,.063,.074)*fringe;
    sky+=float3(.065,.073,.083)*(1.-smoothstep(-.132,.029,rd.y));
    float3 tint=readCel(plate,float2(.103,.124)+.057*sin(domain.xy+1.51),2.617);
    sky+=.084*(tint-float3(.263,.389,.636));
    float sea=1.-smoothstep(-.376,-.11,rd.y+.063*(b.g-.517));
    float3 water=mix(float3(.033,.064,.111),float3(.127,.214,.356),.63*b.r+.45*dust.z);
    float bank=smoothstep(.443,.693,.537*b.y+.34*dust.z+.065*a.w)*smoothstep(.06,.356,rd.x);
    float sparks=1.-smoothstep(.001,.017,abs(.681*dust.g+.39*b.z-.44));
    water=mix(water,float3(.174,.083,.11)+sparks*float3(.491,.078,.018),.922*bank);
    float3 background=mix(sky,water,sea);
    float hazeLayer=1.-smoothstep(.035,.241,abs(rd.y+.214*(b.y-.511)));
    background+=float3(.102,.153,.202)*hazeLayer*smoothstep(.23,.718,wisp);
    background+=float3(.027,.066,.092)*smoothstep(1596.,1622.,f);
    float4 object=layer.read(id);
    bool dropping=f>=1630.;
    if(dropping){
        float r=smoothstep(1643.,1660.,f);
        float3 wind=float3(1.36,2.41,1.763)*rd+float3(-.111,-.034,.048)*t;
        float4 overcast=billows(flow,wind);
        float4 cloud=field(flow,wind*4.679+1.284*overcast.bgr);
        float4 sleet=field(flow,wind*18.711+.78*cloud.gbr+.91*overcast.xyz);
        float v=.631*overcast.b+.219*cloud.y+.117*sleet.r;
        float folds=smoothstep(.241,.757,v-.067*rd.y);
        background=mix(float3(.086,.171,.279),float3(.231,.339,.517),folds);
        background+=float3(.046,.089,.105)*r*(1.-smoothstep(-.11,.147,rd.y));
        background+=float3(.071,.076,.081)*smoothstep(.547,.643,v+.046*b.x);
        background+=float3(.047,.055,.067)*(1.-smoothstep(.011,.118,abs(v-.491+.071*tufts.r)));
        background+=.092*(tint-float3(.321,.472,.661));
    }
    float opacity=dropping?saturate(object.a*3.):object.a;
    float3 c=background*(1.-opacity)+object.rgb;
    if(f<1588.)c+=float3(.067,.127,.151)*envelope(f,1527.,1.21);
    float2 hand=(uv-q.hand.xy)*scale;
    float2 flame=(uv-q.beak.xy)*scale;
    float2 centre=(uv-q.centre.xy)*scale;
    float raw=length(centre);
    float shiver=envelope(f,1537.,2.68);
    float burst=envelope(f,1527.,2.373);
    float wrap=(1.-smoothstep(1528.,1543.,f));
    float close=smoothstep(1585.9,1592.81,f);
    float2 strike=(uv-float2(.51,.444))*scale;
    float fog=exp2(-4.16*dot(strike,strike));
    float haze=smoothstep(.215,.86,wisp+fog*.218);
    float3 plume=mix(float3(.426,.788,.996),float3(.923,.99,1.),saturate(.516*b.r+.627*dust.b));
    float rim=1.-smoothstep(.046,.236,abs(length(strike)+.226*a.g-.083-(f-1523.)*.094));
    c=mix(c,plume,haze*(wrap*.118+rim*burst*.557+shiver*.089));
    c+=float3(.091,.12,.14)*envelope(f,1527.,.548);
    float cool=smoothstep(1542.,1549.,f);
    c*=1.-float3(.138,.122,.081)*(1.-cool);
    c+=float3(.031,.039,.061)*cool*(1.-smoothstep(1557.,1565.,f));
    float2 mark=(uv-float2(.572,.591))*scale;
    c+=float3(.27,.399,.471)*shiver*exp2(-39.11*dot(mark,mark));
    c+=float3(.413,.097,.026)*(1.-bind)*exp2(-121.*dot(flame,flame));
    c+=float3(.161,.298,.357)*bind*(1.-close)*exp2(-151.*dot(hand,hand));
    float dusk=smoothstep(1543.,1559.,f)*(1.-smoothstep(1562.,1578.,f));
    c*=1.-float3(.113,.172,.116)*dusk;
    float3 C=float3((q.centre.xy-.5)*scale*float2(2.,-2.),focal)*(q.centre.w/focal);
    float z=dot(d,C);
    float h=z*z-dot(C,C)+radius*radius;
    float rho=raw/(q.centre.z*radius);
    if(f>1554.){
        // Rotating wave of vapour from the palm to the opposing chest.
        float2 axis=(q.centre.xy-q.hand.xy)*scale;
        float ratio=dot(hand,axis)/max(.0001,dot(axis,axis));
        float progress=clamp(ratio,0.,1.);
        float2 delta=hand-axis*progress;
        float3 pos=float3(centre*cos(5.49*t)+float2(-centre.y,centre.x)*sin(5.49*t),.149*t);
        float4 mist=billows(flow,pos*5.417);
        float4 grit=field(flow,pos*23.73+.961*mist.gbr);
        float noise=.381*(mist.g-.513)+.243*(grit.x-.469)+.119*(dust.y-.487);
        float pulse=smoothstep(1555.,1563.,f)*(1.-smoothstep(1567.,1578.,f));
        float path=length(delta)-.132*progress+noise*.847;
        float along=1.-smoothstep(.041,.131,path);
        float3 colour=mix(float3(.394,.724,.947),float3(.941,.991,1.),smoothstep(.193,.682,mist.x));
        c=mix(c,colour,pulse*along*.415);
        float cloud=1.-smoothstep(.18,.793,abs(rho-.872)+noise*2.147);
        float wake=smoothstep(1560.,1574.,f)*(1.-smoothstep(1577.,1588.,f));
        c=mix(c,colour,cloud*wake*.319);
        c+=float3(.063,.073,.064)*wake;
        float turn=smoothstep(1569.,1579.,f)*(1.-smoothstep(1584.,1593.,f));
        float vapour=turn*exp2(-6.77*abs(rho-1.131)+noise);
        c+=float3(.184,.256,.291)*vapour;
        if(h>-.008&&z>0.&&f>=1567.){
            float gap=sqrt(max(.0,h));
            float3 P=d*(z-gap);
            float3 n=normalize(P-C);
            float3 world=turnWorld(n,q.wind);
            float angle=(min(f,1629.)-1567.)*.031;
            if(dropping){
                float age=(f-1629.)/60.;
                angle+=min(.517,age)*2.763+.903*smoothstep(.517,1.612,age);
            }
            float cs=cos(angle),sn=sin(angle);
            float3 coord=float3(cs*world.x-sn*world.y,cs*world.y+sn*world.x,world.z);
            float nd=clamp(-dot(d,n),0.,1.);
            float4 frost=billows(flow,coord*2.652);
            float4 facets=field(flow,coord*8.16+frost.rbg*.989);
            float4 fine=field(flow,coord*27.491+facets.wyz*.917);
            float2 vein=fissures(coord+.059*(facets.bgr-.5)+.023*(fine.xyz-.5));
            float rough=.38*(frost.x-.48)+.241*(facets.g-.534)+.117*(fine.b-.524);
            float ring=1.-smoothstep(.001,.009,vein.x+.0014*(fine.g-.432));
            float shoulder=1.-smoothstep(.003,.037,vein.x);
            float3 normal=normalize(n+.066*(facets.xyz-.561)+.017*(fine.rgb-.523));
            float3 inside=P+refract(d,normal,.764)*gap*.722;
            float2 offset=.5+inside.xy*float2(.5,-.5)*focal/(inside.z*scale);
            float4 behind=layer.sample(linearSampler,mix(uv,offset,.892));
            float mask=dropping?saturate((behind.a-1./3.)*1.5):behind.a;
            float3 dark=behind.rgb/max(.01,mask);
            float3 medium=mix(float3(.049,.318,.601),float3(.42,.831,.972),
                              saturate(.467+.83*rough+.387*vein.y-.161*nd+.271*world.y));
            float fringe=1.-smoothstep(.037,.441,nd);
            medium+=float3(.311,.313,.237)*fringe;
            float3 silhouette=dark*float3(.373,.576,.676)+float3(.027,.112,.198);
            float3 ice=mix(medium,silhouette,saturate(mask*(.923-.441*rough)));
            float3 reflection=reflect(d,normal);
            float soft=.51+.49*dot(reflection,normalize(float3(-.415,.611,-.458)));
            float gloss=smoothstep(.849,.927,soft+.321*rough);
            ice+=float3(.147,.143,.117)*smoothstep(.628,.791,soft+.161*rough);
            ice+=float3(.263,.319,.34)*gloss;
            ice+=float3(.31,.312,.299)*ring+float3(.092,.109,.114)*shoulder;
            if(dropping){
                float settle=smoothstep(1639.,1669.,f);
                float settleLight=smoothstep(1662.,1729.,f);
                float strength=smoothstep(1721.,1749.,f);
                float2 toHand=(uv-q.beak.xy)*scale;
                float hot=exp2(-27.*dot(toHand,toHand));
                float crack=1.-smoothstep(.002,.041,vein.x+.023*rough);
                float magma=saturate(strength*(.61+hot+.481*nd+.54*rough)+.294*strength*crack);
                float3 coals=mix(float3(.823,.067,.011),float3(1.,.762,.091),
                    smoothstep(.139,.947,hot+.394*crack+.271*rough+.407*nd));
                ice=ice*float3(.751,.779,.873)+float3(.017,.037,.066)*settle;
                ice+=float3(.026,.052,.081)*settleLight;
                float angleHeat=dot(n,normalize(float3(-.803,.047,-.831)));
                float maskHeat=smoothstep(-.41,.714,angleHeat+rough*.713);
                float3 furnace=mix(coals*float3(.861,.447,.367),coals,.821-.744*mask);
                ice=mix(ice,furnace,magma*(.216+maskHeat*.733));
                ice+=float3(.573,.286,.081)*strength*crack*(.291+.769*maskHeat);
                ice+=float3(.161,.029,.001)*maskHeat*strength*mask;
                ice+=float3(.227,.102,.056)*hot*strength;
            }
            float glint=1.-smoothstep(.004,.076,nd);
            ice+=float3(.572,.537,.547)*glint;
            float caustic=1.-smoothstep(.001,.014,abs(frost.w+.217*facets.y-.621));
            ice+=float3(.13,.149,.141)*caustic;
            float ink=.251+.747*nd+.531*rough;
            float3 flash=mix(float3(.312,.696,.941),float3(.998,.999,1.),saturate(ink));
            float vortices=abs(fract((coord.y-.313*coord.z+.089*frost.x)*2.893-.102*f)-.5);
            float sweep=1.-smoothstep(.003,.093,vortices+.059*(fine.y-.5));
            flash+=float3(.211,.163,.152)*(sweep*.556+shoulder*.43+fringe*.543);
            flash+=float3(.157,.111,.084)*step(.461,facets.y+.17*rough)*turn;
            float still=smoothstep(1597.,1622.,f)*(dropping?.499:1.);
            ice+=float3(.034,.016,.008)*smoothstep(1587.,1611.,f);
            ice=mix(ice,float3(.312,.794,.941),.271*still);
            ice+=float3(.019,.054,.039)*still;
            ice*=1.-.066*envelope(f,1590.,4.1);
            float freeze=smoothstep(.034,.947,close+.693*rough);
            float fill=smoothstep(1567.,1579.,f);
            float field=fill*(1.59-.2*world.y)-(.781-.409*nd)+rough*1.591;
            float material=max(smoothstep(-.314,.875,field),smoothstep(1572.,1577.,f));
            float edge=smoothstep(-.009,.011,h);
            float3 frozen=mix(flash,ice,freeze);
            frozen+=float3(.081,.127,.181)*exp2(-4.*abs(field))*fill;
            c=mix(c,frozen,edge*material);
        }
    }
    if(f==1629.){
        float front=1.-smoothstep(.12,.53,rho*.351+1.9*(b.x-.48));
        float3 steam=mix(float3(.194,.423,.619),float3(.564,.781,.916),.728*a.g+.272*b.y);
        c=mix(c,steam,.534+.173*front);
    }
    if(dropping)c=ashAndDust(c,flow,uv,centre,q.hand.xy,f);
    return c;
}
