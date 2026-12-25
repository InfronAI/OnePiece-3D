#pragma once
#include "flight.hpp"
#include "gorge.hpp"
#include "glide.hpp"
#include "counterturn.hpp"

// Pull back from the drawn close-up through the spray. The forearm is
// the origin of the jet. Keep the full shoulder-to-wrist chain alive as
// the bird unfolds and leave enough depth for a wing to pass the camera.
struct Uplift {
    static constexpr int first=1869,reverse=1908,birth=1913,wide=1947,stop=Gorge::stop;
    static float exposure(int frame){
        if(frame<1887)return float(frame);
        if(frame>=Gorge::first)return Gorge::shutter(frame);
        constexpr float keys[][2]={
            {1887,1887},{1892,1892.53f},{1896,1893.16f},{1897,1897.37f},
            {1898,1898.72f},{1900,1899.29f},{1901,1900.93f},{1902,1903.31f},
            {1906,1903.67f},{1907,1906.97f},{1908,1908},{1910,1911.38f},
            {1912,1912.63f},{1916,1915.4f},{1917,1917.85f},{1918,1919.139f},
            {1922,1924.467f},{1926,1925.911f},{1927,1927.924f},{1928,1929.16f},
            {1930,1930.39f},{1931,1931.86f},{1932,1934.071f},{1936,1935.953f},
            {1937,1937.21f},{1938,1938.373f},{1942,1942.929f},{1946,1944.791f},
            {1947,1947.687f},{1948,1948.93f},{1950,1949.833f},{1951,1952.617f},
            {1952,1954.873f},{1956,1955.491f},{1957,1957.694f},{1958,1959.52f},
            {1960,1960.317f},{1961,1962.461f},{1962,1964.107f},{1966,1964.21f}};
        for(size_t i=1;i<sizeof(keys)/sizeof(keys[0]);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return float(frame);
    }
    // The palm and collar on art08a move less than a pixel between cels.
    // Invert the same camera crop used by the compute pass, including roll.
    static Q locate(float x,float y,Q lens,float ratio,float depth=1.f){
        float u=(x-lens.x)*16.f/9.f,v=y-lens.y;
        float a=cos(lens.w),b=sin(lens.w);
        return {.5f+(u*a+v*b)/(lens.z*ratio),.5f+(v*a-u*b)/lens.z,1.f/lens.z,depth};
    }
    static void closeUp(int frame,Flight &view,Flight::Mesh& mesh,Q lens,float ratio){
        auto &s=view.actor;
        float f=view.tick;
        float coil=ease(1884,1903,f);
        Q hand=locate(.649f,.334f,lens,ratio);
        Q head=locate(.459f,.226f,lens,ratio);
        s.camera({0,0,3},O,39.714f);
        V point={(hand.x-.5f)*ratio*6.f/s.view.eye.w,(.5f-hand.y)*6.f/s.view.eye.w,0};
        if(f>=1881){
            for(int i=0;i<84;i++){
                int seed=62*i+721;
                float spin=(f-1880)*.031f;
                float t=frac(i*.1123f+spin*.641f);
                float a=2.399963f*i+3.871f*spin;
                V radial=turn(X,Z,a);
                V start=point+radial*(.064f+.219f*t*coil)+Z*(.011f+.341f*t*sn(seed));
                V end=start+norm(radial+.671f*Z+1.246f*Y)*(.071f+.111f*rnd(seed))*(.319f+coil);
                float r=(.002f+.013f*rnd(seed+1))*(.397f+.865f*coil)*sin(kPi*t);
                if(r>.001f)s.crystal(start,end,r,a,i+1);
            }
            view.emit(mesh,4);
        }
        view.cues={hand,head,head,{f,float(frame),coil,0},{0,0,0,s.view.eye.w}};
    }
    static void wall(Scene &s,V root,float length,int count,int seed){
        for(int i=0;i<count;i++){
            int k=seed+173*i;
            float dx=(i-(count-1)*.5f)*.72f;
            V p=root+X*dx+Z*(.617f*sn(k));
            float height=length*(1.f+.214f*sn(k+1));
            V rise=Y*height-X*(.077f+.187f*rnd(k+5))*height+Z*sn(k+9)*.391f;
            s.crag(p,rise,X,Z,.799f+.28f*rnd(k+2),1.141f,false,k);
        }
    }
    static void arena(Flight& view,Flight::Mesh& mesh){
        auto &s=view.actor;
        V a={-3.71f,0,-3.9f},b={-3.71f,0,3.76f};
        V c={1.179f,0,3.76f},d={1.179f,0,-3.9f};
        s.quad(a,b,c,d,rgb(0xb0ecff),SURFACE);
        V down={6.41f,-2.47f,-.073f};
        s.quad(d,c,c+down,d+down,rgb(0x76c8ef),SHELF);
        s.quad(b,b-Y*2.3f,c-Y*2.3f,c,rgb(0x7edcfd),SHELF);
        s.quad(c,c-Y*2.3f,c+down-Y*2.3f,c+down,rgb(0x9cedff),SHELF);
        for(int i=0;i<32;i++){
            int seed=193+67*i;
            float z=sn(seed+3)*3.583f;
            V top={1.291f+.191f*i,-.19f-.081f*i,z};
            s.crag(top-1.213f*Y,Y*(1.113f+.241f*rnd(seed+13))-.371f*X,X,Z,.479f,.34f,false,seed);
        }
        wall(s,V{-2.238f,-3.826f,-7.248f},8.07f,8,144);
        wall(s,V{10.18f,-5.21f,-10.197f},9.51f,5,267);
        wall(s,V{18.86f,-7.82f,-11.381f},9.016f,7,388);
        for(int i=0;i<21;i++){
            int seed=i*81+136;
            float a=i*2.399963f;
            V radial=X*cos(a)+Z*sin(a);
            V pos=radial*(1.097f+.691f*rnd(seed))-Y*.161f;
            s.crystal(pos,pos+Y*(.214f+.451f*rnd(seed+4))+radial*.134f,.088f,a,seed);
        }
        view.emit(mesh,25);
    }
    static void build(int frame,float ratio,Flight &view,Flight::Mesh& mesh,Q lens={.5f,.5f,1.f,0.f},bool earlier=false){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        auto &s=view.actor;
        float f=exposure(frame);
        if(earlier)f=mix(f,exposure(frame-1),.392f);
        view.aspect=ratio;view.tick=f;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        if(frame<reverse){closeUp(frame,view,mesh,lens,ratio);return;}
        float coil=ease(1908,1914,f);
        float draw=ease(1913,1921,f);
        float lift=ease(1917,1936,f);
        float cast=ease(1929,1951,f);
        float sweep=ease(1948,1973,f);
        float leave=ease(1961,1976,f);
        float rise=ease(1912,1928,f);
        float distance=2.226f+1.173f*coil+1.967f*draw+1.283f*lift+1.843f*cast-.093f*sweep;
        float azimuth=.273f+.327f*coil-.267f*draw+.311f*lift-.753f*cast+.411f*sweep;
        float elevation=-.071f+.121f*coil+.184f*draw-.338f*lift-.016f*cast+.274f*sweep;
        float bank=-.067f+.241f*coil-.278f*draw+.223f*lift+.034f*cast-.159f*sweep;
        V focus={.531f+.167f*coil+.817f*draw+.977f*lift+.817f*cast+2.913f*sweep+2.44f*leave,
                 1.327f-.157f*coil+.144f*draw+.749f*lift+.31f*cast+.437f*sweep,
                 .211f+.464f*draw+.634f*cast+.712f*leave};
        float angle=41.83f+3.47f*lift-3.27f*leave;
        bool track=frame>=Gorge::first;
        auto path=Gorge::path(f);
        if(track)Gorge::dolly(f,path.bill,focus,distance,azimuth,elevation,bank,angle);
        V axis={sin(azimuth)*cos(elevation),sin(elevation),cos(azimuth)*cos(elevation)};
        s.camera(focus+axis*distance,focus,angle,bank);
        Scene::Act a;
        a.punch=.711f-.488f*coil+.734f*draw;
        a.lean=-.097f-.193f*coil+.571f*draw-.15f*cast;
        a.turn=.187f-.891f*coil+1.077f*draw-.491f*cast;
        a.tilt=.109f-.541f*coil+.616f*draw-.157f*cast;
        a.crouch=.226f+.296f*coil-.288f*draw+.264f*lift;
        a.lock=true;a.spread=.834f;
        a.energy=.889f-.367f*cast;
        a.target={1.186f-.61f*coil+1.17f*draw,1.336f+.316f*coil-.43f*draw+.172f*cast,.453f+.424f*coil-.146f*draw};
        a.brace=a.footLock=true;
        a.support=V{-.363f,Counterturn::soleLevel,-.173f};
        a.toe=V{.391f,Counterturn::soleLevel,.194f};
        V hand=s.fighter(false,O,norm(X+Z*.29f),a);
        V head=s.poses[0].head;
        view.emit(mesh,0);
        V wrist=s.poses[0].wrist[1];
        V arm=norm(hand-wrist);
        for(int j=0;j<37;j++){
            int seed=133+71*j;
            V radial=turn(Scene::sideOf(arm,Y),arm,tau*j/37.f);
            V start=mix(hand,wrist,rnd(seed)*1.983f)+radial*.078f;
            float size=(.028f+.057f*rnd(seed+3))*(1.f-.71f*cast);
            V dir=norm(radial*.548f+arm*(.751f+sn(seed+9)));
            s.crystal(start,start+dir*size*2.618f,size,j,seed);
        }
        view.emit(mesh,4);
        V line=norm(V{.927f+.094f*lift,.131f-.217f*draw+.237f*lift-.114f*cast,
                      .613f-.42f*draw+.278f*lift-.391f*cast+.063f*sweep});
        V beak=hand;
        if(track){
            line=path.axis;
            beak=path.bill;
            Glide::feathers(view,mesh,beak,line,path.size,path.phase,path.bank);
            Gorge::spires(view,mesh);
            Gorge::snow(view,mesh,beak,f);
        }else if(frame>=birth){
            float size=.149f+.456f*rise+.188f*lift+.194f*cast+.127f*leave;
            V path={2.348f+2.183f*lift+1.764f*cast+3.094f*sweep+2.034f*leave,
                    1.672f+.511f*lift+.182f*cast+.171f*sweep-.138f*leave,
                    .921f+.636f*lift+.426f*cast+.318f*leave};
            beak=mix(hand+line*.383f,path,draw);
            float phase=3.661f-3.175f*rise+.783f*lift+.717f*cast+2.137f*sweep;
            float roll=-.171f+.203f*draw-.159f*cast+.391f*sweep;
            float unfold=ease(1914,1932,f);
            Glide::feathers(view,mesh,beak,line,size,phase,roll,.891f*(1.f-unfold),0,.153f+.847f*unfold);
        }
        for(int i=0;i<91;i++){
            int seed=i*41+171;
            float t=max(0.f,(f-birth)/60.f);
            float phase=frac(rnd(seed)+1.62f*t);
            float a=tau*(rnd(seed+2)+.526f*phase)+3.44f*t;
            V radial=turn(Y,line,a);
            V start=mix(hand,beak,phase)+radial*(.08f+(.316f+.591f*rnd(seed+5))*sin(kPi*phase));
            float r=(.011f+.049f*rnd(seed+7))*(.33f+.67f*draw)*(1.f-sweep)*sin(kPi*phase);
            if(r<.002f)continue;
            s.crystal(start,start+norm(radial+line*2.f)*(r*3.813f),r,a,seed);
        }
        view.emit(mesh,4);
        arena(view,mesh);
        view.tip=beak;
        view.cues={view.screen(hand),view.screen(beak),view.screen(head),
                   {f,float(frame),draw,lift},{azimuth,elevation,bank,s.view.eye.w}};
    }
};
