// Mask channels: height in metres, ice coverage, radiant heat and substrate.
// Geological features live in the same island coordinate system at all focal lengths.
inline float3 cone(float2 v,float radius,float h,float onset,Tex r,constant Frame &f){
    float t=f.eye.w;
    float n=sm(onset-.43,onset+1.35,t);
    float s=length(v);
    float2 u=v/max(s,.01);
    float angle=atan2(v.x,v.y);
    float k=s/radius;
    float rib=ns(r,u*8.+s*.008);
    float wave=sin(6.*angle+1.89*sin(angle*7.+.3)+s*.029);
    float cor=detail(r,v*.0185);
    float drain=ns(r,spin(v*.026)-8.);
    float d=k+.033*wave+.046*(rib-.5)+.24*(cor-.5)+.08*(drain-.5);
    float upline=saturate(1.12-d*1.13);
    float cone=pow(upline,1.49)*(1.-.38*sm(.136,.084,d));
    float melt=sm(1.09,.49,d);
    float flow=abs(sin(angle*6.+.836*sin(angle*3.+s*.023)+.297*wave+(drain-.5)*1.84+cor*1.57));
    flow=1.-sm(.004,.07+drain*.17,flow);
    float heat=max(sm(.142,.099,d),flow*melt)*n;
    heat=max(heat,sm(.047,.0,abs(flow-.03))*melt*n*.17);
    heat+=max(0.,drain-.533)*.99*melt*n;
    float rocks=((cor-.5)*.154+.034*wave)*melt*sm(.07,.396,d);
    float y=max(0.,cone+rocks-.038*flow*melt)*h*(.49+.51*n);
    return float3(y,heat,melt);
}
kernel void basin(uint2 id [[thread_position_in_grid]],constant Frame &f [[buffer(0)]],
                  Tex r [[texture(0)]],texture2d<float,access::write> out [[texture(1)]]){
    if(id.x>=out.get_width()||id.y>=out.get_height())return;
    float2 p=((float2(id)+.5)/f.chart.x-.5)*f.chart.y;
    float t=f.eye.w;
    float4 stage=f.state;
    float2 q=shear(p);
    float g=detail(r,q);
    float n=ns(r,q*.82+19.),k=ridged(r,p*.0056);
    float2 ss=rand2(r,p*.0051);
    float spot=detail(r,p*.043);
    float grit=ns(r,p*.273);
    float flake=k*.57+spot*.32+grit*.11;
    float2 rail=p+56.*(ss-.5);
    float d=length(rail/float2(1260,1044))+(g-.5)*.233+(flake-.5)*.078+.022*sin(p.x*.017+p.y*.015);
    float edge=sm(1.015,.988,d);
    float beds=sm(.29,.73,d)*sm(1.04,.93,d);
    float width=seam(p.y);
    float x=p.x-width+41.*(ss.y-.5)+26.*(spot-.5);
    float wedge=abs(x);
    float district=length((p-float2(-12,-5))/float2(571,567));
    float plateau=1.-sm(.76,1.,district);
    float west=1.-sm(-91.,72.,x);
    float y=44.+n*15.1+g*6.1+(flake-.4)*6.3;
    y+=beds*(1.-plateau)*(7.+24.*k+(g-.49)*29.+34.*(flake-.4));
    float3 a=cone(p-float2(734,-384),337.,297.,21.64,r,f);
    float3 b=cone(p-float2(872,-73),278.,212.,22.43,r,f);
    float3 c=cone(p-float2(584,266),218.,123.,27.4,r,f);
    float3 cone=max(a,max(b,c));
    y+=cone.x;
    float ice=sm(.48,.78,stage.x)*west;
    float fold=sm(.38,.68,d)*sm(1.11,.973,d)*(1.-plateau*.97)*west;
    float align=dot(p,normalize(float2(-.92,.705)));
    float scar=abs(fract(align*.012+ss.x*.81+ns(r,p*.0197)*.24)-.5);
    float ridge=k+.485*(g-.37)+(.5-scar)*.68+.135*(spot-.5);
    float raised=fold*sm(1124.,700.,p.y)*(9.+223.*max(0.,ridge-.31))*(.57+.58*ns(r,q*.436));
    y+=raised*(.127+1.04*ice);
    float cap=sm(123.,251.,y)*.69;
    float lava=max(cone.y,0.);
    float2 thin=p+117.*(rand2(r,spin(p)*.006)-.5)+13.*(spot-.5);
    float crack=abs(sin(thin.y*.016+thin.x*.024+2.6*sin(thin.x*.011+thin.y*.016)));
    float secondary=abs(sin(thin.y*.031+thin.x*.021+1.5*sin(thin.x*.028+thin.y*.006)));
    crack=min(crack,secondary*1.42+.116*(1.-sm(.33,.56,g)));
    float feed=sm(1.048,.92,d)*sm(14.,225.,x)*sm(.32,.56,d)*sm(22.,32.,t);
    lava=max(lava,(1.-sm(.029,.18,crack))*feed*(.65+.44*spot));
    float field=stage.y*(1.-west);
    lava+=max(0.,(flake-.54)*1.4)*field*sm(.25,.44,d);
    y-=4.9*lava;
    float coast=mix(-88.,-10.,sm(1.27,1.02,d));
    y=mix(coast,y,edge);
    // Old quay. A broken bay opens before the cross-island channel.
    // Terrace the slope around the inner basin. The quay face is open to the sea.
    float seaward=sm(486.,867.,p.y)*sm(1155.,536.,abs(p.x+12.));
    float terraces=(1.-sm(593.,843.,p.y))*32.+9.6+5.*spot+10.*(g-.5);
    y=mix(y,min(y,terraces),seaward);
    float dock=sm(713.,800.,p.y)*sm(-563.,-406.,p.x)*sm(257.,104.,p.x);
    y=mix(y,min(y,14.7+3.*spot),dock);
    float oldBay=length((p-float2(-119,1094))/float2(408,301))+.027*(spot-.5);
    float berth=sm(819.,842.,p.y)*sm(-462.,-385.,p.x)*sm(153.,82.,p.x);
    y=mix(y,-19.+flake*11.,max(sm(1.,.908,oldBay),berth));
    float split=sm(-500.,1000.,p.y)*.16+sm(-799.,267.,p.y)*.095;
    float grow=sm(-.16,.38,stage.z+.28-(-p.y+917.)*.000452)*sm(26.95,31.,t);
    float widthR=(63.+.031*max(p.y,0.)+91.*split+(flake-.37)*111.+67.*(g-.4))*grow;
    float cut=sm(widthR+17.,widthR-12.,wedge)*(grow);
    float trough=sm(widthR+27.,widthR+4.,wedge);
    y=mix(y,min(y,-19.-27.*flake),cut);
    y-=sm(widthR+64.,widthR,wedge)*(3.+5.*flake)*grow;
    float lf=sm(.44,.746,g*.75+.42*spot+sin(p.y*.069)*.07);
    lava=max(lava,sm(.93,.42,abs(wedge-widthR)*.063)*lf*grow*(1.-west)*.78);
    float advance=distance(p,float2(-188.,1130.));
    float border=stage.x*2870.+(g-.5)*158.+(flake-.4)*55.;
    float rime=sm(border+28.,border-34.,advance)*sm(8.21,9.,t);
    float frost=max(ice*sm(.65,.93,stage.x),rime*west);
    float snow=max(frost*.86+sm(.5,1.,stage.x)*west*.135,cap*west*stage.x);
    snow=saturate(snow+.12*(flake-.41));
    float shelf=sm(1.113,1.011,d)*(1.-trough*grow)*(1.-sm(7.,14.,y));
    float sleet=sm(border+12.,border-7.,advance)*sm(9.76,11.4,t)*shelf;
    sleet*=1.-sm(3.,138.,x);
    float berg=((.44+flake)*3.16+4.*max(0.,k-.41))*sleet;
    y=mix(y,max(y,berg),sleet);
    y+=.89*snow+fold*snow*4.;
    snow=max(snow,sleet);
    lava*=sm(1.08,1.,d);
    out.write(float4(y,snow,saturate(lava),flake),id);
}
inline uint2 tile(uint id,uint row){return uint2(id/2,row+(id%2));}
inline float3 plot(uint2 q,float h,constant Frame &f){
    float2 p=((float2(q)+.5)/f.chart.x-.5)*f.chart.y;
    return float3(p.x,h,p.y);
}
vertex World ground(uint id [[vertex_id]],uint row [[instance_id]],constant Frame &f [[buffer(0)]],
                    texture2d<float,access::read> m [[texture(0)]]){
    uint2 q=tile(id,row);
    uint top=uint(f.chart.x)-1;
    float4 a=m.read(q);
    float left=m.read(uint2(max(q.x,1u)-1,q.y)).x,right=m.read(uint2(min(q.x+1,top),q.y)).x;
    float back=m.read(uint2(q.x,max(q.y,1u)-1)).x,front=m.read(uint2(q.x,min(q.y+1,top))).x;
    World w;
    w.p=plot(q,a.x,f);
    w.n=normalize(float3(left-right,f.chart.y/f.chart.x*2.,back-front));
    w.tag=0;w.shade=1.;w.data=a.yzw;w.clip=project(w.p,f);
    return w;
}
vertex float4 groundSun(uint id [[vertex_id]],uint row [[instance_id]],constant Frame &f [[buffer(0)]],
                    texture2d<float,access::read> m [[texture(0)]],constant float4 &field [[buffer(1)]]){
    uint2 q=tile(id,row);
    return solar(plot(q,m.read(q).x,f),f,field);
}
