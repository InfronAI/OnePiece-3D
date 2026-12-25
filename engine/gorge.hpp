#pragma once
#include "flight.hpp"

// The side camera follows the same hooked bill all the way from
// the ledge to the reverse shot between the teeth. Distances here
// are measured in the launch platform's world coordinates.
struct Gorge {
    static constexpr int first=1967,stop=2019;
    static constexpr int wall=130,flurry=131;
    // The second camera looks down the flight path. Its local Z axis
    // points forward along the gorge. Only the viewpoint changes.
    static constexpr float span=1.327f,beat=3.653f,tilt=-.044f;
    static constexpr float lateral=.151f,vertical=-.029f;
    static float shutter(int frame){
        constexpr float keys[][2]={
            {1966,1964.21f},{1967,1964.782f},{1968,1964.997f},{1970,1965.036f},
            {1971,1965.157f},{1972,1965.79f},{1976,1966.344f},
            {1977,1966.719f},{1979,1968.849f},{1982,1975.483f},
            {1986,1977.118f},{1989,1979.127f},{1992,1980.183f},
            {1996,1980.603f},{2002,1983.837f},{2006,1984.738f},
            {2007,1985.957f},{2008,1986.903f},{2010,1987.755f},
            {2011,1988.583f},{2012,1989.193f},{2016,1990.143f},{2018,1991.943f},{2019,1992.63f}};
        for(size_t i=1;i<sizeof(keys)/sizeof(keys[0]);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return float(frame);
    }
    struct Path {V bill,axis;float size,phase,bank;};
    static Path path(float f){
        float takeoff=ease(1948,1973,f),leap=ease(1961,1976,f);
        float dt=max(0.f,f-1964.21f);
        float climb=ease(1968,1983,f),dive=ease(1980,1992,f);
        float bank=ease(1972,1987,f),enter=ease(1983,1992,f);
        float speed=.0153f*dt*dt-.000073f*dt*dt*dt;
        V tip={6.295f+3.094f*takeoff+2.034f*leap+speed,
               2.365f+.171f*takeoff-.138f*leap+1.297f*climb-.519f*dive+1.464f*ease(1964.21f,1972,f),
               1.983f+.318f*leap+.177f*climb+.94f*dive};
        V line=norm(V{1.021f,.037f+.223f*climb+(-.26f+vertical*1.021f)*dive,
                          .08f+.063f*takeoff-.296f*bank+(.153f-lateral*1.021f)*enter});
        float size=.987f+.127f*leap+(span-1.114f)*ease(1975,1992,f);
        // The wrists lag behind the shoulders on both strokes. At the
        // cut, match the pose seen head-on by the moving jaw camera.
        float phase=1.986f+2.137f*takeoff+.821f*ease(1966,1975,f)
                 +2.266f*ease(1970,1987,f)+1.834f*ease(1979,1989,f)
                 +(tau+beat-9.044f)*ease(1986,1992,f);
        float roll=-.127f+.391f*takeoff-.663f*ease(1968,1979,f)
            +.631f*ease(1976,1991,f)+(tilt-.232f)*ease(1983,1992,f);
        return {tip,line,size,phase,roll};
    }
    static void dolly(float f,V bill,V &focus,float &distance,float &azimuth,float &elevation,float &bank,float &angle){
        float lag=ease(1964,1973,f),tight=ease(1970,1989,f),rush=ease(1979,1992,f);
        float arc=ease(1971,1983,f),leave=ease(1984,1992,f);
        float firstBeat=ease(1966,1976,f),last=ease(1984,1992,f);
        V aim=bill+V{-2.413f+.814f*tight-.463f*rush,
                       .469f-.593f*arc-.092f*rush,
                       -.636f+.497f*arc-.241f*leave};
        focus=mix(focus,aim,lag);
        distance=mix(distance,8.428f-1.279f*tight-1.216f*rush+.181f*last,lag);
        azimuth=mix(azimuth,.146f+.147f*firstBeat-.226f*arc+.108f*leave,lag);
        elevation=mix(elevation,.231f-.432f*arc+.138f*leave,lag);
        float ahead=ease(1970,1977,f)-ease(1979,1987,f);
        azimuth+=.154f*ahead;
        elevation+=.091f*ahead;
        bank=mix(bank,-.219f+.293f*arc-.014f*rush+.164f*last,lag);
        angle=mix(angle,45.71f-3.26f*tight-3.148f*rush,lag);
        // Back away from the nearer wing with a longer focal length.
        float d=2.853f*ease(1966,1979,f)+2.919f*ease(1984,1994,f);
        angle=atanf(tanf(angle*kPi/360.f)*distance/(distance+d))*360.f/kPi;
        distance+=d;
    }
    static void spires(Flight &v,Flight::Mesh& mesh){
        auto &s=v.actor;
        // The outermost flight feather clears the near lip of each pillar.
        for(int j=0;j<3;j++){
            V base=V{15.793f+1.101f*j,-6.62f,-11.681f-.931f*j};
            V rise=V{1.093f-.493f*j,20.517f-.633f*j,.227f};
            s.crag(base,rise,X,Z,3.161f-.177f*j,1.72f,false,228+33*j);
        }
        v.emit(mesh,wall);
    }
    static void snow(Flight &v,Flight::Mesh& mesh,V bill,float f){
        auto &s=v.actor;
        for(int i=0;i<141;i++){
            int k=i*47+73;
            float age=frac(rnd(k)+.0273f*(f-1964.f));
            float angle=2.399963f*i+age*.663f;
            V radius=(cos(angle)*Y+sin(angle)*Z);
            V p=bill+radius*(.714f+2.527f*rnd(k+1))-(.329f+6.871f*age)*X-.317f*Y*age;
            float r=(.004f+.024f*rnd(k+4))*sin(kPi*age)*ease(1964,1974,f);
            if(r>.001f)s.crystal(p,p+norm(-X+radius*.431f)*r*3.414f,r,angle,k);
        }
        v.emit(mesh,flurry);
    }
};
