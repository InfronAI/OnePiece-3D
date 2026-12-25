fragment float4 develop(Canvas s [[stage_in]],constant Frame &f [[buffer(0)]], Tex image [[texture(0)]],
              depth2d<float> rangeMap [[texture(1)]], Tex r [[texture(2)]]){
    float2 uv=s.uv;
    float4 c=image.sample(clampS,uv);
    float depth=rangeMap.sample(rawS,uv);
    if(depth>0. && c.a>0.){
        float z=distFrom(depth,f);
        float ao=0.;
        float contour=0.;
        for(int j=0;j<10;j++){
            float a=2.39996*j;
            float2 w=float2(cos(a),sin(a));
            float l=float(j)*.1;
            float2 delta=(w*(1.21+12.*l*l))/f.film.xy;
            float nz=distFrom(rangeMap.sample(rawS,uv+delta),f);
            float q=(z-nz)/(max(.173,z*.017));
            ao+=sm(.01,.48,q)*sm(3.,.58,q);
            contour=max(contour,sm(.21,.8,abs(q))*(1.-sm(.07,.26,l)));
        }
        c.rgb*=1.-.052*ao-.106*contour;
    }
    return float4(max(float3(0.),c.rgb),1.);
}
inline float3 compressFilm(float3 a){
    float3 x=max(float3(0.),a*.72);
    float3 k=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14);
    return saturate(k);
}
fragment float4 printFrame(Canvas s [[stage_in]],constant Frame &f [[buffer(0)]],Tex image [[texture(0)]],Tex r [[texture(1)]]){
    float2 uv=s.uv;
    float3 c=image.sample(wideS,uv,level(0)).rgb;
    float3 bloom=0.;
    for(int i=1;i<=6;i++){
        float3 b=image.sample(wideS,uv,level(float(i))).rgb;
        bloom+=max(b-.38,0.)*(.033-.0023*i);
    }
    c+=bloom;
    c*=f.sun.w;
    bool dawn=f.lens.x==3.;
    bool night=f.lens.x==2.;
    float contrast=night?1.014:(dawn?1.083:1.093);
    c=pow(max(c,float3(0.)),float3(contrast))*(night?1.046:1.106);
    if(!night)c*=mix(float3(.945,1.0,1.023),float3(1.084,1.035,.961),sm(.16,.83,dot(c,float3(.32,.49,.19))));
    c*=1.-.268*pow(saturate(dot(uv-.5,uv-.5)*1.7),1.39);
    float luma=dot(c,float3(.235,.655,.11));
    c=mix(float3(luma),c,1.085);
    float3 compressed=compressFilm(c);
    compressed+=float3(.0039,.0068,.013)*(1.-compressed);
    float3 z=pow(compressed,float3(.45454));
    float grain=r.sample(loopS,(s.clip.xy+floor(f.eye.w*24.)*float2(74,177))/512.,level(0)).b-.5;
    z+=.013*grain;
    return float4(z,1.);
}

// Integrate all aperture, motion and pixel samples before applying display transfer.
kernel void accumulate(uint2 id [[thread_position_in_grid]],constant float &weight [[buffer(0)]],
     texture2d<float,access::read> plate [[texture(0)]],texture2d<float,access::read_write> total [[texture(1)]]){
    if(id.x>=plate.get_width()||id.y>=plate.get_height())return;
    float4 x=plate.read(id);
    if(weight<.999999)x=mix(total.read(id),x,weight);
    total.write(x,id);
}
