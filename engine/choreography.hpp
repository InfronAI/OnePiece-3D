void establish(V at,V target,float fov,float roll,float speed=0,float shake=0){
    V kick=randomVec(int(t*30+.1f))*shake;
    float d=view.middle.w;
    float arc=d*.048f*sin(t*6.7f);
    V shift=cross(target-at,Y)*arc;
    camera(at+kick+shift,target+kick*.35f,fov*(1+d*.061f*cos(t*7.23f)),
           roll+.047f*kick.x+d*.042f*sin(t*8.24f));
    view.fx.x=speed;
}
void closeCombat(V offset,float separation,float reach,float charge){
    for(int i:{-1,1}){
        V fist=offset+V{i*(separation-.028f),1.33f,.297f};
        Act a{reach,0,charge,.1f,0,fist,true};
        a.lean=.073f*sin(11*t)+.08f*(1-reach);
        a.tilt=.082f*sin(7*t+i);a.turn=.065f*sin(9.4f*t+i);
        fighter(i>0,offset+X*((1.012f+separation)*i),-X*i,a);
        (i>0?view.hot:view.cold)=vec(fist,charge*1.4f);
    }
}
#include "impacts.hpp"
#include "pursuit.hpp"
#include "inserts.hpp"
#include "strikes.hpp"
#include "opening.hpp"
#include "air.hpp"
void first(const std::string& id,float f,float u){
    if(id=="seal"){seal(u);return;}
    if(id=="opening"||id=="strike"){intro(id=="opening",u);return;}
    if(id=="bastion"||id=="rise"){barricade(id=="rise",u);return;}
    if(id=="dive"||id=="rain"){aerial(id=="dive",u);return;}
    if(id=="dodge"){slip(u);return;}
    if(id=="block"||id=="kick"){
        if(f<296)parry(f);else roundhouse(f);return;
    }
    if(id=="launch"){groundStrike(f,u);return;}
    if(id=="meteor"){climb(u);return;}
    if(id=="fall"){descend(u);return;}
    throw std::runtime_error("Missing opening action "+id);
}

#include "fracture.hpp"
#include "tide.hpp"
#include "shell.hpp"
#include "breach.hpp"
void channel(const std::string& id,float f,float u){
    if(id=="splash")splashdown(u);
    else if(id=="sink")immerse(u);
    else if(id=="surge")seaWall(u);
    else if(id=="under")belowIce(u);
    else if(id=="shelf")tiltedShelf(u);
    else if(id=="wake")aftershock(u);
    else if(id=="rift")fracture(u);
    else if(id=="lances"||id=="volley")javelins(id=="volley",u);
    else if(id=="breach"||id=="ram"){
        punchThrough(id=="ram",u);
        if(id=="breach"){
            view.fx.z+=.214f*expf(-sq((2*f-1425)*.111f));
            view.exposure.w=.216f*ease(.84f,1,u);
        }
    }
    else if(id=="lock")reversal(u);
    else if(id=="prison"||id=="orb")imprison(u,id=="prison");
    else throw std::runtime_error("Missing channel action "+id);
}
#include "duality.hpp"
void duel(const std::string &id,float f,float u){
    if(id=="beast"||id=="howl")breakout(u,id=="howl");
    else if(id=="summon"||id=="wings")wingRise(id=="wings",u);
    else if(id=="bird"||id=="soar"||id=="beak")flyby(id=="soar",id=="beak",u);
    else if(id=="maw")throughTeeth(u);
    else if(id=="collision"||id=="hunt"||id=="spray")
        expanse(id=="hunt",id=="spray",u,(f-1069)/30);
    else if(id=="bite"||id=="shatter")biteDown(id=="shatter",u);
    else if(id=="meet"||id=="grip")ricochet(u,id=="meet");
    else if(id=="retreat"||id=="charge")powerStroke(id=="retreat",u);
    else if(id=="blast")finalContact(u);
    else if(id=="knuckle"&&2*f<2338)frostFist(sat((2*f-2281)/56.f));
    else if(id=="knuckle"||id=="visor")sight(sat((2*f-2338)/33.f));
    else throw std::runtime_error("Missing duel action "+id);
}
#include "undertow.hpp"
#include "endgame.hpp"
void finale(const std::string& id,float f,float u){
    if(id=="tunnel")pipeWave(u);
    else if(id=="melt")throughIce(u);
    else if(id=="run")escapeTunnel(u);
    else if(id=="evade")aerialTurn(u);
    else if(id=="giant"||id=="pressure")leviathan(u,id=="pressure");
    else if(id=="shadow")overhang(u);
    else if(id=="chase"||id=="sprint")sprintOut(id=="sprint",u);
    else if(id=="canyon")narrows(u);
    else throw std::runtime_error("Missing final action "+id);
}
