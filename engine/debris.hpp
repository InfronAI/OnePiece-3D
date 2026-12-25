#pragma once
#include "math.hpp"
#include <array>

// Screen bins only accelerate lookup. Every airborne object has a metric
// position, velocity and depth, and is projected again for each shutter.
struct Debris {
    enum Kind:int {SHARD,SPRAY,CINDER,SPARK,SNOW,PLUME,CRUST,HAIL,SLAG};
    struct Chip {Q place,material,blur;};
    struct Burst {int at,until;float x,y;Kind kind;int count;float size,speed,bias;};
    static constexpr int tile=32;
    int width,height,nx,ny;
    float aspect;
    std::vector<Chip> chips;
    std::vector<std::vector<unsigned>> cells;
    std::vector<unsigned> offsets,indices;
    std::vector<Burst> cues;
    Debris(int w,int h):width(w),height(h),nx((w+tile-1)/tile),ny((h+tile-1)/tile),
        aspect(float(w)/h),cells(nx*ny),offsets(nx*ny+1){
        std::ifstream in("film/accents.csv");
        if(!in)throw std::runtime_error("Missing accents");
        std::string s;std::getline(in,s);
        while(std::getline(in,s)){
            if(s.empty())continue;
            for(char &c:s)if(c==',')c=' ';
            std::stringstream row(s);
            Burst b;
            std::string kind;
            row>>b.at>>b.until>>b.x>>b.y>>kind>>b.count>>b.size>>b.speed>>b.bias;
            if(!row||b.at>=b.until||b.count>700)throw std::runtime_error("Invalid spray cue");
            if(kind=="ice")b.kind=SHARD;
            else if(kind=="spray")b.kind=SPRAY;
            else if(kind=="ash")b.kind=CINDER;
            else if(kind=="spark")b.kind=SPARK;
            else if(kind=="snow")b.kind=SNOW;
            else if(kind=="plume")b.kind=PLUME;
            else if(kind=="crust")b.kind=CRUST;
            else if(kind=="hail")b.kind=HAIL;
            else if(kind=="slag")b.kind=SLAG;
            else throw std::runtime_error("Invalid particle type "+kind);
            cues.push_back(b);
        }
    }
    void project(V pos,V vel,float size,float angle,float alpha,float hue,Kind kind){
        if(pos.z<.65f||alpha<.017f)return;
        constexpr float f=1.04f;
        float z=f/pos.z;
        float x=pos.x*z+.5f*aspect,y=pos.y*z+.5f;
        float r=z*size;
        float exposure=kind==SPARK?.015f:.0078f;
        float dx=z*(vel.x-pos.x*vel.z/pos.z)*exposure,
              dy=z*(vel.y-pos.y*vel.z/pos.z)*exposure;
        float drag=sqrtf(dx*dx+dy*dy);
        if(r<.0003f||drag>.21f)return;
        if(kind==SPARK||kind==SNOW||kind==SPRAY)angle=atan2f(dy,dx);
        float blur=(kind==PLUME||kind==CRUST)?.34f:(kind==SHARD||kind==CINDER?.58f:1);
        float radius=r+drag*blur+.004f;
        if(x+radius<0||x-radius>aspect||y+radius<0||y-radius>1)return;
        int lowX=max(0,int((x-radius)*height)/tile);
        int highX=min(nx-1,int((x+radius)*height)/tile);
        int lowY=max(0,int((y-radius)*height)/tile);
        int highY=min(ny-1,int((y+radius)*height)/tile);
        auto index=unsigned(chips.size());
        for(int j=lowY;j<=highY;j++)for(int i=lowX;i<=highX;i++)cells[j*nx+i].push_back(index);
        float focus=sat(1.34f/pos.z-.43f);
        chips.push_back({Q{x,y,r,alpha},Q{cos(angle),sin(angle),hue,float(kind)},
                         Q{dx*blur,dy*blur,focus,z}});
    }
    void flightFeathers(int frame,const Burst& b,int seed){
        // A feather curls into a flake as it falls. Integrate the constant
        // gravity and linear drag analytically, including the projected
        // speed used for the shutter. Stagger the roots across the wing.
        for(int i=0;i<b.count;i++){
            int s=seed+i*61;
            float age=(frame-b.at)/60.f-.169f*sq(rnd(s+2));
            if(age<=0)continue;
            float t=.17f*age+.831f*(1.f-expf(-4.35f*age))/4.35f;
            float z=3.36f+1.07f*rnd(s);
            float side=sn(s+3),span=.115f*side;
            float angle=i*2.399963f+.14f*sn(s+5);
            V start={((b.x-.5f)*aspect-.077f*abs(side))*z/1.04f,
                     ((b.y-.5f)+span)*z/1.04f,z};
            float power=b.speed*(.65f+.67f*rnd(s+6));
            V v=V{cos(angle)+b.bias,.72f*sin(angle)-.17f,-.42f-.891f*rnd(s+1)}*power;
            float k=2.6f+1.73f*rnd(s+9),m=expf(-k*t);
            V fall=Y*(9.81f/k);
            V pos=start+(v-fall)*((1.f-m)/k)+fall*t;
            V speed=(fall+(v-fall)*m)*(.17f+.831f*expf(-4.35f*age));
            float pitch=atan2f(v.y,v.x)+sn(s+11)*t*7.79f+.35f*sn(s+37);
            float size=b.size*.001f*(.253f+.94f*sq(rnd(s+41)));
            float alpha=(.67f+.31f*rnd(s+8))*ease(0,.039f,t)*(1-ease(.16f,.56f,t));
            float heat=sat(.87f*ease(-.94f,.69f,pos.x)+sn(s+24)*.31f+.149f+.48f*ease(.076f,.232f,t));
            project(pos,speed,size,pitch,alpha,heat,PLUME);
        }
    }
    void spall(int frame,const Burst& b,int seed){
        // Split pieces of the mantle overtake the fist. Expose the angular
        // mass with the key pose, with a short continuation inside the hold.
        float dt=float(frame-b.at);
        float snap=5.f*floorf(dt*.2f);
        float time=(snap+.114f*(dt-snap))/60.f;
        for(int i=0;i<b.count;i++){
            int s=seed+i*113;
            float t=time+.273f-.141f*rnd(s+3);
            float azimuth=2.399963f*i+.26f*sn(s+1);
            float z=3.85f+1.11f*rnd(s);
            float drag=.73f+1.09f*rnd(s+7);
            float hold=expf(-drag*t),h=(1.f-hold)/drag;
            float speed=b.speed*(.58f+.79f*rnd(s+2));
            V start={((b.x-.5f)*aspect+.44f*sn(s+4))*z/1.04f,
                     ((b.y-.5f)+.21f*sn(s+8))*z/1.04f,z};
            V v=V{cos(azimuth)+b.bias,.71f*sin(azimuth)-.24f,-.48f-.82f*rnd(s+6)}*speed;
            V fall=Y*(9.81f/drag);
            V pos=start+(v-fall)*h+fall*t;
            V velocity=(v-fall)*hold+fall;
            float pitch=atan2f(v.y,v.x)+.57f*sn(s+13)+t*sn(s+5)*6.8f;
            float size=b.size*.001f*(.12f+1.58f*powf(rnd(s+49),2.54f));
            float hot=.34f+.59f*rnd(s+32);
            float alpha=ease(.74f,1.45f,pos.z)*ease(.83f,.513f,t)*(.84f+.15f*rnd(s+53));
            project(pos,velocity,size,pitch,alpha,hot,CRUST);
        }
    }
    void cleave(int frame,const Burst& b,int seed){
        // Split the mass on both sides of a common contact. Slow the
        // shutter for the weightless part of the arc, then let it fall.
        bool fire=b.kind==SLAG;
        float side=fire?1.f:-1.f;
        for(int i=0;i<b.count;i++){
            int s=seed+89*i;
            float a=2.399963f*i+.31f*sn(s+6);
            float span=.046f+.882f*sq(rnd(s+17));
            float z=5.1f+2.96f*rnd(s);
            float spread=span*(fire?.36f:.418f);
            float drift=span*(fire?.194f:.243f);
            V origin=V{(b.x-.5f)*aspect+side*spread+(fire?.132f:.201f)*sn(s+41),
                       b.y-.5f+drift*sin(a)+.071f*sn(s+15),1.f}*(z/1.04f);
            origin.z=z;
            float age=(frame-b.at)*.016667f-.059f*span-.041f*rnd(s+26);
            if(age<=0)continue;
            float t=.079f*(1.f-expf(-12.65f*age))+.149f*age+.131f*sq(age);
            float rate=.999f*expf(-12.65f*age)+.149f+.262f*age;
            float decay=2.41f+2.32f*rnd(s+2);
            V v=V{(fire?.621f:.47f)*cos(a)+.534f*side,sin(a)*.946f-.047f,
                  -.343f-.657f*rnd(s+4)}*(b.speed*(.443f+.691f*rnd(s+1)));
            V gravity=Y*(fire?.736f:9.1f)/decay;
            float damping=expf(-decay*t);
            V pos=origin+(v-gravity)*((1-damping)/decay)+gravity*t;
            V velocity=((v-gravity)*damping+gravity)*rate;
            float size=b.size*.001f*(.086f+1.19f*powf(rnd(s+11),2.24f));
            float angle=.384f*sn(s+3)+a+sn(s+8)*t*9.69f;
            float pulse=ease(.0f,.057f,age)*(1.-ease(.56f,.984f,age));
            float alpha=(.641f+.332f*rnd(s+18))*pulse;
            float hue=fire?.181f+.531f*rnd(s+7):.291f+.626f*rnd(s+7);
            project(pos,velocity,size,angle,alpha,hue,fire?CRUST:SHARD);
        }
    }
    void fly(int frame,const Burst& b,int seed){
        if(b.kind==SLAG||b.kind==HAIL){cleave(frame,b,seed);return;}
        if(b.kind==CRUST){spall(frame,b,seed);return;}
        if(b.kind==PLUME){flightFeathers(frame,b,seed);return;}
        for(int i=0;i<b.count;i++){
            int s=seed+i*37;
            float delay=.13f*sq(rnd(s+3));
            float t=(frame-b.at)/60.f-delay;
            float lifespan=.29f+.58f*rnd(s+8);
            if(t<0||t>lifespan)continue;
            float initial=3.37f+1.39f*rnd(s);
            float azimuth=2.399963f*i+.18f*sn(s+2);
            float energy=b.speed*(.58f+.82f*rnd(s+12));
            bool heat=b.kind==CINDER||b.kind==SPARK;
            float shape=b.kind==SPRAY?.66f:1;
            V start=V{(b.x-.5f)*aspect,b.y-.5f,0}*(initial/1.04f)+Z*initial;
            V v=V{cos(azimuth)+b.bias,sin(azimuth)*shape-(heat?.18f:b.kind==SPRAY?.58f:.25f),
                  -.36f-.77f*rnd(s+7)}*energy;
            float k=heat?1.55f:.77f;
            float gravity=heat?1.58f:9.81f;
            float a=expf(-k*t);
            V pos=start+v*((1-a)/k)+Y*(.5f*gravity*t*t);
            V vel=v*a+Y*(gravity*t);
            float size=b.size*(.24f+1.07f*sq(rnd(s+41)))*.001f;
            float alpha=(.47f+.51f*rnd(s+6))*(1-ease(.36f,1,t/lifespan))*ease(0,.018f,t);
            float spin=sn(s+61)*t*15.73f+tau*rnd(s+4);
            project(pos,vel,size,spin,alpha,rnd(s+22),b.kind);
        }
    }
    void wind(int frame){
        // A sparse moving weather field. It disappears during close facial
        // and hand studies. Sweeps are defined in the virtual camera's space.
        if(frame<0||frame>=4311||(frame>=25&&frame<101)||(frame>=2281&&frame<2372))return;
        bool submerged=frame>=1018&&frame<1240;
        bool fast=(frame>=255&&frame<460)||(frame>=849&&frame<940)||(frame>=2585&&frame<2705)
                 ||(frame>=3342&&frame<3412)||(frame>=4100&&frame<4311);
        bool heat=(frame>=647&&frame<1001)||(frame>=1749&&frame<1869)||(frame>=3412&&frame<3515)
                 ||(frame>=3754&&frame<4100);
        float t=frame/60.f;
        for(int i=0;i<(fast?133:75);i++){
            int s=i*51+917;
            float travel=fast?8.2f:1.24f;
            float d=2.81f+5.31f*rnd(s);
            float wind=(heat?-.39f:.55f)+.31f*sn(s+7);
            float drift=submerged?-.93f:heat?-1.21f:.62f;
            drift*=1+sn(s+29)*.52f;
            float z=d*(1-frac((t*travel)/d+rnd(s+11)))+.86f;
            float x=12.24f*(frac(rnd(s+2)+wind*t/12.24f)-.5f);
            float y=6.83f*(frac(rnd(s+4)+drift*t/6.83f)-.5f);
            float coverage=float(fast?.36f:.25f)*(.62f+.38f*sin(t*4.7f+i));
            coverage*=ease(.86f,1.72f,z)*ease(d+.86f,d-.64f,z);
            project(V{x,y,z},V{wind,drift,-travel},.003f+.0073f*rnd(s+91),0,coverage,rnd(s+43),heat?SPARK:SNOW);
        }
    }
    void build(int frame){
        chips.clear();indices.clear();
        for(auto &cell:cells)cell.clear();
        wind(frame);
        bool overlap=false;
        if(frame>=0){
            for(auto &b:cues)if(frame>=b.at&&frame<b.until){
                fly(frame,b,b.at*317+int(b.kind)*2489);
                overlap|=b.kind>=PLUME;
            }
        }
        for(int i=0;i<nx*ny;i++){
            offsets[i]=unsigned(indices.size());
            auto &cell=cells[i];
            if(overlap)std::stable_sort(cell.begin(),cell.end(),[&](unsigned a,unsigned b){
                return chips[a].blur.w<chips[b].blur.w;
            });
            indices.insert(indices.end(),cell.begin(),cell.end());
        }
        offsets.back()=unsigned(indices.size());
        if(indices.empty())indices.push_back(0);
        if(chips.empty())chips.push_back(Chip{});
    }
};
