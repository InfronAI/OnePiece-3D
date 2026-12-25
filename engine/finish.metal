// Appended to color.metal by the runtime compiler.
struct Cue {
    float4 trim, lens, action, hit, light, pivot, printGrade, sampling;
};
constexpr sampler linearSampler(coord::normalized, address::clamp_to_edge,
                                filter::linear, mip_filter::linear);
using Image=texture2d<float>;
float3 readCel(Image image,float2 uv,float lod=0.){
    return image.sample(linearSampler,uv,level(lod)).rgb;
}
// MULTIPLANE
float random1(float n){
    uint x=as_type<uint>(n);
    x^=x>>16; x*=0x7feb352du; x^=x>>15; x*=0x846ca68bu; x^=x>>16;
    return float(x>>8)*(1./16777216.);
}
float grain(float2 pixel,float t){
    float3 j=fract(float3(pixel.xy,t)*float3(.1031,.11369,.13787));
    j+=dot(j,j.yzx+19.19);
    return fract((j.x+j.y)*j.z);
}
float luma(float3 a){return dot(a,float3(.2126,.7152,.0722));}
float ink(float a,float time,float count){
    float x=a*count;
    return mix(random1(floor(x)+time*391.),random1(1.+floor(x)+time*391.),
               smoothstep(0.,1.,fract(x)));
}
float envelope(float x,float center,float radius){
    float q=(x-center)/radius;
    return exp2(-q*q);
}
// For the side-on cut, contract a circular crown of facets into an
// opening between two arcs. X is the signed ink field. Y controls how
// much steam softens the edge on that exposure.
float2 ringPrint(float2 p,int f){
    float t=float(f-2080);
    float y=p.y;
    float x=abs(p.x+.021*y);
    float arc=atan2(x,.53-y);
    float jag=pen(arc,115.,31.)-.47;
    float2 point=float2(p.x+.073*y,y-.073);
    float angle=atan2(point.y,point.x);
    float radial=pen(angle,79.,13.)-.5;
    float cuts=pen(angle,217.,11.)-.5;
    float grit=chalk(p*float2(17.,5.)+float2(.014*t,.059*t));
    float veil=chalk(p*float2(5.,2.3)+float2(.16*t,.27*t));
    float veil2=chalk(p*float2(7.,11.)+float2(-.077*t,.229*t));
    float r=length(float2(x*.91,(y-.03)*1.03));
    float ripple=.029*radial+.021*cuts+.043*grit;
    // Hand-drawn tips on a fan of overlapping plates. Outer pins bend
    // towards the lips while the centre is punched out by the collision.
    float crest=clamp(.46+.34*sin(34.54*p.x+.637*y)+.5*jag,0.,1.);
    float tooth=.271*crest*crest+.049*jag;
    float top=-.203+.583*x*x+.056*x-tooth;
    float tail=.421-.771*x+.747*x*x;
    float side=x-.727+.09*(.061-y)+.049*jag;
    float shell=max(max(top-y,y-tail),side)+ripple;
    float cavity=length(float2(1.067*p.x,.841*(y-.119)))+.187*abs(p.x)-.256-.214*(y-.016)+ripple;
    if(f==2080){
        float jitter=chalk(p*float2(58.,2.)+float2(.77,.12));
        float spray=max(max(top-y+.239-.16*grit,y-.563+.269*x),x-.65);
        float spark=max(r-.491+.291*x-.481*y,abs(x)-.65);
        return float2(-min(spray,spark)+.246*jitter+.132*grit+.051*cuts,.118);
    }
    if(f==2081){
        float ellipse=length(float2(x*.684,(y-.163)*1.023))-.591;
        float halo=max(ellipse,-cavity+.09*veil);
        return float2(halo+.171*veil+.13*grit,.135);
    }
    if(f<=2086){
        float bloom=smoothstep(2082.,2085.,float(f));
        float hole=-cavity-.033*(1.-bloom)+.167*veil-.104*grit;
        float shape=shell+.017*veil2;
        if(f==2082)return float2(shape,.069);
        float gust=chalk(p*float2(8.,4.1)+float2(-.271*t,1.75*t));
        float steam=.214*grit+.189*veil2+.212*veil+.48*gust;
        float shift=f==2083?.017:f==2084?.471:f==2085?.791:.697;
        float core=abs(x-.043)-.022+.026*grit;
        float trace=max(.108-y,core);
        float wake=abs(y-.116+.082*sin(6.7*p.x)+.29*veil2)-.038;
        float scar=max(.11-x,wake);
        hole=min(hole,core+.089+.051*veil2);
        float opened=max(shape+.176*grit+.137*veil2+.057*(bloom-.5)*sin(31.*p.x+t*3.41),
                         hole+.086*veil-.131*(1.-bloom));
        opened+=steam*shift;
        float rim=min(trace,scar+.12*(1.-shift));
        opened=min(opened,rim+.163*(1.-shift)+.061*cuts);
        if(f==2086)opened+=.079*radial+.067*cuts+.118*grit-.043*cos(29.*x);
        float w=f==2083?.089:f==2084?.151:f==2085?.157:.183;
        return float2(opened,w);
    }
    if(f<=2088){
        float peak=cos(39.1*p.x+.311*p.y);
        float diamond=length(float2(1.094*x,.786*(y-.018)))+.24*abs(x);
        float core=.34-diamond+.067*peak+.411*tooth+.107*radial+.32*grit;
        float flange=-shell+.17*veil2-.057;
        float prongs=min(flange,.82*x-abs(y+.019)-.197);
        float charge=max(core,.437*prongs);
        if(f==2087)charge=.741*core+.181*shell+.259*(y-.3)+.169*veil+smoothstep(.47,.889,x)*.154;
        else charge-=.052*cos(13.*p.x+1.31*y);
        return f==2087?float2(charge+.076*veil,.237):float2(charge+.051*cuts,.031);
    }
    return float2(veil*.251+.139*veil2+.029*jag+.145*exp2(-11.7*r*r),.721);
}

// The collision is printed on a second, high contrast stock. Carry
// the outline of the cuff and a few finger marks through its inversion.
// Then draw the compression of a pair of crossing pressure fronts.
struct FlashInk {float2 edge;float3 dark,bright;};
FlashInk impactPrint(float2 p,int f,float tint){
    float t=float(f-2485);
    float a=atan2(p.y,p.x+.00004),r=length(p);
    float grain=chalk(p*float2(9.46,16.83));
    float dust=chalk(p*float2(21.29,71.3)+float2(t*.431,0.));
    float turn=pen(a,81.,54.)-.5;
    float line=pen(a,377.,71.)-.5;
    float sample=pen(a,673.,33.)-.5;
    float x=abs(p.x),y=abs(p.y);
    float3 paper=float3(1.,.999,1.-.418*tint);
    float3 black=float3(.023,.017,.013);
    float sig=0.,w=.01;
    if(f<2491){
        // The two sleeves pull apart as the flare overtakes the frame.
        float recoil=smoothstep(1.,5.,t);
        float fist=smoothstep(-.528,-.341,p.x);
        float extent=.246-.097*recoil+.063*float(f==2487)+.041*fist;
        float tip=-p.x+.012+.017*sin(p.y*17.74)-.026*recoil-.06*float(f<=2486)-.081*float(f==2487)-.038*float(f==2488);
        float top=extent-abs(p.y+.014+.016*p.x-.037*float(f==2487)+.029*float(f==2490));
        float forearm=min(top+.014,tip);
        float bevel=length(max(float2(-tip,-top)+.102,0.))-.102;
        float glove=min(forearm,-bevel+.093*grain);
        float thumb=.119-length(float2((p.x+.207)*.906,p.y-.113));
        if(f==2488)glove=max(glove,thumb+.016);
        float fingers=.017*sin(58.64*p.y-.571)+.023*grain;
        glove+=fingers*fist*smoothstep(-.391,-.017,p.x);
        float hand=f<=2486?tip:glove;
        if(f==2487){
            float trace=length(float2(p.y+.069,.491*(p.x+.788)));
            hand=min(hand,trace-.079-.064*grain);
        }
        if(f<=2486){
            float cuff=min(-p.x-.66,.149-abs(p.y+.067));
            hand=min(hand,-cuff+.073*grain+.005);
        }
        // Long highlights trace the two tendons and the curled finger.
        float band=abs(p.y+.292+.026*p.x+.047*grain);
        float gleam=max(.011-band-.166*abs(p.x+.617),.016-abs(p.y+.141+.071*grain)-.317*abs(p.x+.312));
        gleam=max(gleam,.025-abs(p.y-.126+.063*grain)-.316*abs(p.x+.351));
        float incise=gleam+.034*dust-.074*smoothstep(-.19,-.06,p.x);
        float lip=.526+.149*recoil-.441*p.y*p.y-.068*p.y;
        if(f==2487||f==2488)lip+=(f==2487?.207:.204)-.254*p.y;
        if(f==2485)lip-=.041;
        float lava=p.x-lip-.082*grain-.064*dust-.049*line;
        if(f==2489)lava-=.26+.086*line;
        if(f==2490)lava=p.x-.793-.084*grain-.14*y;
        sig=-max(hand-.037*grain-.032*dust,lava);
        if(f<=2488){
            float carvings=f==2487?.011:f==2488?-.038:.007;
            if(f>=2487){
                float inset=.013-abs((p.x+.211)*.721+.051*grain)-.079*abs(p.y);
                float joint=.032-abs(p.y-.097-.029*dust)-.379*abs(p.x+.164);
                incise=max(incise,max(inset,joint)-.031);
            }
            sig=max(sig,incise-.009-carvings);
            float edge=.011-abs(p.y+.063+.161*(p.x-.578)*(p.x-.578))+.008*dust-.113*abs(p.x-.631);
            sig=max(sig,min(edge+.002,p.x-.383));
        }
        if(f>2487){
            float gap=1.-smoothstep(.01,.61,p.x);
            sig+=gap*(.094*line+.033*turn)*(f==2488?.46:.32);
            if(f==2490){
                float z=pen(a,57.,33.);
                sig=min(sig,max(.919-z+.141*sample,.241-r+.136*turn));
                sig=max(sig,min(.033+incise,.027-x+.341)-.039);
                sig+=.224*max(0.,-p.x-.71);
                float nail=abs(p.y-.072-.037*grain)-.126*p.x;
                sig=max(sig,min(.047-nail,-p.x-.058));
            }
        }
        if(f==2485){
            float stain=smoothstep(-.016,.696,p.x+.237*grain+.12*turn);
            black=float3(.031,.025,.044)+float3(.141,.018,.014)*stain;
            paper.b-=.22;
            black+=float3(.086,.051,.048)*exp2(-27.*p.x*p.x-13.*p.y*p.y);
        }else black=float3(.022,.008,.01);
        paper.g-=.059*smoothstep(.254,.716,p.x);
        if(f==2486||f==2487)paper.b-=.065;
        if(f==2486)black+=float3(.116,.017,.0)*smoothstep(.367,.88,p.x);
        if(f==2488)paper.b-=.039;
        float cast=smoothstep(.098,.446,abs(p.x-.179));
        paper+=float3(0.,.008,-.004)*cast;
        w=f==2485?.033:f==2486?.044:f==2487?.086:f==2488?.031:f==2489?.073:.019;
        paper.b+=.059*grain;
    }else if(f<2495){
        float u=t-6.;
        float squeeze=smoothstep(.01,3.73,u);
        if(f==2491){
            sig=.16+min(.366,.714-r)+.349*turn+.1*line+.327*grain;
            sig+=.69*max(0.,-p.x-.546);
            sig-=.573*exp2(-7.67*(p.x+.408)*(p.x+.408)-16.11*(p.y+.057)*(p.y+.057));
        }else{
            float wave=max(.163-y,.155-x);
            float grit=.241*pen(a,57.,91.)+.683*pen(a,117.,15.)-.393;
            float inertia=abs(x-(f==2492?.39:.229))+.174*turn+.123*grain;
            float flare=min(.583-y,inertia-.247*y);
            float stain=wave+.069*grain-.022;
            sig=max(wave,flare)-.079+.053*sample+.217*turn+.097*grain+.217*grit;
            sig=mix(sig,stain,squeeze*.821);
            sig+=.216*max(0.,-p.x-.059)-.066*p.y;
            sig-=.107*exp2(-8.*(p.x-.617)*(p.x-.617)-54.*(p.y-.396)*(p.y-.396));
        }
        if(f==2492)sig-=.093*exp2(-83.*(p.x+.271)*(p.x+.271)-18.*p.y*p.y);
        if(f==2494)sig=mix(sig,.012+max(.201-y,.131-x)+.094*grain,.563);
        if(f<=2493){
            float slope=abs(p.y+.021)-.117+.037*p.x;
            sig=max(sig,min(-slope,.016-p.x)+.021*dust);
            if(f<2493)sig+=.26*max(0.,-p.x-.15);
        }
        black=f==2491?float3(.418,.271,.13):float3(.041,.021,.019);
        float cool=(1.-smoothstep(-.128,.031,p.x))*(1.-smoothstep(.073,.24,abs(p.y)));
        paper=float3(1.,.991,.913-.548*tint);
        paper+=cool*float3(-.013,-.022,.561);
        if(f==2492)paper.b-=.036;
        if(f==2491)paper-=float3(.162,.147,.112)*cool;
        w=f==2491?.311:f==2492?.128:f==2493?.233:.246;
    }else if(f<2498){
        float slim=smoothstep(.03,.434,abs(p.y));
        float width=f==2496?.081:f==2495?.095:.133;
        float rays=f==2497?.172:f==2495?.048:.017;
        float thick=width*(1.064-.184*x)+.017*grain;
        float cross=max(thick-y,.024-x-.034*slim);
        float core=.119-length(float2(p.x*.74,p.y));
        sig=max(cross,core)+rays*(.112*turn+.027*line+.357*grain);
        sig+=.017*exp2(-47.*x*x);
        if(f==2497)sig+=.123*exp2(-11.*r*r);
        black=f==2495?float3(.104,.081,.036):float3(.013,.016,.017);
        paper=float3(1.,1.,1.-.534*tint+.054*float(f==2497));
        w=f==2496?.051:f==2495?.092:.181;
    }else{
        float s=pen(a,97.,4.)-.5;
        float penumbra=pen(a,389.,9.)-.5;
        float stream=pen(a,1341.,13.)-.5;
        float star=.126*(s+.55*turn)+.079*penumbra+.371*stream;
        sig=.766-length(float2(.716*p.x,1.081*p.y))+.037*grain;
        if(f==2498){
            sig+=.06*turn+star*.225;
            sig=max(sig,.341-y+.061*line);
            sig=max(sig,.329-x+.071*turn);
        }else sig+=star*.643+.089*line;
        black=float3(.023,.023,.009);
        paper=float3(1.,1.,1.-.525*tint);
        w=f==2498?.094:f==2499?.171:.252;
    }
    return {float2(sig,w),saturate(black),saturate(paper)};
}

float3 printImpact(float2 uv,float3 c,float frame,float bias,float tint,float weight,float polarity){
    int f=int(round(frame));
    if(f>=2080&&f<=2089){
        float2 field=ringPrint((uv-.5)*float2(1.7611,1.),f);
        float ink=smoothstep(-field.y,field.y,field.x+(bias-.5)*1.96);
        bool negative=(f>=2082&&f<=2086)||f==2089;
        if((polarity<0.)!=negative)ink=1.-ink;
        return mix(saturate(c),float3(ink),smoothstep(0.,.46,weight));
    }
    if(f>=2485&&f<=2500){
        FlashInk plate=impactPrint((uv-.5)*float2(1.7611,1.),f,tint);
        float value=smoothstep(-plate.edge.y,plate.edge.y,plate.edge.x+(bias-.5)*1.96);
        bool negative=(f>=2487&&f<=2494)||f>=2497;
        if((polarity<0.)!=negative)value=1.-value;
        float3 ink=mix(plate.dark,plate.bright,value);
        return mix(saturate(c),ink,smoothstep(0.,.46,weight));
    }
    return collisionInk(uv,c,frame,bias,tint,weight,polarity);
}
// SURFACE_EFFECTS
// RIME
// BREAKER
// OVERHANG
// Light reflected off flying ice and magma. The sky takes the same impulse
// as the characters, at a lower exposure. These are film-frame cues.
float3 reflected(float3 c,float3 wide,float2 uv,float f){
    float blue=0.,red=0.,air=0.;
    float2 origin=float2(.52,.48);
    if(f<25.){
        blue=.25+.29*envelope(f,4.,9.);origin=float2(.37,.54);
    }else if(f<101.){
        blue=.41*envelope(f,57.,24.);
        red=.48*envelope(f,93.,11.);
    }else if(f<150.){
        blue=.41*envelope(f,110.,17.);
    }else if(f>=292.&&f<430.){
        blue=.23+.35*envelope(f,339.,7.);
    }else if(f>=520.&&f<621.){
        blue=.49*envelope(f,545.,15.)+.22*envelope(f,589.,15.);
    }else if(f>=830.&&f<940.){
        red=smoothstep(830.,865.,f)*(.68+.24*envelope(f,896.,16.));
        origin=float2(.51,.31);
    }else if(f>=940.&&f<1018.){
        red=.41*envelope(f,951.,19.);
    }else if(f>=1131.&&f<1240.){
        blue=.34*envelope(f,1191.,47.);
        red=.24*envelope(f,1224.,19.);
    }else if(f>=1330.&&f<1407.){
        blue=.33+.28*envelope(f,1376.,11.);
    }else if(f>=1407.&&f<1488.){
        red=.52*envelope(f,1441.,29.);
    }else if(f>=1577.&&f<1749.){
        blue=.43*envelope(f,1609.,22.);
        red=.49*envelope(f,1748.,14.);
        origin=float2(.71,.54);
    }else if(f>=1749.&&f<1869.){
        red=.76+.24*envelope(f,1764.,12.);
        origin=float2(.42,.49);
    }else if(f>=1869.&&f<2019.){
        blue=.34+.46*envelope(f,1931.,19.);
        origin=float2(.62,.51);
    }else if(f>=2019.&&f<2080.){
        red=.43+.68*smoothstep(2051.,2076.,f);
        air=.58*smoothstep(2059.,2077.,f);
    }else if(f>=2082.&&f<2221.){
        blue=.6*envelope(f,2204.,18.);
        red=.58*envelope(f,2138.,8.);
    }else if(f>=2281.&&f<2372.){
        blue=.38*envelope(f,2316.,24.)+.29*envelope(f,2367.,9.);
    }else if(f>=2372.&&f<2485.){
        red=.46*envelope(f,2429.,22.)+.69*envelope(f,2466.,14.);
        origin=float2(.56,.47);
    }else if(f>=2585.&&f<2756.){
        blue=.31+.24*envelope(f,2718.,13.);
        red=.33*envelope(f,2698.,13.);
    }else if(f>=2756.&&f<2974.){
        blue=.39+.16*envelope(f,2880.,31.);
    }else if(f>=2974.&&f<3066.){
        red=.37+.35*envelope(f,3037.,27.);
        origin=float2(.32,.51);
    }else if(f>=3066.&&f<3412.){
        blue=.27+.26*envelope(f,3294.,31.);
    }else if(f>=3412.&&f<3515.){
        red=.33*envelope(f,3458.,18.);
    }else if(f>=3635.&&f<3706.){
        red=.55+.21*envelope(f,3682.,9.);
    }else if(f>=3754.&&f<4100.){
        red=.31+.16*envelope(f,3927.,57.)+.69*envelope(f,4001.,23.);
    }else if(f>=4100.&&f<4198.){
        blue=.42;
    }else if(f>=4198.&&f<4314.){
        // The right wall is briefly illuminated through the last cooling
        // cracks. The front recedes into the vanishing point as it freezes.
        float slice=abs(uv.x-.5);
        float rim=.49+.26*(wide.g-.3)+.034*(c.b-.5);
        float wall=smoothstep(rim,rim+.067,uv.x)*(1.-smoothstep(.56+slice*.74,.6+slice*.74,uv.y));
        float front=(f-4198.)/33.-.79*slice-.13*c.g;
        wall*=smoothstep(4207.,4221.,f);
        float hot=wall*(1.-smoothstep(-.21,.06,front));
        float flame=wall*envelope(front,-.09,.07);
        float v=luma(c);
        float3 ore=mix(float3(.114,.046,.087),float3(.52,.096,.039),v);
        ore+=smoothstep(.58,.77,v)*float3(.67,.31,.054);
        c=mix(c,ore,hot*.86)+flame*float3(.41,.36,.26);
        red=.53*smoothstep(4257.,4307.,f);
        blue=.31*envelope(f,4251.,29.);
    }
    float r=length((uv-origin)*float2(1.66,1.));
    float wrap=.27+.73*exp2(-r*r*3.87);
    float hot=saturate(.42+1.73*(wide.r-wide.b));
    float cool=saturate(.22+2.01*(wide.b-wide.r));
    blue*=wrap*(.27+.93*cool);red*=wrap*(.55+.77*hot);
    float3 mask=.42+2.32*saturate(c)*(1.-saturate(c));
    c+=mask*(blue*float3(-.012,.153,.213)+red*float3(.298,.048,-.012));
    c+=air*float3(.27,.013,-.026);
    return c;
}
#ifdef PERFORMANCE_PASS
// The line weight is tied to depth, not to a contrast filter. The two
// sides of an elbow produce an inner line only if one occludes the other.
float3 contourPrint(float3 c,Image forms,uint2 id,uint2 size,float frame){
    if(!((frame>=25.&&frame<292.)||(frame>=429.&&frame<558.)||
         (frame>=568.&&frame<712.)||(frame>=1408.&&frame<1577.)||
         (frame>=2191.&&frame<2281.)||(frame>=2372.&&frame<2448.)||
         (frame>=2756.&&frame<3066.)||(frame>=3245.&&frame<3342.)||
         (frame>=4100.&&frame<4198.)))return c;
    float4 a=forms.read(id);
    float3 front=a.xyz/max(.01,a.w);
    float accent=0.,over=0.,ridge=0.;
    float pixel=float(size.y)/1080.;
    constexpr int2 dirs[8]={int2(-1,0),int2(1,0),int2(0,1),int2(0,-1),
                      int2(-1,1),int2(1,1),int2(1,-1),int2(-1,-1)};
    for(int j=0;j<8;j++){
        int2 p=clamp(int2(id)+dirs[j],int2(0),int2(size)-1);
        float4 b=forms.read(uint2(p));
        float3 h=b.xyz/max(.001,b.w);
        float weight=j<4?1.:.68;
        float edge=a.w-b.w;
        accent=max(accent,weight*max(edge,-.67*edge));
        float delta=(h.z-front.z)/(max(.27,front.z)+.084);
        float test=weight*min(a.w,b.w);
        over=max(over,test*smoothstep(.005,.045,delta));
        float2 t=front.xy-h.xy;
        ridge=max(ridge,test*smoothstep(.54,1.93,dot(t,t))*.43);
    }
    float shape=max(.82*accent,max(.65*over,.57*ridge));
    if(pixel<.86)shape*=.64;
    float light=saturate(dot(c,float3(.22,.65,.13)));
    float3 line=mix(float3(.018,.014,.059),float3(.073,.108,.147),light);
    line+=float3(.099,.012,0.)*smoothstep(.077,.57,c.r-c.b);
    float soften=1.-.83*envelope(frame,610.,1.9)-.52*envelope(frame,636.8,2.);
    float burnoff=.96-.72*smoothstep(.781,1.07,light);
    return mix(c,min(c,line),shape*burnoff*soften);
}
#endif
kernel void printFilm(Image image [[texture(0)]],texture3d<float> eddies [[texture(1)]],
                Image guard [[texture(2)]],Image crystal [[texture(3)]],device uchar4 *pixels [[buffer(0)]],
                constant Cue& q [[buffer(1)]],constant uint2& size [[buffer(2)]],
                const device Chip *chips [[buffer(3)]],const device uint *offsets [[buffer(4)]],
                const device uint *indices [[buffer(5)]],constant ShelfCues& shore [[buffer(6)]],
                constant FlightCues& bird [[buffer(7)]],
                Image overlap [[texture(4)]],constant FlightCues& adjacent [[buffer(8)]],
#ifdef PERFORMANCE_PASS
                Image forms [[texture(5)]],
#endif
                uint2 id [[thread_position_in_grid]]){
    if(any(id>=size))return;
    float2 extent=float2(size),texels=float2(image.get_width(),image.get_height());
    float2 uv=(float2(id)+.5)/extent;
    float2 relative=(uv-.5)*extent/extent.y;
    float2 offset=relative*abs(q.lens.z);
    float cs=cos(q.lens.w),sn=sin(q.lens.w);
    float2 pt=q.lens.xy+float2(dot(offset,float2(cs,-sn)),dot(offset,float2(sn,cs)))*texels.y/texels;
    if(q.lens.z<0.)pt.x=1.-pt.x;
#ifndef SAKUGA_2D_PASS
    // By the breakwater the fist is an isolated cel. Another camera
    // photographs the banks and foam, allowing the wrist to exit right.
    if(q.action.x>=3893.&&q.action.x<3971.){
        float tick=5.*floor((q.action.x-3893.)/5.)+3893.;
        float draw=bird.clock.x;
        pt.x-=.113*smoothstep(3894.,3905.,mix(tick,q.action.x,.27));
        float dive=smoothstep(3913.,3952.,draw);
        float turn=.237+.059*sin(.134*draw);
        float2 p=(uv-float2(.383,.712))*float2(1.76111,1.);
        float2 c=float2(dot(p,float2(cos(turn),-sin(turn))),dot(p,float2(sin(turn),cos(turn))))*float2(.5625,1.);
        float2 punch=float2(.117,.531)+c*.566;
        pt=mix(pt,punch,dive);
    }
#endif
    bool layered=q.sampling.y>.5;
#ifndef SAKUGA_2D_PASS
    // These shots have their own projected geometry or local materials.
    // All share the fragment pass, print grade and output quantisation.
    {
        float f=q.action.x;
        bool finished=true;
        float3 result;
        if(f>=150.&&f<201.)result=blockade(image,crystal,id,uv,eddies,bird);
        else if(f>=520.&&f<558.)result=iceParry(image,crystal,id,uv,eddies,bird);
        else if(f>=568.&&f<638.)result=counterKick(image,crystal,id,uv,eddies,bird);
        else if(f>=2092.&&f<2191.)result=convergence(image,crystal,id,uv,eddies,bird);
        else if(f>=2191.&&f<2281.)result=crashThrough(image,guard,crystal,id,uv,pt,layered,eddies,bird);
        else if(f>=2372.&&f<2448.)result=powerDelivery(image,crystal,id,uv,eddies,bird);
        else if(f>=3066.&&f<3245.)result=brokenShelf(crystal,id,uv,f,eddies,shore);
        else if(f>=3245.&&f<3342.)result=wingRelease(image,crystal,id,uv,eddies,bird);
        else if(f>=3582.&&f<3635.)result=skimming(image,crystal,id,uv,eddies,bird);
        else if(f>=2904.&&f<3066.)result=intercept(image,crystal,id,uv,eddies,bird);
        else if(f>=1488.&&f<1522.)result=gripView(image,crystal,id,uv,eddies,bird);
        else if(f>=1522.&&f<1749.)result=counterturn(image,crystal,id,uv,eddies,bird);
        else if(f>=1749.&&f<1869.)result=hatch(image,crystal,id,uv,pt,eddies,bird);
        else if(f>=1869.&&f<2019.)result=uplift(image,crystal,id,uv,pt,eddies,bird);
        else if(f>=2019.&&f<2080.)result=snapView(image,crystal,id,uv,eddies,bird);
        else if(f>=2501.&&f<2585.)result=overCoast(image,crystal,id,uv,eddies,bird);
        else if(f>=2585.&&f<2756.)result=insideBarrel(image,crystal,id,uv,eddies,bird);
        else if(f>=2756.&&f<2904.)result=ridgeRun(image,crystal,id,uv,eddies,bird);
        else if(f>=292.&&f<429.)result=aerialDive(image,crystal,id,uv,eddies,bird);
        else if(f>=429.&&f<520.){
            result=overRocks(image,crystal,id,uv,eddies,bird);
            if(f>429.){
                // Sample the moving geometry twice across the shutter.
                // Keep a sharp contour at the four principal contacts.
                float hit=envelope(f,445.,.731)+envelope(f,467.,.553)
                         +envelope(f,488.,1.173)+envelope(f,492.,.617);
                float run=smoothstep(465.,468.,f)-smoothstep(482.,483.4,f);
                float w=.416-.209*hit-.271*run-.173*envelope(f,519.,.541);
                result=mix(result,overRocks(image,overlap,id,uv,eddies,adjacent),w);
            }
        }
        else if(f>=712.&&f<940.)result=emberRain(image,crystal,id,uv,eddies,bird);
        else if(f>=940.&&f<1068.)result=floodFront(image,crystal,id,uv,eddies,bird);
        else if(f>=1068.&&f<1131.)result=crystalTide(image,crystal,id,uv,eddies,bird);
        else if(f>=1131.&&f<1240.)result=belowFloe(image,crystal,id,uv,eddies,bird);
        else if(f>=1240.&&f<1330.)result=tipping(image,crystal,id,uv,eddies,bird);
        else if(f>=1330.&&f<1418.)result=ridgeStrike(image,crystal,id,uv,eddies,bird);
        else if(f>=1418.&&f<1488.)result=throughGlass(image,crystal,id,uv,eddies,bird);
        else if(f>=4100.&&f<4314.)result=downChannel(image,crystal,id,uv,eddies,bird);
        else if(f>=638.&&f<712.)result=onTheRocks(image,crystal,id,uv,eddies,bird);
        else if(f>=3342.&&f<3412.)result=overSpires(image,crystal,id,uv,eddies,bird);
        else if(f>=3515.&&f<3582.)result=downToSea(image,guard,crystal,id,uv,eddies,bird);
        else if(f>=3971.&&f<4032.)result=iceSalvo(image,crystal,id,uv,eddies,bird);
        else if(f>=3696.&&f<3742.)result=throughEmbers(image,crystal,id,uv,eddies,bird);
        else if(f>=25.&&f<101.)result=freezeSleeve(image,crystal,id,uv,eddies,bird);
        else if(f>=101.&&f<150.)result=burstSleeve(image,crystal,id,uv,eddies,bird);
        else if(f>=201.&&f<292.)result=fromBelow(image,crystal,id,uv,eddies,bird);
        else if(f>=2281.&&f<2344.)result=frostFist(image,guard,crystal,id,uv,eddies,bird);
        else if(f>=2344.&&f<2352.){
            constexpr float blur[]={2.741,2.26,1.89,.51,.363,1.387,2.03,2.681};
            float lod=blur[int(f)-2344];
            float3 base=readCel(image,pt,lod);
            float3 shade=base*float3(.749,.796,.811)-float3(.097,.116,.107);
            float3 edge=base-readCel(image,pt,2.77+lod*.416);
            result=shade+.371*edge;
        }
        else if(f>=2352.&&f<2372.)result=overShoulder(image,crystal,id,uv,eddies,bird);
        else if(f>=2448.&&f<2485.)result=collideFists(image,crystal,id,uv,eddies,bird);
        else if(f>=3635.&&f<3696.)result=burningWing(image,crystal,id,uv,pt,q.pivot.xy,f,eddies);
        else if(layered&&f>=4032.&&f<4100.)result=overhang(image,guard,uv,f,eddies);
        else finished=false;
        if(finished){
            if(f==101.){
                // Track along the sleeve for one last exposure as the
                // camera backs out. Keep the grip on the left longer.
                float arm=uv.x+.119*(uv.y-.434);
                float grip=.451+.223*(1.-2.*smoothstep(.184,.784,arm));
                float2 at=saturate((uv-.511)*.974+float2(.496,.553));
                uint2 other=uint2(at*float2(crystal.get_width()-1,crystal.get_height()-1));
                result=mix(result,freezeSleeve(image,overlap,other,at,eddies,adjacent),grip);
            }
            if(f==150.)result=mix(result,burstSleeve(image,overlap,id,uv,eddies,adjacent),.397);
            if(f==201.)result=mix(result,blockade(image,overlap,id,uv,eddies,adjacent),.453);
            if(f>=289.&&f<=291.){
                float3 reverse=aerialDive(image,overlap,id,uv,eddies,adjacent);
                float shift=f-288.;
                float cover=.037*shift+.021*shift*shift;
                float spill=smoothstep(.21,.79,uv.x+.169*uv.y);
                result=mix(result,reverse,cover*(.31+.973*spill));
            }
            if(f==637.)result=mix(result,onTheRocks(image,overlap,id,uv,eddies,adjacent),.515);
            if(f==1067.||f==1131.){
                float3 crest=crystalTide(image,overlap,id,uv,eddies,adjacent);
                result=mix(result,crest,f==1067.?.472:.467);
            }
            if(f==1239.)result=mix(result,tipping(image,overlap,id,uv,eddies,adjacent),.467);
            if(f==1329.)result=mix(result,ridgeStrike(image,overlap,id,uv,eddies,adjacent),.417);
            if(f>1947.&&f<2019.){
                float3 close=uplift(image,overlap,id,uv,pt,eddies,adjacent);
                float fast=smoothstep(.381,1.161,bird.clock.x-adjacent.clock.x);
                result=mix(result,close,.379-.144*fast);
            }
            if(f==1417.)result=mix(result,throughGlass(image,overlap,id,uv,eddies,adjacent),.251);
            if(f==1520.||f==1521.){
                float3 overhead=counterturn(image,overlap,id,uv,eddies,adjacent);
                float flow=smoothstep(.197,.591,uv.y+.097*uv.x);
                float cover=f==1520.?.042+.079*flow:.041+.64*flow;
                result=mix(result,overhead,cover);
            }
            if(f==2371.)result=mix(result,powerDelivery(image,overlap,id,uv,eddies,adjacent),.202);
            if((f>=2377.&&f<2404.)||(f>=2432.&&f<2447.)){
                float3 early=powerDelivery(image,overlap,id,uv,eddies,adjacent);
#ifdef PERFORMANCE_PASS
                result=mix(result,early,f<2389.?.233:.159);
#else
                result=mix(result,early,f<2382.?.329:f<2389.?.442:f<2404.?.334:.376);
#endif
            }
#ifndef PERFORMANCE_PASS
            if(f==2430.)result=mix(result,powerDelivery(image,overlap,id,uv,eddies,adjacent),.256);
#endif
            if(f==3635.)result=mix(result,skimming(image,overlap,id,uv,eddies,adjacent),.327);
            if(f>=3693.&&f<3696.){
                float3 next=throughEmbers(image,overlap,id,uv,eddies,adjacent);
                result=mix(result,next,.267+.256*(f-3693.));
            }
#ifdef PERFORMANCE_PASS
            result=contourPrint(result,forms,id,size,f);
#endif
            result=fallout(result,id,size,chips,offsets,indices);
            if(f>=4087.&&f<4100.)result=mix(result,corridor(result,uv,f,eddies),smoothstep(4087.,4102.,f)*.57);
            if(f>=4097.&&f<4100.){
                // Let the flying spray carry the cut. Each side is an
                // independently animated view at this same instant.
                float3 next=downChannel(image,overlap,id,uv,eddies,adjacent);
                float2 p=uv-float2(.371,.574);
                float4 flake=billows(eddies,float3(p*float2(4.531,6.213),.227*f));
                float edge=abs(p.x)+.17*abs(p.y)-.317+.421*(flake.g-.526);
                float cover=smoothstep(-.149,.131,edge+.18*(f-4098.251));
                float wipe=.614*cover+.386*(f-4096.09)/3.977;
                float body=1.-smoothstep(.063,.178,length(p*float2(1.017,.513)));
                wipe=mix(wipe,smoothstep(4097.62,4098.91,f),body);
                result=mix(result,next,saturate(wipe));
            }
            if(f==3741.)result=collisionInk(uv,result,f,q.hit.y,q.hit.z,q.hit.w,q.hit.x);
            else result=trimPrint(result,q.printGrade);
            result+=.009*(grain(float2(id),.227+floor(f*.5))-.5);
            pixels[id.y*size.x+id.x]=uchar4(uchar3(round(saturate(result).bgr*255.)),255);
            return;
        }
    }
#else
    layered=false;
#endif
    float3 original=readCel(image,pt);
    float3 soft=readCel(image,pt,1.25);
    float3 broad=readCel(image,pt,3.4);
    float3 farLight=readCel(image,pt,5.1);
    if(layered){
        if(q.action.x>=0.&&q.action.x<25.)original=breakwater(image,guard,pt,q.action.x,eddies);
        else if(q.action.x>=3473.&&q.action.x<3475.)original=throatFire(image,guard,pt,uv,q.action.x,eddies);
        else if(q.action.x>=3754.&&q.action.x<3848.){
            float3 world=rimeBed(image,guard,pt,q.action.x,eddies);
            float4 face=crystal.read(id);
            original=face.rgb+world*(1.-face.a);
        }else original=hookPass(image,guard,pt,q.action.x);
        soft=original;
        broad=original;
        farLight=original;
    }
    if(q.action.x>=126.&&q.action.x<=130.){
        // Accelerate the arm through the two body poses. Streak one side
        // of the movement first, keeping the eye line readable until contact.
        float amount=envelope(q.action.x,127.8,1.27);
        float2 delta=float2(.084,-.007)*amount;
        float3 blurred=0.;
        float sum=0.;
        for(int j=-8;j<=8;j++){
            float k=float(j)*.125;
            float w=1.-.75*k*k;
            blurred+=w*readCel(image,pt+k*delta,.68+amount);
            sum+=w;
        }
        float width=(1.-smoothstep(.32,.723,uv.y))*smoothstep(.09,.458,uv.x);
        float mixin=(.37+.417*width)*amount;
        original=mix(original,blurred/sum,mixin);
        soft=mix(soft,blurred/sum,.86*mixin);
    }
    if(q.action.x>=2355.&&q.action.x<=2367.){
        // A short directional shutter follows the fist. Shield the stationary
        // eyes and take every tap from a single drawing on the same exposure.
        float f=q.action.x;
        float intensity=.761*envelope(f,2356.63,1.13)+envelope(f,2360.35,1.18)
                        +.54*envelope(f,2363.6,1.57);
        float guard=smoothstep(.05,.24,length((uv-float2(.697,.273))*float2(1.22,1.)));
        float extentU=intensity*(.017+.128*guard);
        float2 direction=float2(1.,-.244);
        float3 blur=0.;
        float sum=0.;
        for(int j=0;j<19;j++){
            float k=(float(j)-9.)/9.;
            float w=1.-.82*k*k;
            blur+=w*readCel(image,pt+k*extentU*direction,1.+1.29*intensity);
            sum+=w;
        }
        original=mix(original,blur/sum,.91*sqrt(intensity));
        soft=mix(soft,blur/sum,.84*sqrt(intensity));
    }
#ifndef SAKUGA_2D_PASS
    bool landing=q.action.x>=631.&&q.action.x<=642.;
    if(landing||(q.action.x>=4213.&&q.action.x<=4224.)){
        // At the corner, the dolly swings ninety degrees. Integrate the
        // streaks across a horizontal shutter and retain the ice strata.
        float amount=landing?envelope(q.action.x,635.54,2.84):envelope(q.action.x,4218.52,2.75);
        float3 sum=0.;
        float weights=0.;
        for(int k=-44;k<=44;k++){
            float u=float(k)/44.;
            float w=1.-.83*u*u;
            float2 samplePos=pt+(landing?float2(.436,-.099):float2(.487,.018))*u*amount;
            samplePos=1.-abs(1.-abs(samplePos));
            sum+=w*readCel(image,samplePos,1.21+3.41*amount);
            weights+=w;
        }
        float3 pan=sum/weights;
        original=mix(original,pan,saturate(amount*1.16));
        soft=mix(soft,pan,saturate(amount*1.16));
        broad=mix(broad,pan,amount);
        farLight=mix(farLight,pan,amount);
    }
#endif
#ifdef SAKUGA_2D_PASS
    // Crisp 2D sakuga cel-line sharpening & punchy impact contrast.
    float restore=4.*q.sampling.x*(1.-q.sampling.x);
    float limit=.042+.014*restore;
    float3 rgb=original+clamp((original-soft)*(.28+.24*restore),-limit,limit);
#else
    // Recover a small amount of line contrast lost to temporal filtering.
    // Leave actual drawings and all impact cels unchanged.
    float restore=4.*q.sampling.x*(1.-q.sampling.x);
    float limit=.025+.007*restore;
    float3 rgb=original+clamp((original-soft)*(.145+.206*restore),-limit,limit);
#endif
    float2 ray=uv-q.pivot.xy;
    if(q.lens.z<0.)ray.x=-ray.x;
    float w=length(relative);
    if(q.action.y>.0001&&!layered){
        float strength=smoothstep(.10,.77,w)*q.action.y;
        float2 span=ray*(strength*.046);
        float3 trail=readCel(image,pt-span*.22,.55)+readCel(image,pt-span*.53,1.)
                    +readCel(image,pt-span*.87,1.25)+readCel(image,pt-span*1.32,1.66);
        rgb=mix(rgb,trail*.25,strength*.43);
    }
#ifndef SAKUGA_2D_PASS
    if(q.action.x>=0.)rgb=reflected(rgb,farLight,uv,q.action.x);
#endif
    rgb=develop(rgb,q.trim);
    // Narrow bloom around the painted rim light. It must not gray the sky.
#ifdef SAKUGA_2D_PASS
    float3 bloom=max(broad-.78,0.)*.10+max(farLight-.68,0.)*.06;
    float hot=saturate((broad.r-broad.b-.42)*1.6);
    rgb+=q.action.w*.45*(bloom+float3(.045,.016,.002)*hot*hot);
#else
    float3 bloom=max(broad-.715,0.)*.23+max(farLight-.59,0.)*.137;
    float hot=saturate((broad.r-broad.b-.37)*1.9);
    rgb+=q.action.w*(bloom+float3(.066,.024,.002)*hot*hot);
#endif
    if(q.action.z>.001){
        float2 p=ray*float2(1.762,1.);
        float ang=atan2(p.y,p.x);
        float line=floor(ang*227.);
        float seed=random1(line+323.*floor(q.action.x/3.));
        float rr=length(p);
        float onset=.41+.47*random1(line+214.);
        float taper=smoothstep(onset-.065,onset+.085,rr);
        float white=pow(max(0.,seed),6.4);
        float thin=1.-smoothstep(.05,.29,abs(fract(ang*227.)-.5));
        rgb+=q.action.z*taper*thin*(float3(.58,.57,.6)*white-float3(.066));
    }
    rgb*=1.-q.pivot.w*dot(uv-.5,uv-.5);
#ifndef SAKUGA_2D_PASS
    if(q.action.x>=0.){
        rgb=effects(rgb,broad,farLight,uv,pt,q.action.x,eddies);
        if(q.action.x<25.&&layered)rgb=openingBreaker(rgb,uv,q.action.x,eddies);
        if(q.action.x==2091.)rgb=afterImage(rgb,uv);
        rgb=fallout(rgb,id,size,chips,offsets,indices);
    }
#endif
    if(q.hit.w>0.){
        rgb=printImpact(uv,rgb,q.action.x,q.hit.y,q.hit.z,q.hit.w,q.hit.x);
#ifndef SAKUGA_2D_PASS
        if(q.action.x==2485.){
            // Re-render the contact side of the shutter for frame-accurate
            // seeks. No state, colour or depth is read from the last frame.
            float3 glow=collideFists(image,overlap,id,uv,eddies,adjacent);
            rgb=mix(rgb,saturate(glow),.14);
        }
#endif
    }
    else if(q.action.x>=0.){
#ifndef SAKUGA_2D_PASS
        // The walls and heel spray straddle two different lighting setups.
        // Expose the actor first. Only the final print includes foreground ice.
        rgb=timedLight(rgb,q.light);
        if(q.action.x==23.||q.action.x==24.){
            float3 hand=freezeSleeve(image,overlap,id,uv,eddies,adjacent);
            rgb=mix(rgb,hand,q.action.x==23.?.068:.389);
        }
        if(q.action.x>=4083.&&q.action.x<4119.)rgb=corridor(rgb,uv,q.action.x,eddies);
        if(q.action.x>=4187.&&q.action.x<4210.)rgb=skate(rgb,uv,q.action.x,eddies);
        if(q.action.x>=3412.&&q.action.x<3428.)rgb=beforeForge(rgb,crystal,id,uv,eddies,bird);
        if(q.action.x>=3848.&&q.action.x<3971.)rgb=bowWave(rgb,image,crystal,id,uv,pt,eddies,bird);
        if(q.action.x>=3754.&&q.action.x<3848.){
            float2 throat=(pt-float2(.509,.491))*float2(1.217,1.);
            float protect=1.-smoothstep(.071,.151,length(throat));
            float bridge=1.-smoothstep(3809.,3814.,q.action.x);
            float3 ivory=mix(original*float3(1.031,1.053,1.083),rgb,.221);
            rgb=mix(rgb,ivory,protect*bridge);
            rgb=vapourRing(rgb,pt,q.action.x,eddies);
        }
        rgb=trimPrint(rgb,q.printGrade);
#endif
    }
    float paper=(grain(float2(id),floor(q.action.x*.5)+.73)-.5)*.010;
    if(q.action.x>=3754.&&q.action.x<3757.){
        // Brief persistence of the last ink exposure on the returning
        // colour image. Re-evaluate its lines, never sample previous frames.
        float speed=q.action.x-3754.;
        float2 p=(uv-.5)*float2(1.76111,1.);
        float3 ghost=lancePrint(rgb,p,3753,12.,-.56427);
        rgb=mix(rgb,ghost*.906,.213*max(0.,1.-speed*.436));
    }
    rgb=saturate(rgb+paper)*(1.-saturate(q.pivot.z));
    pixels[id.y*size.x+id.x]=uchar4(uchar3(round(rgb.bgr*255.)),255);
}
