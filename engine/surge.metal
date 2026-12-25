// A driven front of molten stone and the less dense flame following it.
// Coordinates are measured from the moving centre of the erupting fist.
// Retain contour ink in the cool crust and light the air outside the edge.
float3 furnace(float3 c,float2 p,float radius,float lengthwise,float t,
               float opacity,Flow flow){
    float r=radius;
    float tail=lengthwise;
    // Feather the whole scattering lobe before leaving the capsule.
    // A hard bounding box here cuts the glow off along a visible rectangle.
    if(p.x< -1.78*r||p.x>tail+1.78*r||abs(p.y)>1.86*r+.076*tail)return c;
    float age=saturate(p.x/(tail+.0001));
    p.y+=.076*clamp(p.x,0.,tail)+r*.076*sin(7.12*t+age*3.76);
    float2 local=float2(p.x-clamp(p.x,0.,tail),p.y);
    float fog=1.-smoothstep(1.106,1.778,length(local)/r);
    if(fog<=0.)return c;
    float2 q=p/r;
    float3 wind=float3(.972*q.x-3.8*t,.965*q.y+1.29*t,.659*t);
    float4 rolls=billows(flow,wind*1.19);
    float4 cracks=field(flow,wind*4.36+1.91*rolls.zyw);
    float4 flame=field(flow,wind*10.75+cracks.xyz*.974+rolls.ywz);
    float core=length(local*float2(.903,1.05))/r;
    float lobes=1.+.123*cos(6.74*age+1.75*t)+.067*sin(11.*q.y+3.31*rolls.r+2.4*t);
    float embers=.393*(rolls.y-.5)+.372*(rolls.r-.5)+.119*(cracks.x-.5)+.047*(flame.y-.5);
    float edge=lobes-core+embers-.137*age;
    float hotCenter=.751-.42*min(1.,core)-.075*age+.19*p.y/r;
    float boiling=hotCenter+1.49*(rolls.x-.443)+.334*(cracks.y-.47)+.146*(flame.g-.52);
    float vein=1.-smoothstep(.012,.104,abs(cracks.z-.38*rolls.b-.362));
    float leak=smoothstep(-.14,.16,edge+.252*vein+.143*boiling);
    float3 magma=burn(boiling+.091*vein);
    float3 diffusion=burn(hotCenter+.771*(rolls.x-.49)+.186*cracks.b);
    magma=mix(magma,diffusion,.212);
    float s=smoothstep(-.064,.082,edge);
    float rim=1.-smoothstep(.011,.047,abs(edge+.006));
    magma=mix(magma,float3(.235,.025,.069),.597*rim*(1.-vein));
    float3 glow=float3(.47,.129,.033)*exp2(-2.84*abs(edge));
    float tongue=1.-smoothstep(.166,.353,abs(edge));
    float sparks=smoothstep(.633,.76,.92*flame.z+.113*cracks.r)*tongue;
    float3 gas=glow+.38*float3(1.,.431,.037)*sparks;
    float3 body=mix(c+gas,magma,s*.91+.09*leak);
    // Forward scattering at the edge, strongest in the high-temperature core.
    float hot=smoothstep(.234,.761,hotCenter+.376*rolls.x);
    body=mix(body,float3(1.,.569,.102),.18*hot*hot);
    body+=hot*float3(.089,.053,.013);
    return mix(c,body,saturate(opacity)*fog);
}
// Ray/convex-prism intersections for the seracs breaking through the
// foreground. The crest is bevelled separately from the long side faces.
// The nearest two entry planes determine the thin white edge of each face.
float3 serac(float3 c,float2 uv,float3 top,float radius,float spin,
             float lean,float heat,Flow flow){
    float2 screen=float2(1.76111,1.);
    if(abs((uv.x-top.x)*screen.x)>2.04*radius+.37||uv.y<top.y-1.57*radius)return c;
    // Small chips interrupt the outer edges, largest near the crest.
    float2 delta=(uv-top.xy)*screen/radius;
    float4 rough=billows(flow,float3(delta*float2(6.4,3.71),4.7*spin));
    float4 granular=field(flow,float3(delta*22.,spin*5.34)+rough.ywx);
    float2 nick=(.092*(rough.rg-.5)+.019*(granular.rb-.5));
    uv+=radius*nick/screen*(1.-.74*smoothstep(.18,1.,delta.y));
    float3 origin=-float3((top.xy-.5)*screen,1.)*top.z;
    float3 ray=float3((uv-.5)*screen,1.);
    float cs=cos(lean),sn=sin(lean);
    origin.xy=float2(cs*origin.x-sn*origin.y,sn*origin.x+cs*origin.y);
    ray.xy=float2(cs*ray.x-sn*ray.y,sn*ray.x+cs*ray.y);
    float r=radius*top.z;
    float enter=0.,nearOther=-50.,exitDepth=99.;
    float3 normal=0.;
    for(int j=0;j<15;j++){
        int side=j%7;
        float a=spin+.8976*float(side)+.11*sin(float(side)*13.14);
        float ratio=1.+.106*sin(float(side)*5.67+spin*1.42);
        float3 n=float3(cos(a),-.073,sin(a));
        float d=r*ratio;
        if(j==14){n=float3(.322*sin(spin*4.17),-1.,.173*cos(spin*2.67));d=0.;}
        else if(j>=7){n.y=-.821+.25*sin(float(j)*3.5+spin);d*=.683+.278*sin(float(side)*4.17+3.32*spin);}
        float denom=dot(ray,n);
        float t=(d-dot(origin,n))/(denom+(denom<0.?-1.:1.)*1.e-7);
        if(denom<0.){
            if(t>enter){nearOther=enter;enter=t;normal=n;}
            else nearOther=max(nearOther,t);
        }else exitDepth=min(exitDepth,t);
    }
    if(enter<=0.||enter>exitDepth)return c;
    normal=normalize(normal);
    float3 p=(origin+ray*enter)/r;
    float4 band=billows(flow,p*float3(5.83,1.29,6.53)+spin*3.12);
    float4 chips=field(flow,p*float3(24.,6.7,22.)+3.38*band.wyz);
    float4 seam=field(flow,p*21.1+band.rgb*1.52+chips.xyz*.182);
    float v=saturate(.57+.487*dot(normal,normalize(float3(.742,-.721,-.19)))+
                     .176*(band.r-.5)+.084*(chips.y-.5)-.108*p.y);
    float ridge=min((enter-nearOther)*.76,exitDepth-enter)/r;
    float rim=1.-smoothstep(.001,.021,ridge+.009*(granular.w-.47));
    float cap=smoothstep(.363,.981,-normal.y);
    float stratum=smoothstep(.44,.482,.39*band.w+.58*band.y+.081*seam.x);
    float shadow=smoothstep(.311,.357,.77*band.w+.274*chips.b);
    float3 ice=mix(float3(.028,.139,.327),float3(.397,.736,.894),v);
    ice+=float3(.04,.066,.075)*(stratum+shadow-.931);
    float fracture=abs(.24*p.y+.673*p.x+p.z+.29*(band.z-.5)+.106*(seam.b-.5));
    float crack=1.-smoothstep(.005,.016,fracture);
    float stripe=smoothstep(.637,.723,.761*band.g+.24*chips.x+.041*seam.z);
    ice=mix(ice,float3(.862,.961,.998),.346*cap+.145*stripe);
    ice+=float3(.15,.183,.185)*crack;
    ice=mix(ice,float3(.909,.981,1.),rim*(.87-.34*band.y));
    // Thin mineral seams split at a weak layer, fading into the blue
    // body of the cliff. Vary their density with depth, keeping the cap pale.
    float grain=dot(float3(p.x,p.y,p.z),float3(11.3,.371,7.93))+
                .531*(band.r-.5)+.279*(chips.x-.5)+.05*seam.b;
    float banding=smoothstep(.421,.46,abs(fract(grain)-.5));
    ice+=banding*(.017+.057*chips.w)*(1.-.7*cap);
    float3 pivot=float3(p.x-.44*p.z,p.y,p.z+.12*p.y);
    float q=abs(fract(.74*(pivot.x-.318*abs(pivot.y-.393))+.439*abs(pivot.y-pivot.z)
                       +.091*band.x+.074*chips.w+.027*seam.y)-.5);
    float fissure=(1.-smoothstep(.002,.009,q))*smoothstep(.21,.57,band.z);
    ice=mix(ice,float3(.092,.32,.609),.477*fissure);
    float flakes=smoothstep(.72,.837,.57*granular.w+.43*rough.r+.121*cap);
    ice=mix(ice,float3(.78,.926,1.),.48*flakes+.088*cap);
    float reflection=heat*pow(saturate(.29-.51*normal.x+.27*normal.y),2.);
    ice=mix(ice,float3(1.,.487,.257),.54*reflection);
    ice+=float3(.18,.068,.016)*heat*rim;
    float fog=smoothstep(1.96,6.15,top.z);
    ice=mix(ice,float3(.593,.777,.938),.174*fog);
    float wind=smoothstep(.27,.874,uv.y-top.y);
    ice=mix(ice,float3(.29,.63,.84),.27*wind);
    return mix(c,ice,smoothstep(0.,.012,(exitDepth-enter)/r));
}
