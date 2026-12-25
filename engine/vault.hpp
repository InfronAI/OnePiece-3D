#pragma once
#include "plunge.hpp"

// Reverse to the waterline. The projectile order and speed are inherited
// from the preceding shot. The last lance lodges in a rotating ledge.
struct Vault {
    enum Material {STONE_FLOOR=42,SKYLINE,SPRAY};
    static constexpr int first=429,block=445,start=456,leap=478,peg=488,land=492,off=503,stop=520;
    static constexpr float sole=Counterturn::soleLevel;
    static float clock(int f){
        static constexpr float marks[][2]={
            {429,429},{430,430},{431,431},{432,432.379f},{435,433.683f},
            {436,434.237f},{437,435.449f},{438,438},{439,439.18f},{440,440.661f},
            {441,441.831f},{442,442.963f},{443,443.533f},{444,444.178f},{445,445},
            {446,445.674f},{447,447.37f},{448,448.719f},{450,451.03f},{452,453.483f},
            {453,453.841f},{454,454.371f},{455,454.826f},{456,455.281f},{457,456.783f},
            {458,457.931f},{459,459.111f},{461,461},{462,462.16f},{464,463.496f},
            {465,464.041f},{466,464.867f},{467,467},{468,468.091f},{470,470.14f},
            {472,472.721f},{473,473},{474,473.619f},{475,474.211f},{476,475.076f},
            {477,476.758f},{478,478},{480,480.593f},{482,483.248f},{485,485.131f},
            {486,485.917f},{487,487.13f},{488,488},{490,489.971f},{492,492},
            {493,492.397f},{496,493.933f},{497,494.978f},{498,496.291f},{499,498.162f},
            {500,499.483f},{503,499.909f},{504,503.073f},{505,503.627f},{506,504.143f},
            {507,504.846f},{509,506.396f},{511,508.547f},{512,510.181f},{513,511.711f},
            {514,513.499f},{515,514.968f},{516,516},{517,517.14f},{518,518},{519,519}};
        for(size_t i=1;i<sizeof(marks)/sizeof(*marks);i++){
            auto a=marks[i-1],b=marks[i];
            if(f<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],f));
        }
        return float(f);
    }
    static float early(int frame){
        return frame>first&&frame<stop?mix(clock(frame),clock(frame-1),.493f):clock(frame);
    }
    static V base(){return Plunge::reef();}
    static V perch(){return base()+V{-5.321f,1.113f,-.04f};}
    static float pitch(float f){
        V gap=Plunge::end(4)-perch();
        float before=atan2f(gap.y+.012f,gap.x);
        return before+( .057f-before)*ease(488,501,f)-.249f*ease(502,515,f);
    }
    static V deck(V p,float f){return perch()+turn(p-perch(),Z,pitch(f));}
    static V location(float f){
        V run=base()-X*(2.28f*ramp(start,leap,f));
        if(f<=leap)return run;
        if(f<land)return Plunge::arc(run,perch(),37.f,ramp(leap,land,f));
        float t=max(0.f,(f-off)/26.9f);
        return perch()+V{-11.93f,7.51f,.36f}*t-Y*(4.905f*t*t);
    }
    // A blade of basalt rises above the far edge. Construct a real
    // landing face for the ricochet at the waterline and fold its two flanks
    // back into the rock. Keep the central part of the face planar.
    static constexpr int ricochet=461,embed=467;
    static V stone(){return perch()+V{1.537f,-.153f,-1.674f};}
    static V follow(V p,float f){
        // The last bolt shears the rear spur away. It carries the blue
        // splinter down with it as the load transfers to the front ledge.
        float a=max(0.f,(f-peg)/60.f);
        V shift=V{.631f,-8.117f,-1.84f}*a-Y*(.5f*9.81f*a*a);
        return stone()+shift+turn(p-stone(),Z,-1.481f*a);
    }
    static V normal(){return norm(V{.871f,.491f,.153f});}
    static V upRock(){return norm(cross(Z,normal()));}
    static void fin(Scene& s,float f){
        V n=normal(),a=upRock(),b=cross(n,a);
        constexpr int bands=9,rings=17;
        V prev[bands+1]{},back[bands+1]{};
        for(int i=0;i<=rings;i++){
            float t=(i-8.f)/7.f;
            float height=1.337f*t;
            V l=O,r=O,u=O,v=O;
            for(int j=0;j<=bands;j++){
                float x=2.f*j/bands-1.f;
                int k=i*111+j*331;
                float broken=ease(.24f,.819f,fabsf(t))+.531f*ease(.423f,.827f,fabsf(x));
                float bevel=.324f*ease(.681f,1.f,t)+.106f*sq(x);
                float d=broken*(.044f*sn(k)-bevel);
                float y=height+broken*(.067f*sn(k+1)-.379f*bevel);
                float side=x*(.317f-.037f*t)+.046f*broken*sn(k+3);
                V p=stone()+a*y+b*side+n*d;
                V q=p-n*(1.274f-.447f*t+.077f*sn(k+4))+.017f*a;
                p=follow(p,f);q=follow(q,f);
                auto quad=[&](V a,V b,V c,V d){s.quad(a,b,c,d,rgb(white),STONE);};
                if(i&&j){
                    quad(r,l,p,prev[j]);quad(v,back[j],q,u);
                }
                if(j&&(i==0||i==rings))quad(l,u,q,p);
                if(i&&(j==0||j==bands))quad(prev[j],p,q,back[j]);
                r=prev[j];l=p;prev[j]=p;
                v=back[j];u=q;back[j]=q;
            }
        }
    }
    static V chip(float f){
        if(f<=embed)return Plunge::arc(Plunge::end(2),stone(),embed-ricochet,ramp(ricochet,embed,f));
        return follow(stone()-normal()*(.001f+.193f*ease(embed,embed+2,f)),f);
    }
    static void splinter(Scene& s,float f){
        if(f<=ricochet)return;
        V pin=chip(f),end=follow(stone()+normal(),f)-follow(stone(),f);
        V tangent=norm(mix(norm(V{.629f,.107f,.754f}),end,ramp(ricochet,embed,f)));
        V a=norm(cross(tangent,Z)),b=cross(tangent,a);
        float size=.937f*(.51f+.49f*ease(ricochet,ricochet+2,f));
        s.loom(pin-tangent*.0011f,pin+size*tangent,a,
               {{0,.085f,.066f},{.16f,.121f,.097f},{.27f,.098f,.071f},
                {.57f,.057f,.038f},{1,.0001f,.0001f}},rgb(white),ICE,7,.002f,.471f);
        for(int j=0;j<6;j++){
            V spine=a*cos(.733f+j*2.39f)+b*sin(.733f+j*2.39f);
            V p=pin+tangent*.171f+.069f*spine;
            V q=pin+tangent*(.345f+.189f*rnd(j))+.131f*spine;
            s.crystal(p,q,.036f,.67f,j+19);
        }
    }
    static void platform(Scene& s,float f){
        V p=perch();
        V a=p+V{-.959f,0,-2.167f};
        V b=a+Z*3.128f,c=b+X*2.653f,d=c-Z*1.922f;
        V sink=Y*4.013f;
        s.quad(a,b,c,d,rgb(white),BASALT);
        for(auto edge:{std::pair{a,b},std::pair{b,c},std::pair{c,d},std::pair{d,a}}){
            V m=edge.first,n=edge.second;
            s.quad(m,n,n-sink,m-sink,rgb(white),STONE);
        }
        for(int j=0;j<27;j++){
            int k=187+j*121;
            float h=.156f+.337f*rnd(k+4);
            V gap=j<19?V{-.97f+2.47f*(j/18.f),0,1.01f}:V{-.98f,0,1.04f-.349f*(j-19)};
            s.crag(p+gap-Y*2.813f,Y*(2.519f+.219f*rnd(k+7))-.34f*X,X,Z,h,.372f,true,k);
        }
        for(auto& v:s.vertices){v.p=deck(v.p,f);v.n=turn(v.n,Z,pitch(f));}
        fin(s,f);
        V o=base()+V{-3.427f,0,-1.38f};
        V b1=o+Z*2.712f,c1=b1+X*4.794f,d1=c1-Z*2.712f;
        s.quad(o,b1,c1,d1,rgb(white),BASALT);
        for(auto edge:{std::pair{o,b1},std::pair{b1,c1},std::pair{c1,d1}}){
            V a=edge.first,b=edge.second;
            s.quad(a,b,b-Y*2.413f,a-Y*2.413f,rgb(white),STONE);
        }
        for(int j=0;j<49;j++){
            int k=7031+13*j;
            V p=o+V{j*.101f,-1.144f,2.611f+.21f*sn(k)};
            float w=.114f+.43f*rnd(k+1);
            s.crag(p,Y*(1.031f+.168f*rnd(k+5))-.164f*X,X,Z,w,.47f,true,k);
        }
    }
    // Three ridgelines run along the inlet, lower on the near side.
    // Their crests have both a long fracture and short raised facets.
    static void shoreline(Scene& s){
        constexpr int n=90,rows=15;
        for(int h=0;h<3;h++){
            V prev[rows+1]{};
            for(int i=0;i<=n;i++){
                float u=i*.354f+h*1.673f;
                float high=.647f+.274f*sin(u*1.34f)+.162f*sin(u*3.791f)+.12f*sn(i+481*h);
                float crest=.423f+.124f*sin(u*2.173f)+.041f*sn(i+3814*h);
                V l=O,r=O;
                for(int j=0;j<=rows;j++){
                    int k=23134+i*1911+h*87+j*881;
                    float v=j/float(rows),hill=max(0.f,1.f-1.87f*fabsf(v-crest));
                    float y=(high*(.765f+h*.467f)+.091f*sn(k))*hill-.619f-.211f*sq(v);
                    V p=base()+V{(i-56)*.451f-.847f*hill+.096f*sn(k+2),y,-5.287f-4.381f*h+3.874f*(v-.51f)};
                    if(i&&j)s.quad(r,l,p,prev[j],rgb(white),FROST);
                    r=prev[j];l=p;prev[j]=p;
                }
            }
        }
    }
    static void wall(Scene& s,float f){
        shoreline(s);
        if(f>517){
            float t=ramp(517.99f,520.663f,f);
            s.crag(base()+V{-9.f,10.641f-t*14.711f,-2.327f},Y*7.751f-X*2.33f,X,Z,4.841f,4.171f,false,13);
        }
    }
    static float spread(float f){return ease(431,437,f)-ease(438,447,f);}
    static V wrist(float f){
        float side=spread(f),recover=ease(448,458,f);
        V hand=base()+V{-.348f+.784f*side,1.641f-.461f*side,.039f-.27f*side};
        V contact=Plunge::end(1)+norm(Plunge::velocity(1,block))*.153f;
        hand=mix(hand,contact,ease(437,445,f));
        hand+=V{-.631f,.439f,.274f}*ease(block,452,f);
        return mix(hand,location(f)+V{-.617f,.913f,.21f},recover);
    }
    static void guard(Scene& s,float f){
        Scene::Act pose;
        V origin=location(f);
        float side=spread(f),punch=ease(438,447,f);
        float deflect=ease(445,452,f);
        float settle=ease(451,457,f);
        float run=ease(451,457,f);
        float duck=ease(432,439,f)-ease(440,446,f);
        float crouch=ease(486,493,f);
        float spring=ease(500,504,f);
        float flight=ease(502,510,f);
        V facing=norm(-X+Z*(.85f-.769f*side-.477f*punch+.511f*deflect-.914f*settle+.313f*spring));
        pose.draft=V{1.127f,.184f+.398f*cos(.361f*(f-434.f)),-.314f}*ease(431,435,f);
        pose.draft+=V{.416f,.479f,-.214f}*(ease(446,449,f)-ease(453,459,f));
        pose.punch=.513f-.336f*side+.29f*punch-.367f*deflect-.067f*run;
        pose.energy=.827f+.117f*punch-.329f*ease(leap-2,leap+3,f);
        pose.turn=-.381f+.78f*side-.643f*punch+1.481f*deflect-.889f*settle-.243f*run;
        pose.crouch=.441f+.114f*duck-.27f*side+.037f*punch-.077f*deflect-.121f*run+.22f*ease(leap-2,leap+3,f)+.437f*crouch-.68f*spring;
        pose.lean=-.201f+.39f*side-.223f*punch+.293f*deflect-.402f*run+.174f*ease(leap-2,leap+3,f)+.447f*spring+.286f*duck+.191f*ease(451,465,f)-.21f*ease(477,486,f);
        pose.tilt=-.231f+.54f*side-.125f*punch-.24f*deflect+.14f*run;
        pose.lock=f<start;
        pose.target=wrist(f);
        pose.run=flight*.78f;
        pose.stride=1.f+(f-start)/22.f;
        pose.brace=pose.footLock=true;
        V heel=base()+Y*sole;
        pose.toe=heel+V{-.219f,0,.274f};
        pose.support=heel+V{.311f,0,-.271f};
        // Take the recovery step first. The rear sole cannot lift until
        // the other tread is down and carrying the load.
        float preparation=ease(448,453,f);
        pose.toe=mix(pose.toe,heel+V{-.38f,0,.114f},preparation)+Y*.079f*sin(kPi*preparation);
        pose.support=mix(pose.support,heel+V{.375f,.221f,-.114f},ease(453,start,f));
        if(f>=start&&f<leap){
            facing=-X;
            pose.brace=pose.footLock=false;
            origin+=Y*(sole-.102f);
            pose.run=1.f;
        }
        if(f>=leap){
            float a=sin(kPi*ramp(leap,land,f));
            float b=ramp(leap,land,f);
            V level=origin+Y*sole;
            pose.toe=level+V{-.38f+.139f*b-.33f*flight,.654f*a+.21f*flight,.114f+.017f*b};
            pose.support=level+V{.31f+.214f*a+.215f*flight,.171f*(1.f-b)+.131f*a+.41f*flight,-.141f};
        }
        if(f<436){
            auto a=Plunge::stance(f);
            float u=ease(431,435,f);
            // Hold the overhead defence across the cut before drawing
            // the wrist down. Both views use the same planted feet.
            pose.target=mix(a.act.target,pose.target,u);
            pose.turn=mix(a.act.turn,pose.turn,u);
            pose.energy=mix(a.act.energy,pose.energy,u);
            pose.punch=mix(a.act.punch,pose.punch,u);
            pose.crouch=mix(a.act.crouch,pose.crouch,u);
            pose.lean=mix(a.act.lean,pose.lean,u);
            pose.tilt=mix(a.act.tilt,pose.tilt,u);
            pose.spread=mix(a.act.spread,pose.spread,u);
            facing=norm(mix(a.heading,facing,u));
        }
        s.fighter(true,origin,facing,pose);
        if(f>leap){
            float angle=pitch(min(float(off),f))*ease(leap,land,f)+flight*.428f;
            auto apply=[&](V v){return origin+turn(v-origin,Z,angle);};
            for(auto& v:s.vertices){v.p=apply(v.p);v.n=turn(v.n,Z,angle);}
            s.transformPose(true,apply);
        }
    }
    static V fist(Scene& s,float f){
        V palm=s.poses[1].palm[1];
        V line=-norm(Plunge::velocity(1,block));
        float hit=ease(436,446,f),release=ease(447,457,f);
        float w=(.081f+.171f*hit)*(1.f-release*.837f);
        V nose=palm+line*(w*.701f)-X*(.173f*ease(445,449,f)*(1.f-ease(451,457,f)));
        if(f<432||f>465)return nose;
        Intercept::flames(s,nose,line,w,.41f,.961f,12);
        V front=nose;
        float depth=-1.e5f;
        for(auto& v:s.vertices)if(int(v.pigment.w)==LAVA&&dot(v.p,line)>depth){
            depth=dot(v.p,line);
            front=v.p;
        }
        float lock=ease(439,445,f)*(1.f-ease(445,448,f));
        V delta=(Plunge::end(1)+.0111f*line-front)*lock;
        for(auto& v:s.vertices)v.p+=delta;
        return front+delta;
    }
    static constexpr float embedded=.931f;
    static V head(float f){
        V d=norm(Plunge::velocity(4,peg));
        V pin=Plunge::end(4)+d*(.0031f+.213f*ease(peg,peg+3,f));
        return perch()+turn(pin-perch(),Z,pitch(f)-pitch(peg));
    }
    // Split the actual triangles rather than shrinking the entire lance.
    // The forward section shares the deck's rigid transform. The other
    // half spins away from the break under gravity.
    static void lodged(Scene& s,float f){
        size_t start=s.vertices.size();
        V d=norm(Plunge::velocity(4,peg));
        V root=Plunge::end(4);
        V cut=root-d*embedded;
        Plunge::shaft(s,root,d,Plunge::scale(4),4);
        std::vector<Vertex> original(s.vertices.begin()+start,s.vertices.end());
        s.vertices.resize(start);
        float age=(f-peg)/60.f;
        for(int h:{1,-1}){
            auto plane=[&](V v){return float(h)*dot(d,v-cut);};
            V spin=h>0?Z:norm(Z+.167f*X);
            float theta=h>0?pitch(f)-pitch(peg):-16.714f*age;
            V offset=h>0?head(f)-root:V{23.374f,11.4f,16.23f}*age-Y*(4.905f*sq(age));
            V pivot=h>0?root:cut;
            auto rotate=[&](Vertex v){
                v.p=pivot+offset+turn(v.p-pivot,spin,theta);
                v.n=turn(v.n,spin,theta);
                return v;
            };
            for(size_t j=0;j<original.size();j+=3){
                Vertex poly[5]{},rim[2]{};
                int n=0,k=0;
                for(int i=0;i<3;i++){
                    auto a=original[j+i],b=original[j+(i+1)%3];
                    float u=plane(a.p),v=plane(b.p);
                    if(u>=0)poly[n++]=a;
                    if((u>=0)==(v>=0))continue;
                    float t=u/(u-v);
                    Vertex edge={mix(a.p,b.p,t),norm(mix(a.n,b.n,t)),a.pigment};
                    poly[n++]=edge;rim[k++]=edge;
                }
                for(int i=2;i<n;i++)
                    for(auto v:{poly[0],poly[i-1],poly[i]})s.vertices.push_back(rotate(v));
                if(k==2&&int(rim[0].pigment.w)==ICE)
                    s.tri(rotate(rim[0]).p,rotate(rim[1]).p,rotate({cut,d,rim[0].pigment}).p,rgb(white),LIGHT);
            }
        }
    }
    static void needles(Scene& s,float f){
        for(int j=0;j<Plunge::count;j++){
            float last=Plunge::strike(j);
            if(f>last&&(j==1||j==0||j==3))continue;
            if(j==2&&f>last){splinter(s,f);continue;}
            if(j==4&&f>peg){lodged(s,f);continue;}
            float time=min(f,last);
            V tip=Plunge::tipAt(j,time);
            V axis=Plunge::sight(j,time);
            if(f>=last&&j!=1){
                float sink=ease(last,last+3,f);
                tip+=axis*(.0031f+.213f*sink);
                if(j==4){
                    float twist=pitch(f)-pitch(peg);
                    tip=perch()+turn(tip-perch(),Z,twist);
                    axis=turn(axis,Z,twist);
                }
            }
            Plunge::shaft(s,tip,axis,Plunge::scale(j),j);
        }
    }
    static void flurry(Scene& s,float f){
        for(int j=0;j<=Plunge::count;j++){
            float when=j==Plunge::count?off:Plunge::strike(j);
            float age=(f-when)/60.f;
            if(age<=0||age>.534f)continue;
            V p=j==Plunge::count?perch():Plunge::end(j);
            int count=j==1?107:42;
            for(int i=0;i<count;i++){
                int k=i*139+j*1921+73;
                float a=i*2.399963f;
                float t=age-.065f*rnd(k);
                if(t<=0)continue;
                V u=V{sin(a)-.171f,.324f+.851f*rnd(k+4),cos(a)};
                if(j==1)u=V{-.467f+.836f*sn(k+3),sin(a)-.471f,cos(a)*1.21f};
                V v=norm(u)*(1.781f+4.891f*rnd(k+1));
                V x=p+v*t-Y*(4.905f*t*t);
                if(x.y<-.159f)continue;
                float w=(.017f+.061f*rnd(k+17))*(1.f-ease(.147f,.333f,age))*(j==1?.63f:j==5?1.f:.531f);
                if(w<.003f)continue;
                if(j==Plunge::count)s.crag(x,Y*w*2.11f+X*w,X,Z,w,w,true,k);
                else s.crystal(x,x+turn(norm(v),Z,9.4f*t)*w*2.73f,w,a,k);
            }
        }
    }
        // Long lens close to water level. The line of action runs right to
    // left throughout. Follow the jump late, letting the cliff rise into
    // the foreground as the camera passes its shoulder.
    struct Track {float tick,lead,height,yaw,tilt,reach,gate,roll;};
    static Track track(float f){
        static constexpr Track p[]={
            {429,-1.317f,.889f,-.023f,-.173f,4.832f,25.81f,.027f},
            {432,-1.187f,.847f,-.013f,-.173f,4.651f,25.41f,.031f},
            {437,-.948f,.811f,.073f,-.169f,4.519f,25.83f,.037f},
            {440,-.793f,.877f,.097f,-.161f,4.453f,26.53f,.041f},
            {443,-.623f,.894f,.119f,-.157f,4.377f,27.11f,.039f},
            {446,-.517f,.904f,.137f,-.144f,4.313f,27.13f,.033f},
            {449,-.514f,.841f,.109f,-.147f,4.237f,27.81f,.103f},
            {452,-.526f,.811f,-.037f,-.154f,4.138f,28.63f,.079f},
            {456,-.73f,.817f,-.107f,-.161f,4.021f,29.87f,-.001f},
            {459,-.663f,.789f,-.091f,-.172f,4.071f,30.37f,-.037f},
            {463,-.476f,.824f,-.039f,-.181f,4.162f,30.72f,-.019f},
            {467,-.481f,.862f,.031f,-.18f,4.21f,30.36f,-.021f},
            {470,-.617f,.832f,.103f,-.173f,4.33f,29.92f,.027f},
            {473,-.713f,.791f,.131f,-.157f,4.43f,29.75f,.013f},
            {477,-.743f,.857f,.221f,-.161f,4.483f,29.26f,.029f},
            {480,-.617f,.657f,.233f,-.171f,4.512f,29.87f,.014f},
            {482,-.427f,.617f,.204f,-.181f,4.56f,30.21f,-.027f},
            {485,-.049f,.697f,.121f,-.184f,4.65f,30.61f,-.013f},
            {488,.207f,.827f,.047f,-.158f,4.72f,30.48f,.056f},
            {491,.187f,.917f,.021f,-.123f,4.71f,30.13f,.081f},
            {494,.078f,.931f,.016f,-.116f,4.651f,29.91f,.086f},
            {498,-.121f,.947f,.011f,-.097f,4.517f,29.63f,.048f},
            {500,-.197f,.896f,.017f,-.079f,4.43f,29.31f,.011f},
            {504,-.221f,.871f,.019f,-.079f,4.373f,29.23f,.011f},
            {507,-.517f,1.117f,.019f,-.111f,4.348f,29.71f,.032f},
            {510,-.891f,1.363f,.012f,-.168f,4.41f,29.98f,.048f},
            {513,-1.371f,1.592f,-.011f,-.199f,4.48f,30.42f,.061f},
            {519,-1.741f,1.783f,-.063f,-.237f,4.67f,30.73f,.074f}};
        for(size_t i=1;i<sizeof(p)/sizeof(*p);i++){
            auto a=p[i-1],b=p[i];
            if(f>b.tick)continue;
            float u=ramp(a.tick,b.tick,f);
            return {f,mix(a.lead,b.lead,u),mix(a.height,b.height,u),
                    mix(a.yaw,b.yaw,u),mix(a.tilt,b.tilt,u),mix(a.reach,b.reach,u),
                    mix(a.gate,b.gate,u),mix(a.roll,b.roll,u)};
        }
        return p[sizeof(p)/sizeof(*p)-1];
    }
    static void camera(Scene& s,float f){
        auto p=track(f);
        float opening=ease(457,430,f),landscape=ease(494,467,f);
        float offset=.477f*opening+.047f*(ease(431,438,f)-ease(438,446,f))+.077f*landscape;
        float tilt=.028f*landscape+.012f*ease(453,437,f);
        float slide=ease(443,447,f)-ease(447,457,f);
        float rush=ease(457,465,f)-ease(472,483,f);
        offset+=.059f*rush-.236f*(ease(481,488,f)-ease(494,498,f));
        V aim=location(min(f,float(off)))+V{p.lead-.071f*slide-.128f*rush,p.height+offset,0};
        V dir=norm(V{p.yaw,p.tilt+tilt,1});
        float size=p.gate+1.021f+1.471f*ease(480,490,f)+.791f*rush;
        s.camera(aim+dir*p.reach,aim,size,p.roll-.137f*(ease(431,437,f)-ease(441,446,f)));
    }
    static void build(int frame,float aspect,Flight& view,Flight::Mesh& mesh,bool shutter=false){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        auto &s=view.actor;
        float f=shutter?early(frame):clock(frame);
        view.tick=f;view.aspect=aspect;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        camera(s,f);
        guard(s,f);view.emit(mesh,0);
        V mark=fist(s,f);view.emit(mesh,19);
        platform(s,f);view.emit(mesh,STONE_FLOOR);
        wall(s,f);view.emit(mesh,SKYLINE);
        needles(s,f);view.emit(mesh,Plunge::NEEDLE);
        flurry(s,f);view.emit(mesh,SPRAY);
        view.fist=mark;view.tip=Plunge::tipAt(1,f);
        view.cues={view.screen(mark),view.screen(Plunge::end(1)),view.screen(location(f)),
                  {f,float(frame),ease(444,452,f),ease(454,466,f)},vec(s.eye,s.view.eye.w)};
    }
};
