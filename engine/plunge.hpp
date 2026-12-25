#pragma once
#include "ridgerun.hpp"
#include "bastion.hpp"

// One ocean, one high jumper, and five different ballistic paths.
// Look across the shoulder until the tips fan out, then fly between them.
struct Plunge {
    enum Material {SEA=39, NEEDLE, REEF, GUARD=129};
    static constexpr int first=292, cast=338, reverse=357, exit=361, stop=429, count=5;
    static constexpr float g=9.81f;
    static float exposure(int frame){
        static constexpr float marks[][2]={
            {292,292},{293,292.4535f},{295,293.6225f},{296,294.1143f},
            {297,294.8344f},{298,295.7827f},{299,296.5329f},{300,297.4790f},
            {301,298.3110f},{302,300.9100f},{305,303.0780f},{306,303.7385f},
            {307,305.2944f},{308,306.5109f},{311,309.7403f},{312,311.0609f},
            {313,311.5945f},{315,312.5134f},{316,312.8770f},{317,315.1400f},
            {318,317.0500f},{319,317.8653f},{320,318.5747f},{321,320.2570f},
            {322,322.1030f},{326,323.0630f},{327,326.3150f},{328,328.7672f},
            {329,328.8070f},{330,328.8480f},{331,330.1733f},{332,330.7730f},
            {336,330.7870f},{337,331.1260f},{338,338},{340,338.4186f},
            {342,339.2604f},{346,339.7335f},{347,340.0230f},{348,340.9210f},
            {349,342.0760f},{350,342.4127f},{354,343.0710f},{355,343.8310f},
            {356,345.1458f},{357,347.3871f},{358,348.8286f},{359,351.7908f},
            {360,355.2860f},{361,362.3000f},{362,364.0381f},{363,365.0004f},
            {364,365.6943f},{366,366.4452f},{368,367.6236f},{369,368.4997f},
            {370,369.5132f},{372,371.0063f},{374,372.1273f},{375,373.0331f},
            {376,373.8007f},{378,376.2064f},{380,380.8708f},{382,382.6060f},
            {383,383.2506f},{384,384.1397f},{385,385.4465f},{386,386.1742f},
            {388,387.9673f},{389,389.1740f},{390,390.3346f},{392,391.7492f},
            {393,392.2842f},{394,392.9594f},{396,394.9636f},{397,397.0008f},
            {398,398.8788f},{401,403.9696f},{402,405.5571f},{404,407.1328f},
            {406,408.4957f},{408,410.8725f},{411,414.2002f},{412,415.1771f},
            {414,416.1447f},{416,416.9638f},{417,417.7785f},{420,420.5918f},
            {422,422.7359f},{423,423.2873f},{425,424.1883f},{426,425.1485f},
            {427,426.5848f},{428,428}};
        for(size_t i=1;i<sizeof(marks)/sizeof(marks[0]);i++){
            auto a=marks[i-1],b=marks[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return float(frame);
    }
    static V reef(){return V{19.83f,0,0};}
    static V origin(){return V{1.48f,20.42f,.091f};}
    static V launch(int j){
        // Each icicle has its own socket. Stagger their depth so that
        // the arm can extend through the centre of the formation.
        static constexpr V sockets[count]={
            {1.2370f,17.7130f,1.3700f},{0.5370f,18.5430f,0.7710f},{1.3610f,19.9230f,-1.4600f},
            {-0.1010f,18.5630f,-1.0500f},{0.5480f,17.2750f,-0.4500f}};
        return sockets[j];
    }
    static float release(int j){return cast+float(j%2)+.59f*j;}
    static float strike(int j){
        static constexpr int impacts[]={438,445,461,473,488};
        return impacts[j];
    }
    static V end(int j){
        const V d[]={{-.211f,0,1.038f},{-.436f,1.273f,.174f},{-1.827f,0,.34f},
                     {-2.771f,0,-1.252f},{-4.31f,.331f,.421f}};
        return reef()+d[j];
    }
    static V arc(V from,V to,float duration,float u){
        return mix(from,to,u)+Y*(.5f*g*sq(duration/60.f)*u*(1-u));
    }
    static V tipAt(int j,float f){
        float period=strike(j)-release(j);
        return arc(launch(j),end(j),period,(f-release(j))/period);
    }
    static V velocity(int j,float f){
        float dt=(strike(j)-release(j))/60.f;
        return (end(j)-launch(j))/dt+Y*g*(.5f*dt-(f-release(j))/60.f);
    }
    static V sight(int j,float f){
        V d=norm(velocity(j,f));
        if(f>=strike(j)-2.f||f<=355)return d;
        // The tips stay on their arcs. The vanes turn inwards after
        // release, then align with the velocity before contact.
        static constexpr V mark[count]={{-.73f,1.14f,-.617f},{-.47f,.66f,-.711f},
            {-.435f,.37f,.517f},{.47f,.873f,.581f},{.317f,1.421f,.341f}};
        V toward=norm(reef()+mark[j]-tipAt(j,f));
        return norm(mix(d,toward,ease(355,379,f)*ease(strike(j)-2,425,f)));
    }
    static void shaft(Scene& s,V tip,V axis,float size,int j){
        V d=norm(axis);
        V side=norm(cross(d,Z));
        V root=tip-d*size*2.989f;
        s.loom(root,tip,side,{{0,.002f,.002f},{.19f,.033f*size,.028f*size},
               {.43f,.051f*size,.047f*size},{.47f,.119f*size,.102f*size},
               {.584f,.133f*size,.124f*size},{.694f,.086f*size,.069f*size},
               {.867f,.047f*size,.041f*size},{1,.0004f,.0004f}},
               rgb(white),ICE,6,.004f,1.416f*j);
        for(int i=0;i<3;i++){
            V rib=turn(side,d,2.094395f*i+1.416f*j);
            V a=tip-size*1.226f*d;
            V peak=a+size*(.249f*rib-.913f*d);
            s.crystal(a,peak,.061f*size,1.f,i+451*j);
        }
        V a=tip-d*(.426f*size),b=root+d*(.12f*size);
        for(int h:{1,-1}){
            V center=mix(a,b,.531f)+h*side*(.134f*size);
            s.brush(a+side*(.042f*h*size),center+h*side*(.054f*size),b,.014f*size,rgb(white),LIGHT,9,.57f);
        }
    }
    static void water(Scene& s){
        V a=reef()+V{-311.f,-.176f,-644.f};
        s.quad(a,a+Z*1288.f,a+Z*1288.f+X*1151.f,a+X*1151.f,rgb(white),SURFACE);
    }
    // The ice column is offset from the volley. It disintegrates behind
    // the aiming arm. Its projected shadow remains on the water below.
    static void pillar(Scene& s,float f){
        for(int i=0;i<26;i++){
            int key=777+i*213;
            float a=tau*i/26;
            float radius=2.913f+1.274f*sn(key+13);
            V radial=X*cos(a)+Z*sin(a);
            V base=V{11.13f,-2.417f,-8.394f}+radial*radius;
            float height=14.26f+4.63f*rnd(key+31)+.72f*cos(a)-1.43f*radius;
            float retract=ease(292+11*rnd(key+33),327+5*rnd(key+37),f);
            V lean=Z*(1.71f+sn(key)*.96f)+X*(3.814f+1.945f*sn(key+21));
            V up=(Y*height+lean)*(1.f-.951f*retract);
            if(up.y<1.39f)continue;
            s.crag(base,up,X,Z,.753f+.734f*rnd(key+5),.923f+.513f*rnd(key+9),false,key);
        }
    }
    static void rocks(Scene& s){
        V p=reef();
        s.oval(p-Y*.527f,{1.838f,.516f,1.45f},rgb(white),STONE,X,Y,Z,25,9);
        for(int j=0;j<13;j++){
            float a=tau*j/13;
            V root=p+X*(cos(a)*1.281f)+Z*(sin(a)*1.074f)-.49f*Y;
            s.crag(root,.109f*X+(.366f+.186f*rnd(j))*Y,X,Z,.394f,.374f,true,j+1781);
        }
        V a=p-X*.92f-Z*.78f;
        s.quad(a,a+Z*1.56f,a+Z*1.56f+X*1.84f,a+X*1.84f,rgb(white),BASALT);
    }
    struct Defence {Scene::Act act;V heading;};
    static Defence stance(float f){
        Scene::Act hot;
        float guard=ease(403,428,f);
        float ready=ease(373,410,f);
        V p=reef();
        V facing=norm(-X+Z*(.32f+.53f*guard));
        hot.energy=.37f+.531f*guard;
        hot.punch=.23f+.28f*guard;
        hot.turn=.361f-.74f*guard;
        hot.crouch=.091f+.147f*ready+.219f*guard;
        hot.lean=-.243f+.037f*guard;
        hot.tilt=-.041f-.19f*guard;
        hot.lock=true;
        hot.target=p+V{-.271f-.077f*guard,1.114f+.536f*guard,.37f-.386f*guard};
        hot.footLock=hot.brace=true;
        V foot=p+Y*Counterturn::soleLevel;
        hot.toe=foot+V{-.219f,0,.274f};
        hot.support=foot+V{.311f,0,-.271f};
        hot.spread=.472f;
        hot.pitch=1.117f*ease(356.f,319.f,f);
        hot.draft=turn(V{1.32f,.817f,.461f},Y,-yaw)*ease(338,292,f);
        return {hot,facing};
    }
    static void defender(Scene& s,float f){
        auto a=stance(f);
        s.fighter(true,reef(),a.heading,a.act);
    }
    // Place the reverse shot in the same set as the punch. Only the
    // coordinate axes change. The defender's boots define the origin.
    static constexpr float yaw=.459f;
    static V toShelf(V p){return Bastion::hotFoot+turn(p-reef(),Y,yaw);}
    static V fromShelf(V p){return reef()+turn(p-Bastion::hotFoot,Y,-yaw);}
    static float departure(){
        float height=19.471f-fromShelf(Bastion::coldFoot(1)).y;
        return cast-60.f*(1.113f+sqrtf(sq(1.113f)+2.f*g*height))/g;
    }
    static V jump(float f){
        float t=(f-cast)/60.f;
        const V load=fromShelf(Bastion::coldFoot(1));
        const V p={.117f,19.471f,.117f};
        V v=(load-p)*(60.f/(departure()-cast));
        v.y=-1.113f;
        return p+v*t-.5f*g*sq(t)*Y;
    }
    struct AirPose {Scene::Act act; V heading; float bank,angle;};
    static AirPose posture(float f,V p){
        float lift=ease(292,313,f);
        float pitch=ease(299,319,f);
        float release=ease(309,328,f);
        float flick=ease(333,350,f);
        V d=norm(X+(.39f-.61f*lift)*Z);
        Scene::Act pose;
        pose.punch=.123f+.711f*release;
        pose.crouch=.326f-.159f*lift;
        pose.turn=.511f-.96f*release+.211f*flick;
        pose.tilt=.16f-.371f*lift;
        pose.lean=.193f*pitch;
        pose.energy=.817f+.136f*release;
        pose.spread=.317f+.679f*release;
        float trail=ease(292.f,306.f,f);
        pose.draft=V{-.94f-.387f*release,-.83f+.679f*release,-.375f}*trail;
        pose.lock=pose.footLock=pose.brace=true;
        pose.target=p+V{.391f+.902f*release-.569f*flick,1.579f-.393f*release+.461f*flick,.463f-.347f*release+.472f*flick};
        pose.support=p+V{-.761f+.277f*lift,.167f+.651f*lift,-.206f};
        pose.toe=p+V{.157f-.121f*lift,.113f+.136f*lift,.349f};
        return {pose,d,.447f-.631f*lift-.193f*flick,-.473f-.482f*pitch-.572f*flick};
    }
    static void orient(Scene& s,float bank,float angle){
        V hip=s.poses[0].hip;
        auto rotate=[&](V v){return turn(turn(v,Z,angle),X,bank);};
        auto point=[&](V a){return hip+rotate(a-hip);};
        for(auto &v:s.vertices){v.p=point(v.p);v.n=rotate(v.n);}
        s.transformPose(false,point);
    }
    // Keep the distant body at a chosen point while rotating the real lens.
    static void frameAt(Flight& view,V eye,V target,float u,float v,float fov,float bank){
        Scene& s=view.actor;
        s.camera(eye,target,fov,bank);
        V p=norm(s.look*s.view.eye.w+s.right*((2.f*u-1.f)*view.aspect)+s.up*(1.f-2.f*v));
        V spin=cross(p,s.look);
        if(len(spin)<1.e-7f)return;
        float angle=atan2f(len(spin),dot(p,s.look));
        V axis=norm(spin);
        s.look=turn(s.look,axis,angle);
        s.right=turn(s.right,axis,angle);
        s.up=turn(s.up,axis,angle);
        s.view.forward=vec(s.look,0);
        s.view.right=vec(s.right,s.aspect);
        s.view.up=vec(s.up,s.t);
    }
    // Hang the two outer panels over a continuous shoulder seam. Each
    // step integrates a unit tangent, so the hems keep the same length
    // as a gust travels from one shoulder towards the two free ends.
    static void mantle(Scene& s,float f){
        const auto& p=s.poses[0];
        V spine=norm(p.collar-p.hip);
        V back=norm(cross(p.shoulder[1]-p.shoulder[0],spine));
        V side=norm(cross(spine,back));
        V seam=p.collar+back*.139f-spine*.052f;
        Scene::Dye dye(false);
        float bank=ease(295,319,f),lash=ease(336,348,f);
        float phase=(f-291.f)*.234f;
        constexpr int columns=19,rows=31;
        for(int sign:{-1,1}){
            V prev[columns+1]{};
            for(int i=0;i<=rows;i++){
                float u=i/float(rows);
                V l=O,r=O;
                for(int j=0;j<=columns;j++){
                    float v=j/float(columns);
                    V last=prev[j];
                    float wave=phase-5.19f*u+.719f*v+sign*1.713f;
                    float cut=.061f*cos(v*6.181f)+.038f*sin(v*16.41f)+.127f*(v-.5f);
                    float angle=13.237f*v+3.14f*u-.76f*sin(wave*.61f);
                    float fan=.117f+.144f*v+.147f*sin(wave)-.077f*cos(angle);
                    float width=.017f+.299f*v;
                    V edge=seam+side*sign*width-spine*.077f*sq(v)-back*.026f*sq(v);
                    float air=.27f+.231f*bank+.137f*lash;
                    V drag=-spine*(.834f-.41f*bank)+back*(air+.211f*sin(wave)+.103f*sin(angle));
                    V drift=V{-.691f-.53f*lash,-.212f+.679f*bank+.379f*sin(.93f*wave),
                              -.321f-.423f*bank+.181f*cos(wave)};
                    V aim=norm(drag+drift*ease(.02f,.431f,u)+side*sign*fan);
                    V pt=i?last+aim*((1.367f+cut)/rows):edge;
                    V col=mix(dye.lining,dye.cloth,.44f+.232f*sin(angle)+.153f*sq(u));
                    if(j==1||j==columns||i==rows)col=dye.inner;
                    if(j==columns-1||i==rows-1)col=dye.band;
                    if(j==2||i==rows-3)col=dye.trim;
                    if(i&&j)s.quad(l,r,last,pt,col,FABRIC);
                    if(i&&(j==4||j==columns-3))s.streak(last,pt,.0017f,dye.band,PEN);
                    prev[j]=pt;r=last;l=pt;
                }
            }
        }
    }
    static float advance(float f){return ease(338,349,f);}
    static float scale(int j){return .81f+.041f*j;}
    // Shared world geometry for the two lenses and the contact tests.
    // The shaft has reached its final length by the instant it fires.
    static void spear(Scene& s,int j,float f,V palm){
        float born=ease(307+j*2.1f,325+j*1.97f,f);
        if(born<=.0001f)return;
        float move=ease(313.f+1.27f*j,release(j),f);
        V start=launch(j);
        // Sweep a broken crescent past the gauntlet. Each ribbon of
        // frost rolls out towards a different launch point.
        static constexpr V arcFan[count]={
            {.636f,-.636f,.592f},{-.347f,.19f,.48f},{.587f,.129f,-.641f},
            {.27f,-.974f,-.572f},{.12f,-1.182f,.083f}};
        V frozen=palm+arcFan[j];
        V tip=f<release(j)?mix(frozen,start,move):tipAt(j,f);
        // The long axes sight along the chord, then weathercock
        // into the actual descent as the tails clear the hand.
        V d=norm(end(j)-start);
        V vel=sight(j,max(f,release(j)));
        V bearing=norm(mix(d,vel,ease(351,404,f)));
        static constexpr V drift[count]={
            {0.1310f,0.0370f,0.1320f},{0.0300f,0.1110f,-0.1160f},{0.0290f,-0.1330f,0.1170f},
            {0.1370f,0.0770f,0.2360f},{0.1470f,0.2110f,0.0470f}};
        vel=norm(bearing+drift[j]*ease(376,335,f));
        float align=ease(314.f,319.f,f)*(1.f-ease(328.f,release(j),f));
        if(j<=2&&align>.0001f){
            // The three foremost crystals first hang in a chord
            // by the shoulder. Fan them out before the arm fires.
            static constexpr V offset[]={{.403f,.01f,.903f},{.226f,.413f,.394f},{1.487f,.149f,-1.319f}};
            static constexpr V tangent[]={{.571f,-.783f,-.191f},{.623f,-.736f,-.202f},{.721f,-.652f,-.175f}};
            V rack=s.poses[0].hip+offset[j];
            tip=mix(tip,rack,align);
            vel=norm(mix(vel,tangent[j],align));
        }
        float length=scale(j)*born*(.517f+.483f*ease(319,release(j),f));
        shaft(s,tip,vel,length,j);
    }
    // The follow camera stays behind the trailing crystal. As their
    // trajectories diverge, a continuous zoom keeps the target in view.
    struct Lens {float tick;Q focus;V angles;};
    static Lens dolly(float f){
        static const Lens knots[]={
            {362,{.8350f,.2130f,31.2300f,.0980f},{.0310f,.8590f,-.2000f}},
            {368,{.8320f,.2060f,30.4100f,.1010f},{.0170f,.8700f,-.2680f}},
            {378,{.8040f,.1900f,29.4460f,.1190f},{.0090f,.9030f,-.3670f}},
            {388,{.7950f,.2100f,27.7600f,.1410f},{.0170f,.9250f,-.3240f}},
            {397,{.7860f,.2480f,26.5100f,.1770f},{.0140f,.9310f,-.2880f}},
            {404,{.7560f,.2420f,25.9000f,.2100f},{.0120f,.9380f,-.2210f}},
            {412,{.6820f,.2530f,25.2000f,.2820f},{.0190f,.9400f,-.1770f}},
            {417,{.6570f,.3640f,24.8100f,.4110f},{.0230f,.9410f,-.1120f}},
            {421,{.6350f,.4210f,24.4000f,.5950f},{.0180f,.9290f,-.0620f}},
            {423,{.6350f,.4520f,24.2100f,.7670f},{.0150f,.9250f,-.0230f}},
            {425,{.6230f,.4520f,24.0000f,1.0300f},{.0160f,.9190f,-.0070f}},
            {428,{.5870f,.4620f,23.6400f,1.4000f},{.0180f,.9120f,.0510f}}};
        constexpr int end=int(sizeof(knots)/sizeof(*knots))-1;
        int i=1;
        while(i<end&&f>knots[i].tick)++i;
        auto a=knots[max(0,i-2)],b=knots[i-1],c=knots[i],d=knots[min(end,i+1)];
        float h=c.tick-b.tick,u=ramp(b.tick,c.tick,f);
        float t=smooth(u),v=sq(1-u)*u*h/(c.tick-a.tick),w=sq(u)*(u-1)*h/(d.tick-b.tick);
        auto curve=[&](auto p,auto q,auto r,auto s){return q+(r-q)*t+(r-p)*v+(s-q)*w;};
        return {f,curve(a.focus,b.focus,c.focus,d.focus),curve(a.angles,b.angles,c.angles,d.angles)};
    }
    static void follow(Flight& view,float f,V target){
        auto lens=dolly(f);
        V a=lens.angles;
        Q pt=lens.focus;
        V ray=V{cos(a.x)*cos(a.y),-sin(a.y),-sin(a.x)*cos(a.y)};
        float degrees=360.f*atanf(1.f/(pt.z*pt.w))/kPi;
        frameAt(view,target-pt.z*ray,target,pt.x,pt.y,degrees,a.z);
    }
    static V stage(Flight& view,float f,bool wide){
        auto& s=view.actor;
        float up=ease(292,310,f),wind=ease(307,326,f);
        float enter=advance(f);
        float rapid=ease(346,359,f);
        float close=ease(416,429,f);
        V focus=reef()+Y*(1.014f+.16f*close);
        V palm=O;
        if(wide){
            V p=jump(f);
            auto a=posture(f,p);
            a.act.customCape=true;
            V head=s.fighter(false,p,a.heading,a.act,true);
            V hip=s.poses[0].hip;
            V anchor=hip+turn(turn(head-hip,Z,a.angle),X,a.bank)*(.742f+.155f*up);
            V route=norm(focus-anchor);
            V z=norm(cross(route,Y)),n=norm(cross(z,route));
            float range=1.413f-.128f*up+.297f*wind-.621f*enter;
            float side=1.376f-.077f*up+.137f*wind-.273f*enter;
            V eye=anchor-route*range+z*side+n*(.532f-.121f*up+.051f*wind-.117f*enter);
            V rail=arc(origin(),focus,111.f,.067f)-norm(focus-origin())*2.77f;
            // Delay the move up to the spears. Keep the follow-through
            // visible at frame right; the rail overtakes the arm last.
            float recoil=ease(337,341,f),castOff=ease(340,348,f);
            float cut=ease(348.f,362.03f,f);
            eye+=n*(-.127f*recoil+.504f*castOff)+z*(.121f*recoil-.071f*castOff+.987f*cut);
            eye=mix(eye,rail+Z*2.019f+norm(X+Y)*1.23f,cut*.53f);
            frameAt(view,eye,focus,.822f-.027f*enter,.182f+.047f*wind,46.1f+6.414f*up-2.69f*enter,
                    -.241f+.249f*up-.079f*wind-.127f*rapid);
            // Give view-dependent pen strokes and nails the actual
            // inverse-transformed lens, even on the banked body.
            s.eye=hip+turn(turn(eye-hip,X,-a.bank),Z,-a.angle);
            s.fighter(false,p,a.heading,a.act);
            orient(s,a.bank,a.angle);
            s.eye=eye;
            mantle(s,f);
            palm=s.poses[0].palm[1];
        }else{
            follow(view,f,focus);
        }
        return palm;
    }
    static void build(int frame,float aspect,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=exposure(frame);
        view.tick=f;view.aspect=aspect;
        auto& s=view.actor;
        s.begin(frame,60,1902,1080,false);
        s.t=f/60.f;
        bool wide=frame<exit;
        V palm=stage(view,f,wide);
        float wind=ease(307,326,f),close=ease(416,429,f);
        V focus=reef()+Y*(1.014f+.16f*close);
        if(wide){
            size_t start=mesh.size();
            view.emit(mesh,2);
            for(size_t j=start;j<mesh.size();j++)mesh[j].drawing.y=GUARD;
        }
        defender(s,f);view.emit(mesh,0);
        rocks(s);if(wide)pillar(s,f);view.emit(mesh,REEF);
        water(s);view.emit(mesh,SEA);
        for(int j=0;j<count;j++)spear(s,j,f,palm);
        view.emit(mesh,NEEDLE);
        V focusNeedle=f<cast?launch(0):tipAt(0,f);
        view.tip=focusNeedle;
        view.cues={view.screen(wide?palm:focus),view.screen(focusNeedle),view.screen(focus),
                   {f,wide?0.f:1.f,wind,close},vec(s.eye,float(frame))};
    }
};
