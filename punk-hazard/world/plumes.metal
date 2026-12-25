// Each participating medium is clipped to an oriented view of its world-space bounds.
// Extinction uses actual fragment depth in metres at the sea, building or fracture.
struct Wisp {
    float4 clip [[position]];
    float2 q;
    float4 pos [[flat]],tint [[flat]],axis [[flat]];
};
vertex Wisp drift(uint id [[vertex_id]],uint instance [[instance_id]],
                  constant Frame &f [[buffer(0)]], device const Puff *puffs [[buffer(4)]]){
    float2 q=float2((id&1)?1.:-1.,(id&2)?1.:-1.);
    Puff a=puffs[instance];
    Wisp v;v.pos=a.pos;v.tint=a.tint;v.axis=a.axis;v.q=q;
    int type=int(a.axis.w);
    float radius=a.pos.w;
    float3 relative=a.pos.xyz-f.eye.xyz;
    float z=dot(relative,f.look.xyz);
    float3 u=f.right.xyz,h=f.up.xyz;
    if(type==6||type==7||type==8){
        float footprint=max(.01,z)*f.look.w/(f.film.y*.5);
        float w=max(radius,footprint*.685);
        if(type!=8)v.tint.w*=min(1.,radius/w);
        float3 axis=a.axis.xyz;
        float left=dot(u,axis),up=dot(h,axis);
        float l=length(float2(left,up));
        float3 h0=l>.0001?normalize(u*left+h*up):h;
        float3 w0=l>.0001?normalize(u*up-h*left):u;
        v.clip=project(a.pos.xyz+h0*q.y*(w+l)+w0*q.x*w,f);
        return v;
    }
    float B=radius*max(max(a.axis.x,a.axis.y),a.axis.z);
    if(z<B*1.12){
        v.clip=float4(q,0.,1.);
        return v;
    }
    // Four projected corners of the bounding box enclose the ellipsoid.
    float2 size=radius*float2(length(a.axis.xyz*u),length(a.axis.xyz*h));
    float depth=radius*length(a.axis.xyz*f.look.xyz);
    float2 perspective=abs(float2(dot(relative,u),dot(relative,h)))/max(1.,z);
    size=(size+depth*perspective)*min(2.12,z/max(.1,z-depth));
    v.clip=project(a.pos.xyz+u*(size.x*q.x)+h*(size.y*q.y),f);
    return v;
}
inline float cloudlet(Tex r,float3 p){
    float h=.57*ns3(r,p);
    p=p.yzx*2.17+3.; h+=.27*ns3(r,p);
    p=p.zxy*2.24+15.;return h+.16*ns3(r,p);
}
fragment float4 plumeLight(Wisp w [[stage_in]],constant Frame &f [[buffer(0)]],
                depth2d<float> scene [[texture(0)]],Tex r [[texture(1)]]){
    int mode=int(w.axis.w);
    float seed=fract(w.axis.w)*217.;
    float2 uv=w.clip.xy/f.film.xy;
    float z=distFrom(scene.sample(rawS,uv),f);
    float radius=w.pos.w;
    float3 pos=w.pos.xyz;
    float t=f.eye.w;
    if(mode==6||mode==7||mode==8){
        float occlude=z-dot(pos-f.eye.xyz,f.look.xyz);
        if(occlude<0.)discard_fragment();
        float d=dot(w.q,w.q);
        float a=mode==8?pow(saturate(1.-sqrt(d)),3.):(1.-sm(.09,.89,d));
        if(mode==7)a*=1.-abs(w.q.y)*.67;
        float alpha=a*w.tint.a*sm(0.,max(.00025,radius*.57),occlude);
        return float4(w.tint.rgb*alpha,alpha*(mode==8?.09:1.));
    }
    float3 ray=unproject(uv,f);
    float sceneDist=z*length(ray);
    ray=normalize(ray);
    float3 R=radius*w.axis.xyz;
    float3 ro=(f.eye.xyz-pos)/R;
    float3 rd=ray/R;
    float A=dot(rd,rd);
    float hit=-dot(ro,rd)/A;
    float3 offset=ro+rd*hit;
    float delta=1.-dot(offset,offset);
    if(delta<=0.)discard_fragment();
    float sag=sqrt(delta/A);
    float start=max(.032,hit-sag),end=min(sceneDist,hit+sag);
    if(end<=start)discard_fragment();
    float3 lit=f.key.rgb;
    float3 sky=f.sky.rgb;
    float3 sun=normalize(f.sun.xyz/w.axis.xyz);
    float m=pow(saturate(dot(f.sun.xyz,ray)),5.);
    float3 c=0.;
    float thru=1.;
    float3 velocity=float3(-.12,-.34,.056);
    float freq=2.21;
    float density=w.tint.w;
    int steps=f.chart.z>=2.?15:9;
    if(mode==2||mode==3){velocity=float3(.21,-2.42,-.16);freq=2.69;}
    if(mode==1){velocity=float3(.027,-.165,.079);freq=2.57;}
    if(mode==0||mode==9)steps=f.chart.z>=2.?9:6;
    if(mode==5)velocity=float3(-.054,-.27,.149);
    float step=(end-start)/float(steps);
    float phase=hash(w.clip.xy+f.film.zw*333.);
    float3 wind=velocity*t+float3(seed,seed*.735,seed*.861);
    float3 base=ro+rd*(start+phase*step);
    float factor=density*step*sqrt(A);
    for(int i=0;i<steps;i++){
        float3 point=base+rd*(step*i);
        float k=dot(point,point);
        float3 loc=point*freq+wind;
        float raw=cloudlet(r,loc);
        float fade=(1.-k);
        float shape=fade-.486+(raw-.5)*1.96;
        if(shape<0.)continue;
        float n=sm(.0,.55,shape)*sm(.02,.24,fade);
        float alpha=1.-exp(-n*factor);
        if(alpha<.00014)continue;
        float3 component;
        if(mode==2||mode==3) {
            float heat=.43*fade+.81*raw-.176*point.y;
            float3 blaze=fire(heat)*(.39+.87*n);
            float3 smoke=sky*.31+lit*.067;
            component=mix(smoke,blaze,sm(.34,.76,heat));
        } else {
            float lightEdge=dot(sun,point);
            float light=cloudlet(r,loc+sun*.38);
            float rayDensity=shape+(light-raw)*1.91-.22*lightEdge;
            float illuminate=saturate(.24+(shape-rayDensity)*1.56+lightEdge*.294+.18*point.y);
            float rim=pow(1.-n,2.)*(.43+.92*m);
            float scatter=exp(-2.3*max(0.,rayDensity));
            float3 front=sky*(.49+.33*illuminate+.24*point.y);
            float3 side=lit*((.082+.264*illuminate+.287*scatter+.53*rim)*(.77+.57*m));
            component=front+side;
            if(mode==1||mode==5) {
                component*=mode==1?float3(.157,.135,.163):float3(.44,.363,.344);
                float bounce=sm(635.,126.,pos.y)*sm(-.11,-.83,point.y);
                if(mode==1)component+=float3(.74,.137,.024)*bounce*(.51+raw);
            }else if(mode==9){
                component=sky*.54+lit*(.072+.223*illuminate);
            }else if(mode==4){
                component+=sky*.18+float3(.032,.106,.162);
            }
        }
        c+=component*w.tint.rgb*(thru*alpha);
        thru*=1.-alpha;
        if(thru<.021)break;
    }
    float coverage=1.-thru;
    if(coverage<=.00001)discard_fragment();
    float3 vc=vapor(c/max(.00001,coverage),pos,f);
    return float4(vc*coverage,coverage);
}
