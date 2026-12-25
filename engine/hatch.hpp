#pragma once
#include "counterturn.hpp"

// Continue the major ice seams from the long shot. Each site is a
// weighted direction on a unit sphere. A triple of equal scores cuts
// the sphere in at most two points. Only vertices on the upper envelope
// are kept, so both sides of every edge share exactly the same corners.
struct Hatch {
    static constexpr int first=1749,split=1767,guard=1813,stop=1869,sites=23;
    static constexpr float radius=Counterturn::radius;
    static constexpr float angle=62.f*.031f+.517f*2.763f+.903f;
    static float clock(int frame){
        if(frame<1751)return frame;
        if(frame<=1756)return 1751.f+.017f*(frame-1751);
        if(frame<1759)return 1755.036f+(frame-1757)*2.697f;
        if(frame<1761)return 1757.837f+.03f*(frame-1759);
        if(frame<1767)return 1761.f+min(frame-1761,1)*2.307f+.021f*(frame-1761);
        if(frame>=1839){
            float d=(frame-1839)%5;
            return frame-d+(d==0?.0f:.854f+d*.017f);
        }
        return float(frame);
    }
    static Q site(int i){
        float h=(i+.5f)*(2.f/sites)-1;
        float a=i*2.3999632f;
        float r=sqrtf(1.f-h*h);
        V axis=turn(V{r*cos(a),h,r*sin(a)},Z,-angle);
        return vec(axis,.026f*sin(a*5.49f));
    }
    struct Tile {
        int cell;
        std::vector<V> rim;
        V centre,spin,velocity;
        float lag,width,speed;
        Tile(int owner,const std::vector<V>& corners,int seed):cell(owner),rim(corners){
            centre=O;
            for(V &v:rim){v*=radius;centre+=v;}
            centre/=float(rim.size());
            V normal=norm(centre);
            spin=norm(randomVec(seed+43));
            float lateral=len(normal- Z*normal.z);
            float peel=1.f-ease(.16f,.921f,lateral);
            V air=norm(V{normal.x+.064f*sn(seed),normal.y+.061f*sn(seed+2),.147f*sn(seed+7)});
            velocity=normal*(1.291f+2.98f*rnd(seed+2))
                     +air*(3.818f+5.172f*rnd(seed+3)+3.198f*peel)+Y*1.375f;
            speed=6.41f+11.89f*rnd(seed+35);
            lag=.17f+.431f*rnd(seed)+2.127f*lateral;
            width=.041f+.07f*rnd(seed+16);
        }
        float age(float f)const{return max(0.f,(f-split-lag)/60.f);}
        V offset(float t)const{return velocity*t-Y*(4.905f*t*t);}
        V position(V p,float t)const{
            return centre+turn(p-centre,spin,t*speed)+offset(t);
        }
        void draw(Flight& view,Flight::Mesh& mesh,float f)const{
            auto &s=view.actor;
            float t=age(f);
            if(f>=split&&centre.z<-.18f&&t>.09f)return;
            V top=position(norm(centre)*radius,t);
            V base=position(norm(centre)*(radius-width),t);
            V old=position(rim.back(),t);
            V last=position(norm(rim.back())*(radius-width),t);
            for(V v:rim){
                V front=position(v,t);
                V rear=position(norm(v)*(radius-width),t);
                s.tri(old,front,top,rgb(0xa6dcfc),SURFACE);
                s.tri(last,base,rear,rgb(0x5887d2),ICE);
                s.quad(old,last,rear,front,rgb(0x77ccf9),SHELF);
                last=rear;old=front;
            }
            // Invert only the rigid motion of this tile. The thermal
            // fissures are evaluated in the original, unbroken sphere.
            size_t start=mesh.size();
            view.emit(mesh,24);
            V pivot=centre+offset(t);
            for(size_t i=start;i<mesh.size();i++){
                auto& v=mesh[i];
                V q=centre+turn(v.impulse.xyz-pivot,spin,-t*speed);
                v.impulse=vec(q/radius,t);
            }
        }
    };
    static const std::vector<Tile> &tiles(){
        static const auto pieces=[](){
            std::vector<Tile> deck;
            std::vector<V> rings[sites];
            Q plane[sites];
            for(int i=0;i<sites;i++)plane[i]=site(i);
            for(int i=0;i<sites;i++)for(int j=i+1;j<sites;j++)for(int k=j+1;k<sites;k++){
                V u=plane[j].xyz-plane[i].xyz,v=plane[k].xyz-plane[i].xyz;
                V h=cross(u,v);
                if(dot(h,h)<.000001f)continue;
                float a=plane[i].w-plane[j].w,b=plane[i].w-plane[k].w;
                V p=(cross(v,h)*a+cross(h,u)*b)/dot(h,h);
                float rr=1.f-dot(p,p);
                if(rr<0)continue;
                for(float sign:{-1.f,1.f}){
                    V q=p+norm(h)*(sign*sqrtf(rr));
                    float best=dot(q,plane[i].xyz)+plane[i].w;
                    bool valid=true;
                    for(auto &m:plane)if(dot(q,m.xyz)+m.w>best+.00001f){valid=false;break;}
                    if(valid)for(int a:{i,j,k})rings[a].push_back(q);
                }
            }
            for(int i=0;i<sites;i++){
                auto &loop=rings[i];
                if(loop.size()<3)throw std::runtime_error("Ice cell lost a vertex");
                V centre=norm(plane[i].xyz);
                V across=Scene::sideOf(centre,Y),up=cross(centre,across);
                auto order=[&](V v){return atan2f(dot(v,up),dot(v,across));};
                std::sort(loop.begin(),loop.end(),[&](V a,V b){return order(a)<order(b);});
                std::vector<V> core;
                int seed=713*i+416;
                for(size_t j=0;j<loop.size();j++){
                    V a=loop[j],b=loop[(j+1)%loop.size()];
                    V mid=norm(a+b),c=norm(centre+a),d=norm(centre+b),e=norm(c+d);
                    core.push_back(c);core.push_back(e);
                    deck.emplace_back(i,std::vector<V>{a,mid,e,c},seed+int(j)*61);
                    deck.emplace_back(i,std::vector<V>{mid,b,d,e},seed+int(j)*61+28);
                }
                deck.emplace_back(i,core,seed+677);
            }
            return deck;
        }();
        return pieces;
    }
    static void close(float f,Flight& view,Flight::Mesh& mesh){
        auto& s=view.actor;
        float rock=ease(1749,1751,f);
        float drive=ease(1751,1758,f);
        float turnIn=ease(1757,1764,f);
        float breach=ease(1767,1775,f);
        float far=ease(1774,1793,f);
        V target=V{-.671f+.172f*rock+.038f*drive-.027f*turnIn+.486f*breach,
                   .191f-.176f*rock+.113f*drive-.078f*turnIn-.053f*breach,.0f};
        float d=2.732f-.141f*rock-.132f*drive-.136f*turnIn+2.621f*breach+.713f*far;
        float yaw=-.127f-.224f*rock+.061f*drive-.076f*turnIn+.31f*breach;
        V axis=norm(V{sin(yaw),-.061f+.067f*rock+.061f*turnIn,cos(yaw)});
        s.camera(target+d*axis,target,43.17f+.861f*rock,-.069f+.113f*drive-.06f*turnIn);
        if(f<1808.f)for(auto& tile:tiles())tile.draw(view,mesh,f);
        view.cues={view.screen(O),view.screen(O),view.screen(O),{f,rock,drive,turnIn},
                   {breach,far,d,s.view.eye.w}};
    }
    static void interpose(float f,Flight &view,Flight::Mesh &mesh){
        auto &s=view.actor;
        float draw=ease(1813,1828,f),brace=ease(1825,1837,f),slip=ease(1839,1869,f);
        float right=.105f-.234f*(1.f-draw)-.032f*slip;
        V foot=V{-.718f-.557f*slip,0,0};
        V target=foot+V{(1.f-2*right)*5.363f,2.612f-.359f*draw,.17f};
        s.camera(target+V{1.42f,-.241f,8.019f},target,39.27f,-.218f+.041f*draw);
        Scene::Act act;
        act.punch=.431f+.127f*brace;
        act.lean=-.303f-.591f*brace+.211f*slip;
        act.tilt=-.332f+.277f*brace;
        act.turn=-.43f+.657f*brace;
        act.crouch=.517f+.341f*brace;
        act.energy=.647f;
        act.spread=.273f;
        act.lock=true;
        act.target=foot+V{.241f,.929f+.267f*brace,.29f};
        act.yield=.768f;
        act.stance=.387f;
        V to=norm(X+Z*.236f);
        act.footLock=act.brace=true;
        act.toe=foot+V{.339f,Counterturn::soleLevel,.146f};
        act.support=foot+V{-.381f,Counterturn::soleLevel,-.131f};
        s.fighter(false,foot,to,act);
        view.emit(mesh,0);
        V end={.046f,0,0};
        V a=foot-Z*1.46f-X*4.539f;
        V b=end-Z*.981f;
        V c=end+Z*.754f-X*.136f;
        V d=foot+Z*1.374f-X*4.539f;
        s.quad(a,d,c,b,rgb(0x9fe9ff),SURFACE);
        s.quad(b,c,c-Y*1.124f,b-Y*.731f,rgb(0x52bbf7),SHELF);
        s.quad(c,d,d-Y*1.754f,c-Y*1.124f,rgb(0x52bbf7),SHELF);
        size_t start=s.vertices.size();
        for(int i=0;i<32;i++){
            V p=c-X*.163f*i-Y*.211f;
            p.z+=.123f*sn(i*19);
            s.crag(p-Y*.561f,Y*(.487f+.446f*rnd(7*i))-X*.211f,X,Z,.327f,.282f,false,i*11+318);
        }
        for(int i=0;i<9;i++){
            V p=end-Z*(.182f*i-.653f)-Y*.121f;
            s.crag(p-Y*.901f,Y*(.981f+.131f*sn(17*i))-X*.039f,X,Z,.261f,.332f,false,i*71+31);
        }
        for(size_t i=start;i<s.vertices.size();i++)s.vertices[i].p.y=min(.0f,s.vertices[i].p.y);
        for(int i=0;i<33;i++){
            V p=foot+V{.077f-.75f*rnd(i*72),.058f,.221f*sn(i*78)};
            float t=(f-guard)/60.f;
            p+=X*frac(rnd(i*94)+t)*1.013f+Y*.117f*sq(sin(i+18.431f*t));
            s.crystal(p,p+X*.033f+Y*.069f,.022f,i*1.013f,i+311);
        }
        view.emit(mesh,10);
        view.cues={view.screen(foot),view.screen(O),view.screen(s.poses[0].head),
                   {f,draw,brace,slip},{0,0,0,s.view.eye.w}};
    }
    static void build(int frame,float ratio,Flight &view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=clock(frame);
        view.aspect=ratio;view.tick=f;
        view.actor.begin(frame,60,1902,1080,false);view.actor.t=f/60.f;
        if(frame<guard)close(f,view,mesh);
        else interpose(f,view,mesh);
    }
};
