#pragma once
#include "frame.hpp"
#include "heading.hpp"
// Metres. South is +z. Lenses are vertical fields of view in degrees.
//  0   6   10   14     18    21    24   27  30   33   36  40.5    44
//  48     51    54    57   60     64        72
constexpr F3 pier={-188,7.0f,1130},stackBase={228,59,-112},pipeCenter={20,116,176};
constexpr F3 hotA={734,196,-384},hotB={872,165,-73},hotC={584,139,266};
constexpr F3 hitA={155,61,385},hitB={-124,85,106};
const Take cuts[]={
// open crossing, a chain and the cliff
{0,6, {-557,134,1810},{-257,32,1383}, {-113,82,438},{-88,84,373},27,32.5, -1,0,0},
{6,10, {-190.53,7.90,1131.98},{-188.39,7.74,1132.39}, {-188,7.42,1130.11},{-187.77,7.391,1130.27},32,34,1,-2.2,0},
{10,14, {-154,8.4,1142},{-69,6.6,1430},{-181,5,1120},{-186,12,1163},31,38,-4,2,0},
{14,18, {-874,263,1522},{-357,352,1317}, {-421,31,612},{-253,74,393},30,30,3,-2,0},
// day four. Old district and furnace
{18,21, {-147,115,462},{-37,89,409}, {-122,91,352},{-9,95,342},38,46,3,-2,1},
{21,24, {485,177,686},{546,147,391}, {701,246,-353},{705,353,-325},33,45,0,-2,1},
{24,27, {-73,146,598},{-87,117,616},{385,491,-109},{151,171,403},40,41,-4,7,1},
{27,30, {334,214,526},{183,127,649},{154,56,387},{107,52,418},42,49,4,-3,1},
{30,33, {-38,117,799},{53,216,191}, {-18,14,478},{-32,34,-174},39,46,3,-6,1},
{33,36, {-366,206,604},{-156,204,568},{-194,88,272},{-114,152,164},42,47,0,-5,1},
{36,40.5, {303,477,1213},{45,849,1562},{-51,98,235},{3,43,90},38,42,-4,0,1},
// night
{40.5,44, {-319,242,896},{-161,176,624},{338,166,37},{286,154,-50},26,25,-1,0,2},
{44,48, {-64,24,712},{-19,31,426}, {0,112,-115},{58,109,104},31,40,2,0,2},
{48,51, {-174,134,223},{-138,143,267}, {65,114,177},{-18,90,174},42,39,1,-4,2},
{51,54, {28,49,362},{-38,26,588}, {38,83,185},{42,38,185},36,35,1,-4,2},
// tenth dawn
{54,55.5, {-190.33,7.48,1131.83},{-185.81,7.384,1131.64},{-189.58,7.17,1130.80},{-185.3,7.14,1130.94},31,34,4,0,3},
{55.5,57, {.049f,.458f,2.915f},{.328f,-.095f,1.451f}, {-.058f,-.015f,.0f},{-.926f,-.291f,.598f},41,34,3,-6,3},
{57,60, {-115,17,1199},{-84,19,1164}, {218,222,-73},{215,187,-84},13,14.5,0,1,3},
{60,64, {-112,106,428},{-138,128,550}, {224,128,-90},{119,112,-96},31,33,-1,0,3},
{64,72, {-901,938,2120},{-128,1547,2749}, {-63,26,100},{-17,5,4},36,33,-3,0,3}
};
constexpr int takeCount=sizeof(cuts)/sizeof(cuts[0]);
constexpr float lengthSec=72;
inline int identify(float t){int n=0;while(n<takeCount-1 && t>=cuts[n].end)n++;return n;}
struct Light {
    F3 sun,key,fill,horizon;
    float density,storm,exposure,cloud;
};
inline Light light(int l){
    switch (l){
    case 0:return {{-.72,.263,-.55},{3.62,2.34,1.16},{.31,.474,.663},{.433,.541,.611},.000358,.083,.963,.19};
    case 1:return {{.63,.59,-.38},{3.05,2.38,1.85},{.37,.525,.717},{.528,.62,.719},.000301,.38,.939,.537};
    case 2:return {{.27,.27,-.92},{.18,.30,.55},{.08,.126,.24},{.06,.117,.223},.00049,.81,.82,.44};
    default:return {{.395,.143,-.865},{3.6,1.52,.68},{.34,.49,.69},{.67,.54,.48},.000316,.49,1.09,.51};
    }
}
namespace fracture {
constexpr float contact=47.64f;
constexpr float head=203.f;
constexpr float freeze=44.23f,flow=45.11f;
inline float approach(int side,float t){
    float u=ramp(side<0?freeze:flow,contact,t);
    return head*(1.f-u*(.64f+.36f*u));
}
}
inline Frame frame(const Screen &view){
    float t=view.time;
    int n=identify(t);
    bool map=getenv("DRIFT_MAP")!=nullptr;
    if(map)n=19;
    const auto &c=cuts[n]; auto lightRig=light(c.light);
    float u=ramp(c.start,c.end,t),p=blend(u,sstep(u),.22f);
    F3 eye=blend(c.a,c.b,p),aim=blend(c.from,c.to,p);
    float focal=blend(c.fov,c.zf,p);
    float roll=rad*blend(c.roll,c.tilt,p);
    if (n==19){eye+=sin(piF*p)*F3{82,23,102};}
    if (n==15){
        // Accelerate the axial track, then change scale at the water line.
        float u0=ramp(54.,57.,54.f+(t-54.f)*1.52f);
        p=blend(u0,sstep(u0),.22f);
        eye=blend(c.a,c.b,p);aim=blend(c.from,c.to,p);
        focal=blend(c.fov,c.zf,p);roll=rad*blend(c.roll,c.tilt,p);
        t=54.f+(t-54.f)*1.52f;
    }
    if(n==16) {
        float in=.083f*ramp(55.5,57,t)+.917f*ease(56.066,56.94,t);
        eye=blend(c.a,c.b,in)+xAxis*.196f*sinf(piF*in);
        aim=blend(c.from,c.to,in)+xAxis*.151f*sinf(piF*ease(55.5,56.563,t));
        focal=blend(c.fov,c.zf,in);
        lightRig.exposure=.921f;
    }
    if (n==6){
        float flight=ramp(22.16,27.23,t+.05f);
        aim=blend(F3{734,335,-384},hitA,flight)+1003.f*flight*(1.f-flight)*yAxis;
        aim-=yAxis*11.f;
        aim+=xAxis*blend(24.f,-13.f,u);
    }
    if (n==12||n==14) eye.x=channel(eye.z)+(n==12?2.f:26.f);
    if(n==12){
        // Retain the gap below the span, then tilt upward just ahead of the rupture.
        aim.y+=ease(44.38,47.77,t)*45.f;
        aim.x-=ease(45.17,47.62,t)*40.f;
    }
    if(n==13)eye.y+=ease(51.,48.,t)*53.f;
    if(map) {
        eye=F3{-137,1774,2818};
        aim=F3{-12,22,94};
        focal=32.1f;roll=0.f;
        lightRig={{-.493f,.523f,-.618f},{2.97,2.312,1.752},{.331,.481,.696},{.584,.642,.68},.000296f,.337f,.954f,.23f};
    }
    float bump=0;
    for (auto b:std::vector<std::pair<float,float>>{{8.332,.32},{10.69,.82},{19.36,.87},{22.18,.71},{27.23,1.78},{28.34,.87},{31.24,.57},{33.83,1.26},{36.7,1.32},{48.68,.82},{49.52,1.2},{51.86,1.42},{56.22,.46},{59.28,.42},{61.83,1.22}})bump+=b.second*pulse(t-b.first,.41);
    if(n==16)bump=.91f*pulse(t-56.507f,.167f);
    if(map)bump=0;
    F3 a=unit(aim-eye);
    float half=tanf(rad*focal*.5f);
    F3 x=turn(unit(cross(a,yAxis)),a,roll),y=cross(x,a);
    a=unit(a+half*bump*(x*(.009f*sinf(41*t)+.005f*cosf(77*t))+y*(.014f*cosf(29*t)+.007f*sinf(54*t))));
    x=unit(cross(a,y));y=cross(x,a);
    Frame f{};
    f.eye=v4(eye,t);f.look=v4(a,half);f.right=v4(x,half*view.w/view.h);f.up=v4(y,n==1||n==15||n==16?.03125f:.25f);
    f.sun=v4(unit(lightRig.sun),lightRig.exposure);
    f.key=v4(lightRig.key,lightRig.cloud);f.sky=v4(lightRig.fill,lightRig.storm);f.haze=v4(lightRig.horizon,lightRig.density);
    f.state={ease(8.2,12.7,t)*.12f+ease(13,17.8,t)*.115f+ease(18,26,t)*.07f+ease(32.8,37.6,t)*.695f,
        ease(18,22.5,t)*.47f+ease(22.2,25.7,t)*.32f+ease(27.23,36.9,t)*.21f,
        ease(26.71,33.13,t),ease(49.49,52.24,t)};
    f.film={(float)view.w,(float)view.h,view.jx,view.jy};
    f.shadow={0,95,0,3104};
    f.nearSun=v4(aim, std::clamp(len(aim-eye)*.81f,6.f,1460.f));
    f.lens={float(c.light),float(n),len(aim-eye),bump};
    f.chart={(float)view.grid,2944,view.quality*1.f,p};
    f.tremor=v4(pier,t);
    if(underway(t)){
        const auto s=steamship(t);
        f.cutter={s.center.x,s.center.z,s.bow.x,s.bow.z};
    }
    f.hit=v4(hitA,pulse(t-27.23,.49f)+.39f*pulse(t-28.35,.24f));
    f.bright=v4(hotA,pulse(t-22.18,.54f)+.31f*pulse(t-22.73,.31f));
    if(t>=44.f && t<54.f){
        f.surge={pipeCenter.x-fracture::approach(-1,t),pipeCenter.x+fracture::approach(1,t),
            ease(47.6,47.735,t)*expf(-max(0.f,t-47.735f)*4.58f)
            +.64f*ease(48.533,48.65,t)*expf(-max(0.f,t-48.65f)*6.14f),
            pulse(t-49.41f,.49f)};
    }
    return f;
}
