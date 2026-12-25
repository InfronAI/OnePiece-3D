#pragma once
#include "flight.hpp"
#include <array>

// A solid ice block cut by the perpendicular bisectors between growth
// sites. Both sides of every fault are made from the same half-space.
// Faces have a narrow separate bevel, for one reflected edge under a
// moving light. The mesh is precomputed once, independently of play order.
struct KeelIce {
    struct Face {
        std::vector<V> ring;
        V normal;
        bool fault;
    };
    struct Cell {
        V centre=O;
        float volume=0;
        std::vector<Face> faces;
    };
    struct Body {
        std::vector<Cell> cells;
        float volume=0;
    };
    struct State {
        V pivot,axis;
        float scale=1,theta=0,spin=0,roll=0,age=0;
        V apply(V p,V centre)const{
            V q=turn(p-centre,axis,theta)+centre;
            return pivot+turn(turn(q,Y,spin),Z,roll)*scale;
        }
        V normal(V n)const{return turn(turn(turn(n,axis,theta),Y,spin),Z,roll);}
    };
    static void add(std::vector<V>& a,V p){
        for(auto q:a)if(dot(p-q,p-q)<1.0e-11f)return;
        a.push_back(p);
    }
    static V mean(const std::vector<V> &points){
        V c=O;for(V p:points)c+=p;
        return c/float(points.size());
    }
    static Face cap(std::vector<V> points,V n,bool internal){
        const V c=mean(points);
        V a=Scene::sideOf(n,Y),b=cross(n,a);
        auto angle=[&](V p){return atan2f(dot(p-c,b),dot(p-c,a));};
        std::sort(points.begin(),points.end(),[&](V l,V r){return angle(l)<angle(r);});
        return {std::move(points),n,internal};
    }
    static void clip(Cell& geometry,V plane,float distance,bool internal){
        std::vector<Face> kept;
        std::vector<V> rim;
        for(const auto& face:geometry.faces){
            std::vector<V> q;
            V a=face.ring.back();
            float h0=dot(a,plane)-distance;
            for(auto b:face.ring){
                float h1=dot(b,plane)-distance;
                if((h0>0)!=(h1>0)){
                    V hit=mix(a,b,h0/(h0-h1));
                    add(q,hit);add(rim,hit);
                }
                if(h1<=0)add(q,b);
                a=b;h0=h1;
            }
            if(q.size()>=3)kept.push_back({std::move(q),face.normal,face.fault});
        }
        if(rim.size()>=3)kept.push_back(cap(std::move(rim),plane,internal));
        geometry.faces=std::move(kept);
    }
    static void measure(Cell& chunk){
        std::vector<V> nodes;
        for(auto &face:chunk.faces)for(auto v:face.ring)add(nodes,v);
        if(nodes.size()<4)return;
        V pivot=mean(nodes),centre=O;
        double mass=0;
        for(auto &face:chunk.faces){
            V a=face.ring[0];
            for(size_t j=2;j<face.ring.size();j++){
                V b=face.ring[j-1],c=face.ring[j];
                float weight=fabsf(dot(a-pivot,cross(b-pivot,c-pivot)))/6.f;
                centre+=(pivot+a+b+c)*(.25f*weight);
                mass+=weight;
            }
        }
        if(mass>1.e-8){chunk.volume=float(mass);chunk.centre=centre/float(mass);}
    }
    static Body split(){
        Cell block;
        for(auto axis:{X,Y,Z})for(int side:{-1,1}){
            V n=axis*float(side),a=Scene::sideOf(n,Y),b=cross(a,n);
            std::vector<V> corners;
            for(int i:{-1,1})for(int j:{-1,1})corners.push_back(1.41f*(n+a*i+b*j));
            block.faces.push_back(cap(std::move(corners),n,false));
        }
        for(int j=0;j<9;j++)for(float slope:{-.64f,-.04f,.594f}){
            float alpha=tau*(j-.237f+slope*.31f)/9.f;
            V n=norm(V{cos(alpha),slope,sin(alpha)});
            clip(block,n,.657f+.021f*sn(467+j)+(slope>.4f?.104f:.044f),false);
        }
        clip(block,norm(Y-X*.19f),1.039f,false);
        clip(block,norm(-Y+.163f*Z),1.084f,false);
        measure(block);
        std::vector<V> sites;
        for(int i=0;i<41;i++){
            float d=.124f+.542f*sqrtf(rnd(303+i*89));
            float a=(i+1)*2.39996f+.177f*sn(i*67);
            float v=(i+.341f+.232f*sn(i*89))/41.f;
            sites.push_back(V{cos(a)*d*.922f,1.826f*(v-.5f),sin(a)*d});
        }
        // The hottest edge breaks into smaller pieces first.
        for(int i=0;i<17;i++){
            int k=6311+i*103;
            sites.push_back(V{.453f+.153f*sn(k),.376f*sn(k+1),.148f+.352f*sn(k+2)});
        }
        Body result;
        result.volume=block.volume;
        for(size_t i=0;i<sites.size();i++){
            Cell cell=block;cell.volume=0;
            for(size_t j=0;j<sites.size();j++){
                if(j==i)continue;
                V n=norm(sites[j]-sites[i]);
                clip(cell,n,dot(n,(sites[i]+sites[j])*.5f),true);
                if(cell.faces.empty())break;
            }
            measure(cell);
            if(cell.volume>1.e-7f)result.cells.push_back(std::move(cell));
        }
        float filled=0.f;
        for(auto &c:result.cells)filled+=c.volume;
        if(result.cells.size()<54||fabsf(filled-result.volume)>.0001f)
            throw std::runtime_error("Fracture did not conserve the parent volume");
        return result;
    }
    static const Body &body(){static const auto block=split();return block;}
    static float trigger(bool opening,const Cell &ice,int key){
        float travel=len(ice.centre-V{.663f,.015f,.176f});
        return (opening?2203.04f:2241.61f)+travel*(opening?1.13f:2.33f)+.48f*rnd(key+79);
    }
    static V incoming(float f){
        float before=max(0.f,2191.f-f);
        float age=before*(.00521f+.039f*ease(0,15,before));
        float enter=ease(2190,2205,max(2191.f,f));
        return V{.004f-.79f*age,2.447f-.924f*enter+8.87f*age-4.905f*age*age,.127f-.957f*age};
    }
    static State locate(const Cell &ice,int i,float f,bool opening){
        int k=49139+97*i;
        V c=ice.centre;
        float crossAt=trigger(opening,ice,k);
        float u=min(f,crossAt),age=max(0.f,(f-crossAt)/60.f);
        float assemble=opening?1.f:ease(2225.f+3.1f*(1+c.y)+rnd(k),2237.1f+2.61f*rnd(k+1),u);
        float r=opening?.525f:.478f;
        float pitch=opening?.021f*(u-2199):-.167f+.196f*assemble;
        float roll=opening?-.143f:.079f;
        V centre=opening?incoming(u):
                          V{-.187f,.836f+.538f*assemble,.221f};
        V home=V{.267f*sn(k+5),-.419f-.461f*rnd(k+6),.415f*sn(k+7)};
        V axis=norm(randomVec(k+76)+X*.2f);
        float spin=sn(k+178)*21.11f;
        float impulse=opening?1.53f:1.f;
        V direction=norm(V{.67f*c.x-.19f,1.116f*c.y+.23f*sn(k+48),
                            1.19f*c.z+.23f*sn(k+12)});
        float speed=(3.09f+2.84f*rnd(k+28))*(1.097f-.328f*sat(ice.volume*8));
        V velocity=V{-1.34f,1.569f,.07f}+direction*(speed*impulse);
        // Direct glancing fragments along the length of the guard. Splitting
        // the incident momentum into two fans keeps the counter readable.
        if(velocity.x<0){
            float divert=(opening?.66f:.817f)*ease(-.34f,.07f,c.y);
            float vx=velocity.x;
            velocity.x*=1-divert;
            velocity.z=-sqrtf(max(.001f,sq(vx)-sq(velocity.x)+sq(velocity.z)));
        }
        // Wide fans below the chin. Keep fragments clear of the lens.
        if(velocity.z>1.37f)velocity.z=1.37f+.231f*(velocity.z-1.37f);
        V pivot=centre+home*(1-assemble)+age*velocity-Y*(4.905f*sq(age));
        return {pivot,axis,r*(.367f+.633f*assemble),.67f*sn(k+4)*(1-assemble)+spin*age,
                pitch,roll,f-crossAt};
    }
    static void draw(Flight& view,Flight::Mesh& mesh,float f,bool opening){
        auto &s=view.actor;
        const auto &block=body();
        for(size_t i=0;i<block.cells.size();i++){
            const auto &cell=block.cells[i];
            auto state=locate(cell,int(i),f,opening);
            if(!opening&&f<2225+3.1f*(1+cell.centre.y)+rnd(49139+97*int(i)))continue;
            V pos=state.apply(cell.centre,cell.centre);
            if(view.project(pos).w<.5f)continue;
            size_t first=mesh.size();
            for(const auto &face:cell.faces){
                V normal=state.normal(face.normal);
                V rest=mean(face.ring);
                auto point=[&](V p){
                    return state.apply(mix(p,cell.centre,.0031f),cell.centre);
                };
                V mid=point(rest);
                const int material=face.fault?GLASS:SHELF;
                V a=point(face.ring.back());
                for(V p:face.ring){
                    V b=point(p);
                    V u=mix(a,mid,.076f)+normal*.00104f;
                    V v=mix(b,mid,.076f)+normal*.00104f;
                    if(len(cross(v-u,mid-u))>1.e-9f)
                        s.tri(u,v,mid,rest,material,normal);
                    if(len(a-b)>.00001f){
                        V lip=norm(normal+norm((u+v)*.5f-mid)*.23f);
                        s.tri(a,b,u,rest,FROST,lip);
                        s.tri(u,b,v,rest,FROST,lip);
                    }
                    a=b;
                }
            }
            // The inclusions are fixed in the original block, so they travel
            // with the chipped faces even under fast tumbling.
            for(auto& v:s.vertices){
                V local=turn(turn((v.p-state.pivot)/state.scale,Z,-state.roll),Y,-state.spin);
                v.pigment.xyz=cell.centre+turn(local-cell.centre,state.axis,-state.theta);
            }
            view.emit(mesh,0);
            for(size_t j=first;j<mesh.size();j++){
                mesh[j].drawing.y=154.f;
                mesh[j].impulse.w=state.age;
            }
        }
    }
};
