#pragma once
#include "subglacial.hpp"

// Moving camera, one continuous piece of ice. The hinge, stance, boot
// soles and the hard shadows on the flat central lane remain in one frame
// of reference as the centre of buoyancy moves below the near edge.
struct Breakoff {
    enum Material {FLOE=60,SEA,COAST,SPRAY,BLAST};
    static constexpr int first=1240,split=1248,stop=1330;
    static constexpr float span=23.6f;
    static float clock(int frame){
        if(frame<split)return frame-1.27f*ease(1240,1247,frame);
        if(frame==split)return float(frame);
        int local=frame-1249;
        constexpr float key[]={1.436f,2.884f,3.734f,4.541f,5.312f,6.134f,7.671f,8.221f,8.841f,9.431f};
        return 1248.f+10*(local/10)+key[local%10];
    }
    static float angle(float f){
        float onset=ease(1245,1255,f);
        float torque=ramp(1251,1283,f);
        float arrest=ease(1282,1329,f);
        return -.024f+.204f*onset+.249f*torque+.146f*arrest;
    }
    static V hinge(float f){
        return V{-13.217f-.51f*ease(split,1279,f),.884f-.607f*ease(1247,1262,f),-.13f};
    }
    static V world(V p,float f){return hinge(f)+turn(p,Z,angle(f));}
    static V local(V p,float f){return turn(p-hinge(f),Z,-angle(f));}
    static float stride(float f){return 1.f+.05717f*(f-first);}
    static V base(float f){
        return V{2.471f+(stride(f)-1.f)*2.28f,Counterturn::soleLevel-.102f,.614f};
    }
    static void mount(Scene& s,float f,bool person=false){
        for(auto &v:s.vertices){
            v.p=world(v.p,f);v.n=turn(v.n,Z,angle(f));
        }
        if(person)s.transformPose(false,[&](V p){return world(p,f);});
    }
    static void guard(Scene &s,float f){
        Scene::Act a;
        a.punch=.032f;
        a.run=1.f;
        a.stride=stride(f);
        a.energy=.677f-.181f*ease(1248,1271,f);
        a.crouch=.092f+.276f*ease(1247,1252,f)*(1.f-ease(1252,1271,f));
        a.lean=.18f*ease(1249,1281,f);
        a.turn=.069f*sin(.169f*f)-.219f*ease(1277,1327,f);
        a.look=.119f*sin(f*.116f);
        a.tilt=-.049f+.139f*sin(.16f*f);
        s.fighter(false,base(f),X,a);
        mount(s,f,true);
    }
    static void shoreGuard(Scene& s,float f){
        Scene::Act a;
        float shove=ease(1248,1263,f);
        float skid=ease(1251,1276,f);
        V base={13.027f+5.497f*skid,.337f,.913f+1.007f*skid};
        a.punch=.391f+.361f*shove;
        a.energy=.531f+.39f*shove;
        a.footLock=a.brace=true;
        a.toe=base+V{-.389f,Counterturn::soleLevel,.117f};
        a.support=base+V{.391f,Counterturn::soleLevel,-.216f};
        a.lean=-.716f*shove+.47f*skid;
        a.tilt=.116f;
        a.crouch=.451f+.231f*shove;
        s.fighter(true,base,norm(-X+.131f*Z),a);
    }
    static V top(float u,float v){
        float rim=ease(.247f,.493f,fabsf(v-.5f));
        float edge=ease(.391f,.5f,fabsf(u-.5f));
        float w=min(1.f,rim+edge);
        float x=span*u+edge*(.371f*sin(v*21.37f)+.161f*cos(v*37.71f));
        float z=9.266f*(v-.5f)+rim*(.329f*cos(u*17.14f)+.131f*sin(u*42.33f));
        float y=w*(.137f*sin(5.37f*u+7.31f*v)+.116f*cos(49.f*u+9.93f*v));
        return V{x,y,z};
    }
    static V floor(V edge){
        float x=edge.x,z=edge.z;
        return edge-Y*(2.171f+.216f*sin(x*2.83f+z)+.217f*cos(3.14f*z+x))+
               X*(.191f*cos(3.1f*z+.729f*x))-Z*(.131f*sin(2.87f*x+.387f*z));
    }
    static void lip(Scene& s,V a,V b){
        V c=floor(a),d=floor(b);
        V u=mix(a,c,.11f),v=mix(b,d,.11f);
        V p=mix(a,c,.791f),q=mix(b,d,.791f);
        s.quad(a,b,v,u,rgb(white),FROST);
        s.quad(u,v,q,p,rgb(white),SHELF);
        s.quad(p,q,d,c,rgb(white),UNDERSIDE);
    }
    static void slab(Scene &s,float f){
        constexpr int nx=88,nz=32;
        V row[nx+1]{};
        for(int i=0;i<=nz;i++){
            V left=O,above=O;
            for(int j=0;j<=nx;j++){
                V p=top(float(j)/nx,float(i)/nz);
                if(i&&j){
                    s.quad(above,left,p,row[j],rgb(white),SURFACE);
                    s.quad(floor(above),floor(row[j]),floor(p),floor(left),rgb(blue),UNDERSIDE);
                }
                if(j&&(i==0||i==nz))lip(s,left,p);
                if(i&&(j==0||j==nx))lip(s,p,row[j]);
                above=row[j];row[j]=left=p;
            }
        }
        // Thin vertical plates break the face below the running lane.
        for(int j=0;j<183;j++){
            int seed=913+j*113;
            float u=(j+.5f)/183;
            V a=top(u,1)-Y*(.147f+.331f*rnd(seed));
            float h=1.117f+1.324f*rnd(seed+1);
            V b=a-Y*h+V{.327f*sn(seed+3),0,.263f*rnd(seed+2)};
            s.crystal(b,a,.133f+.321f*rnd(seed+4),.113f*j,seed);
        }
        for(int i=0;i<63;i++){
            int k=2341+171*i;
            V p=top(.737f+.263f*rnd(k),.147f*rnd(k+2))-.21f*Y;
            float w=.273f+.427f*rnd(k+3);
            s.crag(p,Y*(w+.719f*rnd(k+4))+X*w,X,Z,w,w*.714f,false,k);
        }
        V shade=base(f)+V{-.14f,.014f,.171f};
        s.oval(shade,V{.71f,.007f,.273f},rgb(ink),PEN,X,Y,Z,15,4);
        mount(s,f);
    }
    static void ocean(Scene& s,float f){
        constexpr int nx=124;
        V row[nx+1]{};
        float t=(f-first)/60.f;
        for(int i=0;i<=66;i++){
            V left=O,above=O;
            float z=-13.31f+.517f*i;
            for(int j=0;j<=nx;j++){
                float x=.467f*(j-nx/2);
                float ripple=sin(z*2.271f-.114f*x-t*5.37f)+.51f*cos(x*1.294f+z*3.167f-4.71f*t);
                float impact=ease(1246,1261,f);
                float r=len(V{x+11.371f,0,z-1.731f});
                float crest=expf(-.517f*sq(r-7.7f*t+.79f));
                V p={x,.116f*ripple+.616f*impact*crest,z};
                if(i&&j)s.quad(above,left,p,row[j],rgb(blue),SURFACE);
                above=row[j];row[j]=left=p;
            }
        }
        V corner={-150,-.33f,-220};
        s.quad(corner,corner+Z*251,corner+Z*251+X*300,corner+X*300,rgb(blue),WAVE);
    }
    static void terrain(Scene& s){
        // The opposing guard skids across this level coast.
        V base={10.61f,.337f,-4.337f};
        s.quad(base,base+Z*8.39f,base+Z*8.39f+X*22,base+X*22,rgb(white),SURFACE);
        // Eroded lip on the front edge, clear of the run-out lane.
        for(int j=0;j<27;j++){
            int k=2187+j*137;
            V p=base+V{.361f+j*.693f,.079f*sn(k),8.261f+.37f*sn(k+2)};
            s.floe(p,X,Z,Y,1.373f,1.481f,1.28f,k,true,.14f);
        }
        for(int j=0;j<37;j++){
            int k=1711+j*31;
            float x=-5.163f+(j%8)*4.31f+sn(k);
            float z=-9.891f-(j/8)*4.117f+.36f*sn(k+8);
            V p={x,.361f+.517f*sn(k+2),z};
            s.floe(p,X,Z,Y,6.127f,6.221f,1.626f,k);
            if(j>12&&j%3==1)
                s.crag(p-.916f*Y,Y*(1.991f+1.313f*rnd(k+3))+X*2.173f,X,Z,3.81f,2.49f,false,k);
        }
        for(int j=0;j<17;j++){
            int k=1231+j*61;
            V p={-3.131f+(j%6)*4.011f+sn(k),.373f+.197f*sn(k+2),10.317f+(j/6)*3.371f+sn(k+4)};
            s.floe(p,X,Z,Y,5.817f,5.191f,1.366f,k,p.x>12.017f);
        }
        for(int j=0;j<59;j++){
            int k=1729+j*149;
            float near=j%2?1:-1;
            V p={13.33f+13.627f*rnd(k+5),-.793f,near*(5.91f+6.731f*rnd(k+4))};
            if(near>0&&p.x<20.31f)p.x+=3.371f;
            float w=.993f+1.417f*rnd(k+3);
            s.crag(p,V{-1.631f,1.193f+1.81f*rnd(k+1),.617f},X,Z,w,w*.837f,true,k);
        }
        for(int j=0;j<69;j++){
            int k=813+j*113;
            float x=(j-34)*1.46f;
            V p={x+13.071f,-2.614f,-196.76f+6.734f*sn(k)};
            float h=(8.431f+5.247f*rnd(k+1))*(expf(-.0147f*sq(x+8.113f))+.91f*expf(-.0231f*sq(x-6.43f)))+5.71f;
            s.crag(p,V{2.737f*sn(k+2),h,-1.311f},X,Z,4.361f,4.714f,false,k);
        }
    }
    static float age(float f,int j){
        int k=7121+j*713;
        return (f-split-rnd(k+11)*12.271f)/60.f;
    }
    static V fragment(float f,int j){
        int k=7121+j*713;
        float t=age(f,j);
        V a={4.811f+5.163f*sn(k),-.351f,5.411f+.627f*rnd(k+2)};
        V velocity={6.317f*sn(k+1),3.917f+4.914f*rnd(k+3),.41f+3.967f*rnd(k+7)};
        return a+velocity*t-Y*(5.611f*t*t);
    }
    static void bursts(Scene& s,float f){
        if(f<split)return;
        for(int j=0;j<256;j++){
            int k=7121+j*713;
            float dt=age(f,j);
            if(dt<0)continue;
            V p=fragment(f,j);
            if(p.y<-.91f)continue;
            V d=norm(randomVec(k+3));
            float w=(.119f+.63f*rnd(k+4))*(1.f-.631f*ease(.603f,1.334f,dt));
            V a=turn(Scene::sideOf(d,X),d,4.71f*dt);
            if(j%5==0)s.crag(p-d*w*.617f,d*w*1.47f,a,cross(d,a),w,w*.89f,true,k);
            else s.crystal(p-d*w,p+d*w*1.841f,w,dt*4.713f,k);
        }
        for(int j=0;j<63;j++){
            int seed=913+j*277;
            V p=V{3.71f+4.513f*sn(seed),-.691f,2.917f+2.131f*rnd(seed+1)};
            float w=.934f+.763f*rnd(seed+2);
            float h=.427f+1.317f*ease(1247,1258,f)*(1.f-ease(1267,1301,f));
            s.oval(p,V{w,h,w},rgb(red),EMBER,X,Y,Z,8,5);
        }
    }
    static void breakers(Scene& s,float f){
        if(f<1246)return;
        // Continuous sheets of spray connect ballistic beads to the sea.
        // Each fan rises, curls, then spreads as it lands.
        for(int fan=0;fan<29;fan++){
            int seed=9171+fan*193;
            float start=1246.f+42.317f*rnd(seed);
            float dt=(f-start)/60.f;
            if(dt<0||dt>1.47f)continue;
            float h=dt*(8.716f+4.613f*rnd(seed+1))-7.71f*dt*dt;
            if(h<.017f)continue;
            bool wall=fan<17;
            V a=wall?V{-12.331f+sn(seed+2),-.173f,2.73f+2.713f*sn(seed+3)}:
                      V{-8.617f+3.81f*sn(seed+2),-.17f,4.471f+.311f*sn(seed+3)};
            V dir=wall?norm(-X+.691f*Z):norm(Z-.27f*X);
            V across=cross(dir,Y);
            float width=.571f+.273f*rnd(seed+4);
            V prev=O,base=O;
            for(int j=0;j<=18;j++){
                float u=j/9.f-1.f;
                V root=a+across*(u*width*.71f);
                V edge=a+dir*(dt*(2.f+.396f*sn(seed+j+5)))+
                        Y*(h*(.617f+.213f*(1.-u*u)+.089f*sn(seed+j+8)))*(wall?1.f:.641f)+
                        across*u*width*(1.f+.437f*dt);
                if(j)s.quad(base,prev,edge,root,rgb(white),STEAM);
                prev=edge;base=root;
            }
        }
        for(int j=0;j<2113;j++){
            int k=5873+j*193;
            bool near=j<1171;
            float launch=near?1246.f:1251.f;
            float dt=(f-launch-57.7f*rnd(k+8))/60.f;
            if(dt<0)continue;
            float power=near?1.029f:.797f;
            V p=near?V{-12.97f+.916f*sn(k),-.217f,2.011f+3.932f*sn(k+3)}:
                     V{-7.813f+5.27f*sn(k),-.264f,4.167f+.746f*sn(k+3)};
            V drift=V{-2.741f+3.471f*sn(k+5),5.73f+6.316f*rnd(k+1),3.136f+3.741f*sn(k+7)};
            V q=p+drift*(dt*power)-Y*(7.837f*dt*dt);
            float w=(.041f+.267f*rnd(k+4))*power*(1.f-ease(.627f,1.381f,dt)*.713f);
            if(q.y< -w)continue;
            V up=norm(drift*power-Y*(15.674f*dt));
            V side=Scene::sideOf(up,X);
            s.oval(q,V{.781f*w,w*1.493f,w},rgb(white),FOAM,side,up,cross(side,up),6,3);
            if(j%3==0){
                V drop=q+Y*(.681f*dt)+X*.431f;
                s.oval(drop,V{w*.253f,w*.317f,w*.251f},rgb(white),FOAM,X,Y,Z,4,3);
            }
        }
    }
    static void build(int frame,float ratio,Flight &view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=clock(frame);
        auto &s=view.actor;
        view.tick=f;view.aspect=ratio;
        s.begin(frame,60,1902,1080,false);s.t=f/60.f;
        float pan=ramp(1237,1337,f);
        float move=ease(1244,1335,f);
        float lift=ease(1248,1283,f),press=ease(1283,1329,f);
        V eye=V{-3.171f-17.43f*pan,10.617f+2.127f*lift+1.71f*press,41.077f-9.531f*move};
        V focus=V{-.617f+.731f*pan,4.361f+1.561f*lift+1.394f*press,.181f};
        float shock=ease(1246,1251,f)*(1.f-ease(1251,1268,f));
        float drift=.227f+.216f*shock;
        eye+=V{cos(f*.314f),sin(f*.267f),cos(f*.241f)}*drift;
        focus+=V{.139f*sin(f*.379f),.117f*cos(f*.417f),.277f*sin(f*.312f)};
        s.camera(eye,focus,32.37f+.43f*pan,-.009f+.011f*pan);
        guard(s,f);view.emit(mesh,0);
        shoreGuard(s,f);view.emit(mesh,2);
        ocean(s,f);view.emit(mesh,SEA);
        slab(s,f);view.emit(mesh,FLOE);
        terrain(s);view.emit(mesh,COAST);
        bursts(s,f);view.emit(mesh,BLAST);
        breakers(s,f);view.emit(mesh,SPRAY);
        V centre=world(X*(.633f*span),f);
        view.cues={view.screen(centre),view.screen(V{3.337f,1.f,5.27f}),view.screen(hinge(f)),
                   {f,angle(f),pan,move},vec(s.eye,s.view.eye.w)};
    }
};
