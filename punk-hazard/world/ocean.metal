inline float3 swell(float2 p,float t,float2 flow,float wave,float a,float offset){
    float k=TAU/wave;
    float phase=k*dot(p,flow)-sqrt(9.81*k)*t+offset;
    float h=a*sin(phase);
    float2 xz=flow*a*.63*cos(phase);
    return float3(xz.x,h,xz.y);
}
inline float3 seaLevel(float2 p,constant Frame &f){
    float t=f.eye.w;
    float3 q=float3(p.x,0,p.y);
    q+=swell(p,t,normalize(float2(.42,-1)),57.,1.01,.24);
    q+=swell(p,t,normalize(float2(-1,-.74)),33.,.47,1.9);
    q+=swell(p,t,normalize(float2(-.2,-1.)),16.,.27,.7);
    q+=swell(p,t,normalize(float2(.97,-.63)),9.2,.123,1.3);
    q+=swell(p,t,normalize(float2(.91,.83)),4.1,.051,.23);
    float surf=1.-sm(2440.,4210.,length(p));
    q.y*=.65+.53*f.sky.w;
    float d=length(p-f.hit.xz);
    float w=d-max(0.,t-27.25)*139.;
    float shock=max(0.,1.-abs(w)*.0153);
    q.y+=shock*shock*12.*sm(27.,27.58,t)*sm(33.,32.,t)*surf;
    float lead=626.-988.*ramp(29.76,33.9,t);
    float off=p.x-seam(lead);
    float front=lead+off*off*.002+11.2*sin(off*.08+.62*t)+8.7*cos(off*.093-1.17*t);
    float rush=sm(29.47,29.97,t)*sm(34.43,33.31,t)*sm(142.,83.,abs(off));
    float amplitude=35.+5.63*sin(.0761*off-2.31*t)+3.1*sin(.135*off+t)+1.3*cos(dot(p,float2(.19,.27))+2.*t);
    float dv=p.y-front;
    q.y+=rush*(amplitude*exp(-sq(dv*(dv>0.? .0122:.0317))) +5.*sm(front-22.,front+95.,p.y));
    q.z-=rush*9.*exp(-sq((dv+8.)*.042));
    return q;
}
vertex World water(uint id [[vertex_id]],uint row [[instance_id]],constant Frame &f [[buffer(0)]],
                     constant uint2 &size [[buffer(2)]]){
    // Concentric rings avoid seams all the way out to the marine horizon.
    uint2 ij=uint2(id%2+row,id/2);
    float r=float(ij.x)/float(size.x);
    float h=max(8.,f.eye.y)*.79;
    float radius=h*(exp2(r*log2(1.+26800./h))-1.);
    float a=TAU*float(ij.y)/float(size.y);
    float2 p=f.eye.xz+float2(cos(a),sin(a))*radius;
    World w;
    w.p=seaLevel(p,f);w.clip=project(w.p,f);
    // Take tangents in the undisplaced wave domain. Fragment derivatives of
    // very thin ring triangles can pick a different quad at the waterline.
    // The footprint follows the grid, with a floor to avoid cancellation.
    float e=clamp(.48*radius*(TAU/float(size.y)),.083,2.3);
    float3 tx=seaLevel(p+float2(e,0),f)-seaLevel(p-float2(e,0),f);
    float3 tz=seaLevel(p+float2(0,e),f)-seaLevel(p-float2(0,e),f);
    w.n=safe(cross(tz,tx));w.shade=1.;w.data=float3(0);w.tag=90u;
    return w;
}
inline float3 waterFilm(Tex r,float2 p,float t,float size){
    float2 wind=float2(-.239,-.56)*t;
    float2 q=p*.163;
    float2 perturb=rand2(r,.42*q+wind*.11)-.5;
    q+=perturb*.8;
    float2 slope=(rand2(r,q+wind*.337)-.5)*.21;
    slope+=(rand2(r,spin(q)*2.83-wind*.43)-.5)*.14;
    slope+=(rand2(r,spin(q*float2(4.9,8.35))+wind*1.038)-.5)*.093*sm(2.3,.18,size);
    slope+=(rand2(r,q*float2(14.,31.)+wind*1.53)-.5)*.091*sm(1.,.14,size);
    slope+=(rand2(r,spin(q)*float2(73.,55.)-wind*3.1)-.5)*.078*sm(.31,.05,size);
    return float3(slope.x,0,slope.y);
}
inline float rimMask(Tex land,constant Frame &f,float2 p){
    float h=earth(land,f,p).x;
    float b=max(earth(land,f,p+float2(0,-18)).x,earth(land,f,p+float2(6,-7)).x);
    b=max(b,earth(land,f,p+float2(-11,6)).x);
    return max(sm(-21.,-.93,h),sm(-4.,24.,b)*.73);
}
fragment float4 oceanPass(World v [[stage_in]],constant Frame &f [[buffer(0)]],Tex r [[texture(0)]],Tex land [[texture(1)]],
                         depth2d<float> farMap [[texture(2)]],depth2d<float> localMap [[texture(3)]],Tex mirror [[texture(4)]],
                         depth2d<float> reflectDepth [[texture(5)]]){
    float3 p=v.p;
    float t=f.eye.w;
    float3 eye=f.eye.xyz-p;
    float dist=length(eye);
    float size=dist*2.*f.look.w/f.film.y;
    float3 view=eye/dist;
    float3 n=normalize(v.n);
    if(n.y<0.)n=-n;
    float2 displacement=rand2(r,p.xz*.0113+float2(.05,-.038)*t)-.5;
    float3 warped=float3(displacement.x,.0,displacement.y);
    float far=sm(.92,3.2,size);
    n=normalize(mix(n,Y,sm(.52,3.42,size)*.91)+waterFilm(r,p.xz,t,size)*(.87+.38*f.sky.w)*(1.-.73*far)+warped*(.12-.02*far));
    float3 refl=reflect(-view,n);
    float F=pow(1.-max(.01,dot(n,view)),4.);
    float sunlight=sunray(p,n,f,farMap,localMap);
    sunlight*=shadeCloud(r,p,f);
    float2 q=p.xz;
    float spray=rimMask(land,f,q)*sm(1500.,1420.,max(abs(q.x),abs(q.y)));
    float tide=mix(sm(-1.13,1.28,p.y),.32+ns(r,p.xz*.019)*.28,sm(.26,2.36,size));
    float2 wavelet=q*float2(.051,.097)+float2(.17,.14)*t;
    float2 swirl=rand2(r,wavelet*.286-.12*t)-.5;
    float white=detail(r,wavelet+swirl*1.8+n.xz*.29);
    float eddies=detail(r,q*.286+swirl*1.31-t*.21+n.xz*.43);
    float lead=626.-988.*ramp(29.76,33.9,t);
    float surge=sm(29.43,29.99,t)*sm(35.,33.5,t);
    float rush=surge*sm(181.,93.,abs(q.x-seam(p.z)))*(.36+.71*sm(lead-58.,lead+12.,p.z));
    float churning=sm(11.3,34.7,p.y+8.6*(eddies-.5))*surge;
    float stormCover=sm(6.7,24.5,p.y)*surge;
    float current=detail(r,q*float2(.117,.038)+n.xz*.97+t*float2(.081,1.7));
    float amount=.02*tide+.51*spray+.045*(tide-.5)+.069*sm(.73,.99,p.y)+rush*.076;
    float foam=sm(.814,.92,white*.68+.32*eddies+amount);
    foam+=sm(.77,.915,eddies*.61+white*.39+amount*.671)*.62;
    foam=max(foam,sm(.835,.95,white+spray*.13)*.39);
    foam=saturate(foam+churning*sm(.279,.664,current)*.766);
    foam=mix(foam,sm(.241,.737,white*.56+current*.44+churning*.204),stormCover*.56);
    // Paired Kelvin arms start at the foremost submerged rib. Turbulent
    // screw-wash widens aft, with residual crests advecting into the swell.
    float occlusion=0.;
    if(dot(f.cutter.zw,f.cutter.zw)>.9){
        float2 rel=p.xz-f.cutter.xy;
        float x=dot(rel,f.cutter.zw),z=dot(rel,float2(-f.cutter.w,f.cutter.z));
        float aft=50.-x;
        if(aft> -9. && aft<448. && abs(z)<186.) {
            float cross=abs(z)+3.87*(white-.5)+6.1*(eddies-.5);
            float lane=5.+aft*.336;
            float fringe=3.7+.018*aft;
            float bow=sm(-8.,6.,aft)*sm(414.,33.,aft);
            float comb=bow*sm(fringe*1.73,0.,abs(cross-lane));
            comb+=bow*.45*sm(fringe*1.17,0.,abs(cross-lane*.75+5.1));
            float stern=sm(85.,120.,aft)*sm(437.,149.,aft);
            float churn=stern*sm(15.+.12*(aft-83.),1.,cross);
            float hull=sm(57.,42.,x)*sm(-73.,-48.,x)*sm(21.,11.,abs(z));
            float w=(comb+churn*.99+hull*.52)*(.24+1.13*sm(.18,.875,.73*eddies+.27*white));
            foam=max(foam,saturate(w));
            occlusion=hull;
        }
    }
    float3 bright=f.sky.rgb*float3(.52,.75,.94)+f.key.rgb*sunlight*.42;
    float3 deep=float3(.007,.031,.059),lit=float3(.013,.14,.169);
    float3 under=mix(deep,lit,saturate((tide-.44)*.92+.31*white+spray*.71));
    float3 sea=under*(f.sky.rgb*1.19+f.key.rgb*(.12+.48*saturate(n.y-.48))*sunlight);
    float3 sky=skyBase(normalize(float3(refl.x,abs(refl.y),refl.z)),f);
    float S=saturate(dot(refl,f.sun.xyz));
    float bound=pow(S,112.)*.49+pow(S,942.)*2.98+pow(S,2882.)*3.65;
    float spar=ns(r,q*.087-.42*t);
    float3 spec=f.key.rgb*(sunlight*bound)*(.62+spar*.94)*(1.-.79*far);
    float2 uv=v.clip.xy/f.film.xy;
    float dView=distFrom(reflectDepth.sample(rawS,uv),f);
    float reflectedSpace=1.-saturate(dist/max(1.,dView));
    float2 uvStep=float2(dot(n,f.right.xyz),dot(n-Y,f.look.xyz));
    uvStep*=(.17+reflectedSpace*.26)*min(1.,.267/f.look.w);
    float2 sampleUV=uv+uvStep;
    float border=sm(0.,.039,min(min(sampleUV.x,1.-sampleUV.x),min(sampleUV.y,1.-sampleUV.y)));
    float blur=.53+2.*saturate(reflectedSpace)+1.16*far;
    float4 reflection=mirror.sample(wideS,sampleUV,level(blur));
    float3 reflectCol=reflection.rgb;
    float4 soft=mirror.sample(wideS,sampleUV*.99+.005,level(4.4));
    float3 fan=soft.rgb;
    float3 echo=mix(reflectCol,fan,.164);
    float scene=sm(.11,.78,mix(reflection.a,soft.a,.29));
    border*=scene;
    sky=mix(sky,min(echo,float3(2.7,2.36,1.83)),border);
    float3 backwash=max(echo-f.sky.rgb*.62,0.)*(.179+.33*white)*border;
    float glow=sm(390.,89.,distance(p.xz,float2(290.,165.)))+sm(1400.,919.,p.x)*sm(400.,870.,p.x);
    float3 hot=float3(1.,.21,.041)*glow*sm(19.,28.,t)*(.4*white+.58*pow(saturate(n.x+.5),4.));
    float3 c=mix(sea,sky,.054+.674*F)+spec+hot*.26+backwash*.68;
    float3 crest=mix(float3(.01,.127,.239),float3(.043,.371,.513),sm(.23,.75,current));
    c=mix(c,crest,.78*stormCover);
    c*=1.-.58*occlusion;
    c=mix(c,bright,foam*(.932-.101*stormCover));
    c=mix(c,bright*.56+float3(.0,.24,.285),churning*(.11+.061*white));
    return float4(vapor(c,p,f),-max(.09,F)*(1.-foam*.81));
}
