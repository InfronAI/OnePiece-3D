// A folded tunic with two overlapping lapels, embroidered hems and a
// loose split mantle. Distance along the cloth is also the wind delay.
void hem(V a,V b,V c,V d,float w,V pigment){
    V ab=mix(a,b,w),dc=mix(d,c,w);
    quad(a,ab,dc,d,pigment,FABRIC);
}
void mantle(V root,V back,V across,V up,float width,float extent,float push,Dye dye){
    // Parametric cloth bands. The two panels share the neckline and
    // separate behind the hips. The trailing tips lag shoulders by 0.32 s.
    constexpr int strips=12,steps=23;
    for(int side:{-1,1}){
        Point previous[strips+1]{};
        auto position=[&](float x,float y){
            const float travel=t-.32f*y-.046f*x;
            const float wave=travel*10.3f+x*2.92f+side*1.47f;
            const float scallop=.061f*sin(x*27+side*.18f)+.028f*cos(x*39);
            float r=extent*y*(1+(.172f*x-.13f+scallop)*sq(y));
            float spread=(.94f*x+.059f+sq(y)*(.23f+.23f*x))*width;
            float sag=r*(.86f-.52f*push)-.07f*sin(kPi*y);
            float billow=.133f*sin(wave)+.071f*sin(.49f*wave-x*2);
            float fold=.046f*(.54f+y)*sin(x*17+y*4+side*1.5f);
            return root+across*side*(spread+r*(.096f*cos(wave)+y*.17f))
                +back*(.033f+r*(.63f+.29f*push)+fold)
                +up*(.086f*(1-x)-sag+r*(billow+.29f*sq(y))-.07f*x*x+fold);
        };
        for(int row=0;row<=steps;row++){
            Point last{},old{};
            float v=float(row)/steps;
            for(int j=0;j<=strips;j++){
                float x=float(j)/strips;
                V p=position(x,v);
                V n=norm(cross(position(x+.006f,v)-p,position(x,v+.006f)-p));
                Point now{p,n},before=previous[j];
                if(row&&j){
                    V col;
                    if(admiralCast()){
                        // Crisp white Marine Admiral Justice Coat draped over both Admirals' shoulders.
                        col=rgb(0xedf1f8);
                        if(row==steps||j==strips)col=dye.fire?rgb(0x7c1724):rgb(0x1f3a66);
                        if(j==1||row==steps-2)col=dye.fire?rgb(0xb8c2d2):rgb(0xc6d3e6);
                        if(row>steps/3&&row<steps*3/4&&j>=2&&j<=4)col=rgb(0x1f2b3f); // "正義" back stroke
                    }else{
                        col=dye.fire?rgb(0x861c27):dye.lining;
                        if(row==steps||j==strips)col=dye.fire?dye.trim:dye.band;
                        if(j==1||row==steps-2)col=dye.fire?rgb(0x4b1727):rgb(0x507da6);
                    }
                    patch(last,now,before,old,col,FABRIC);
                    if(j==4||j==9){
                        V a=before.p+before.n*.001f,c=p+n*.001f;
                        streak(a,c,.002f,admiralCast()?rgb(0x7e8ea8):(dye.fire?rgb(0x471327):rgb(0x51729c)),PEN);
                    }
                }
                previous[j]=now;last=now;old=before;
            }
        }
    }
}
void pennant(V a,V back,V across,V up,float length,float width,float side,Dye d){
    V last1=O,last2=O,last3=O;
    for(int i=0;i<=26;i++){
        float h=float(i)/26,r=length*h;
        float wave=t*10.8f-h*8.5f+side*.94f;
        V p=a+back*r+up*r*(.16f*sin(wave)+.072f*cos(1.58f*wave)-.22f*h)
              +across*r*(.12f*side+.093f*cos(wave));
        float flutter=.78f*sin(.76f*wave+.32f);
        V span=norm(up+across*flutter)*width*(.88f+.26f*sin(h*3.2f));
        V top=p+span,bottom=p-span+back*(.06f*h);
        if(i){
            quad(last1,top,p,last2,d.fire?d.lining:d.band,FABRIC);
            quad(last2,p,bottom,last3,d.fire?d.cloth:d.inner,FABRIC);
            hem(last1,last2,p,top,.11f,d.trim);
        }
        last1=top;last2=p;last3=bottom;
    }
}
void coat(V hip,V neck,V forward,V side,float mass,Dye d,float drive,V draft=O,bool customCape=false,bool boundRibbon=false){
    V along=norm(neck-hip);
    V front=norm(forward-along*dot(forward,along));
    float w=mass;
    V torsoBase=admiralCast()?d.cloth:(d.fire?d.inner:d.cloth);
    loom(hip,neck,front,{{-.08f,.148f*w,.115f},{.025f,.192f*w,.137f},{.10f,.175f*w,.123f},
        {.27f,.15f*w,.108f},{.32f,.186f*w,.125f},{.38f,.17f*w,.128f},
        {.57f,.208f*w,.153f},{.73f,.255f*w,.169f},{.88f,.254f*w,.141f},
        {.97f,.19f*w,.115f},{1,.122f*w,.106f}},torsoBase,FABRIC,24,.054f,.24f,.9f);
    auto loc=[&](float z,float x,float h){return mix(hip,neck,z)+side*(w*x)+front*h;};
    if(admiralCast()){
        // Open V-collar dress shirt (navy for Kuzan, bright red-orange floral for Sakazuki).
        V vTopL=loc(.96f,-.095f,.116f),vTopR=loc(.96f,.095f,.116f),vBot=loc(.64f,0,.174f);
        tri(vTopL,vTopR,vBot,d.inner,FABRIC);
        // Double-breasted Marine suit lapels & gold buttons.
        for(int sign:{-1,1}){
            V a=loc(.99f,sign*.097f,.078f),b=loc(.91f,sign*.228f,.134f);
            V c=loc(.34f,sign*.035f,.146f),e=loc(.36f,-sign*.09f,.148f);
            V top=loc(.73f,sign*.072f,.185f),low=loc(.69f,sign*.202f,.142f);
            quad(a,b,low,top,d.cloth,FABRIC);
            quad(top,low,c,e,d.cloth,FABRIC);
            brush(a+front*.004f,top+front*.05f,e+front*.004f,.0035f,d.boot);
            for(int bIdx=0;bIdx<3;bIdx++){
                V btn=loc(.58f-.14f*bIdx,sign*.065f,.155f);
                oval(btn,{.013f,.013f,.007f},d.fire?d.trim:rgb(0x3a485e),IRON,side,along,front,8,5);
            }
            // Golden braided Marine Admiral epaulettes + hanging golden fringe tassels on both shoulders!
            V ep=loc(.93f,sign*.245f,.012f)+along*.028f;
            oval(ep,{.095f*w,.036f,.072f},d.trim,IRON,side,along,front,12,7);
            oval(ep+along*.018f,{.079f*w,.022f,.055f},rgb(0xf4da74),IRON,side,along,front,10,6);
            for(int tIdx=0;tIdx<6;tIdx++){
                float u=float(tIdx)/5.f-.5f;
                V root=ep+side*(sign*.078f*w)+front*(u*.105f);
                V tip=root-along*(.095f+.018f*sin(t*14+tIdx))+side*(sign*.032f);
                tube(root,tip,.011f,.008f,tIdx%2?d.trim:rgb(0xc69329),IRON,6);
            }
        }
        // Pink rose boutonniere pinned to Akainu's left chest lapel.
        if(d.fire){
            V rose=loc(.75f,-.112f,.166f);
            oval(rose,{.037f,.037f,.022f},d.band,FABRIC,side,along,front,10,6);
            oval(rose+front*.014f,{.022f,.022f,.014f},rgb(0xf7a2be),FABRIC,side,along,front,8,5);
        }
        // Marine suit lower tails (crisp white for Kuzan, deep crimson for Sakazuki).
        for(int sign:{-1,1}){
            V a1=loc(.14f,.088f*sign,.13f), b1=loc(.14f,.183f*sign,.035f);
            V tail=loc(-.32f+drive*.11f,sign*.26f,-.18f)+side*.046f*sin(t*10+sign);
            V c1=loc(-.24f,.21f*sign,.125f)+front*(.028f*sin(t*11+sign));
            quad(a1,b1,tail,c1,d.cloth,FABRIC);
        }
    }else{
        for(int sign:{-1,1}){
            V a=loc(.99f,sign*.097f,.078f),b=loc(.91f,sign*.217f,.132f);
            V c=loc(.29f,sign*.027f,.141f),e=loc(.32f,-sign*.11f,.143f);
            V top=loc(.716f,sign*.061f,.182f),low=loc(.679f,sign*.193f,.139f);
            quad(a,b,low,top,d.fire?d.cloth:d.lining,FABRIC);
            quad(top,low,c,e,d.fire?d.cloth:d.lining,FABRIC);
            hem(a,b,low,top,.19f,d.boot);
            hem(top,low,c,e,.19f,d.boot);
            brush(a+front*.004f,top+front*.06f,e+front*.004f,.005f,d.trim);
            // Loose tails below the waistband cover the pelvis without binding
            // the knees during a lunge.
            V a1=loc(.14f,.088f*sign,.13f), b1=loc(.14f,.183f*sign,.035f);
            V tail=loc(-.49f+drive*.17f,sign*.32f,-.26f)+side*.076f*sin(t*10+sign);
            V c1=loc(-.34f,.25f*sign,.133f)+front*(.042f*sin(t*11+sign));
            float wind=ease(.001f,.711f,len(draft));
            if(d.fire&&wind>.001f){
                // Subdivide the free hem. Bending gets stronger away from
                // the belt. Use the inboard corner as a second fixed seam.
                V rim[15]{};
                V drift=norm(draft);
                for(int j=0;j<=16;j++){
                    V l=O,r=O;
                    float u=j/16.f;
                    for(int i=0;i<=14;i++){
                        float v=i/14.f;
                        V point=mix(mix(a1,b1,v),mix(c1,tail,v),u);
                        float cycle=t*11.1f+sign*1.27f-4.13f*u-3.61f*v;
                        V fold=along*(.034f*sin(8.314f*v+cycle)+.011f*cos(cycle*2.617f))
                            +side*sign*(.043f*cos(7.19f*v+cycle)+.051f*sin(13.71f*v-6.11f*u))
                            +drift*(u*.079f)+front*(.031f*sin(12.713f*v+cycle));
                        point+=fold*(u*wind);
                        V col=d.cloth*(.791f+.191f*sin(11.31f*v-5.613f*u+sign));
                        if(i==1||j==15)col=d.trim;
                        if(i==2||j==16)col=d.inner;
                        if(i&&j)quad(l,point,rim[i],r,col,FABRIC);
                        l=point;r=rim[i];rim[i]=point;
                    }
                }
            }else{
                quad(a1,b1,tail,c1,d.fire?d.cloth:d.inner,FABRIC);
                hem(c1,a1,b1,tail,.09f,d.trim);
            }
        }
        loom(loc(.03f,0,0),loc(.239f,0,0),front,
             {{0,.209f*w,.15f},{.23f,.205f*w,.142f},{.58f,.197f*w,.148f},{1,.195f*w,.14f}},d.boot,HIDE,18);
        for(float v:{.063f,.186f}){
            loom(loc(v,0,0),loc(v+.022f,0,0),front,{{0,.218f*w,.151f},{1,.217f*w,.151f}},d.trim,IRON,20);
        }
        V brooch=loc(.138f,.061f,.144f);
        oval(brooch,{.053f,.052f,.025f},d.trim,IRON,side,along,front,8,5);
        oval(brooch+front*.021f,{.033f,.031f,.017f},d.inner,HIDE,side,along,front,6,4);
    }
    // Broad mantle and a thinner, faster ribbon give different wind speeds.
    V attachment=neck-front*.119f-along*.029f;
    V anchor=neck-front*.108f;
    if(dot(draft,draft)>.0001f){
        // Wind stretches the loose fabric behind the shoulders even when
        // the runner leans forward. Keep the original seam positions.
        front=norm(front-draft);
        side=norm(side-front*dot(side,front));
        V normal=norm(cross(side,front));
        along=dot(normal,along)<0?-normal:normal;
    }
    if(!customCape)mantle(attachment,-front,side,along,.317f*mass,d.fire?1.28f:1.13f,drive,d);
    if(!admiralCast()){
        if(!boundRibbon)pennant(anchor+side*.083f,-front,side,along,d.fire?1.12f:1.45f,.054f,1,d);
        if(!d.fire)pennant(anchor-side*.075f,-front,side,along,1.21f,.033f,-1,d);
    }
}
