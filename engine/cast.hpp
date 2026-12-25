#include "portrait.hpp"
#include "robes.hpp"
#include "hand.hpp"

struct Act {
    float punch=.2f,run=0,energy=.36f,crouch=0,kick=0;
    V target=O;
    bool lock=false;
    float lean=0,turn=0,look=0,stride=-1,tilt=0,spread=0;
    V toe=O;
    bool footLock=false;
    float yield=0;
    // Lock the longitudinal ankle spacing while the torso turns on a
    // planted stance. Negative retains the usual moving, widening step.
    float stance=-1;
    bool brace=false;
    V support=O;
    float pitch=0;
    V draft=O;
    float toeFlex=1;
    // Separate meshes for a hand grasping a solid sleeve. The wrist
    // target directly constrains the two-bone arm until the release.
    bool customHand=false,customSleeve=false,customCape=false;
    V wristTarget=O;
    bool boundRibbon=false; // trailing ribbon fastened to the mantle
    float sink=0; // additional hip compression in a three point stance
    // Independent secondary controls, always zero in the archive cut.
    float eyelids=0,jawOpen=0,secondWeight=0,forwardCurl=1;
    V headLag=O,hairLag=O,otherGuard=O;
    float propWeight=0;
    V handProp=O; // palm centre of a downward, weight-bearing fist
};
struct Skeleton {
    bool active=false;
    V hip,collar,head;
    V leg[2],knee[2],ankle[2],toe[2];
    V shoulder[2],elbow[2],wrist[2],palm[2];
};
Skeleton poses[2]{};
template<class Transform>
void transformPose(bool fire,const Transform& rotate){
    auto &pose=poses[fire];
    pose.hip=rotate(pose.hip);pose.collar=rotate(pose.collar);pose.head=rotate(pose.head);
    for(int i=0;i<2;i++){
        pose.shoulder[i]=rotate(pose.shoulder[i]);pose.elbow[i]=rotate(pose.elbow[i]);
        pose.wrist[i]=rotate(pose.wrist[i]);pose.palm[i]=rotate(pose.palm[i]);
        pose.leg[i]=rotate(pose.leg[i]);pose.ankle[i]=rotate(pose.ankle[i]);
        pose.knee[i]=rotate(pose.knee[i]);pose.toe[i]=rotate(pose.toe[i]);
    }
    Q &guard=fire?view.guardR:view.guardL;
    const V ground=rotate(guard.xyz);
    guard=vec(ground,expf(-fabsf(ground.y)*1.37f));
}
struct Limb {V mid,end;};
static constexpr float upperArm=.369f,forearm=.349f,femur=.469f,tibia=.457f;
static Limb solve(V base,V dest,V pole,float first,float second){
    const float length=len(dest-base);
    V axis=length<1.e-6f?Y:(dest-base)/length;
    V normal=pole-axis*dot(pole,axis);
    normal=len(normal)>.005f?norm(normal):sideOf(axis,Y);
    float reach=std::clamp(length,fabsf(first-second)+.0005f,first+second-.0005f);
    float along=(reach*reach+first*first-second*second)/(2*reach);
    return {base+axis*along+normal*sqrtf(max(0.f,first*first-along*along)),base+axis*reach};
}
void neckwear(V collar,V up,V face,V side,Dye d,float size){
    V top=collar+up*(.095f*size)+face*.023f;
    V a=collar-up*.126f;
    loom(a,top,face,{{0,.132f*size,.107f},{.34f,.092f*size,.085f},{1,.075f*size,.068f}},d.skin,SKIN,15);
    if(admiralCast()){
        // Tall upturned white Marine Admiral Justice Coat collar behind & beside the neck.
        V back=-face;
        for(int sign:{-1,1}){
            V b0=collar-up*.02f+back*.088f+side*(sign*.055f*size);
            V b1=collar-up*.02f+face*.062f+side*(sign*.138f*size);
            V t0=collar+up*.145f+back*.115f+side*(sign*.072f*size);
            V t1=collar+up*.128f+face*.048f+side*(sign*.165f*size);
            quad(b0,b1,t1,t0,rgb(0xedf1f8),FABRIC);
            quad(b0+face*.008f,t0+face*.008f,t1+face*.008f,b1+face*.008f,d.fire?rgb(0x7c1724):rgb(0x1f365c),FABRIC);
        }
        return;
    }
    for(int i=0;i<3;i++){
        float q=.18f-.013f*i;
        V dir=norm(up+side*(.21f-.15f*i)+face*.15f);
        V mid=collar+up*(.035f*i-.024f)-face*.019f;
        loom(mid-dir*.043f,mid+dir*.027f,face,{{0,q*size*.88f,q*.83f},{.53f,q*size,q*.91f},{1,q*.93f*size,q*.86f}},
            i==2?d.band:i==1?d.inner:d.cloth,FABRIC,22,.058f,.28f);
        brush(mid+face*q*.71f-side*q*.58f,mid+face*q*1.28f-dir*.033f,
              mid+face*q*.73f+side*q*.58f,.0043f,d.boot);
    }
}
// Cloth bunches above the boot and along the flexing knee. The sole is
// constructed along the foot instead of in world space to follow toe-off.
void leggings(V h,V k,V foot,V side,V forward,V up,Dye d,float mass,float toePitch,V &tip){
    V trouser=admiralCast()?d.cloth:(d.fire?d.boot:d.inner);
    V light=admiralCast()?(d.fire?rgb(0x55101a):rgb(0xc6d3e6)):(d.fire?d.inner:d.band);
    V thigh=norm(k-h),calf=norm(foot-k);
    V fronts=norm(cross(side,thigh))*(d.fire?-1.f:1.f);
    if(dot(fronts,forward)<0)fronts=-fronts;
    V across=sideOf(thigh,fronts);
    loom(h,k,fronts,{{-.16f,.086f*mass,.086f},{-.04f,.118f*mass,.119f},
        {.19f,.132f*mass,.135f},{.49f,.116f*mass,.129f},{.77f,.108f*mass,.115f},
        {.83f,.129f*mass,.127f},{.93f,.117f*mass,.11f},{1.12f,.075f*mass,.079f}},
        trouser,FABRIC,16,.072f,.19f,.56f);
    for(int j:{-1,1}){
        V a=h+across*(.119f*mass*j);
        V b=k+across*(.099f*mass*j);
        brush(a,mix(a,b,.58f)+across*j*.031f+fronts*.036f,b,.009f,light,FABRIC);
    }
    oval(k,V{.102f*mass,.104f,.104f},trouser,FABRIC,side,up,forward,12,7);
    V calfCol=admiralCast()?d.cloth:d.boot;
    loom(k,foot,forward,{{-.02f,.101f,.098f},{.16f,.11f,.107f},{.24f,.09f,.092f},
        {.31f,.106f,.107f},{.43f,.083f,.082f},{.87f,.061f,.065f},{1.03f,.057f,.062f}},
        calfCol,admiralCast()?FABRIC:HIDE,14,.057f,.16f,.04f);
    if(!admiralCast()){
        for(int j=0;j<4;j++){
            float v=.18f+j*.18f,r=.106f-.011f*j;
            V a=mix(k,foot,v);
            loom(a,a+calf*(j==0?.021f:.034f),forward,{{0,r,r},{1,r-.001f,r-.001f}},
                 j==0?d.trim:d.band,j==0?IRON:HIDE,14,.019f);
        }
    }
    V f=forward*cos(toePitch)-up*sin(toePitch),u=up*cos(toePitch)+forward*sin(toePitch);
    V mid=foot-u*.042f;
    loom(mid-f*.079f,mid+f*.192f,u,{{0,.041f,.04f},{.11f,.068f,.059f,.011f},
        {.32f,.066f,.088f,.026f},{.53f,.071f,.064f,.017f},{.80f,.077f,.046f},
        {.95f,.063f,.041f},{1,.045f,.029f}},d.boot,HIDE,14);
    loom(mid-f*.071f-u*.045f,mid+f*.19f-u*.045f,u,{{0,.063f,.012f},{.4f,.068f,.013f},
        {.83f,.078f,.014f},{1,.055f,.012f,.012f}},d.band,HIDE,12);
    tip=mid+f*.192f;
}
void sleeve(V shoulder,V elbow,V forward,V side,Dye d,float mass){
    V axis=norm(elbow-shoulder);
    V s=sideOf(axis,forward),face=cross(s,axis);
    oval(shoulder,V{.115f,.121f,.119f}*mass,d.cloth,FABRIC,side,forward,norm(cross(side,forward)),14,9);
    loom(shoulder,elbow,face,{{-.205f,.086f*mass,.071f},{-.044f,.134f*mass,.119f},
        {.25f,.128f*mass,.13f},{.39f,.106f*mass,.103f},{.66f,.106f*mass,.118f},
        {.74f,.126f*mass,.129f},{.90f,.103f,.098f},{1.08f,.102f,.107f}},
        d.cloth,FABRIC,18,.083f,.3f);
    if(!admiralCast()){
        V a=mix(shoulder,elbow,.316f),b=mix(shoulder,elbow,.442f);
        loom(a,b,face,{{0,.14f*mass,.134f},{1,.12f*mass,.118f}},d.band,FABRIC,18,.055f,.17f);
        loom(a,a+axis*.011f,face,{{0,.143f*mass,.141f},{1,.14f*mass,.139f}},d.trim,IRON,18,.045f);
    }
    for(int j=0;j<4;j++){
        V d1=turn(s,axis,j*1.54f),d2=turn(d1,axis,.39f);
        brush(mix(shoulder,elbow,.833f)+d1*.126f,mix(shoulder,elbow,.78f)+d1*.15f,
              mix(shoulder,elbow,.557f)+d2*.108f,.0043f,d.inner,PEN,6,1);
    }
}
V fighter(bool fire,V base,V heading,Act act,bool placeOnly=false){
    Dye d(fire);
    Skeleton &pose=poses[fire];pose.active=true;
    (fire?view.guardR:view.guardL)=vec(base,expf(-fabsf(base.y)*1.37f));
    float br=sat(act.crouch+.022f*sin(t*10.4f+fire*2.8f)),push=sat(act.punch);
    float mass=fire?1.136f:1.f,sign=fire?-1.f:1.f;
    float stride=act.stride<0?t*2.44f+fire*.22f:act.stride;
    float swing=sin(stride*tau)*act.run;
    V f=norm(heading),s=sideOf(f,Y)*sign,upward=norm(cross(s,f))*sign;
    float twist=.092f+.27f*push-.49f*swing+act.turn;
    V flank=s*cos(twist)+f*sin(twist),aim=f*cos(twist)-s*sin(twist);
    float bend=.078f+.363f*push+.55f*act.run+.32f*br-.46f*act.kick+act.lean;
    V axis=norm(upward*cos(bend)+f*sin(bend)+s*act.tilt);
    V skinFront=norm(aim-axis*dot(axis,aim));
    if(act.sink>0){
        // At a full crouch, forward and the spine are nearly parallel.
        // Transport the shoulder frame around the spine, keeping its
        // original handedness as the chest turns down to the ground.
        V down=turn(norm(cross(axis,cross(f,Y))),axis,-twist*sign);
        skinFront=norm(mix(skinFront,down,ease(.002f,.074f,act.sink)));
    }
    V across=norm(cross(skinFront,axis))*sign;
    float ride=.915f-act.sink-.112f*push-.224f*br+act.run*(-.141f+.092f*sq(cos(stride*tau)))+.009f*sin(t*6.3f);
    V hip=base+upward*ride+f*(.069f*push+.11f*act.kick)+s*(.042f*swing);
    if(act.propWeight>0){
        V shoulder=hip+axis*.514f+flank*(.226f*mass)+upward*(.053f*push);
        V delta=shoulder-(act.handProp+upward*.061f);
        float h=dot(delta,upward);
        float horizontal=max(0.f,dot(delta,delta)-h*h);
        // Leave a small angle in the elbow at maximum load. Lower the
        // pelvis by the necessary amount, never stretch the arm bones.
        float reach=upperArm+forearm-.028f;
        float allowed=sqrtf(max(.00001f,reach*reach-horizontal));
        hip-=upward*(act.propWeight*max(0.f,h-allowed));
    }
    V chest=hip+axis*.514f;
    V collar=hip+axis*.615f;
    V head=collar+upward*(fire?.163f:.166f)+f*(.054f+.059f*act.run)-upward*act.run*.032f;
    head+=act.headLag;
    pose.hip=hip;pose.collar=collar;pose.head=head;
    if(placeOnly)return head; // The tracking lens needs its mark before drawing.
    V face=norm(f+s*(.093f+act.look)+upward*(-.073f-.15f*br+.095f*act.run+act.pitch));
    V headUp=norm(upward+s*(act.tilt*.53f-.073f*swing));
    coat(hip,collar,skinFront,across,mass,d,sat(.18f+.48f*push+act.run*.89f+act.kick*.52f),act.draft,act.customCape,act.boundRibbon);
    neckwear(collar,upward,face,s,d,mass);
    portrait(head,face,headUp,d,.28f+act.energy*.59f+br*.08f,.48f*act.look,
             act.eyelids,act.jawOpen,act.hairLag);
    for(int j:{-1,1}){
        float side=j;int idx=j>0;
        V leg=hip+s*(side*.099f);
        float reach=act.stance>=0?side*act.stance:side*(.30f+.21f*push+.067f*br)+.044f*push;
        V step=base+s*(side*.19f)+f*reach+upward*.102f;
        // 34 percent of the running cycle is planted. The forward speed
        // along this line is constant, then the foot lifts and swings past.
        float phase=frac(stride+(j>0?0:.5f)),air=ramp(.34f,1,phase);
        float runX=.38f-(phase*2.28f)+2.28f*smooth(air);
        float lift=sin(air*kPi)*(.36f+.13f*cos(air*kPi));
        V run=base+upward*(.102f+lift)+f*runX+s*(side*.114f);
        step=mix(step,run,act.run);
        float toePitch=act.run*(1.04f*sin(air*kPi*1.37f)*sin(air*kPi))*act.toeFlex;
        if(j>0){
            step=mix(step,leg+f*.836f+upward*.363f,act.kick);
            if(act.footLock)step=act.toe;
            toePitch-=.26f*act.kick;
        }
        if(j<0&&act.brace)step=act.support;
        auto low=solve(leg,step,f+s*(side*.23f)+upward*(act.kick*.61f),femur,tibia);
        if(j<0&&act.propWeight>0&&low.mid.y<.204f){
            // In deep flexion the usual sagittal knee pole can pass below
            // the rock. Roll the knee around the hip-to-ankle axis on its
            // exact IK circle, opening the stance towards the free side.
            V post=norm(low.end-leg);
            V c=leg+post*dot(low.mid-leg,post);
            float radius=len(low.mid-c);
            V rise=norm(Y-post*post.y);
            V flank=norm(cross(post,rise));
            if(dot(flank,s)>0)flank=-flank;
            float h=low.mid.y;
            float gap=max(0.f,.204f-h);
            float height=h+gap*gap/(gap+.037f);
            float z=std::clamp((height-c.y)/max(.00001f,radius*rise.y),-1.f,1.f);
            low.mid=c+(rise*z+flank*sqrtf(max(0.f,1.f-z*z)))*radius;
        }
        pose.leg[idx]=leg;pose.knee[idx]=low.mid;pose.ankle[idx]=low.end;
        leggings(leg,low.mid,low.end,s,f,upward,d,mass,toePitch,pose.toe[idx]);

        V shoulder=chest+flank*(side*.226f*mass)+upward*(.053f*push*side);
        V palm=shoulder+f*(idx?.279f+.48f*push:.35f-.57f*push)
               +upward*(idx?-.19f+.217f*push:-.048f-.34f*push)+s*(.06f*side);
        float swingA=-side*sin(stride*tau);
        V runHand=shoulder+f*(.173f+.52f*swingA)-upward*(.262f-.38f*swingA)+s*(side*.114f);
        palm=mix(palm,runHand,act.run);
        palm=mix(palm,shoulder-f*.19f-upward*.26f+s*side*.42f,act.yield);
        if(idx&&act.lock)palm=act.target;
        if(!idx&&act.secondWeight>0)palm=mix(palm,act.otherGuard,act.secondWeight);
        V punchAxis=norm(palm-shoulder);
        V axisHand=idx&&act.lock?norm(punchAxis*.74f+f*.26f):punchAxis;
        V bendPlane=s*(side*.45f)-upward*.93f-f*(.48f+.39f*act.run);
        V wrist=palm-axisHand*.061f;
        if(idx&&act.customHand)wrist=act.wristTarget;
        if(idx&&act.propWeight>0){
            axisHand=norm(mix(axisHand,-upward,act.propWeight));
            wrist=mix(palm,act.handProp,act.propWeight)-axisHand*.061f;
        }
        auto arm=solve(shoulder,wrist,bendPlane,upperArm,forearm);
        V elbow=arm.mid;
        wrist=arm.end;
        if(!(idx&&act.lock))axisHand=norm(axisHand*.32f+norm(wrist-elbow)*.68f);
        palm=wrist+axisHand*.061f;
        pose.shoulder[idx]=shoulder;pose.elbow[idx]=elbow;pose.wrist[idx]=wrist;pose.palm[idx]=palm;
        sleeve(shoulder,elbow,skinFront,s,d,mass);
        float power=act.energy*(idx?1:.21f);
        if(idx&&act.propWeight>0)power*=1.f-act.propWeight;
        V palmBack=norm(s*side+upward*.37f);
        V thumb=sideOf(palmBack,axisHand)*(sign*side);
        V dorsal=norm(cross(axisHand,thumb))*(sign*side);
        if(!idx||!act.customSleeve)gauntlet(elbow,wrist,dorsal,d,power);
        if(idx&&act.customHand)continue;
        hand(palm,axisHand,thumb,dorsal,d,idx?(1-act.spread)*act.forwardCurl:.79f-.34f*act.run,fire?1.18f:1.08f,power);
        if(idx&&power>.66f)
            tracer(palm-axisHand*.12f,elbow-f*(power*.33f),power*.092f,fire,3.1f,4);
    }
    return pose.palm[1];
}
