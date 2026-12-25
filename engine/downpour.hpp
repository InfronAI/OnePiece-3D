#pragma once
#include "plunge.hpp"

// Track the same leading fireball from the upstroke through cloud cover
// to sea level. Secondary projectiles have their own velocity and range.
struct Downpour {
    enum Material {CINDER=45,CORE,SKY,SEA};
    static constexpr int first=712,launch=727,reverse=849,stop=940,count=21;
    static constexpr float g=9.81f;
    static float clock(int frame){
        if(frame<=717)return first+.197f*(frame-first);
        if(frame<723)return 714.416f+(frame-718)*1.686f;
        if(frame<727)return 721.883f+(frame-723)*.933f;
        if(frame<747)return float(frame);
        if(frame<849){
            constexpr float draw[]={1.613f,3.127f,4.361f,5.512f,6.791f,7.947f,8.423f,8.841f,9.241f,9.61f};
            if(frame>=847)return 846.969f+(frame-847)*1.041f;
            int n=frame-747;
            return 746.f+10*(n/10)+draw[n%10];
        }
        if(frame==849)return 849;
        if(frame<857)return 850.743f+.207f*(frame-850);
        if(frame<867)return 856.726f+(frame-857)*1.046f;
        if(frame>=937)return float(frame);
        constexpr float close[]={1.271f,2.487f,3.749f,4.887f,6.071f,7.341f,8.047f,8.681f,9.292f,9.96f};
        int n=frame-867;
        return 866.f+10*(n/10)+close[n%10];
    }
    static V caster(Scene& s,float f){
        float pull=ease(713,721,f),strike=ease(719,727,f);
        float follow=ease(727,742,f);
        V face=norm(-X+.351f*Z);
        Scene::Act act;
        act.punch=.097f+.627f*strike;
        act.energy=.734f+.254f*pull;
        act.turn=.17f+.661f*pull-1.134f*strike;
        act.crouch=.137f+.43f*pull-.481f*strike;
        act.lean=-.233f-.37f*strike+.092f*follow;
        act.tilt=.219f-.274f*strike;
        act.lock=act.footLock=act.brace=true;
        V windup={.154f+.396f*pull,1.041f-.259f*pull,.376f};
        act.target=mix(windup,V{-.387f,2.31f,.211f},strike);
        act.toe=V{-.34f,Counterturn::soleLevel,.214f};
        act.support=V{.321f,Counterturn::soleLevel,-.169f};
        s.fighter(true,O,face,act);
        return s.poses[1].palm[1];
    }
    static V muzzle(){
        static const V source=[](){
            Scene s;
            s.begin(launch,60,1902,1080,false);
            s.camera(V{1,.1f,3},Y,50.f);
            return caster(s,launch);
        }();
        return source;
    }
    static V bay(){return V{-13.73f,0,23.71f};}
    static float fire(int j){
        return j<3?launch+float(j)*4.33f:launch+2.073f*j+sn(1401+j);
    }
    static float impact(int j){
        constexpr float keys[]={955,978,985,993};
        if(j>=18)return 963.f+7.f*(j-18);
        return j<4?keys[j]:978.f+3.61f*j+13.17f*sn(91*j);
    }
    static V target(int j){
        const V mark[]={{.703f,0,1.13f},{-.437f,0,.031f},{-1.96f,0,.527f},{1.326f,0,.447f}};
        if(j<4)return bay()+mark[j];
        if(j>=18){
            const V flank[]={{-3.921f,0,-1.687f},{-2.17f,0,-1.361f},{-3.119f,0,.134f}};
            return bay()+flank[j-18];
        }
        float a=2.399963f*j+.113f*sn(712+j);
        float r=6.137f+13.71f*rnd(771*j+13);
        return bay()+r*(X*cos(a)+Z*sin(a));
    }
    static V position(int j,float f){
        float travel=impact(j)-fire(j);
        return Plunge::arc(muzzle(),target(j),travel,(f-fire(j))/travel);
    }
    static V velocity(int j,float f){
        float dt=(impact(j)-fire(j))/60.f;
        return (target(j)-muzzle())/dt+Y*g*(dt*.5f-(f-fire(j))/60.f);
    }
    static float radius(int j,float f){
        float grow=ease(fire(j),fire(j)+26.f,f);
        if(f<reverse)return (.053f+.319f*grow)*(.713f+.678f*rnd(42*j));
        return (j==0?.947f:.731f+.36f*rnd(93*j))*(.437f+.563f*ease(849,871,f));
    }
    static void shower(Scene& s,float f,int firstID,bool streaks){
        for(int i=firstID;i<count;i++){
            if(f<fire(i)||f>impact(i))continue;
            V p=position(i,f),d=norm(velocity(i,f));
            V a=Scene::sideOf(d,X),b=cross(d,a);
            float r=radius(i,f);
            if(i>=18)r*=streaks?.699f:.741f;
            if(!streaks)r*=.819f;
            else{
                // Avoid an occluding companion in the lens path.
                float depth=dot(p-s.eye,s.look);
                if(depth<.13f)continue;
                r*=.461f*ease(.071f,2.43f,depth);
                if(r<.006f)continue;
            }
            float h=(.393f+1.471f*rnd(13*i+144))*(streaks?.813f:1.23f);
            s.loftRock(p,a,b,d,r);
            s.loom(p,p-d*(h+.64f*r),b,{{0,.83f*r,.88f*r},{.307f,.641f*r,.611f*r},
                    {.741f,.22f*r,.214f*r},{1,.004f,.004f}},rgb(red),EMBER,8,.14f,float(i));
            if(streaks||i<3)for(int j=0;j<5;j++){
                V dir=turn(a,d,tau*j*.2f);
                V q=p+dir*(r*.68f);
                V v=-d*(h*(.413f+.427f*rnd(j+137*i)))+dir*r*.234f;
                s.flameTongue(q,v,cross(d,dir),dir,r*.284f,f*.067f+j,j,.92f);
            }
        }
    }
    static void sky(Scene& s){
        s.oval(s.eye,V{200,200,200},rgb(white),STEAM,X,Y,Z,40,22);
    }
    static void sea(Scene& s){
        V a=bay()-X*83.f-Z*83.f;
        s.quad(a,a+Z*166.f,a+Z*166.f+X*166.f,a+X*166.f,rgb(white),SURFACE);
        for(int j=0;j<36;j++){
            int k=911+j*153;
            float a=tau*j/36;
            V p=bay()+(X*cos(a)+Z*sin(a))*(13.71f+3.173f*sn(k))-Y*3.14f;
            s.crag(p,Y*(2.639f+1.983f*rnd(k+1))-X*.781f,X,Z,1.337f,1.81f,j<6,k);
        }
    }
    static void rocket(Flight& view,Flight::Mesh& mesh,float f){
        Scene& s=view.actor;
        float reach=ease(715,723,f);
        float shoot=ease(719,731,f);
        float leave=ease(726,750,f);
        float floatUp=ease(741,784,f);
        float high=ease(756,816,f);
        V leading=position(0,max(f,float(launch)));
        V prep=V{-.714f,.181f,1.31f};
        V firstAim=V{-.123f,1.154f-.165f*reach,.041f};
        V centre=mix(firstAim,Y*2.14f,shoot);
        V eye=prep+V{.111f,-.081f,-.13f}*reach+V{-.833f,.11f,-.143f}*shoot;
        V away=V{3.39f,1.126f,3.071f};
        V low=V{1.381f,3.117f,3.173f};
        eye=mix(eye,mix(away,low,floatUp),leave);
        centre=mix(centre,mix(leading,V{-4.41f,18.43f,8.48f},.817f*high),leave);
        float roll=.331f-.661f*shoot+.391f*leave-.717f*high;
        float fov=49.773f+.621f*reach+13.11f*leave-4.71f*high;
        if(f<733)s.camera(eye,centre,fov,roll);
        else{
            float find=ease(733,742,f);
            float left=.49f+.112f*find-.151f*floatUp+.061f*high;
            float up=.361f-.077f*find+.164f*floatUp+.083f*high;
            Plunge::frameAt(view,eye,centre,left,up,fov,roll);
        }
        V hand=muzzle();
        if(f<751){
            hand=caster(s,f);
            V arm=norm(hand-s.poses[1].elbow[1]);
            view.emit(mesh,0);
            V nose=hand+arm*.16f;
            Intercept::flames(s,nose,arm,.121f+.167f*reach,.511f,.961f,11);
            view.emit(mesh,CORE);
        }
        shower(s,f,0,false);view.emit(mesh,CINDER);
        sky(s);view.emit(mesh,SKY);
        view.tip=leading;view.fist=hand;
        view.cues={view.screen(leading),view.screen(centre),view.screen(hand),
                   {f,0,shoot,leave},vec(eye,s.view.eye.w)};
    }
    static void fall(Flight& view,Flight::Mesh& mesh,float f){
        Scene& s=view.actor;
        float flare=ease(853,875,f),close=ease(864,892,f);
        float side=ease(886,909,f),over=ease(904,915,f);
        float far=ease(906,928,f);
        V p=position(0,f),v=norm(velocity(0,f));
        float size=radius(0,f);
        V low=norm(V{-.413f,-.731f,.913f});
        V shift=norm(V{.512f,-.265f,1.f});
        V high=norm(V{.624f,.817f,.71f});
        V axis=norm(mix(mix(low,shift,side),high,over));
        float distance=6.617f-3.267f*flare-1.601f*close-.414f*side+1.651f*over+2.763f*far-.327f*ease(937,940,f);
        float pan=.653f+.026f*flare-.142f*close+.19f*side-.044f*far-.071f*ease(878,885,f)+.047f*ease(898,906,f);
        float tilt=.461f+.049f*flare-.053f*close+.044f*over+.006f*far;
        V centre=p-v*size*.63f;
        V eye=centre+axis*distance;
        float roll=.013f-.191f*close-.071f*side+.417f*over-.119f*far-.319f*ease(876,884,f)+.191f*ease(896,904,f);
        Plunge::frameAt(view,eye,centre,pan,tilt,48.913f+6.78f*close,roll);
        V back=turn(Scene::sideOf(v,X),v,-1.197f-.914f*close-.416f*ease(876,886,f)-.287f*ease(896,904,f)+.43f*over);
        s.moltenFist(p,v,back,size,3.31f*size,.998f,443,true);
        size_t firstVertex=mesh.size();
        view.emit(mesh,CORE);
        // Coordinates in the moving rigid fist, used to transport the
        // outer crust while gas flows along the length of the wrist.
        V flank=norm(cross(v,back));
        for(size_t i=firstVertex;i<mesh.size();i++){
            auto& u=mesh[i].impulse;
            V r=(u.xyz-p)/size;
            u=Q{dot(r,flank),dot(r,back),-dot(r,v),u.w};
        }
        shower(s,f,1,true);view.emit(mesh,CINDER);
        sky(s);view.emit(mesh,SKY);
        sea(s);view.emit(mesh,SEA);
        view.tip=p;view.fist=centre;
        view.cues={view.screen(p),view.screen(centre),view.screen(p-v*size*1.867f),
                   {f,1,size,over},vec(eye,s.view.eye.w)};
    }
    static void build(int frame,float aspect,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=clock(frame);
        view.tick=f;view.aspect=aspect;
        auto& s=view.actor;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        if(frame<reverse)rocket(view,mesh,f);
        else fall(view,mesh,f);
    }
};
