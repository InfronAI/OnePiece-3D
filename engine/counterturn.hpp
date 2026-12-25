#pragma once
#include "descent.hpp"
#include "grip.hpp"

// The two-shot and the close-up share the same world, figures, moving
// shelf and shell centre. Only the lens changes at the cut. The opaque
// geometry is resolved first, for transmission through the ice.
struct Counterturn {
    static constexpr int first=1522,contact=1537,frost=1567,prison=1577,release=Descent::first,stop=Descent::stop;
    static constexpr float radius=1.371f;
    // Height from the lowest vertex on the fourteen-sided boot to the ankle.
    static constexpr float soleLevel=.101794f;
    static float exposure(int frame){
        if(frame>=release)return float(frame);
        if(performancePass()&&frame>=1527&&frame<1577){
            // Leave the caught palm on its verified contact patch until
            // 1526. Accelerate the shin into 1537. A very short recoil
            // catches the body's weight before it lifts free of the ledge.
            constexpr float k[]={
               1526.21f,1527.14f,1527.97f,1528.61f,1529.24f,
               1529.96f,1530.81f,1531.85f,1533.16f,1534.74f,1537,
               1537.72f,1538.19f,1538.63f,1539.19f,1540.01f,
               1541.18f,1542.68f,1544.17f,1545.43f,1546.48f,1547.45f,
               1548.34f,1549.23f,1550.14f,1551.09f,1552.2f,1553.42f,
               1554.66f,1555.88f,1557.f};
            if(frame<=1557)return k[frame-1527];
            float t=frame;
            if(frame<1567)t-=.617f*sq(sin(kPi*ramp(1557,1567,t)));
            else t+=.534f*sq(sin(kPi*ramp(1567,1577,t)));
            return t;
        }
        // Settle the camera on the poses that carry weight. The mist
        // continues to drift across the interval between exposures.
        constexpr float keys[][2]={
            {1522,1522},{1526,1522.03f},{1527,1526.21f},{1528,1529.f},
            {1530,1529.12f},{1531,1531.41f},{1532,1533.62f},{1536,1533.82f},
            {1537,1537},{1538,1538.53f},{1540,1539.07f},{1541,1541.09f},
            {1542,1544.2f},{1546,1544.49f},{1547,1546.87f},{1548,1549.9f},
            {1550,1550.3f},{1551,1551.96f},{1552,1555.07f},{1556,1555.63f},
            {1557,1557.41f},{1558,1559.92f},{1560,1560.81f},{1561,1562.43f},
            {1562,1565.02f},{1566,1566.18f},{1567,1567},{1568,1569.21f},
            {1570,1570.46f},{1571,1571.55f},{1572,1573.73f},{1576,1576},
            {1577,1577},{1579,1580.41f},{1587,1587},{1588,1588.87f},{1590,1590.12f},
            {1591,1592.8f},{1592,1593.66f},{1596,1594.18f},{1597,1597.62f},
            {1598,1598.93f},{1600,1599.17f},{1601,1602.14f},{1602,1603.19f},
            {1606,1603.47f},{1607,1607.99f},{1608,1609.03f},{1610,1609.17f},
            {1611,1612.56f},{1612,1613.59f},{1616,1613.97f},{1617,1617.91f},
            {1618,1618.55f},{1620,1618.79f},{1621,1621.77f},{1622,1622.44f},
            {1625,1622.62f},{1627,1623.33f},{1628,1626.42f},{1629,1629}};
        for(size_t i=1;i<sizeof(keys)/sizeof(keys[0]);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return float(frame);
    }
    // The loose facet separates to the right of the supporting boot,
    // leaving a broken ledge and the dark sea below the red guard.
    static void ridge(Scene &s,float f){
        auto lip=[](float z){return .283f+.176f*sin(z*2.71f)+.094f*cos(z*6.43f)+.064f*z;};
        float t=max(0.f,(f-contact)/60.f);
        float fall=4.905f*t*t;
        for(int side:{-1,1}){
            if(side>0&&t>1.134f)continue;
            for(int i=0;i<42;i++){
                auto node=[&](int j,int k){
                    float z=(j-21.f)*.342f;
                    int key=j*199+k*61;
                    float dist=k*1.241f+.31f*sn(key)*min(k,1);
                    V p={lip(z)+dist*side,0,z+.169f*sn(key+2)*min(k,1)};
                    p.y=(.183f*sn(key+1)-.069f)*ease(2.097f,3.371f,len(p));
                    if(side>0)p=turn(p,Z,-.694f*t)+V{t*1.57f,-fall,-.451f*t};
                    return p;
                };
                for(int k=0;k<6;k++){
                    V a=node(i,k),b=node(i+1,k),c=node(i+1,k+1),d=node(i,k+1);
                    if(side<0)s.quad(a,d,c,b,rgb(0x99edfa),SURFACE);
                    else s.quad(a,b,c,d,rgb(0x99edfa),SURFACE);
                    if(k>0)continue;
                    auto wall=[&](V q,int h){
                        return q+V{side*(.416f+.218f*sn(17*h)), -2.28f+.539f*sn(h),.143f*sn(7*h)};
                    };
                    s.quad(a,b,wall(b,i+1),wall(a,i),rgb(0x71b6d9),SHELF);
                }
            }
        }
    }
    static V belt(const Scene &s){
        auto &p=s.poses[1];
        return mix(p.hip,p.collar,.283f)+V{-.167f,.012f,.067f};
    }
    static V core(float f){
        if(f>=release)return Descent::path(core(release-1),f,radius);
        float t=max(0.f,(f-contact)/60.f);
        float push=ease(1537,1554,f);
        float drop=2.746f*t-4.905f*t*t;
        float hang=ease(1552,1568,f);
        float frozen=ease(frost,1596,f);
        return V{.773f+1.243f*push+.21f*hang,
                 .897f+mix(drop,.323f,hang)+.253f*frozen,
                 -.081f-.387f*push+.104f*frozen};
    }
    static void build(int frame,float ratio,Flight &view,Flight::Mesh &mesh,bool enter=false){
        mesh.clear();
        if(frame<(enter?Grip::first:first)||frame>=stop)return;
        float f=frame<first?Grip::clock(frame):exposure(frame);
        float swing=ease(1522,1537,f);
        float launch=ease(1537,1546,f);
        float spread=ease(1537,1556,f);
        float fall=ease(1544,1559,f);
        float bind=ease(1557,1573,f);
        float close=ease(1577,1597,f);
        float spin=ease(1586,1628,f);
        float rollaway=ease(1627,1629,f);
        V centre=core(f);
        float pan=ease(1537,1558,mix(f,float(frame),.561f));
        float azimuth=-.411f+.619f*swing-.513f*pan-.134f*bind;
        float elevation=1.093f-.681f*swing-.235f*pan-.176f*bind;
        float bank=.328f-.521f*swing+.198f*pan-.043f*bind;
        float distance=5.362f-1.069f*swing-.141f*pan-.449f*bind;
        V target=V{-.026f+.278f*launch+.16f*spread+.342f*bind,
                   .913f+.246f*swing+.263f*launch-.23f*fall+.12f*bind,-.094f*spread};
        float lens=43.62f-.628f*spread+1.141f*bind;
        if(performancePass()&&frame>=first&&frame<prison){
            // The shoulder moves under the palm while the camera comes
            // down off the vertical. Photograph that movement even when
            // the exposure of the grip itself is being held.
            float entry=ease(1522,1527,frame)*(1-ease(1527,1534,frame));
            float profile=ease(1524,1534,frame)*(1-ease(1542,1556,frame));
            float force=ease(1536.f,1539.f,frame)*(1-ease(1539,1546,frame));
            azimuth+=.116f*entry-.173f*profile;
            elevation-=.129f*entry+.147f*profile;
            bank-=.067f*entry+.046f*profile-.093f*force;
            target+=V{.056f,.071f,-.038f}*profile+V{.144f,.013f,.017f}*force;
            distance-=.308f*entry+.783f*profile-.097f*force;
        }
        if(frame>=prison){
            float early=ease(1577,1588,f);
            float arc=ramp(1587,1625,f);
            azimuth=-.654f+.491f*early+1.046f*arc;
            elevation=.031f-.211f*early+.651f*arc;
            bank=-.169f+.267f*early-.527f*spin;
            distance=3.496f-.396f*early-.452f*close-.394f*spin+4.145f*rollaway;
            target=centre+V{-.917f+.389f*early+.451f*close,-.074f+.185f*spin-1.157f*rollaway,.024f};
            lens=42.164f+3.37f*close;
        }
        V axis={sin(azimuth)*cos(elevation),sin(elevation),cos(azimuth)*cos(elevation)};
        Scene &s=view.actor;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        if(frame>=release){
            auto c=Descent::camera(centre,f,ratio);
            azimuth=c.azimuth;elevation=c.elevation;bank=c.roll;
            s.camera(c.eye,c.target,c.focal,bank);
        }else if(frame<first)Grip::camera(s,f);
        else s.camera(target+distance*axis,target,lens,bank);
        view.tick=f;view.aspect=ratio;
        // Wind the hot arm vertically. On the recoil, roll about the
        // pelvis, then capture the entire figure within the ice radius.
        float recoil=ease(1537,1547,f);
        float chill=ease(1560,1575,f);
        float clench=ease(1581,1608,f);
        float glow=ease(1721,1749,f),flight=ease(1629,1660,f);
        float pull=ease(1649,1702,f),thud=Descent::jolt(f);
        V base=centre-Y*.897f;
        Scene::Act red{.622f-.436f*swing+.33f*clench,0,.619f,.274f+.227f*clench};
        red.lean=.038f-.227f*swing-.074f*launch+.431f*clench;
        red.tilt=-.248f+.419f*swing-.034f*clench;
        red.turn=.162f-.673f*swing+.357f*launch;
        red.yield=.826f*launch;red.lock=true;
        red.target=mix(V{.133f,1.15f,.117f},centre+V{-.482f,.958f,.032f},swing);
        red.target=mix(red.target,centre+V{-.652f,.167f,.296f},chill);
        red.target+=Y*.362f*clench;
        red.target=mix(red.target,centre+V{-.541f,.252f,.203f},flight);
        red.target=mix(red.target,centre+V{-.825f,.558f,.217f},glow);
        red.crouch+=.121f*flight+.071f*thud-.393f*glow;
        red.punch+=.268f*glow;
        red.kick=.47f*recoil-.23f*clench+.119f*flight-.137f*glow;
        red.footLock=true;
        red.toe=base+V{-.181f-.232f*recoil,soleLevel+.43f*recoil+.128f*clench,.121f};
        red.brace=true;
        red.support=base+V{.292f,soleLevel,-.17f};
        red.stance=.293f;
        if(frame<first)Grip::drive(red,f);
        if(performancePass()&&frame<prison){
            float catchUp=ease(1493,1498,f)*(1-ease(1501,1513,f));
            float guarded=ease(1512,1521,f)*(1-ease(1524,1532,f));
            float extend=ease(1527,1536,f)*(1-ease(1538,1547,f));
            float impact=ease(1537,1541,f)*(1-ease(1545,1559,f));
            red.pitch+=-.112f*guarded+.293f*catchUp-.23f*extend+.346f*impact;
            red.look+=.276f*extend+.198f*impact;
            red.headLag=V{.032f,.021f,-.019f}*impact+V{.024f,-.008f,.009f}*catchUp;
            red.hairLag=V{.114f,.133f,.077f}*catchUp+V{-.127f,-.11f,.078f}*impact;
            red.eyelids=.963f*ease(1496,1498,f)*(1-ease(1499,1503,f))+
                .987f*ease(1536,1538,f)*(1-ease(1542,1549,f));
            red.jawOpen=.36f*catchUp+.87f*impact;
            red.otherGuard=base+mix(V{-.243f,1.26f,-.432f},V{.241f,.814f,-.519f},recoil);
            red.secondWeight=ease(1527,1534,f)*(1-ease(1551,1567,f));
            red.draft+=V{.282f,.33f,-.39f}*extend+V{-.183f,-.301f,.413f}*impact;
        }
        s.fighter(true,base,norm(-X+Z*.151f),red);
        float tilt=-.686f*recoil+.143f*fall+.632f*chill+.65f*spin;
        float twist=.271f*launch-.581f*clench+.274f*spin;
        if(frame>=release){
            float struggle=ease(1682,1728,f);
            tilt+=1.841f*flight+2.373f*pull+1.126f*struggle-.753f*glow+.096f*thud;
            twist+=.431f*flight-.723f*pull+.123f*glow;
        }
        auto rotate=[&](V v){return turn(turn(v,Y,twist),Z,tilt);};
        auto tiltPoint=[&](V v){return centre+rotate(v-centre);};
        s.transformPose(true,tiltPoint);
        auto contain=[&](V p){
            V v=p-centre;
            float q=len(v)/radius;
            if(q>.837f)v*=mix(1.f,(.837f+.141f*tanhf((q-.837f)/.141f))/q,chill);
            return centre+v;
        };
        for(auto &v:s.vertices){
            v.p=contain(tiltPoint(v.p));
            v.n=rotate(v.n);
        }
        view.emit(mesh,0);
        V hand=s.poses[1].palm[1];
        V axisHand=norm(hand-s.poses[1].wrist[1]);
        if(f<1526.f)axisHand=Grip::axis(axisHand,f);
        float heat=1.f-.771f*chill-.209f*clench+.916f*glow;
        V nose=hand+axisHand*.174f*heat;
        s.moltenFist(nose,axisHand,Y,.162f*heat,.432f*heat,heat,103,false);
        for(int i=0;i<18;i++){
            V across=turn(Scene::sideOf(axisHand,Z),axisHand,tau*i/18.f);
            V a=hand+across*(.091f*heat);
            V tail=Y*(.127f+.311f*rnd(151*i))+across*.159f+X*(.263f-.551f*swing);
            s.flameTongue(a,tail*heat,across,Y,.062f*heat,i,i+432,heat);
        }
        for(auto &v:s.vertices)v.p=contain(v.p);
        view.emit(mesh,19);
        V contactPoint=belt(s);
        V left=V{-.872f+.347f*swing-.367f*spread,.0f,.124f+.278f*fall};
        V palm=left+Y;
        if(f<1589.f){
            Scene::Act blue{.531f-.191f*swing+.54f*bind,0,.557f,
                            .277f-.051f*swing+.489f*fall-.301f*bind};
            float kick=ease(1526,1537,f);
            float settle=ease(1538,1557,f);
            blue.kick=kick*(1.-settle);
            blue.footLock=true;
            blue.brace=true;
            blue.support={-.939f,soleLevel,.023f};
            V forward=norm(X+Z*(.041f-.342f*swing-.107f*fall));
            float pitch=.26f*blue.kick;
            V sole=forward*cos(pitch)+Y*sin(pitch);
            V normal=Y*cos(pitch)-forward*sin(pitch);
            V ankle=contactPoint-.192f*sole+.042f*normal;
            V chamber=left+V{.224f,soleLevel+.466f*ease(1522,1530,f),.228f};
            blue.toe=mix(chamber,ankle,ease(1528,1537,f));
            blue.toe=mix(blue.toe,V{-.579f,soleLevel,.589f},settle);
            if(performancePass()){
                float disengage=ease(1537,1539.2f,f)*(1.f-ease(1539,1547,f));
                blue.toe+=V{-.046f,.018f,.031f}*disengage;
            }
            blue.lock=true;
            blue.lean=-.069f-.14f*swing+.148f*settle+.194f*bind;
            blue.tilt=.203f-.493f*swing+.361f*fall;
            blue.turn=-.103f-.431f*swing+.657f*bind;
            blue.spread=.861f+.127f*bind;blue.stance=.298f;
            blue.target=mix(V{-.095f,1.144f,.144f},left+V{-.216f,1.894f,.394f},swing);
            blue.target=mix(blue.target,left+V{.526f,1.526f,.317f},fall);
            blue.target=mix(blue.target,centre,bind);
            blue.yield=.651f*swing-.389f*bind;
            if(performancePass()){
                float meet=ease(1490,1497,f)*(1-ease(1502,1512,f));
                float pivot=ease(1526,1535,f)*(1-ease(1537,1549,f));
                float hit=ease(1537,1540,f)*(1-ease(1542,1558,f));
                float lock=ease(1552,1566,f)*(1-ease(1576,1588,f));
                blue.look+=-.126f*meet+.224f*pivot-.131f*lock;
                blue.eyelids=.849f*ease(1495,1497,f)*(1-ease(1497,1502,f));
                blue.pitch+=.27f*meet-.133f*pivot+.287f*hit+.113f*lock;
                blue.headLag=V{-.019f,.01f,.003f}*meet;
                blue.hairLag=V{-.17f,.108f,-.223f}*pivot+V{.04f,.077f,.319f}*hit
                            +V{-.181f,.08f,-.128f}*lock;
                blue.spread-=.398f*pivot;
                blue.otherGuard=left+mix(V{.186f,1.323f,-.527f},V{.098f,1.143f,-.533f},launch);
                blue.secondWeight=ease(1527.f,1531.f,f)*(1-ease(1549.f,1562.f,f));
                blue.draft+=V{-.114f,.143f,.242f}*pivot+V{-.093f,.268f,-.19f}*hit;
            }
            palm=f<1526.f?Grip::brace(s,left,forward,blue,f):s.fighter(false,left,forward,blue);
            view.emit(mesh,0);
            ridge(s,f);
            view.emit(mesh,20);
        }
        if(performancePass()&&frame>=1527&&frame<1569){
            // Separate sprays from the planted outside edge and the
            // returning sole. Fragments rise, tumble and drop back onto
            // their own side of the ledge with a single damped bounce.
            for(int j=0;j<2;j++){
                auto &foot=s.poses[0].ankle[j];
                V root=V{foot.x,0,foot.z};
                for(int i=0;i<42;i++){
                    int seed=20091+1117*j+i*71;
                    float age=(f-(j?1555.1f:1527.2f)-4.87f*rnd(seed+1))/60.f;
                    if(age<=0||age>.477f)continue;
                    V radial=turn(-X,Y,2.4f*i);
                    float vert=.41f+1.04f*rnd(seed+3);
                    float air=2*vert/9.81f;
                    float y=age<air?age*(vert-4.905f*age):
                            (age-air)*(.32f*vert-4.905f*(age-air));
                    if(y<0)continue;
                    float r=.0043f+.011f*rnd(seed+7);
                    V d=norm(radial*.81f-X*.419f);
                    V p=root+radial*.12f+d*((.437f+1.17f*rnd(seed+2))*age)+Y*(r+y);
                    V n=turn(Y,d,7*i+age*21.f);
                    s.gem(p,V{.613f,1.63f,.85f}*r,rgb(aqua),ICE,5,3,d,n,cross(d,n),.231f);
                }
            }
            view.emit(mesh,10);
        }
        float t=max(0.f,(f-contact)/60.f);
        if(t>0.f&&t<.84f){
            for(int i=0;i<107;i++){
                int key=318+43*i;
                float age=max(.0f,t-.051f*rnd(key));
                V dir=norm(V{sn(key+1),rnd(key+3),sn(key+7)});
                V v=dir*(.596f+3.944f*rnd(key+13))+Y*1.391f;
                V p={.241f,.053f,.71f*sn(key+17)};
                p+=v*age-Y*(4.905f*age*age);
                V along=turn(dir,X,age*sn(key+27)*8.616f);
                float r=(.018f+.063f*rnd(key+17))*(1-ease(.55f,.79f,t));
                if(r<.001f)continue;
                V side=Scene::sideOf(along,Z);
                s.gem(p,V{r*.536f,r*1.233f,r*.768f},rgb(0xc1f2ff),ICE,5,3,
                      side,along,cross(side,along),.176f);
            }
            view.emit(mesh,10);
        }
        if(frame>=release){
            Descent::guard(f,view,mesh,soleLevel);
            Descent::beach(view,mesh,f);
            V baseHit=core(Descent::impact)-Y*radius;
            Descent::eject(view,mesh,f,baseHit);
            palm=s.poses[0].toe[1];
        }
        // Perspective rays for the shell use the exact same extrinsics.
        view.cues={view.screen(palm),view.screen(nose),view.screen(centre),
                   {f,float(frame),bind,radius},{azimuth,elevation,bank,s.view.eye.w}};
        if(frame<first){
            view.cues.centre=view.screen(s.poses[0].head);
            view.cues.wind=view.screen(s.poses[1].head);
        }
    }
};
