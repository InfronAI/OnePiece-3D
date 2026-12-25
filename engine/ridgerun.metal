// Static ice seams remain fixed to the slope throughout the tracking move.
// The steam jets and trailing embers travel relative to the point of impact.
float4 sprintFace(RimePoint pt,Flow flow){
    int type=int(pt.drawing.y+.5),mat=int(pt.drawing.x+.5);
    float3 p=pt.impulse.xyz,n=pt.facet.xyz;
    if(pt.drawing.z<0.)n=-n;
    float f=pt.facet.w;
    float sun=dot(n,normalize(float3(-.411,.829,.381)));
    float rim=1.-smoothstep(.016,.281,abs(pt.drawing.z));
    if(type==37){
        float e=sin(.671*p.x+.23*p.z);
        float side=saturate(.323+.827*sun+.067*e);
        float3 c=mix(float3(.003,.077,.426),float3(.197,.873,1.),side);
        c+=float3(.39,.291,.279)*step(.461,sun);
        c+=float3(.349,.271,.156)*rim;
        c+=float3(.094,.153,.161)*step(.18,sun);
        c*=1.-.281*(1.-smoothstep(.003,.071,abs(pt.drawing.z)));
        return float4(c,f<2825.?1.:.59);
    }
    float t=(f-2756.)/60.;
    if(type==38){
        float3 w=p*float3(2.151,1.384,2.41)-float3(.511,2.557,0.)*t;
        float4 fire=billows(flow,w);
        float4 oil=field(flow,w*4.861+1.227*fire.xyz);
        float4 flint=field(flow,w*13.1+1.279*oil.wyz);
        float d=.763*fire.r+.191*oil.x+.137*flint.z+.071*sun;
        if(mat==7){
            float l=smoothstep(.236,.773,d+.084*rim);
            return float4(mix(float3(.038,.037,.071),float3(.341,.303,.377),l),1.);
        }
        float k=1.-smoothstep(.009,.041,abs(d-.641));
        float3 c=burn(.497+1.82*(d-.543)-.39*rim);
        c+=float3(.737,.383,.114)*k;
        c=mix(c,float3(.337,.221,.226),.391*(1.-smoothstep(.127,.517,d)));
        if(mat==10)c+=float3(.373,.221,.087);
        return float4(c,1.);
    }
    float3 uvw=p*float3(.682,1.414,1.31);
    float4 flowline=billows(flow,uvw);
    float4 grain=field(flow,3.872*uvw+.917*flowline.zyx);
    float4 chip=field(flow,uvw*11.062+.837*grain.wzy);
    float seam=.754*flowline.r+.193*grain.z+.087*chip.g;
    float ridge=1.-smoothstep(.003,.031,abs(.61-seam));
    float frost=smoothstep(.323,.807,.672*flowline.y+.284*grain.g+.063*chip.x+.127*sun);
    float3 c=mix(float3(.009,.303,.642),float3(.456,.834,.984),frost);
    float fillet=abs(fract(.173*p.x+.191*p.z+.492*flowline.x+.084*grain.r+.029*chip.w)-.352);
    float crack=1.-smoothstep(.003,.028,fillet);
    float flare=.387*step(.673,grain.x+.157*chip.y)+.613*smoothstep(.41,.87,flowline.z);
    c+=float3(.143,.087,.092)*crack*flare;
    c+=float3(.172,.146,.123)*ridge*flare;
    c+=float3(.073,.161,.145)*step(.419,sun);
    if(mat==19){
        float2 t=p.xz-float2(.772,-1.38);
        float m=f<2825.?exp2(-.086*dot(t,t)):0.;
        c+=float3(.068,.013,.011)+float3(.693,.189,.021)*m;
        c=mix(c,float3(.017,.373,.715),.209);
    }else{
        c+=float3(.381,.279,.188)*rim;
        c*=.934+.104*sun;
    }
    if(f>=2825.){
        c=c*float3(.639,.886,.934)+float3(.016,.047,.067);
        return float4(c,.84);
    }
    return float4(c,1.);
}

float3 ridgeRun(Image tint,Image surface,uint2 id,float2 uv,Flow flow,constant FlightCues& q){
    float f=q.clock.x;
    float2 scale=float2(1.76111,1.);
    float2 p=(uv-.5)*scale;
    float2 nose=(uv-q.hand.xy)*scale;
    float2 gate=(uv-q.beak.xy)*scale;
    float2 runner=(uv-q.centre.xy)*scale;
    bool running=q.clock.y<.5;
    float t=(f-2756.)/60.;
    float3 pos=float3(p.x*2.474,p.y*4.242,.171*t);
    float4 cloud=billows(flow,pos);
    float4 mist=field(flow,pos*3.791+1.131*cloud.xyz);
    float4 steam=field(flow,pos*11.31+1.37*mist.xzw);
    float density=.611*cloud.g+.297*mist.r+.139*steam.w;
    float3 sky=mix(float3(.031,.069,.163),float3(.486,.637,.753),smoothstep(.221,.785,density));
    sky+=float3(.36,.241,.193)*smoothstep(.634,.767,density+.083*steam.x);
    float4 object=surface.read(id);
    float3 c;
    if(running){
        float charge=q.clock.w;
        float rush=1.-smoothstep(2759.,2783.,f);
        float height=max(.01,q.beak.z);
        float2 plate=gate/height;
        float2 r=plate+float2(.166,1.17);
        float3 source=float3(plate,1.326*t)-float3(.264,1.427,0.)*t;
        float4 soot=billows(flow,source);
        float4 ash=field(flow,source*3.48+.914*soot.zyx);
        float4 dust=field(flow,source*11.41+1.113*ash.xzy);
        float glow=.633*soot.y+.307*ash.y+.131*dust.w;
        float radius=length(r)-.636*(glow-.53);
        float spike=exp2(-.89*(radius-2.04)*(radius-2.04));
        float opening=1.-smoothstep(1.44,2.27,radius);
        float3 vent=burn(.271+1.45*(glow-.413)+.173*spike);
        sky=mix(sky,vent,opening);
        c=object.rgb+sky*(1.-object.a);
        float warm=smoothstep(.071,.463,c.r-c.b);
        float blue=smoothstep(.043,.271,c.b-c.r);
        float cold=exp2(-8.214*(p.x+.461)*(p.x+.461));
        c+=float3(.021,.073,.114)*cold*smoothstep(-.331,.003,p.y);
        c+=float3(.357,.061,.019)*warm;
        c+=float3(.213,.059,.023)*spike;
        float spark=1.-smoothstep(.028,.103,abs(radius-2.287-.611*(ash.r-.411)));
        c+=float3(.573,.261,.069)*spark*(.216+rush);
        float cloudfront=(.44+.55*rush)*smoothstep(.271,.825,glow+.171*dust.b);
        float vapour=exp2(-.723*(radius-2.34)*(radius-2.34));
        float3 plume=mix(float3(.491,.417,.504),float3(1.,.929,.831),smoothstep(.281,.714,glow));
        float ring=cloudfront*vapour*rush;
        c=mix(c,plume,ring*(.469+.636*blue));
        c+=float3(.233,.063,.013)*exp2(-dot(nose,nose)*102.);
        float2 anchor=runner/max(q.centre.z,.001);
        float foot=exp2(-3.417*anchor.x*anchor.x-41.*anchor.y*anchor.y);
        c*=1.-float3(.486,.39,.187)*foot*blue*(1.-q.clock.z);
        float snow=smoothstep(.572,.861,density+.043*steam.x);
        c+=float3(.151,.141,.166)*snow*(.412+.44*charge);
        c+=float3(.039,.094,.109)*rush;
        c*=1.-float3(.147,.133,.133)*charge;
        c+=float3(.007,.057,.091)*(1.-rush);
        c+=float3(.003,.038,.053)*cold;
        c*=1.-float3(.096,.067,.063)*(1.-rush)*(1.-charge)*smoothstep(.114,.398,p.y);
    }else{
        float hit=q.clock.z,back=q.clock.w;
        float windup=smoothstep(2825.,2827.91,f);
        float release=smoothstep(2832.,2847.,f);
        float stop=smoothstep(2862.,2875.,f);
        float spray=smoothstep(2874.,2876.2,f);
        float2 a=normalize(gate+float2(.0001));
        float3 fog=mix(float3(.021,.371,.761),float3(.476,.844,.972),smoothstep(.232,.791,density));
        float cover=1.-smoothstep(-.061,.444,-p.y+.174*p.x);
        sky=mix(sky,fog,.68+.32*cover);
        float floorMat=1.-smoothstep(.002,.076,abs(object.a-.84));
        float weapon=1.-smoothstep(.003,.071,abs(object.a-.59));
        c=object.rgb+sky*max(0.,1.-object.a/.58);
        float inFlight=release*(1.-stop);
        constexpr sampler along(filter::linear,address::clamp_to_edge);
        if(floorMat>.08){
            float3 total=c;
            float sum=1.;
            for(int j=-5;j<=5;j++){
                float2 at=uv+float(j)*float2(.008,.004)*inFlight;
                float4 v=surface.sample(along,at);
                float w=1.-smoothstep(.003,.067,abs(v.a-.84));
                total+=w*v.rgb;sum+=w;
            }
            c=mix(c,total/sum,.931*floorMat);
        }
        float tipGlow=exp2(-22.1*dot(gate,gate));
        c+=float3(.039,.061,.057)*tipGlow;
        c+=float3(.097,.117,.067)*weapon*tipGlow;
        float hot=smoothstep(.043,.461,c.r-c.b);
        float cold=smoothstep(.037,.311,c.b-c.r);
        float shade=exp2(-3.51*dot(p,p));
        float pulse=envelope(f,2838.,2.93)+envelope(f,2844.,2.19)+envelope(f,2859.,2.67);
        c+=float3(.016,.031,.056)*windup*cold;
        float3 eddy=float3(p.x*2.29,(p.y-.361*p.x)*15.341,t*3.943);
        float4 line=field(flow,eddy);
        float4 blur=field(flow,eddy*float3(1.373,6.61,1.36)+.73*line.zwx);
        float streak=smoothstep(.572,.841,.641*line.y+.363*blur.b+.094*steam.x);
        float factor=release*(1.-stop);
        c+=float3(.239,.148,.086)*factor*streak;
        c+=float3(.023,.057,.053)*pulse*shade;
        c=mix(c,fog,(1.-hot)*(.064+.271*factor)*(1.-weapon));
        c+=float3(.034,.031,.037)*exp2(-22.*dot(gate,gate));
        c*=1.-.149*(1.-windup);
        float size=.123+.146*stop+.031*hit-.104*back;
        float flame=exp2(-dot(nose,nose)/(size*size));
        float3 seed=float3(nose*float2(4.883,3.179),3.476*t);
        float4 fire=billows(flow,seed);
        float4 ore=field(flow,seed*4.913+1.127*fire.yxz);
        float4 coal=field(flow,seed*13.411+1.417*ore.xwy);
        float heat=.663*fire.y+.293*ore.x+.117*coal.z;
        float reach=length(nose)-.313*(heat-.516);
        float blast=1.-smoothstep(2882.,2883.,f);
        float burst=(1.-smoothstep(.137,.369,reach))*spray*(.283+.717*blast)*(1.-.737*back);
        c+=float3(.14,.013,.003)*exp2(-4.16*dot(runner,runner))*stop*(1.-.654*back);
        c=mix(c,burn(.531+1.763*(heat-.491)+.211*flame),burst*(.735+.142*hot));
        c+=float3(.213,.029,.014)*flame*stop;
        c+=float3(.317,.031,.017)*hot;
        float trace=smoothstep(.63,.869,ore.w+.133*coal.g);
        float jump=envelope(f,2876.,1.91)*step(2875.,f);
        float trail=1.-smoothstep(.017,.06,abs(reach-.157-.363*hit));
        float ray=field(flow,float3(a*18.413,t*4.717)).r;
        c+=float3(.336,.336,.229)*(trace+trail)*jump*smoothstep(.417,.811,ray);
        c+=float3(.083,.033,.021)*jump;
        c*=1.-.049*hit*(1.-hot);
        c+=float3(.103,.007,-.023)*back;
        c*=1.-float3(.034,.073,.136)*spray*(1.-back);
        c+=float3(.017,-.053,-.049)*spray*(1.-hit);
    }
    c+=.074*(readCel(tint,float2(.117,.143)+.08*cloud.xy,2.13)-float3(.217,.659,.871));
    return c;
}
