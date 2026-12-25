#include <metal_stdlib>
using namespace metal;

// Gentle final exposure adjustment. Weight midtones more heavily than
// specular whites and the darkest ink. Impact cels do not enter this pass.
float3 trimPrint(float3 color,float4 key){
    float3 c=saturate(color);
    float y=dot(c,float3(.2126,.7152,.0722));
    float3 response=.43+2.28*c*(1.-c);
    return saturate(c+response*(key.xyz+(key.w-1.)*(y-.455)));
}

// The first pass is a monotone S curve with fixed endpoints. A second
// curve uses a log-odds translation, keeping true blacks and whites neutral.
float3 develop(float3 x,float4 trim){
    x=saturate(x);
    float y=dot(x,float3(.2126,.7152,.0722));
    x=saturate(x+(trim.w-1.)*(y-.456)*4.*x*(1.-x));
    float3 gain=exp2(trim.xyz);
    return x*gain/(1.+x*(gain-1.));
}

// Four short graphic passages, in image-height units. Both renderers use
// the same brushwork while retaining the silhouette and light of their own shot.
float splinterHash(float2 cell){
    uint2 u=as_type<uint2>(int2(cell));
    uint h=u.x*0x9e3779b1u^u.y*0x85ebca6bu;
    h^=h>>16;h*=0x7feb352du;h^=h>>15;h*=0x846ca68bu;h^=h>>16;
    return float(h>>8)*(1.f/16777216.f);
}
float pool(float2 q){
    float2 i=floor(q),x=fract(q);
    x=x*x*(3.-2.*x);
    return mix(mix(splinterHash(i),splinterHash(i+float2(1,0)),x.x),
               mix(splinterHash(i+float2(0,1)),splinterHash(i+1.),x.x),x.y);
}
float chalk(float2 q){
    return .57*pool(q)+.29*pool(q*2.49+1.73)+.14*pool(q*6.43+3.2)-.5;
}
float pen(float angle,float count,float seed){
    float k=angle*count*(1./6.2831853);
    float u=fract(k);
    return mix(splinterHash(float2(floor(k),seed)),splinterHash(float2(floor(k)+1.,seed)),u);
}
float3 blockPrint(float3 c,float2 p,int f,float phase,float key,float weight){
    // A strike on the lower edge of the shield. Fragments fan out on one
    // side and the cracks run along the incoming forearm on the other.
    float2 q=p+float2(.116+.028*phase,.005);
    float r=length(q);
    float theta=atan2(q.y,q.x);
    float v=dot(c,float3(.2126,.7152,.0722));
    float rough=chalk(q*float2(9.1,12.3)-phase*.67);
    float streak=pen(theta,73.,floor(phase*.48)+19.);
    float rim=pen(theta,22.,1.+phase);
    float band=abs(q.y-.096*q.x+.046*rough);
    float arm=min(q.x+.046,.184+.05*q.x-band);
    float core=.245+.053*sin(2.1*phase)-r;
    float edge=abs(core)-(.039+.057*rim);
    float breaks=max(arm,max(-edge,.1+.358*rim+.18*streak-r));
    float spray=chalk(q*float2(3.1,31.)+float2(-phase*.7,phase*.14));
    float split=pen(theta,218.,7.);
    float scratches=max(0.,streak-.60)*.39+max(0.,split-.78)*.5;
    float sig=-breaks-.239*rough-scratches+.087*(v-.55);
    sig+=smoothstep(.13,.67,q.x)*.309*spray;
    float3 dark=float3(.004,.007,.012),white=float3(1.);
    float smoothness=.012;
    if(f==557){
        float flare=exp2(-r*7.)*.47+.058*smoothstep(.79,.93,streak);
        return saturate(mix(c,float3(.48,.47,.45),.166)+flare*float3(.79,.39,.34)+key);
    }
    if(f==559){
        sig=.44*rough+.26*spray+.52*(v-.39)+.29-q.x*.49-.11*r;
        smoothness=.469;
    }
    if(f==558||f==560){
        float chipping=chalk(q*float2(17.,25.)+4.16*phase);
        sig+=.185*chipping+.184*rough+.098*(streak-.5);
        sig+=.463*(v-.5);
    }
    if(f==561){
        sig=.25*rough+.47*spray+.38*(v-.25)-.26*q.x;
        dark=float3(.354,.154,.167);white=float3(.995,.71,.704);
        smoothness=.347;
        dark.r=.433;
    }
    if(f==562){dark=float3(.002,.001,.006);white=float3(1.,.009,.016);}
    if(f==563){
        dark=float3(.325,.023,.038);white=float3(.926,.285,.296);
        smoothness=.183;
    }
    if(f==564||f==565||f==567){
        sig+=.41*spray+.38*(v-.47);
        dark=f==567?float3(.31,.181,.112):float3(.234,.039,.055);
        white=f==567?float3(1.,.93,.83):float3(1.,.867,.868);
        if(f==564){dark=float3(.485,.125,.129);white=float3(.93,.612,.629);}
        if(f==565){dark=float3(.312,.117,.131);white=float3(.966,.812,.867);}
        smoothness=f==565?.136:f==564?.246:.29;
    }
    if(f==566)sig+=.31*(v-.51);
    float k=smoothstep(-smoothness,smoothness,sig+key);
    float hold=(f>=558&&f<=566)?.26*(1.-weight):.32*(1.-weight);
    return mix(mix(dark,white,k),c,hold);
}

float3 wingPrint(float3 c,float2 p,int f,float phase,float key,float weight){
    // Feather wedges collapse inward. Small ripples travel over the trailing edge.
    float v=dot(c,float3(.2126,.7152,.0722));
    float x=abs(p.x+.03*p.y);
    float a=phase;
    float clip=smoothstep(1.,7.,a);
    float2 q=float2(x*.88,p.y+.049*sin(1.74*phase));
    float field=chalk(p*float2(15.,4.)+float2(phase*.19,phase*.67));
    float turn=atan2(p.y,p.x);
    float ribs=pen(turn,63.,3.+floor(phase/3.))-.5;
    float blade=pen(turn,178.,13.)-.5;
    float height=p.y+mix(.19,.015,clip)-.79*x+.43*x*x+.08*field;
    float claw=abs(height)-(.272-.14*x+.041*ribs);
    float feather=abs(height-.135*(.4-x))-.129-.19*ribs-.14*field-.054*blade;
    float ribs2=pen(turn,101.,11.)-.5;
    float wings=min(claw+.074*field,feather-.054*ribs2);
    float pinion=max(wings,x-.763-.145*ribs);
    float center=length((p+float2(0.,.03))*float2(1.2,.76))-.126-.082*ribs;
    float sig=min(pinion,center)+.207*field+.061*(v-.42)+.052*blade;
    if(f==2080)sig=-sig+.48*(v-.51)+.17*(ribs+ribs2)+.071*blade;
    if(f==2081){
        sig=.61*q.y+.26*x-.12*field+.024*blade-.17*(v-.52);
        sig-=.471*smoothstep(.033,.249,height);
        sig+=.058*sin(6.*p.y+2.*p.x);
    }
    if(f>=2082){
        float burst=smoothstep(2.,6.,a);
        float vacancy=.19*burst-length(p*float2(.84,1.15))+.134*field;
        sig=max(sig,vacancy);
        sig+=.177*field*burst+.024*sin(height*67.)*burst;
        if(f==2087||f==2088){
            float2 k=float2(1.09*p.x,(p.y+.153)*.87);
            float depth=length(k)-.123*ribs-.205*field;
            float prongs=pow(saturate(pen(turn,43.,33.)),3.2);
            sig=.42-depth+.12*prongs+.048*ribs2+.036*blade;
            if(f==2088)sig-=.139*sin(5.8*p.y)-.135*ribs;
        }
    }
    if(f==2089)return saturate(float3(.53+key+.33*field+.075*ribs));
    if(f==2090)return saturate(float3(.994+key+.023*field));
    if(f==2091)return saturate(mix(c,float3(1.047,.784,.656),.44)+key);
    float w=f==2081?.162:f==2086?.136:f==2087?.101:f>=2084&&f<=2085?.108:f==2083?.07:.011;
    float ink=smoothstep(-w,w,sig+key);
    return mix(float3(.006,.004,.011),float3(1.,.996,1.),ink);
}

// Mirrored gauntlets seen through the blast. The wrist, thumb and finger
// planes use different offsets. Positive distance belongs to the light.
float knucklePrint(float2 p,float tip,float width,float phase){
    float along=p.x-tip;
    float2 local=float2(along,p.y+.021+.114*along);
    float bone=local.y/width;
    float wrist=abs(local.y-.059)-width*(.728+.192*along);
    float ridge=.039*pow(max(0.,cos(12.566*bone+.34)),2.2);
    float heel=.112*bone*bone+.016*bone+.064*ridge;
    float2 bound=float2(abs(local.x-.265)-.226+heel,abs(local.y)-width*.74);
    float fist=length(max(bound,0.))+min(max(bound.x,bound.y),0.)-.079;
    fist+=ridge*exp2(-along*along*22.);
    float thumb=length((local-float2(.176,-width*.848))*float2(.62,1.))-.39*width;
    float shape=min(min(fist,thumb),max(.21-along,wrist));
    float edge=chalk(local*float2(8.,27.)-phase*.32);
    return shape+.051*edge+.044*chalk(local*float2(3.,87.)-.46*phase);
}
float3 ramPrint(float3 c,float2 p,int f,float a,float key,float tint){
    float v=dot(c,float3(.2126,.7152,.0722));
    float edge=chalk(p*float2(5.57,9.1)+a*.28);
    float2 q=p-float2(.027*sin(.61*a),.017*sin(1.71*a));
    float x=abs(q.x);
    float y=abs(q.y);
    float r=length(q);
    float angle=atan2(q.y,q.x);
    float shard=pen(angle,51.,27.)-.5;
    float rough=pen(angle,155.,37.+floor(a*.333))-.5;
    float grain=chalk(float2(x*3.+a*.7,q.y*54.));
    float spark=.04*shard+.043*edge+.027*rough;
    float3 dark=float3(.011,.008,.016);
    float3 white=float3(1.,.995,.854);
    float softness=.013;
    float sig=0.;
    if(f<=2490){
        // Light expands along the line of contact and peels one glove away.
        float gap=.103+.019*a;
        float ice=knucklePrint(float2(-q.x,q.y-.042),gap,.296-.013*a,a);
        float fire=knucklePrint(float2(q.x,-q.y),gap+.049*a,.34,a);
        sig=min(ice,fire)+.034*grain+.034*edge+.032*(v-.55);
        float rim=cos(18.*y-2.3*x);
        float incision=max(.0,rough+.4*shard-.296)*.29*rim;
        sig+=incision*(1.-smoothstep(.12,.37,r));
        float flame=.04+.018*a-x+.063*edge+.048*grain-.27*y;
        sig=max(sig,flame)+.012*rough;
        sig+=max(0.,shard-.31)*.29*smoothstep(.224,.56,r);
        // The strongest notches follow the plates of the glove.
        float hand=q.x<0.?1.:-1.;
        float bone=(q.y*hand+.077*x)/(.27-.01*a);
        float seam=abs(fract(1.83*bone+.54+.083*edge)-.5);
        float plates=1.-smoothstep(.013,.048,seam);
        float hatch=1.-smoothstep(.005,.087,abs(bone+.544+1.51*(x-.43)));
        float lightning=1.-smoothstep(.001,.009,abs((q.y-.18*sin(2.9*q.x))+.101*edge));
        float crown=1.-smoothstep(.004,.014,abs(x-.46+.041*bone+.039*edge));
        float fill=smoothstep(.073,.271,x)*(1.-smoothstep(.36,.63,x));
        sig+=(.12*plates+.15*hatch+.137*crown)*fill+.127*lightning;
        sig+=.133*grain*smoothstep(.32,.81,x);
        sig+=.077*edge+max(0.,rough-.31)*.31;
        sig+=.024*sin(7.*q.y+2.*a)+.083*(v-.52);
        if(f==2485){
            float tip=exp2(-r*3.1);
            dark+=float3(.097,.019,.003)*tip;
            white=float3(1.,.944,.659);
            softness=.049;
        }
        if(f==2487)sig+=.088*edge+.118*shard;
        if(f>=2488)white.b+=.035;
    }else if(f<=2497){
        float narrow=smoothstep(7.,11.,a);
        float lens=.081*narrow;
        float lateral=y+.076*edge+.086*x*(1.-narrow)-.028*x*x+.018*sin(11.*q.x+.5*a);
        float vertical=x-.103*edge+.073*shard+.058*y+.032*sin(6.2*q.y+a);
        float pinch=exp2(-14.*x*y);
        sig=-min(lateral,vertical)+.044*pinch+spark*(1.-.68*narrow);
        float tongue=knucklePrint(float2(-q.x,q.y-.034),.11,.19,a);
        if(f<2495)sig=mix(sig,tongue+spark,.52-.14*(a-6.));
        sig+=lens*grain*.435+.079*rough*(1.-.63*narrow);
        sig+=max(0.,shard-.137)*.72*exp2(-1.72*r);
        sig+=.188*pow(saturate(rough+.5),6.)*exp2(-2.*r);
        dark=mix(float3(.127,.059,.006),float3(.024,.015,.017),narrow);
        white=mix(float3(1.,.985,.428),float3(1.,.958,.311),saturate(tint));
        if(f==2491){dark=float3(.622,.555,.36);white=float3(1.,.97,.685);softness=.048;}
        if(f==2492){dark=float3(.25,.22,.051);white=float3(1.,.985,.452);}
        if(f==2493){dark=float3(.32,.282,.137);white=float3(1.,.984,.514);}
        if(f==2494){dark=float3(.285,.25,.161);white=float3(1.,.978,.472);softness=.04;}
        if(f==2495||f==2496){white.b=.424;softness=f==2495?.071:.032;}
        if(f==2497){white=float3(1.,.986,.654);softness=.136;}
    }else{
        // The expansion meets the lens. The winding ends of the rays remain
        // visible against the corners for the two bright drawings.
        float flare=max(pow(max(0.,shard+.5),4.)*.43,.11*rough);
        float contact=.228*pow(saturate(1.-min(x,y)*8.),3.);
        sig=.419-r+.133*edge+flare+.077*grain+contact;
        sig-=pow(saturate(.5-rough),4.)*.373*smoothstep(.34,.72,r);
        white=f==2498?float3(1.,.997,.60):f==2499?float3(1.,.993,.814):float3(1.,.999,.993);
        dark=f==2498?float3(.12,.076,.02):float3(.48,.445,.338);
    }
    float area=smoothstep(-softness,softness,sig+key);
    float3 paper=mix(dark,white,area);
    float m=1.-smoothstep(.004,.031,abs(sig+key));
    return saturate(paper+float3(.138,.082,-.163)*m);
}

float3 lancePrint(float3 c,float2 p,int f,float a,float key){
    float v=dot(c,float3(.2126,.7152,.0722));
    float front=.175+.049*a;
    float2 q=p-float2(front,.007);
    float x=abs(q.x),r=length(q);
    float angle=atan2(q.y,q.x);
    float rough=chalk(q*float2(7.7,15.3)+float2(.237*a,.057*a));
    float flow=chalk(q*float2(2.93,53.4)+float2(-a*.45,0.));
    float wind=pen(angle,53.,41.+floor(a*.45))-.5;
    float crack=pen(angle,121.,71.)-.5;
    float bend=q.y-.041*sin(3.*q.x+a*.76)*min(x,1.);
    float neck=abs(bend+.029*flow+.013*rough);
    float taper=pow(saturate(-q.x*.75),1.76)*(.147+.08*rough);
    float shaft=.036+taper-neck;
    float slash=shaft+.044*flow+.018*crack+.034*wind;
    float star=.049-x+.07*wind+.04*rough-.135*abs(q.y);
    float sig=max(slash,star);
    float branch=abs(abs(q.y)+.08*rough+.031*flow-.74*x);
    sig=max(sig,.015-branch-.108*r+.08*wind);
    sig+=.059*(v-.3);
    float3 light=float3(.96,1.,1.);
    float3 shadow=float3(.005,.009,.021);
    float w=.009;
    if(f==3741){
        float core=exp2(-4.*r);
        return saturate(c*.57+float3(.178,.211,.271)*core+
                        float3(.26,.63,.86)*smoothstep(-.016,.08,shaft)+key);
    }
    if(f==3742){
        light=mix(float3(.482,.821,1.),float3(1.,.65,.352),smoothstep(-.57,.17,p.x));
        shadow=float3(.072,.009,.011);
        sig+=.096*(v-.43)+.051*rough;
    }
    if(f>=3743&&f<=3749){
        float split=exp2(-.44*(a-3.)*(a-3.));
        sig+=split*.103*rough;
        float cold=smoothstep(.06,.63,-p.x);
        shadow+=cold*float3(.006,.048,.078)*(1.-smoothstep(5.,7.,a));
        light-=cold*float3(.321,.026,0.);
        if(f>=3748)shadow+=smoothstep(-.3,.66,p.x)*float3(.133*(a-6.),.01,.005);
        w=f>=3748?.087:.027;
    }
    if(f>=3750){
        float melt=smoothstep(8.,11.5,a);
        float ash=.21*rough+.072*flow+.057*wind+.034*crack;
        float flare=pen(angle,67.,27.)-.5;
        float wall=.02-q.x+ash-2.25*neck+.29*rough+.122*flare;
        sig=max(shaft+.22*rough,wall+.231*melt)+.123*(v-.44);
        sig+=.087*crack+.23*flow*smoothstep(.12,.71,x);
        if(f>=3751)sig+=(f==3751?.56:.41)*sin(4.7*p.y+.512)+.36*rough;
        if(f==3753)sig-=.466*sin(5.3*p.y-.22)-.25*flow;
        float crest=1.-smoothstep(.01,.133,abs(neck-.105-r*.212+.18*flow));
        sig-=.30*crest;
        sig+=.188*pen(angle,151.,14.)+.15*wind;
        light=float3(.997,1.,.993);
        shadow=mix(float3(.044,.011,.034),float3(.85,.022,.013),
                   smoothstep(-.511,.185,p.x+.76*rough)*melt);
        w=f<3752?.233:.136;
        if(f==3753){shadow+=float3(-.064,.112,.116);w=.281;}
    }
    float3 ink=mix(shadow,light,smoothstep(-w,w,sig+key));
    float seam=1.-smoothstep(.003,.047,abs(sig+key));
    return saturate(ink+seam*mix(float3(-.31,.15,.51),float3(.47,-.148,-.12),
                              smoothstep(-.43,.13,p.x)));
}
float3 collisionInk(float2 uv,float3 c,float frame,float bias,float tint,float weight,float polarity){
    int f=int(round(frame));
    float2 p=(uv-.5)*float2(1.7611,1.);
    float key=(bias-.5)*1.96;
    c=saturate(c);
    float3 image;
    if(f>=557&&f<=567) image=blockPrint(c,p,f,frame-557.,key,weight);
    else if(f>=2080&&f<=2091) image=wingPrint(c,p,f,frame-2080.,key,weight);
    else if(f>=2485&&f<=2500) image=ramPrint(c,p,f,frame-2485.,key,tint);
    else if(f>=3741&&f<=3753) image=lancePrint(c,p,f,frame-3741.,key);
    else return c;
    // Negatives have independent drawn shapes. A flipped CSV sign inverts
    // the actual ink image, while lowering weight to zero fades to the cel.
    bool authoredNegative=f==558||f==559||(f>=562&&f<=564)||(f>=2082&&f<=2086)
      ||(f>=2089&&f<=2091)||(f>=2487&&f<=2494)||(f>=2497&&f<=2500)
      ||(f>=3750&&f<=3753);
    if((polarity<0.)!=authoredNegative)image=1.-image;
    return weight>=.46?image:mix(c,image,smoothstep(0.,.46,weight));
}

// Smooth exposure and chroma keys are distinct from the stylised impact
// frames. Hold paper white and absolute black fixed even at the brightest cue.
float3 timedLight(float3 c,float4 key){
    float3 x=saturate(c);
    float3 gain=exp2(key.xyz);
    x=x*gain/(1.+x*(gain-1.));
    float y=dot(x,float3(.2126,.7152,.0722));
    float3 delta=x-y;
    float d=max(max(abs(delta.r),abs(delta.g)),abs(delta.b));
    float limit=1.-.65*smoothstep(.32,.62,d);
    return saturate(x+delta*((key.w-1.)*limit));
}
