// Analytic shutter over the area swept by each projected object.
struct Chip {float4 place,material,blur;};
float3 exposePiece(float3 under,float2 point,float pixel,Chip q) {
    float2 p=point-q.place.xy;
    float r=q.place.z;
    float2 d=q.blur.xy;
    float sm=length(d);
    if(dot(p,p)>(sm+r+.0035)*(sm+r+.0035))return under;
    float t=clamp(-dot(p,d)/(dot(d,d)+1.e-10),0.,1.);
    float2 dv=p+d*t;
    float2 u=q.material.xy;
    float x=dot(dv,u),y=dot(dv,float2(-u.y,u.x));
    float hue=q.material.z;
    int kind=int(q.material.w);
    float softness=.54*pixel+q.blur.z*.34*r;
    float value=q.place.w*(1.-.64*t);
    float3 ice=mix(float3(.57,.86,1),float3(.98,1.,1.),hue);
    float3 fire=mix(float3(1.,.15,.019),float3(1.,.91,.26),hue);
    if(kind==6){
        // Obsidian in cross section. The core and freshly sheared edge
        // are white hot, the trailing outer surface has begun to cool.
        float X=x/r,Y=y/r;
        float a=(.283+.51*hue)*(.73+.27*abs(u.y));
        float s=Y+.16*X*(X-.45);
        float z=abs(s)/a;
        float rim=max(max(.89*X+.658*z-.842,z-.531-.19*X),
                      max(-.64*X+.741*z-.621,abs(X-.033*s)-.882));
        float aa=softness/r;
        if(rim>.18+aa)return under;
        float bevel=smoothstep(-.133-aa,-.034+aa,rim);
        float seam=abs(s+.09+.15*X+.066*abs(X+.34));
        float shard=abs(X-.19-.83*s);
        float weld=1.-smoothstep(.009,.047+aa,min(seam,.75*shard+.048*abs(X-.12)));
        float lit=smoothstep(-aa,aa,s+.17*abs(X-.14)-.12*X+.073);
        float side=smoothstep(-aa,aa,.54*X-.16-s);
        float3 basalt=mix(float3(.145,.012,.054),float3(.631,.032,.036),hue);
        float3 lava=mix(basalt,float3(1.,.179+.34*hue,.022),.61*lit+.39*side);
        float3 edge=mix(float3(1.,.429,.086),float3(1.,.957,.589),hue);
        lava=mix(lava,edge,max(weld*.98,bevel));
        float mask=1.-smoothstep(-aa,aa,rim);
        float3 glow=float3(.256,.088,.013)*exp2(-19.*abs(rim))*hue;
        return mix(under,lava,mask*value)+glow*value;
    }
    if(kind==5){
        // Asymmetric chipped vanes. The leading edge still reflects the
        // blue sky after the trailing side has caught the heat of the jaw.
        float f=x/r;
        float curve=u.y*u.x;
        float bend=(.085+.44*curve)*(1.-f*f)*r;
        float s=y-bend;
        float w=r*(.128+.245*abs(u.y))*(1.-.23*f)*sqrt(saturate(1.-f*f));
        float z=fract((f-1.06*abs(s)/r)*(2.2+1.91*hue));
        float nick=.089*r*(1.-smoothstep(.03,.14,min(z,1.-z)))*smoothstep(-.87,.45,f);
        float edge=max(abs(x)-r,abs(s)+nick-w);
        float a=1.-smoothstep(-softness,softness,edge);
        float3 shade=mix(float3(.039,.218,.49),float3(.928,.065,.026),hue);
        float3 side=mix(float3(.691,.896,1.),float3(1.,.735,.318),hue);
        float3 tint=mix(shade,side,saturate(.41-.38*sign(s)+.19*z));
        float rim=smoothstep(-.051*r-softness,-.006*r,edge);
        float shaft=1.-smoothstep(.003*r,.027*r+softness,abs(s));
        float3 shine=mix(float3(.93,1.,1.),float3(1.,.843,.58),hue);
        return mix(under,mix(tint,shine,.74*max(rim,shaft)),a*value);
    }
    if(kind==0||kind==2){
        // Slanted cut planes and a bright leading edge, with a warmer
        // reflection on debris rolling out of a fire-lit wake.
        float sy=.31+.41*hue;
        float body=max(abs(x+.24*y)-.79*r,max(abs(.75*x-.89*y)-.78*r,abs(y)-sy*r));
        float facet=smoothstep(-softness,softness,y-.19*x+.07*r);
        float limit=max(softness,.096*r);
        float rim=smoothstep(-limit*2.,-limit*.76,body);
        float a=1.-smoothstep(-softness,softness,body);
        float3 color=kind==0?mix(ice,float3(.14,.41,.73),.78*facet)
                            :mix(fire*.85,float3(.17,.067,.087),.78*facet+.14);
        color=mix(color,kind==0?float3(.94,.99,1.):float3(1.,.48,.071),rim*.89);
        float sharpness=1.-.61*saturate(sm/(r+.0002));
        return mix(under,color,value*sharpness*a);
    }
    float ratio=kind==1?.39:kind==3?.24:.37;
    float range=length(float2(x*ratio,y));
    float dist=range-r*ratio;
    float alpha=1.-smoothstep(-softness,softness,dist);
    if(kind==3){
        float halo=exp2(-abs(range)/(r*.4+pixel));
        return under+value*(fire*(.31*halo+.73*alpha)+float3(.031,.008,0.)*halo);
    }
    return mix(under,ice,value*alpha);
}
float3 fallout(float3 c,uint2 id,uint2 size,const device Chip *chips,
               const device uint *offsets,const device uint *indices){
    uint tile=(id.y>>5)*((size.x+31)>>5)+(id.x>>5);
    uint a=offsets[tile],b=offsets[tile+1];
    if(a==b)return c;
    float2 p=(float2(id)+.5)/float(size.y);
    float pixel=1./float(size.y);
    for(uint i=a;i<b;i++)c=exposePiece(c,p,pixel,chips[indices[i]]);
    return c;
}
