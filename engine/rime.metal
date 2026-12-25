// Render rigid crystal prisms separately so that their own depth buffer
// decides which pieces obscure the others. The base texture is Art16a #75.
struct RimeCorner {float4 clip, drawing, facet, impulse;};
struct RimePoint {
    float4 clip [[position]];
    float4 drawing, facet, impulse;
};
vertex RimePoint rimeVertex(const device RimeCorner *points [[buffer(0)]], uint i [[vertex_id]]){
    RimeCorner v=points[i];
    return RimePoint{v.clip,v.drawing,v.facet,v.impulse};
}
// SHELF
// PINIONS
// FLIGHT
float4 rimePigment(RimePoint pt,Image bed,Flow flow,constant ShelfCues& shore){
    if(pt.drawing.w>11.5&&pt.drawing.y==107.){
        float3 n=pt.facet.xyz;
        if(pt.drawing.z<0.)n=-n;
        float3 hot=furnaceSkin(pt.impulse.xyz,n,pt.facet.w,pt.drawing.z,int(pt.drawing.x+.5),flow);
        float wet=smoothstep(.1,.93,-pt.impulse.z*.17);
        float sheen=smoothstep(.131,.579,n.y+.21*n.z);
        hot=mix(hot,float3(.891,.187,.123),wet*.171);
        hot+=float3(.041,.019,.011)*sheen;
        float fade=smoothstep(4.581,10.743,-pt.impulse.z);
        hot=mix(hot,float3(.597,.071,.067),fade*.571);
        float mixin=pt.impulse.w*(1.-fade);
        return float4(hot*mixin,mixin);
    }
    if(pt.drawing.w>11.5)return flightFace(pt,flow);
    if(pt.drawing.w>9.5)return quillFace(pt);
    if(pt.drawing.w>4.5)return shelfFace(pt,bed,flow,shore);
    if(pt.drawing.w>3.5){
        // The figures use the same independent depth and coverage target.
        // Their normals, materials and anatomically solved poses come from
        // the full-size geometry pass. Rim light separates them from mist.
        float3 normal=pt.facet.xyz;
        float3 pigment=pt.impulse.xyz;
        bool fire=pt.drawing.y>.5;
        float3 rim=fire?float3(1.,.264,.058):float3(.32,.878,1.);
        float side=dot(normal,normalize(float3(fire?.761:-.762,.68,.186)));
        float value=.594+.19*smoothstep(-.44,.21,side)+.253*step(.338,side);
        float3 actor=pigment*value;
        actor+=rim*(.157+.374*step(.813,side))*saturate(side);
        actor+=float3(.026,.041,.079)*(1.-value);
        if(pt.drawing.x==3.)actor=mix(actor,rim,.73);
        float a=pt.drawing.z;
        return float4(actor*a,a);
    }
    float2 st=pt.drawing.xy;
    float2 mount=float2((st.x-9./1040.)/.761,st.y);
    float heat=pt.impulse.x;
    float age=pt.impulse.y;
    float stress=pt.impulse.z;
    float frame=pt.impulse.w;
    float f=(frame-3754.)/60.;
    float k=pt.facet.w;
    float3 n=pt.facet.xyz;
    float2 at=(st-.5)*float2(1.77778,1);
    float dist=length(at-float2(.091,-.003));
    float pulse=envelope(frame,3810.,4.5);
    if(pt.drawing.w<-.5){
        // The foam and steam visible behind a dislodged portion of wing.
        float3 q=float3(at*4.63+float2(.45,.87)*f,f*.68+5.22);
        float4 field1=billows(flow,q);
        float4 field2=billows(flow,q*4.78+field1.rbg*1.81);
        float a=smoothstep(.292,.752,field1.g+.24*(field2.x-.5));
        float3 water=mix(float3(.036,.134,.262),float3(.328,.656,.924),a);
        float smoke=smoothstep(.46,.51,field1.b+.42*(field2.r-.5)+.132-.48*dist);
        water=mix(water,float3(.736,.836,.964),smoke*.781);
        float warmth=smoothstep(-.64,.18,at.x);
        float3 flash=mix(float3(.646,.163,.095),float3(1.,.742,.56),a);
        water=mix(water,flash,warmth*(.186+.762*smoke));
        water+=float3(.744,.487,.226)*pulse*exp2(-5.*dist);
        return float4(water,1.);
    }
    float3 dye=readCel(bed,float2(min(.574,mount.x),mount.y));
    float blade=smoothstep(.54,.605,mount.x);
    float keel=.507-.012*(mount.x-.574)-.007*sin(14.*(mount.x-.53));
    float channel=mount.y-keel;
    float arc=1.-smoothstep(.0004,.0047,abs(channel));
    float3 beak=mix(float3(.999,.831,.521),float3(.989,.417,.107),smoothstep(-.039,.022,channel));
    beak=mix(beak,float3(1.,.986,.861),smoothstep(.004,.046,-channel));
    beak=mix(beak,float3(.429,.064,.043),.889*arc);
    dye=mix(dye,beak,blade);
    float dissociate=smoothstep(.001,.027,age);
    float front=1.-step(.5,pt.drawing.w);
    float shininess=dot(n,normalize(float3(-.43,-.54,-.68)));
    float spark=pow(saturate(shininess),14.);
    float facing=smoothstep(-.83,.48,dot(n,normalize(float3(.864,-.56,.121))));
    float cold=.21+.51*facing+.283*k;
    float3 body=mix(float3(.027,.102,.298),float3(.169,.713,1.),cold);
    float3 glow=mix(float3(.762,.034,.021),float3(1.,.537,.176),saturate(cold-.125+.33*k));
    float thermal=smoothstep(.02,.941,heat+.276*(k-.5)+.146*facing+.247*dissociate);
    float4 grit=field(flow,float3(st*float2(93.,51.),4.91));
    float4 vein=field(flow,float3(st*float2(29.,18.),8.36)+.61*grit.zyx);
    float seam=smoothstep(.36,.58,.712*vein.x+.295*grit.y);
    float radiance=dot(dye,float3(.25,.64,.11));
    float3 shade=mix(body,glow,thermal);
    float3 bounce=mix(float3(.319,.626,.931),float3(1.,.561,.211),thermal);
    shade+=bounce*(.284*seam+.124*k+.22*facing);
    shade=mix(shade,float3(.984,.839,.762),dissociate*.216*smoothstep(.225,.564,k)*heat);
    float3 tint=mix(float3(.25,.663,.987),float3(.989,.393,.04),thermal);
    float3 edge=mix(float3(.818,.99,1.),float3(1.,.911,.682),thermal);
    float rim=pt.drawing.z;
    float aa=clamp(fwidth(rim),.26,1.55);
    float margin=.072+.207*stress+.091*heat+.143*dissociate;
    rim+=.33*(grit.z-.5);
    float cut=1.-smoothstep(margin-.35*aa,margin+.72*aa,rim);
    float bevel=1.-smoothstep(.29,2.6+1.12*heat,rim);
    float3 ink=mix(dye,mix(dye*tint,shade,.39),.143+.271*stress);
    ink+=float3(.016,.164,.117)*(.23+.72*radiance)*(1.-thermal);
    ink+=float3(.156,.071,.006)*heat*seam;
    ink+=tint*(spark*.29+.169*heat)+float3(.086,.026,.004)*heat;
    float eye=1.-smoothstep(.019,.096,length((mount-float2(.54,.479))*float2(1.46,1.)));
    ink=mix(ink,dye,.873*eye);
    float partial=stress*(.14+.52*seam)*(.49+.48*min(1.,k+.16))*(1.-.89*eye);
    float3 rgb=mix(ink,shade,1.-(1.-dissociate*.936)*front);
    float feather=smoothstep(.11,.51,mount.x)*(1.-smoothstep(.47,.57,mount.x));
    rgb=mix(rgb,dye*(.94+.137*radiance),.481*feather*(1.-dissociate));
    rgb+=tint*(.134*bevel+.48*spark)*(.17+.83*stress)*(.31+.69*seam);
    rgb=mix(rgb,edge,cut*max(.01+.83*partial,dissociate*(.48+.37*seam)));
    rgb+=edge*(.104+.119*k)*bevel*dissociate;
    rgb=mix(rgb,beak,blade*.913*(1.-dissociate));
    rgb+=float3(.58,.368,.242)*pulse*exp2(-2.3*dist);
    return float4(rgb,1.);
}

#ifdef PERFORMANCE_PASS
// Emit only the visible rigid character surfaces, with the same depth test
// and MSAA coverage as the colour pass. An ice shard hiding a cheek also
// hides its ink. The travel of a limb never depends on optical flow.
struct Inking {
    float4 paint [[color(0)]];
    half4 form [[color(1)]];
};
fragment Inking rimeFragment(RimePoint pt [[stage_in]],Image bed [[texture(0)]],Flow flow [[texture(1)]],
                             constant ShelfCues& shore [[buffer(0)]]){
    float4 paint=rimePigment(pt,bed,flow,shore);
    int group=int(pt.drawing.y+.5), mat=int(pt.drawing.x+.5);
    bool solid=(group==0||group==2||group==109||group==112||group==113);
    bool actor=pt.drawing.w>11.5 && solid && (mat==0||mat==4||(mat>=11&&mat<=16));
    half4 shape=half4(0.);
    if(actor){
        float3 n=pt.facet.xyz*(pt.drawing.z<0.?-1.:1.);
        shape=half4(half2(n.xy),half(1./max(.0001,pt.clip.w)),half(1.));
    }
    return {paint,shape};
}
#else
fragment float4 rimeFragment(RimePoint pt [[stage_in]],Image bed [[texture(0)]],Flow flow [[texture(1)]],
                             constant ShelfCues& shore [[buffer(0)]]){
    return rimePigment(pt,bed,flow,shore);
}
#endif

// Layer the approach behind the falling wing. The wolf keeps its upper
// silhouette while the original forge guard breaks through a breathing space.
// Local contour of the teeth on the unlit Art16a #75 plate, measured
// in 784 by 441 drawing units. Replacing the area between the jaws leaves
// the dark contact ink on the incisors. Neither edge moves with the wing.
float openMouth(float2 pt){
    constexpr float2 edge[]={
        {583,-39},{464,33},{439,73},{416,91},{365,81},{324,71},{310,72},
        {304,79},{306,94},{310,111},{316,124},{318,147},{322,155},{325,136},{332,162},
        {338,135},{344,154},{352,166},{356,145},{365,157},{372,148},{383,164},
        {392,157},{397,168},{402,163},{410,179},{416,166},{431,179},{441,170},
        {449,185},{452,201},{455,219},{452,238},{443,255},{433,259},{421,252},
        {418,262},{410,258},{408,269},{399,263},{395,276},{382,270},{384,285},
        {367,265},{361,288},{358,279},{353,285},{346,275},{342,303},{347,316},{354,324},{372,327},{411,304},
        {437,302},{453,315},{435,328},{413,371},{409,394},{422,413},{438,465}
    };
    float2 at=pt*float2(784.,441.);
    float cover=0.;
    if(at.x<303.)return 1.;
    if(at.x>514.)return 0.;
    for(uint j=1;j<sizeof(edge)/sizeof(edge[0]);++j){
        float2 a=edge[j-1],b=edge[j];
        float x=saturate((at.x-a.x)/(b.x-a.x));
        float incidence=mix(a.y,b.y,x);
        cover+=smoothstep(incidence-1.1,incidence+1.1,at.y)*(smoothstep(a.x-1.,a.x+1.,at.x)-smoothstep(b.x-1.,b.x+1.,at.x));
    }
    return saturate(1.+cover)*(1.-smoothstep(448.,514.,at.x));
}
float3 rimeBed(Image image,Image guard,float2 pt,float frame,Flow flow){
    if(frame>=3822.){
        float k=fmod(frame-3822.,5.);
        frame+=.951*(2.5*min(k,2.)-k);
    }
    float3 c=readCel(guard,pt);
    float reveal=smoothstep(3810.,3827.,frame);
    float3 moving=readCel(image,pt);
    float right=smoothstep(.621,.857,pt.x);
    float low=smoothstep(.75,.84,pt.y)*smoothstep(.579,.731,pt.x);
    float mask=saturate(max(right,low))*(1.-smoothstep(3800.,3815.,frame));
    c=mix(c,moving,mask);
    // Keep open water visible between both rows of teeth after
    // the mantle has moved into its independent 3D projection.
    float2 slot=pt-float2(.397,.487);
    float gap=openMouth(pt);
    float4 bank=billows(flow,float3(pt*float2(7.419,4.831)+float2(.051,.014)*(frame-3754.),3.611));
    float4 crest=field(flow,float3(pt*float2(24.13,19.93),.079*frame)+1.674*bank.yxz);
    float strength=saturate(.588*bank.y+.417*crest.z);
    float3 strait=mix(float3(.091,.179,.296),float3(.394,.647,.877),strength);
    float haze=smoothstep(.07,.521,pt.x)*exp2(-21.*slot.y*slot.y);
    strait=mix(strait,float3(.981,.279,.127),haze*.347*smoothstep(.273,.751,strength));
    float3 darken=float3(.049,.029,.027)*smoothstep(.097,.213,abs(slot.x));
    float3 horizon=readCel(guard,float2(.379,.057)+float2(.021,.017)*(bank.yz-.5));
    strait=mix(strait,horizon*float3(.897,1.017,1.191),.657*(1.-smoothstep(.089,.374,pt.y)));
    strait+=float3(.096,.149,.216)*smoothstep(.531,.89,pt.y);
    c=mix(c,strait-darken,gap);
    float3 q=float3((pt-float2(.625,.493))*float2(14.,8.)+float2(.032,.016)*(frame-3809.),.012*frame);
    float4 broad=billows(flow,q);
    float4 fleck=field(flow,q*5.73+1.71*broad.gbr);
    float wash=.32*(broad.g-.5)+.127*(fleck.b-.5);
    float cloud=smoothstep(3800.,3816.,frame);
    float2 p=(pt-float2(.672,.553))*float2(1.7,1.);
    float len=length(p*float2(.81,1.26));
    float brim=(1.-smoothstep(.041,.306,len-.083*reveal+wash))*cloud;
    float3 smoke=mix(float3(.553,.034,.013),float3(1.,.753,.607),
                     smoothstep(.19,.67,.74*broad.x+.24*fleck.b));
    smoke=mix(smoke,float3(.899,.786,.802),.51*reveal*smoothstep(.27,.73,broad.r));
    c=mix(c,smoke,brim*.836);
    float zoom=.436+.036*reveal;
    float2 uv=(pt-float2(.727-.023*reveal,.466))/zoom+float2(.583,.365);
    float3 face=readCel(image,uv);
    float3 reflected=float3(.076,.046,.027)*smoothstep(.063,.731,face.r);
    face+=reflected;
    float radius=length((uv-float2(.739,.411))*float2(1.21,.928));
    float edge=radius+.53*wash;
    float inside=(1.-smoothstep(.273,.437,edge))*smoothstep(.415,.491,uv.x);
    inside*=smoothstep(.014,.117,uv.y)*(1.-smoothstep(.782,.93,uv.y));
    inside*=1.-smoothstep(.887,1.02,uv.x);
    float glow=envelope(frame,3814.,5.3);
    c=mix(c,face,saturate(inside*reveal*1.27));
    float extend=smoothstep(3800.,3822.,frame);
    float2 fist=pt-float2(.619-.123*extend,.511+.027*extend);
    float curl=(frame-3801.)/60.;
    c=furnace(c,fist*float2(1.77778,1.),.028+.043*extend,.26*extend+.039,
              .107+curl,.914*smoothstep(3802.,3815.,frame),flow);
    float energy=smoothstep(3806.,3818.,frame)*exp2(-38.*dot(fist,fist));
    c+=float3(.217,.056,.014)*energy+float3(.412,.274,.146)*glow*brim;
    return c;
}

// Condensation on the returning forearm. Roll over the cuff and spread
// from the wrist so the contact point and the guard's eye stay clear.
float3 vapourRing(float3 c,float2 pt,float frame,Flow flow){
    float t=frame-3809.;
    if(t< -3.)return c;
    if(t>13.)t+=.913*(min(2.,fmod(t-13.,5.))*2.5-fmod(t-13.,5.));
    float2 local=(pt-float2(.697,.642))*float2(1.7778,1.);
    float angle=.249;
    float2 q=float2(dot(local,float2(cos(angle),sin(angle))),dot(local,float2(-sin(angle),cos(angle))));
    float hit=smoothstep(3807.,3816.,frame);
    q.x-=.139*(1.-hit);
    float3 axis=float3(q*float2(7.441,9.411)+float2(-.079,.011)*t,.021*t);
    float4 fog=billows(flow,axis);
    float4 ash=field(flow,axis*3.119+1.331*fog.yxz);
    float4 flare=field(flow,axis*8.191+1.961*ash.zyx);
    float ripple=.147*(fog.r-.527)+.067*(ash.x-.447)+.027*(flare.w-.41);
    float radius=length(q*float2(1.041,1.473))+.721*ripple;
    float d=radius+.044*sin(t*.107+1.797*ash.z);
    float edge=1.-smoothstep(.01,.097,abs(d-.117-.056*hit));
    float core=1.-smoothstep(.061,.22,d);
    float v=.571*fog.g+.313*ash.g+.194*flare.y;
    float white=smoothstep(.238,.727,v);
    float3 steam=mix(float3(.569,.174,.183),float3(1.,.879,.823),white);
    float3 cinder=mix(float3(.487,.017,.021),float3(.999,.541,.071),white);
    float mask=smoothstep(3806.,3817.,frame)*smoothstep(.357,.757,v+.117*ash.y);
    float3 hot=mix(cinder,steam,.814*smoothstep(.11,.961,white+.241*edge));
    float cover=mask*(.578*edge+.547*core);
    float burnoff=.381+.487*hit;
    float2 lead=q+float2(.277,-.089);
    float aura=exp2(-94.*dot(lead,lead));
    float w=smoothstep(.019,.317,abs(q.x+.47));
    // The stream separates as it reaches the guard. Leave an opening
    // to read the eyebrow and the return of the shoulder behind it.
    float2 head=(pt-float2(.762,.513))*float2(1.47,1.);
    float through=smoothstep(.071,.141,length(head)+ripple*.327);
    w*=mix(1.,.063+.924*through,smoothstep(3817.,3825.,frame));
    float3 result=mix(c,hot,saturate(cover*burnoff+.37*core*hit)*w);
    result+=float3(.177,.096,.021)*aura*(.271+white)*hit;
    return result;
}
