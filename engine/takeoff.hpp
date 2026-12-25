#pragma once
#include "plunge.hpp"
#include "bastion.hpp"

// Follow the outgoing impulse around to the lee of the ice. The guard
// springs from the low shelf and folds into the following reverse shot.
// Both views sample one gravity arc in different local coordinate frames.
struct Takeoff {
    static constexpr int first=201,handOff=217,lastPlant=221,stop=292;
    enum Kind {LANCER=124, FOUNDRY, VOLCANIC, PINNACLE, SPRAY};
    static float exposure(int frame){
        static constexpr float keys[][2]={
            {200,200.0000f},{201,200.0000f},{202,201.0600f},{206,202.1640f},
            {207,204.3340f},{208,207.2920f},{209,208.1800f},{210,209.2430f},
            {211,210.9700f},{212,213.5210f},{216,213.9640f},{217,215.7200f},
            {218,217.9380f},{219,218.3960f},{220,218.8310f},{221,221.0000f},
            {222,221.6900f},{223,221.7340f},{224,221.7880f},{226,221.9650f},
            {227,222.6120f},{228,223.3250f},{229,223.9840f},{230,224.6310f},
            {231,225.4300f},{232,226.3920f},{233,226.8960f},{234,227.5270f},
            {235,228.2140f},{236,229.0610f},{237,231.0250f},{238,232.9860f},
            {239,235.0640f},{240,237.0660f},{241,239.0140f},{242,241.1040f},
            {246,245.1240f},{247,247.7400f},{248,250.1400f},{249,252.3240f},
            {250,253.6920f},{251,254.8800f},{252,255.8470f},{256,258.0540f},
            {260,262.1030f},{264,265.3100f},{268,267.9110f},{270,271.1700f},
            {273,273.4150f},{278,277.6490f},{280,280.8740f},{288,288.1200f},
            {290,289.8700f},{292,292.0000f}};
        for(size_t i=1;i<sizeof(keys)/sizeof(*keys);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return 292;
    }
    static float departure(){return Plunge::departure();}
    static float clock(float f){
        float u=max(f-lastPlant,0.f);
        float offset=292-lastPlant;
        float advance=(lastPlant-departure())*ease(0,offset,u);
        float push=7.71f*ease(0,27,u)*(1.f-ease(27,offset,u));
        return departure()+u+advance+push;
    }
    static V root(float f){
        if(f<=lastPlant)return Bastion::coldFoot(1);
        return Plunge::toShelf(Plunge::jump(clock(f)));
    }
    static float setTime(float f){return f-1.272f*ease(218.f,200.f,f);}
    static void spring(Scene& s,float f){
        V p=root(f),floor=Bastion::coldFoot(1);
        float stand=ease(214.f,221.8f,f);
        float wind=ease(201.f,214.f,f);
        float speed=ease(219.f,239.f,f);
        float clear=ease(221.f,228.f,f);
        float fold=ease(227.f,258.f,f);
        float spin=ease(235.f,290.f,f);
        float bank=ease(218.f,228.f,f);
        auto a=Plunge::posture(292.f,p);
        auto pose=Bastion::brace(setTime(f)-150.f,1,1,1,1);
        V dir=norm(mix(Bastion::heading(),a.heading,fold));
        float swivel=sin(kPi*spin);
        pose.crouch=mix(pose.crouch,.242f,stand)+.251f*sin(kPi*fold);
        pose.crouch=mix(pose.crouch,a.act.crouch,fold);
        pose.sink*=1.f-stand;
        pose.punch=mix(pose.punch,a.act.punch,stand);
        pose.lean=mix(pose.lean-.061f*wind,-.218f,stand);
        pose.lean=mix(pose.lean,a.act.lean,fold);
        pose.tilt=mix(pose.tilt+.148f*wind,a.act.tilt,stand)+.216f*swivel;
        pose.turn=mix(pose.turn-.363f*wind,a.act.turn,bank)-.743f*swivel;
        pose.pitch=mix(pose.pitch+.17f*wind,a.act.pitch,fold);
        pose.energy=mix(pose.energy,a.act.energy,stand);
        pose.spread=mix(pose.spread+.163f*wind,a.act.spread,fold);
        pose.draft=mix(pose.draft,V{-1.416f,.41f-.397f*speed,.317f},stand)*(1.f-spin);
        pose.footLock=pose.brace=pose.lock=true;
        V rise=p-floor;
        V support=p+V{-.451f,.273f,.049f};
        V toe=p+V{.267f,.679f,.226f};
        pose.support=mix(pose.support+rise,mix(support,a.act.support,fold),clear);
        pose.toe=mix(pose.toe+rise,mix(toe,a.act.toe,fold),clear);
        V reach=mix(p+V{.914f,.614f,.444f},p+V{.623f,1.972f,.053f},bank);
        pose.target=mix(pose.target,mix(reach,a.act.target,fold),ease(213.6f,222.83f,f));
        pose.customHand=f<218.245f;
        pose.wristTarget+=V{.019f,.894f,.117f}*ease(214.f,219.601f,f);
        s.fighter(false,p,dir,pose);
        if(pose.customHand)Bastion::press(s,floor,ease(218.3f,214.01f,f));
        float tilt=.261f*clear*(1.f-spin)+a.bank*spin-.733f*swivel;
        float twist=.219f*clear*(1.f-spin)+a.angle*spin+1.931f*swivel;
        Plunge::orient(s,tilt,twist);
        float yaw=Plunge::yaw*ease(221.f,281.f,f);
        if(yaw>0){
            auto spinPoint=[&](V q){return p+turn(q-p,Y,yaw);};
            for(auto& e:s.vertices){e.p=spinPoint(e.p);e.n=turn(e.n,Y,yaw);}
            s.transformPose(false,spinPoint);
        }
    }
    struct Coal {V nose,grip;float radius;};
    static Coal follow(Scene& s,float f){
        V base=Bastion::hotFoot;
        V facing=norm(-X+Z*.284f);
        float push=ease(203.13f,221.f,f);
        float fall=ease(227.f,252.f,f);
        float swivel=ease(246.f,282.f,f);
        float charge=ease(266.f,289.f,f);
        auto pose=Bastion::drive(base,1,1);
        pose.target+=V{-.378f*push+.453f*fall, -.04f*push-.915f*fall+.271f*charge,.642f*push-.623f*swivel};
        pose.turn+=.763f*ease(200.f,209.f,f)-.491f*fall-.841f*swivel;
        pose.pitch=.551f*push+.37f*swivel;
        pose.punch-=.38f*fall;
        pose.crouch+=.27f*fall;
        pose.lean=-.259f*push+.47f*fall;
        pose.look=.149f*push+.433f*swivel;
        pose.tilt-=.138f*push+.161f*fall;
        pose.draft=V{1.233f,.814f+.416f*sin(f*.68f),.331f+1.27f*swivel}*ease(200,208,f);
        Bastion::lockBoots(pose,base,facing,true);
        // While the high angle hides the deck the red guard changes
        // stance, one foot at a time. Preserve both contacts on the cut.
        auto next=Plunge::stance(292);
        auto& a=next.act;
        float ready=ease(237.f,287.f,f);
        facing=norm(mix(facing,turn(next.heading,Y,Plunge::yaw),ready));
        pose.pitch=mix(pose.pitch,a.pitch,ready);
        pose.energy=mix(pose.energy,a.energy,ready);
        pose.punch=mix(pose.punch,a.punch,ready);
        pose.turn=mix(pose.turn,a.turn,ready);
        pose.crouch=mix(pose.crouch,a.crouch,ready);
        pose.lean=mix(pose.lean,a.lean,ready);
        pose.tilt=mix(pose.tilt,a.tilt,ready);
        pose.look=mix(pose.look,a.look,ready);
        pose.spread=mix(pose.spread,a.spread,ready);
        pose.draft=mix(pose.draft,turn(a.draft,Y,Plunge::yaw),ease(261.f,292.f,f));
        pose.target=mix(pose.target,Plunge::toShelf(a.target),ready);
        auto step=[&](V p,V q,float u){
            return mix(p,Plunge::toShelf(q),smooth(u))+Y*(.072f*sin(kPi*u));
        };
        pose.toe=step(pose.toe,a.toe,ramp(239.f,249.f,f));
        pose.support=step(pose.support,a.support,ramp(251.f,263.f,f));
        V palm=s.fighter(true,base,facing,pose);
        V tip=V{1.576f,4.76f,-.062f}+V{.124f,.117f,.138f}*push;
        tip+=V{.581f,.427f,-.129f}*ease(221.f,234.f,f);
        tip=mix(tip,palm+V{-.233f,.41f,.177f},fall);
        return {tip,palm,(1.004f-.183f*ease(200.f,208.f,f))*(1.f-ease(230,253,f))};
    }
    // Solve for a lens that sees two moving marks at once. Framing each
    // at a specified screen location determines the subtended angle. This
    // avoids a roll singularity when the airborne actor passes overhead.
    static void dualTarget(Flight& view,V eye,V high,V low,float u,float v,float x,float y){
        auto& s=view.actor;
        V a=norm(high-eye),b=norm(low-eye);
        auto film=[&](float left,float top,float focal){
            return norm(V{(2*left-1)*view.aspect,1-2*top,-focal});
        };
        float r=dot(a,b),near=.677f,far=3.314f;
        for(int j=0;j<19;j++){
            float focal=.5f*(near+far);
            float angle=dot(film(u,v,focal),film(x,y,focal));
            if(angle>r)far=focal;else near=focal;
        }
        float f=.5f*(near+far);
        V p=film(u,v,f),q=film(x,y,f);
        V ww=norm(cross(a,b)),cw=norm(cross(p,q));
        V wh=cross(ww,a),ch=cross(cw,p);
        auto map=[&](V d){return dot(d,p)*a+dot(d,ch)*wh+dot(d,cw)*ww;};
        s.right=map(X);s.up=map(Y);s.look=map(-Z);s.eye=eye;
        s.view.forward=vec(s.look,0);
        s.view.up=vec(s.up,s.t);
        s.view.eye=vec(eye,f);
        s.view.right=vec(s.right,view.aspect);
    }
    struct Key {float f;V eye;float u,v,x,y;};
    static Key lens(float f){
        static const Key k[]={
            {200.00000f,{4.61800f,1.31000f,4.74600f},0.32900f,0.74100f,0.73500f,0.63800f},
            {201.48000f,{4.59800f,1.30900f,4.76700f},0.32900f,0.74000f,0.73500f,0.63800f},
            {207.53000f,{4.51100f,1.03600f,5.02200f},0.33100f,0.75600f,0.75100f,0.65700f},
            {209.12000f,{4.59000f,1.02300f,5.04500f},0.32600f,0.74800f,0.74800f,0.65200f},
            {213.91300f,{4.77000f,0.98100f,4.98700f},0.31900f,0.73300f,0.73200f,0.65800f},
            {218.14000f,{4.85300f,1.07400f,4.87300f},0.31000f,0.65800f,0.73600f,0.67600f},
            {218.76000f,{4.88000f,1.12100f,4.81200f},0.30700f,0.64000f,0.73800f,0.67800f},
            {221.00000f,{4.97300f,1.21900f,4.73900f},0.30600f,0.60200f,0.74400f,0.68800f},
            {222.04000f,{5.02400f,1.39600f,4.62900f},0.30800f,0.51700f,0.75000f,0.73300f},
            {222.31000f,{5.00600f,1.40200f,4.60700f},0.30500f,0.50800f,0.75100f,0.73900f},
            {226.93000f,{5.67000f,2.47000f,4.09300f},0.31400f,0.38600f,0.76700f,0.83700f},
            {230.68000f,{6.14000f,3.44400f,3.61200f},0.29800f,0.33300f,0.78300f,0.93600f},
            {234.53000f,{6.35100f,3.85100f,3.11300f},0.29300f,0.28900f,0.81700f,1.03000f},
            {237.99000f,{6.28800f,3.82500f,3.26900f},0.28200f,0.22100f,0.85600f,1.17500f},
            {243.63000f,{5.68400f,3.74600f,2.95700f},0.26100f,0.16100f,0.87500f,1.51300f},
            {246.74000f,{5.28800f,3.61000f,2.74900f},0.25300f,0.14900f,0.88100f,1.47100f},
            {249.47000f,{4.93000f,3.42900f,2.80700f},0.24200f,0.13800f,0.87800f,1.36100f},
            {253.21000f,{4.55000f,3.12100f,2.71800f},0.23100f,0.15100f,0.84100f,1.24700f},
            {259.17000f,{4.21200f,2.76900f,2.65000f},0.21800f,0.14400f,0.82400f,1.12200f},
            {262.91000f,{4.05100f,2.65200f,2.64000f},0.20300f,0.13800f,0.80300f,1.03600f},
            {266.61000f,{3.92100f,2.49100f,2.61700f},0.18400f,0.12900f,0.78600f,0.98800f},
            {270.21000f,{3.51400f,2.21300f,2.53100f},0.16700f,0.11200f,0.74800f,0.86200f},
            {277.11000f,{3.51700f,2.14800f,2.48700f},0.14100f,0.11800f,0.75100f,0.86800f},
            {280.47000f,{3.71100f,2.26400f,2.46000f},0.12900f,0.13100f,0.76900f,0.89800f},
            {287.72000f,{4.02300f,2.39100f,2.22300f},0.11100f,0.13300f,0.73100f,0.84700f},
            {292.00000f,{4.18000f,2.48000f,2.13000f},0.08800f,0.15700f,0.73000f,0.87300f}};
        for(size_t j=1;j<sizeof(k)/sizeof(*k);j++){
            auto a=k[j-1],b=k[j];
            if(f>b.f)continue;
            float t=ramp(a.f,b.f,f);
            return {f,mix(a.eye,b.eye,t),mix(a.u,b.u,t),mix(a.v,b.v,t),mix(a.x,b.x,t),mix(a.y,b.y,t)};
        }
        return k[sizeof(k)/sizeof(*k)-1];
    }
    static void figure(Flight& view,Flight::Mesh& mesh,int kind){
        size_t first=mesh.size();
        view.emit(mesh,2);
        for(size_t i=first;i<mesh.size();i++)mesh[i].drawing.y=kind;
    }
    static void spires(Flight& v,Flight::Mesh& mesh,float f){
        auto& s=v.actor;
        float grow=.217f*ease(215.f,257.f,f);
        // After the knuckle draws back the broken front shelf settles
        // into the cliff. Its raised lip must clear both the ankle and
        // the loose trailing fabric before the leap.
        float slip=ease(203.f,223.f,f);
        V shear=V{-.961f,-.482f,-.637f}*slip;
        V high=Bastion::wallFoot(1,1,1)+shear;
        Bastion::terrain(v,mesh,Bastion::hotFoot,high,48.728f,1,1);
        Bastion::crown(s,1,grow);
        for(auto& e:s.vertices)e.p+=shear;
        Bastion::deck(s);
        size_t lip=s.vertices.size();
        Bulkhead::buttress(s,1,1);
        for(size_t j=lip;j<s.vertices.size();j++)s.vertices[j].p+=V{-1.141f,-1.813f,-.39f}*slip;
        for(int j=0;j<29;j++){
            float t=tau*j/29.f;
            int seed=97*j+201;
            float h=6.387f+.941f*sn(seed+3)+grow*(4.627f+1.236f*sn(seed+2));
            V p=V{-1.416f,-.421f,-4.88f}+V{2.338f*cos(t),0,2.141f*sin(t)};
            V axis={-.471f+.417f*sn(seed+4),h,.763f*sn(seed+6)};
            float width=.817f+.636f*rnd(seed+7);
            s.crag(p,axis,X,Z,width,width*1.214f,false,seed);
        }
        v.emit(mesh,PINNACLE);
    }
    static void scatter(Flight& v,Flight::Mesh& mesh,float f){
        auto& s=v.actor;
        for(int j=0;j<269;j++){
            int seed=j*113+611;
            bool red=j<87;
            float start=red?198.f+32.f*rnd(seed):219.f+17.f*rnd(seed);
            float dt=(f-start)/60.f;
            if(dt<=0)continue;
            float t=tau*rnd(seed+1);
            float r=.53f*sqrtf(rnd(seed+3));
            V axis={cos(t),0,sin(t)};
            V origin=red?V{2.103f,3.65f,-.176f}:Bastion::coldFoot(1);
            V speed=axis*(1.37f+4.173f*rnd(seed+4))+(red?Y*(1.67f+4.38f*rnd(seed+5)):V{2.91f,10.43f+9.671f*rnd(seed+6),-.861f});
            V p=origin+axis*r+speed*dt-Y*(4.905f*dt*dt);
            if(p.y<.043f||len(p-s.eye)<.56f)continue;
            V up=turn(norm(speed-Y*(9.81f*dt)),norm(randomVec(seed+8)),dt*9.38f);
            float w=(.009f+.067f*sq(rnd(seed+2)))*ease(0,.041f,dt);
            if(!red)w*=.513f+.487f*ease(265.f,244.f,f);
            if(red)w*=ease(260.f,236.f,f);
            else w*=ease(291.f,252.f,f);
            if(w<.002f)continue;
            if(red){
                float peak=w*(1.787f+1.153f*rnd(seed+9));
                V u=Scene::sideOf(up,Z);
                s.gem(p,{w,peak,w*.763f},O,EMBER,6,3,u,up,cross(u,up),.43f);
            }else s.crystal(p,p+up*w*(1.46f+1.13f*rnd(seed+9)),w,dt*9.1f,seed);
        }
        v.emit(mesh,SPRAY);
    }
    static void build(int frame,float ratio,Flight& v,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=exposure(frame);
        auto& s=v.actor;
        auto k=lens(f);
        // Roll round the low shoulder as the mantle whips past the
        // lens. The high mark is steadier than the near one.
        float move=ease(251.f,262.f,f);
        float wake=sin(.389f*(frame-257))*.016f+sin(.787f*frame)*.007f;
        float bob=sin(.693f*(frame-256))*.017f+.009f*cos(1.117f*frame);
        k.x+=move*(wake+.018f*ease(263.f,279.f,f));
        k.y+=move*bob;
        float track=ease(267,277,frame);
        float shift=track*(.043f*sin((frame-267)*.524f)+.021f*sin((frame-269)*1.171f));
        k.x+=shift;
        k.y+=track*.037f*cos((frame-270)*.637f);
        k.u+=.151f*shift;
        k.u+=.431f*wake*move;
        k.v+=.491f*bob*move;
        k.eye+=move*V{.106f*cos(.39f*frame),.049f*sin(.438f*frame),.084f*sin(.423f*frame)};
        s.begin(frame,60,1902,1080,false);
        s.t=setTime(f)/60.f;
        v.aspect=ratio;v.tick=f;
        s.eye=k.eye;
        spring(s,f);
        auto& cold=s.poses[0];
        V look=mix(cold.hip,cold.head,.35f);
        size_t pivot=s.vertices.size();
        Coal fire=follow(s,f);
        dualTarget(v,k.eye,look,s.poses[1].head,k.u,k.v,k.x,k.y);
        std::vector<Vertex> hot(s.vertices.begin()+pivot,s.vertices.end());
        s.vertices.resize(pivot);
        figure(v,mesh,LANCER);
        s.vertices.swap(hot);
        figure(v,mesh,FOUNDRY);
        if(fire.radius>.024f){
            Bastion::strike(s,fire.nose,fire.grip,fire.radius,setTime(f)-150.f);
            size_t start=mesh.size();
            v.emit(mesh,VOLCANIC);
            V axis=norm(fire.grip-fire.nose),across=norm(cross(Z,axis)),back=cross(axis,across);
            for(size_t j=start;j<mesh.size();j++){
                V p=(mesh[j].impulse.xyz-fire.nose)/fire.radius;
                mesh[j].impulse=Q{dot(p,across),dot(p,axis),dot(p,back),fire.radius};
            }
        }
        spires(v,mesh,f);
        scatter(v,mesh,f);
        v.cues={v.screen(fire.grip),v.screen(fire.nose),v.screen(look),
                Q{f,fire.radius,ease(219.f,251.f,f),ease(201.f,222.f,f)},
                Q{k.eye.x,k.eye.y,k.eye.z,float(frame)}};
    }
};
