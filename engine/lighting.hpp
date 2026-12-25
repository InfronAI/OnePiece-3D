#pragma once
#include "math.hpp"

// C1 monotone Hermite interpolation. Tangents vanish at extrema and cuts. Keys
// are indexed by sequence frame, so a seek produces exactly the same exposure.
struct Lighting {
    struct Key {int tick;std::string slug;Q value;Q slope;};
    std::vector<Key> keys;
    Q neutral={0,0,0,1};
    Lighting(const char* path,bool print=false){
        if(std::getenv("STRAIT_FLAT_LIGHT")||(print&&std::getenv("STRAIT_BASE_PRINT")))return;
        std::ifstream f(path);
        std::string s;
        const char* header=print?"frame,scene,red,green,blue,contrast":"frame,scene,red,green,blue,saturation";
        if(!std::getline(f,s)||s!=header)
            throw std::runtime_error("Missing or invalid light file: "+std::string(path));
        while(std::getline(f,s)){
            if(s.empty())continue;
            for(char& c:s)if(c==',')c=' ';
            std::stringstream row(s);
            Key key{};
            float r,g,b,sat;
            if(!(row>>key.tick>>key.slug>>r>>g>>b>>sat)||!std::isfinite(r+g+b+sat)
               ||key.tick<0||key.tick>=4314||sat<.4f||sat>1.8f
               ||(!keys.empty()&&key.tick<=keys.back().tick))
                throw std::runtime_error("Invalid light cue in "+std::string(path));
            key.value=Q{r,g,b,sat};keys.push_back(key);
        }
        for(size_t i=1;i+1<keys.size();i++){
            Key& a=keys[i-1];Key& x=keys[i];Key& b=keys[i+1];
            if(a.slug!=x.slug||x.slug!=b.slug)continue;
            Q prev=(x.value-a.value)/float(x.tick-a.tick);
            Q next=(b.value-x.value)/float(b.tick-x.tick);
            for(int k=0;k<4;k++)if(prev[k]*next[k]>0)
                x.slope[k]=2.f*prev[k]*next[k]/(prev[k]+next[k]);
        }
    }
    Q at(int frame) const {
        if(frame<0||frame>=4314||keys.empty())return neutral;
        auto b=std::upper_bound(keys.begin(),keys.end(),frame,[](int n,const Key& x){return n<x.tick;});
        if(b==keys.begin())return neutral;
        auto a=b-1;
        if(b==keys.end()||a->slug!=b->slug)return a->value;
        float d=float(b->tick-a->tick),u=(frame-a->tick)/d;
        return a->value+(b->value-a->value)*smooth(u)
             +d*u*(1-u)*(a->slope*(1-u)-b->slope*u);
    }
};
