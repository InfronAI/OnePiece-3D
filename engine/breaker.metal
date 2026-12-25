// Establish the geography before the very short opening exchange. The two
// painted actions come from our own Art01a. Frame 75 supplies the wide shore
// and the reflected sky beyond the working area of the closer drawing.
float3 breakwater(Image action,Image shore,float2 pt,float f,Flow flow){
    float step=.34*smoothstep(0.,3.,f)+.66*smoothstep(3.,11.,f);
    float pull=smoothstep(14.,24.,f);
    float t=f/60.;
    float2 far=float2(pt.x*.942+.043,pt.y*.836+.211);
    float3 world=readCel(shore,far);
    float2 contact=float2(.394-.039*step-.011*pull,.339-.013*step+.007*pull);
    float size=.724+.026*step+.019*pull;
    // Both arms meet on the same plane. The background drifts only
    // slightly during the recoil so the shoreline stays level.
    float2 uv=(pt-contact)/size+float2(.464,.408);
    float3 actor=readCel(action,uv);
    if(f>22.){
        float u=(f-22.)*.5;
        float2 slide=float2(.149,-.025)*u*u;
        float3 wash=0.;
        for(int j=0;j<13;j++)
            wash+=readCel(action,uv+slide*(float(j)/12.-.66),1.76+u);
        actor=mix(actor,wash/13.,.746*u*u);
    }
    float3 vapour=float3(pt.x*12.+t,pt.y*11.-t*.27,t*1.49);
    float4 rounds=billows(flow,vapour);
    float4 wisps=field(flow,vapour*3.79+2.67*rounds.zyx);
    float mask1=(1.-smoothstep(.869,.996,uv.x))*smoothstep(.001,.045,uv.x);
    float mask2=(1.-smoothstep(.812,.935,uv.y+.092*(rounds.g-.5)))*smoothstep(-.011,.033,uv.y);
    float red=smoothstep(.034,.178,actor.r-actor.b);
    float cloak=red*smoothstep(.677,.814,uv.x)*(1.-smoothstep(.961,.999,uv.x));
    world=mix(world,actor,max(mask1,cloak)*mask2);
    float2 h=(pt-contact)*float2(1.76,1.);
    float r=length(h);
    float flare=exp2(-14.3*r)*(.77+.23*rounds.y);
    world+=float3(.161,.289,.367)*flare*(.846-.72*pull);
    // Ice covers the advancing sleeve and flares at the point of contact.
    float2 edge=(uv-float2(.422,.412))*float2(1.47,2.53);
    float glaze=1.-smoothstep(.104,.176,length(edge)+.088*(wisps.x-.4));
    float bloom=max(0.,(.159+.055*step)-length(h));
    float cool=(1.-smoothstep(.062,.307,actor.r-actor.b));
    float3 pale=mix(float3(.113,.511,.947),float3(.826,.976,1.),smoothstep(.154,.784,world.g));
    world=mix(world,pale,.468*glaze*cool);
    world+=float3(.414,.646,.92)*bloom;
    // A cloud rolls away on the right while the lighter ash lifts around it.
    float2 p=pt-float2(.841+.012*t,.547-.057*step);
    float3 roll=float3(p.x*9.4-1.8*t,p.y*6.2+3.*t,t*.81+2.39);
    float4 cloud=billows(flow,roll);
    float4 curls=field(flow,roll*3.27+1.93*cloud.bgr);
    float3 lobes=float3(length(p*float2(1.,.581)),
                        length((p-float2(.011,-.252))*float2(1.17,.602)),
                        length((p-float2(.023,-.443))*float2(1.,.68)));
    float contour=min(min(lobes.x-.178,lobes.y-.174),lobes.z-.185);
    contour+=.173*(cloud.x-.516)+.062*(curls.y-.529);
    float cloakEnd=.712+.016*sin(pt.y*21.+f*.093)+.038*(curls.x-.46);
    contour=min(contour,cloakEnd-pt.x);
    float edgeSmoke=(1.-smoothstep(-.018,.012,contour))*(1.-smoothstep(.636,.702,pt.y));
    float a=smoothstep(.431,.474,.41*cloud.b+.38*cloud.y+.176*curls.w);
    float3 basalt=mix(float3(.031,.018,.081),float3(.287,.122,.159),a);
    basalt+=float3(.141,.069,.053)*smoothstep(.126,.154,.39*cloud.r-.11*curls.y);
    // Short rounded plumes roll over one another and reveal a thin
    // warm rim where the submerged lava is pushing through the smoke.
    float coal=0.;
    for(int i=0;i<8;i++){
        float a=float(i);
        float2 centre=float2(.818+.057*sin(5.4*a+t*5.),.61-.096*a-.151*t);
        float2 q=(pt-centre)*float2(1.511,1.);
        float outer=length(q)+.019*(curls.b-.5)+.038*(cloud.x-.5)-.135-.026*cos(5.9*a);
        float stroke=1.-smoothstep(.002,.007,abs(outer));
        float fill=1.-smoothstep(-.015,.02,outer);
        float lobe=fill*smoothstep(-.076,.096,q.y+.06*(curls.z-.5));
        float3 put=mix(float3(.109,.06,.083),float3(.347,.18,.193),lobe);
        put*=1.-.88*stroke;
        basalt=mix(basalt,put,.33*fill+.17*stroke);
        coal+=lobe*stroke*.58;
    }
    float heat=smoothstep(.339,.653,pt.y)*smoothstep(.701,1.,pt.x);
    basalt+=float3(.719,.353,.249)*heat*coal;
    basalt+=float3(.534,.063,.016)*heat*smoothstep(.473,.537,cloud.x+.13*curls.b);
    basalt*=1.-.63*(1.-smoothstep(.001,.009,abs(contour)));
    world=mix(world,basalt,edgeSmoke*.993);
    return world;
}

float3 openingBreaker(float3 c,float2 uv,float f,Flow flow){
    float t=f/60.;
    float strike=smoothstep(.5,10.7,f);
    float press=smoothstep(8.,16.,f);
    float pull=smoothstep(18.,24.,f);
    float x=uv.x;
    float y=uv.y;
    float2 source=float2(.357-.033*strike-.024*pull,.31);
    // Enter the shot with a wave already rearing up. Its face rapidly
    // freezes and the next crest folds against the support.
    float3 volume=float3(11.*x-2.1*t,12.*y+3.21*t,t*1.53);
    float4 n=billows(flow,volume);
    float4 fine=field(flow,volume*4.29+n.xzy*2.45);
    float4 streak=field(flow,volume*float3(1.32,5.42,2.2)+n.gbr*1.65);
    float r=length((uv-source)*float2(1.761,1.));
    float growth=.081+.139*strike+.057*press;
    float3 ice=serac(c,uv,float3(-.044,.039,5.64),.147,.175,.695,.03,flow);
    ice=serac(ice,uv,float3(.093,.142,3.93),.119,.651,.54,.02,flow);
    ice=serac(ice,uv,float3(.11+.154*press,.593-.113*strike,3.02),.146,.27,-.458,.06,flow);
    ice=serac(ice,uv,float3(.153+.143*press,.647-.076*strike,2.43),.103,.84,-.99,.04,flow);
    float height=.47-.67*x+.129*(n.b-.5)+.038*(fine.r-.5);
    float rift=(1.-smoothstep(.018,.084,x-.116-.094*strike+.151*(y-.524)));
    float2 head=(uv-float2(.31-.027*strike,.258))*float2(1.661,1.);
    float shield=smoothstep(.047,.139,length(head));
    float drift=smoothstep(.474,.736,y+.098*(n.w-.5));
    float haze=smoothstep(-.02,.136,height)*smoothstep(.0,.174,y);
    float3 glint=float3(.589,.9,.999);
    ice+=glint*(.062+.081*streak.w+.092*haze);
    float wet=1.-smoothstep(.663,.698,y+.035*(n.g-.404));
    float opacity=saturate(rift+drift*(1.-smoothstep(.241,.342,x)))*wet*shield;
    c=mix(c,ice,opacity*.914);
    float2 wave=(uv-float2(.264-.036*strike,.49))*float2(1.76,1.);
    float rebound=length(wave)-growth;
    float edge=abs(rebound+.059*(n.x-.58)+.034*(fine.z-.57));
    float rim=1.-smoothstep(.004,.018,edge);
    float foam=rim*saturate(.76*wet+.53*drift)*(.73+.4*fine.x);
    float arc=smoothstep(.344,.458,y+.08*n.z);
    c=mix(c,float3(.834,.987,1.),saturate(foam*arc*.82));
    c+=glint*.17*exp2(-16.*edge)*arc;
    float thrust=exp2(-143.*r*r)*(.481+.306*sin(t*19.))*shield;
    float2 pt=(uv-source)*float2(1.76,1.);
    float rays=ink(atan2(pt.y,pt.x),floor(f*.333)+1.,43.);
    c+=float3(.441,.678,.91)*thrust*(.09+2.3*pow(rays,8.4));
    // Far lava and its broken specular path over the three wave fronts.
    float2 p=uv-float2(.941,.655);
    c=furnace(c,p*float2(1.76,1.),.067+.014*strike,.115,t+.23,.91,flow);
    float sea=smoothstep(.59,.718,y+.022*(n.y-.44));
    float v=(y-.641)*(.92+.08*n.y);
    float wind=t*(.55-.19*v);
    float3 surf=float3(x*6.15+wind,27.*v-4.45*wind,t*.746);
    float4 curl=billows(flow,surf);
    float4 ripple=field(flow,surf*float3(3.7,2.17,1.3)+curl.bgr*1.73);
    float line=curl.g+.36*(ripple.b-.5)+.08*sin(27.*x+.9*wind);
    float bright=smoothstep(.513,.59,line);
    float mirror=1.-smoothstep(.04,.223,abs(x-.88-.124*(curl.x-.46)+.134*v));
    float3 body=mix(float3(.027,.247,.64),float3(.107,.689,.976),smoothstep(.13,.64,c.g));
    float3 bank=mix(float3(.747,.029,.066),float3(1.,.639,.122),bright);
    float3 water=mix(body,bank,mirror*.921);
    float glimmer=smoothstep(.668,.77,line)*smoothstep(.29,.642,ripple.y);
    water=mix(water,mix(float3(.85,.977,1.),float3(1.,.95,.571),mirror),glimmer*.937);
    float sheet=abs(v-.06-.051*sin(23.*x-4.1*t)-.047*(ripple.x-.5)-.141*(curl.z-.535));
    float lace=1.-smoothstep(.002,.018,sheet);
    c=mix(c,water,sea*(.591+.267*mirror));
    c+=sea*glint*(.281*lace+.149*bright+.134*c.r);
    c+=float3(.169,.039,.016)*mirror*smoothstep(.196,.462,y);
    float shadow=1.-smoothstep(.04,.473,abs(x-.742));
    c*=1.-.089*pull*shadow;
    float end=smoothstep(22.,25.,f);
    float2 shadowFall=float2(x-.729,y-.472)*float2(.93,1.);
    float wipe=1.-smoothstep(.032,.74,length(shadowFall)+.054*(n.y-.5));
    c=mix(c,float3(.209,.115,.133),wipe*end*.219);
    return c;
}
