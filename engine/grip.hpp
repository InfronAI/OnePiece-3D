#pragma once
#include "flight.hpp"

// The palm catch begins over the blue guard's shoulder. Its final
// pose is also the first pose seen by the overhead camera.
struct Grip {
    static constexpr int first=1488,touch=1497,reverse=1522;
    static float clock(int f){
        static constexpr float marks[][2]={
            {1488,1488},{1489,1489.361f},{1491,1491.553f},{1492,1492.617f},
            {1493,1493.01f},{1494,1494.096f},{1495,1495.426f},{1496,1496.011f},
            {1497,1497},{1498,1497.98f},{1499,1499.623f},{1500,1500.607f},
            {1501,1501.376f},{1502,1502.328f},{1503,1502.867f},{1505,1505.467f},{1506,1505.766f},
            {1507,1506.531f},{1508,1507.057f},{1510,1509.891f},{1512,1512.171f},
            {1513,1512.861f},{1515,1514.271f},{1517,1515.583f},{1519,1518.187f},
            {1520,1519.517f},{1521,1521},{1522,1522}};
        for(size_t i=1;i<sizeof(marks)/sizeof(*marks);i++){
            auto a=marks[i-1],b=marks[i];
            if(f<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],f));
        }
        return float(f);
    }
    static V shift(float f){
        // Lift the two hands as one, then lower them to the release.
        float up=ease(1495,1504,f)-ease(1504,1522,f);
        float cover=1.f-ease(1491,1507,f);
        V reach=V{-.061f,.137f,.031f}*up+V{-.029f,.173f,.062f}*cover;
        return reach;
    }
    static V axis(V hand,float f){
        // The forearm settles into pronation as the hand is caught.
        V contact={-.95323133f,-.27730054f,.1202268f};
        float lock=ease(1491,touch,f)-ease(reverse,1526,f);
        return norm(mix(hand,contact,lock));
    }
    static V catchPoint(float f){return V{-.0861f,1.163f,.145f}+shift(f);}
    static void drive(Scene::Act& a,float f){
        float slip=1.f-ease(first,touch,f),turn=1.f-ease(1495,1522,f);
        a.punch+=.117f*turn;
        a.turn+=.294f*slip-.216f*turn;
        a.crouch+=.091f*slip-.074f*turn;
        a.tilt+=.263f*slip+.073f*turn;
        a.lean+=.172f*slip-.063f*turn;
        a.pitch+=.021f*turn-.197f*slip;
        a.look+=.164f*turn;
        a.draft=V{1.11f,.324f+.427f*cos((f-first)*.236f),-.183f}*turn;
        a.target+=shift(f)+V{.236f,.117f,-.279f}*slip;
    }
    static V brace(Scene& s,V origin,V forward,Scene::Act a,float f){
        float away=1.f-ease(1496,1522,f),dodge=1.f-ease(1488,1499,f);
        float close=1.f-ease(1489,touch,f);
        float exit=ease(reverse+.036f,1526.11f,f);
        a.crouch+=.291f*dodge-.134f*away;
        a.turn+=.397f*dodge-.173f*away;
        a.lean+=.205f*dodge-.081f*away;
        a.tilt+=.389f*dodge-.274f*away;
        a.look+=.318f*dodge-.347f*away;
        a.pitch+=.274f*away-.393f*dodge;
        float gust=ease(1526.f,1519.f,f);
        a.draft=V{-.171f,.164f+.269f*sin((f-first)*.411f),1.384f}*gust;
        V palm=catchPoint(f)+V{-.271f,-.541f,.212f}*close;
        V fingers=norm(Y+V{.681f,-.346f,.317f}*close);
        V side=norm(cross(fingers,X)),back=norm(cross(fingers,side));
        palm=mix(palm,a.target,exit);
        a.target=palm;a.customHand=true;
        a.wristTarget=palm-fingers*.061f;
        s.fighter(false,origin,forward,a);
        auto& pose=s.poses[0];
        pose.palm[1]=pose.wrist[1]+fingers*.061f;
        s.hand(pose.palm[1],fingers,side,back,Scene::Dye(false),.037f+.181f*close,1.08f,a.energy);
        return pose.palm[1];
    }
    static void camera(Scene& s,float f){
        // Arc around the outside shoulder as the ice hand rises. A short
        // push on the line of the arm reveals the open fingers.
        float round=ease(1485.3f,1494.6f,f),lift=ease(1493,1499,f);
        float push=ease(1497,1503,f),rollout=ease(1501,1512,f),hold=ease(1509,1522,f);
        float yaw=.271f-1.057f*round-.913f*lift+.341f*push+.327f*rollout+.189f*hold;
        float height=-.077f+.264f*round+.081f*lift-.274f*push+.041f*rollout;
        V aim={-.134f+.177f*round-.041f*lift+.069f*push-.066f*rollout,
               1.348f+.044f*round-.097f*push+.049f*rollout+.013f*hold,
               .153f-.111f*round+.057f*push};
        V path=norm(V{-1,height,yaw});
        float dist=1.686f-.213f*round+.263f*lift-.111f*push+.213f*rollout+.142f*hold;
        float roll=-.154f+.297f*round-.261f*lift+.213f*push-.163f*rollout-.141f*hold;
        s.camera(aim+path*dist,aim,37.11f+1.963f*lift,roll);
    }
};
