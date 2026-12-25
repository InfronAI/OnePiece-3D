#pragma once
#include "flight.hpp"
#include "gorge.hpp"

// Lens at the back of the basalt hound's mouth. Both arcades rotate as
// rigid units. The small incisors, canines and ridges share their hinge.
// Distance to the bird is measured at the point of the hooked beak.
struct Snap {
    static constexpr int first=2019,stop=2080;
    static float shutter(int frame){
        static constexpr float poses[]={
            2019.f,2020.71f,2021.89f,2022.39f,2022.401f,2022.412f,2022.423f,2022.434f,
            2026.36f,2027.47f,2027.59f,2027.65f,2031.37f,2032.48f,2032.55f,2032.62f,
            2032.69f,2032.76f,2035.91f,2038.43f,2039.41f,2040.36f,2041.29f,2041.71f,
            2041.78f,2041.85f,2041.92f,2041.99f,2046.51f,2047.93f,2048.04f,2048.16f,
            2050.83f,2052.53f,2052.66f,2052.79f,2052.92f,2053.05f,2056.42f,2058.23f,
            2059.09f,2060.07f,2061.21f,2062.53f,2063.22f,2064.03f,2064.98f,2066.f,
            2067.f,2068.f,2069.f,2070.f,2071.f,2072.f,2073.f,2074.f,2075.f,2076.f,
            2077.f,2078.f,2079.f};
        static_assert(sizeof(poses)/sizeof(float)==stop-first);
        return poses[frame-first];
    }
    struct Joint {
        V pivot,along,top;
        Joint(int side,float angle){
            pivot={0,.056f*side,-.38f};
            along={0,side*sin(angle),-cos(angle)};
            top={0,side*cos(angle),sin(angle)};
        }
        V at(float x,float h,float d) const {return pivot+x*X+top*h+along*d;}
        V gum(float x) const {
            return at(x,.039f*sq(x)-.037f*cos(x*8.91f),2.907f-.214f*sq(x));
        }
        bool canine(int j)const{return abs(j)==4;}
        V root(int j)const{
            float x=.281f*j;
            if(abs(j)>4)x=copysignf(1.124f+.201f*(abs(j)-4),float(j));
            return gum(x)+top*.137f;
        }
        V point(int j)const{
            float length=canine(j)?1.167f:.633f+.142f*rnd(j+89)+.028f*abs(j);
            return root(j)-top*length-along*length*.328f-X*float(j)*.0191f;
        }
        void enamel(Scene &s,int j)const{
            V a=root(j),b=point(j);
            float w=canine(j)?.193f:.152f,h=w*1.46f;
            float hook=canine(j)?.143f:.076f;
            s.loom(a,b,-along,{{-.1f,w*.721f,h*.8f},{.09f,w,h},{.29f,w*.897f,h*.899f,hook*.47f},
               {.58f,.667f*w,.601f*h,hook*.88f},{.81f,.318f*w,.37f*h,hook*.75f},
               {.937f,.133f*w,.182f*h,hook*.33f},{1,.008f,.009f}},rgb(0x471636),HIDE,18,.034f,.275f,j);
            s.oval(a+top*.117f,{w*1.333f,w*1.52f,h*1.217f},rgb(0xcf180b),LAVA,X,top,along,15,9);
        }
        void arcade(Scene &s)const{
            for(int j=-8;j<=8;j++)enamel(s,j);
            V last[2]{};
            for(int j=0;j<=48;j++){
                float x=(j-24)*.105f;
                V base=gum(x)+top*(.127f+.013f*sin(x*17));
                V edge=base-along*(2.34f-.21f*sq(x))+top*2.3f;
                if(j){
                    s.quad(last[0],base,edge,last[1],rgb(0xb51323),LAVA);
                    s.tube(last[0]-.067f*along,base-.067f*along,.103f,.103f,rgb(0x861126),LAVA,10,.89f,top);
                }
                last[0]=base;last[1]=edge;
            }
        }
    };
    static float reach(float f){
        // A continuous approach under the action's uneven shutter. Keep
        // the bill in front of the near plane even at full extension.
        constexpr float stops[][2]={
            {2019,26.91f},{2027,20.63f},{2032,16.63f},{2039,12.37f},
            {2047,9.63f},{2052,6.93f},{2057,4.681f},{2061,2.827f},
            {2064,1.473f},{2066,.758f},{2068,.322f},{2070,.188f},
            {2073,.159f},{2076,.138f},{2079,.126f}};
        for(size_t i=1;i<sizeof(stops)/sizeof(stops[0]);i++){
            auto a=stops[i-1],b=stops[i];
            if(f<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],f));
        }
        return stops[sizeof(stops)/sizeof(stops[0])-1][1];
    }
    static float gape(float f){
        return .484f+.087f*ease(2019,2023,f)+.127f*ease(2023,2041,f)
              +.249f*ease(2041,2058,f)+.064f*ease(2056,2065,f)
              -.533f*ease(2067,2075,f)-.017f*ease(2075,2079,f);
    }
    static void build(int frame,float ratio,Flight &view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        auto &s=view.actor;
        float f=shutter(frame);
        float wide=ease(2027,2051,f);
        float rush=ease(2053,2066,f);
        float pass=ease(2063,2070,f);
        float hit=ease(2069,2076,f);
        float depth=reach(f);
        float gap=gape(f);
        float roll=.014f-.018f*wide+.047f*rush-.062f*pass-.029f*hit;
        view.aspect=ratio;view.tick=f;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        s.camera(O,-Z,60.4f,roll);
        Joint upper(1,gap),lower(-1,gap+.034f-.027f*pass);
        upper.arcade(s);lower.arcade(s);
        view.emit(mesh,26);
        float size=Gorge::span;
        float x=.031f-.044f*wide+.019f*rush;
        float y=.101f-.08f*wide-.173f*rush-.379f*pass+.217f*hit;
        V tip={depth*x,depth*y,-depth};
        V heading=norm(V{Gorge::lateral-.237f*wide+.073f*rush,Gorge::vertical-.141f*rush-.021f*pass,1});
        float phase=Gorge::beat+.547f*wide-.917f*rush+.083f*pass;
        float bank=Gorge::tilt+.171f*wide-.212f*rush+.094f*pass;
        s.falcon(tip,heading,size,phase,bank,1,.371f*hit,true);
        // The two faces of a translucent ice sheath catch different
        // colours from the mouth. Fit it to the actual hooked bill.
        V up=turn(norm(Y-heading*heading.y),heading,bank);
        V side=norm(cross(up,heading));
        auto local=[&](float d,float h,float v){return tip+size*(heading*d+up*h+side*v);};
        s.oval(local(-.817f,.197f,0),V{.407f,.324f,.362f}*size,rgb(0xaaf2ff),PLUME,heading,up,side,28,18);
        for(int sign:{-1,1}){
            V n=side*sign;
            for(int j=0;j<7;j++){
                float a=j/6.f;
                V root=local(-.411f-.128f*a,.319f+.102f*a,sign*(.086f+.146f*a));
                V end=local(-1.348f-.191f*sn(j+149),.634f-.224f*a,sign*(.273f+.371f*a));
                s.feather(root,mix(root,end,.614f)+up*.08f,end,up,n,.119f,
                          j%2?rgb(0xebffff):rgb(0x91ddff),j+219,false);
            }
        }
        view.emit(mesh,2);
        for(int sign:{-1,1}){
            V sideward=side*sign;
            auto hull=[&](float u,float v){
                float z=.633f*u;
                float w=.205f*powf(u,.817f)*(1.14f+.293f*sin(kPi*u));
                float y=.339f*(1.f-powf(1.f-u,2.717f))+.031f*u;
                float h=y-(.21f+.094f*u)*v*(.517f+.483f*v)*powf(u,.842f);
                return local(-z,h,w*sin(1.446f*v)*sign);
            };
            auto point=[&](float u,float v){
                float y=std::clamp(u,.002f,.998f);
                V d=hull(y+.001f,v)-hull(y-.001f,v);
                V e=hull(y,v+.001f)-hull(y,v-.001f);
                return Scene::Point{hull(u,v),norm(cross(d*500.f,e*500.f))*sign};
            };
            for(int i=0;i<22;i++){
                float u=i/22.f,w=(i+1)/22.f;
                for(int j=0;j<7;j++){
                    float a=j/7.f,b=(j+1)/7.f;
                    s.patch(point(u,a),point(u,b),point(w,b),point(w,a),rgb(white),ICE);
                }
                s.quad(hull(u,1),hull(w,1),local(-.633f*w,.029f*w,0),local(-.633f*u,.029f*u,0),rgb(white),PEN);
            }
            V eye=local(-.516f,.248f,sign*.208f);
            V towards=norm(sideward*.641f+heading*.761f);
            V lateral=norm(cross(up,towards))*sign;
            V across=norm(lateral+up*.39f),height=norm(up-lateral*.39f);
            s.oval(eye,{.131f,.061f,.043f},rgb(white),PEN,across,height,towards,17,9);
            s.oval(eye+towards*.041f,{.09f,.032f,.021f},rgb(white),EYE,across,height,towards,17,9);
            s.oval(eye+towards*.063f,{.011f,.034f,.009f},rgb(white),PEN,across,height,towards,10,7);
            s.brush(hull(.913f,.932f),hull(.621f,.934f)+up*.029f,hull(.26f,1),.0073f,rgb(white),PEN,16,.88f);
        }
        view.emit(mesh,27);
        for(int j=0;j<76;j++){
            int seed=187*j+91;
            float age=frac(rnd(seed)+.0381f*(f-first));
            float angle=2.39996f*j+.37f*age;
            V radial=X*cos(angle)+Y*sin(angle);
            V p=tip+radial*(1.521f+3.817f*rnd(seed+3))-(5.61f-4.613f*age)*Z;
            float w=(.028f+.068f*rnd(seed+4))*sin(kPi*age);
            if(w>.006f)s.crystal(p,p+norm(Z-radial*.47f)*w*7.42f,w,angle,seed);
        }
        view.emit(mesh,4);
        view.tip=tip;
        view.cues={view.screen(upper.point(4)),view.screen(tip),view.screen(lower.point(4)),
                   {f,float(frame),rush,pass},{hit,gap,depth,s.view.eye.w}};
    }
};
