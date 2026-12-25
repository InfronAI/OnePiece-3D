// Multiplane pass. One clean underpainting and a single incoming pose
// from the same take. Coordinates for the matte are in a 668x376 layout.
// Each sample moves the entire attacker with a rigid camera transform.
float hookMatte(float2 uv,float3 pixel) {
    float2 p=uv*float2(668.,376.);
    float x=p.x;
    if(x<151.||x>=668.||p.y<0.||p.y>=376.)return 0.;
    // Left-to-right outline of knuckles, cuff, shoulder, head, and collar.
    constexpr float3 profile[]={
        {152.,224.,234.},{159.,199.,240.},{165.,187.,244.},{171.,183.,245.},
        {180.,182.,252.},{189.,181.,252.},{211.,180.,240.},{230.,178.,234.},
        {239.,176.,221.},{260.,171.,222.},{287.,166.,223.},{312.,158.,228.},
        {337.,153.,234.},{349.,153.,235.},{364.,140.,247.},{379.,132.,253.},
        {391.,134.,251.},{404.,142.,248.},{439.,136.,247.},{483.,129.,254.},
        {497.,126.,254.},{510.,114.,257.},{519.,96.,259.},{528.,65.,261.},
        {549.,50.,268.},{574.,41.,277.},{591.,39.,303.},{607.,41.,324.},
        {623.,41.,340.},{628.,4.,343.},{643.,0.,351.},{668.,0.,361.}
    };
    float2 bounds=float2(0.,376.);
    for(int j=0;j<int(sizeof(profile)/sizeof(profile[0]))-1;j++){
        if(x<=profile[j+1].x){
            float u=saturate((x-profile[j].x)/(profile[j+1].x-profile[j].x));
            bounds=mix(profile[j].yz,profile[j+1].yz,u);
            break;
        }
    }
    float edge=min(min(p.y-bounds.x,bounds.y-p.y),x-153.);
    float matte=smoothstep(-1.7,1.4,edge);
    // Refine the soft edge using the warm arm against the cold sky.
    float cool=smoothstep(.014,.081,pixel.b-pixel.r)*smoothstep(.19,.48,pixel.b);
    return matte*(1.-cool*(1.-smoothstep(1.,5.,edge)));
}
float3 hookPass(Image attack,Image guard,float2 pt,float frame){
    float t=(frame-2206.)*.25;
    float2 back=pt+float2(.125+.04*t,.028+.001*t);
    float3 base=readCel(guard,back);
    float travel=.34*(1.-t)+.023*t;
    float2 tip=float2(.229,.609);
    float3 sum=0.;
    float shade=0.;
    for(int j=0;j<7;j++){
        float s=(float(j)-3.)/3.;
        float shutter=1.-.61*smoothstep(.61,1.,t);
        float u=t+.032*s*shutter;
        float k=1.+.102*(1.-u);
        float2 v=pt-tip-float2(travel-.014*s*shutter,-.082*u*(1.-u));
        v*=float2(1.77778,1.);
        float angle=.057*(1.-u);
        float2 o=float2(cos(angle),sin(angle));
        float2 r=tip+k*float2(dot(v,o)/1.77778,dot(v,float2(-o.y,o.x)));
        float3 ink=readCel(attack,r,.92*shutter);
        float coverage=hookMatte(r,ink);
        float w=1.-.79*s*s;
        sum+=mix(base,ink,coverage)*w;
        shade+=w;
    }
    return sum/shade;
}
