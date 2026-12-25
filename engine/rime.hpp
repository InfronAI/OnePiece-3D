#pragma once
#include "math.hpp"

// A crystalline mantle built on the silhouette of our own Art16a drawing.
// The front surface has a rounded breast and a swept wing. Construct each
// convex cell once, then carry its faces together under a rigid transform.
struct Rime {
    using P=simd_float2;
    using Loop=std::vector<P>;
    struct Cell {Loop border;P centre;float thickness;int seed;};
    struct Corner {
        Q clip;            // Metal homogeneous clip position
        Q drawing;         // material UV, distance to rim and surface id
        Q facet;           // world normal and stable variation
        Q impulse;         // heat, release age, rim stress and frame
    };
    static_assert(sizeof(Corner)==64);
    std::vector<Cell> cells;
    std::vector<Corner> mesh;
    static constexpr float sx=1040, sy=585;
    static constexpr int strike=3809;
    V point=O;
    static float sqr(P v){return simd_dot(v,v);}
    static float area(P a,P b){return a.x*b.y-a.y*b.x;}
    // Half-space clipping with outward normal n passing through the midpoint m.
    static Loop clip(const Loop& path,P m,P n){
        Loop result;
        if(path.empty())return result;
        P a=path.back();
        float h=simd_dot(a-m,n);
        for(P b:path){
            float k=simd_dot(b-m,n);
            if((h<0)!=(k<0))result.push_back(a+(b-a)*(h/(h-k)));
            if(k<0)result.push_back(b);
            a=b;h=k;
        }
        return result;
    }
    // The wing has narrow barbs. Closing a cell across a barb makes the rim
    // a single unbroken edge instead of a self-intersecting side wall.
    static Loop hull(Loop path){
        if(path.size()<3)return {};
        std::sort(path.begin(),path.end(),[](P a,P b){return a.x==b.x?a.y<b.y:a.x<b.x;});
        Loop out;
        for(int side=0;side<2;side++){
            size_t start=out.size();
            for(P p:path){
                while(out.size()>=start+2&&area(out.back()-out[out.size()-2],p-out.back())<.001f)
                    out.pop_back();
                out.push_back(p);
            }
            out.pop_back();
            std::reverse(path.begin(),path.end());
        }
        return out;
    }
    void carve(){
        Loop outline={P{-98,-60},P{165,-60},P{201,-2},P{222,37},P{232,85},P{253,138},P{290,193},
            P{317,214},P{303,199},P{345,212},P{322,195},P{358,208},P{329,170},P{325,147},
            P{354,181},P{390,189},P{365,145},P{362,120},P{388,160},P{404,166},P{396,133},
            P{404,111},P{418,168},P{431,208},P{448,219},P{469,218},P{475,201},P{488,216},
            P{508,215},P{522,226},P{532,218},P{542,230},P{555,229},P{574,244},P{584,230},
            P{598,247},P{608,255},P{666,257},P{722,267},
            P{766,278},P{790,298},P{751,293},P{694,300},P{627,304},P{602,312},P{590,332},P{569,334},P{552,343},P{535,341},
            P{521,356},P{499,367},P{480,356},P{476,371},P{458,365},P{437,401},P{390,428},
            P{405,412},P{350,445},P{361,430},P{304,449},P{313,435},P{247,461},P{263,440},
            P{218,449},P{224,440},P{132,455},P{79,489},P{-94,613},P{-99,256},P{12,307},
            P{117,324},P{174,303},P{134,306},P{153,287},P{92,298},P{109,277},P{57,283},
            P{89,255},P{21,258},P{47,233},P{-98,239}};
        Loop seeds;
        for(int j=-3;j<16;j++)for(int i=-3;i<18;i++){
            int s=8307+(j*29+i)*89;
            float a=(i+.51f*sn(s)+.17f*(j&1))*37.f;
            float b=(j+.53f*sn(s+1))*43.f;
            // Branching faults follow the wing sweep. Secondary nuclei
            // split the high-stress bands irregularly along their length.
            if(rnd(s+16)<.47f)seeds.push_back(P{a+13.f+12.f*sn(s+4),b+6.f-16.f*sn(s+5)});
            if(rnd(s+18)<.11f)continue;
            seeds.push_back(P{a,b});
            // Smaller fragments close to the tip. These reach failure first.
            if(a>368 && a<600 && b>182 && b<372)
                seeds.push_back(P{a+9.f+4.f*sn(s+2),b+18.f});
        }
        // Thin slivers where the two halves of the beak meet.
        for(int i=0;i<8;i++){
            float x=613.f+22.61f*i;
            for(int side:{-1,1})seeds.push_back(P{x+5.f*sn(i*97+side),286.f+side*(9.3f-.99f*i)});
        }
        int seed=621;
        for(P p:seeds){
            Loop path=outline;
            for(P q:seeds){
                if(path.empty())break;
                if(sqr(p-q)>.01f && sqr(p-q)<121.f*121.f)path=clip(path,.5f*(p+q),q-p);
            }
            path=hull(path);
            if(path.size()<3)continue;
            P c={0,0};
            for(P q:path)c+=q;
            c/=float(path.size());
            float surface=0;
            for(size_t i=0;i<path.size();++i)surface+=area(path[i]-c,path[(i+1)%path.size()]-c);
            if(surface<3.f)continue;
            cells.push_back({std::move(path),c,.048f+.078f*rnd(seed+15),seed});
            seed+=97;
        }
        if(cells.size()<120||cells.size()>500)throw std::runtime_error("Invalid mantle mesh");
        // Support point of the actual beak, including the back of the bevel.
        for(auto &c:cells)for(auto p:c.border){
            V ray=mount(p);
            V q=ray*(1.f+c.thickness/ray.z);
            if(q.x>point.x)point=q;
        }
    }
    static P filmPoint(P p){return P{p.x*.761f+9.f,p.y};}
    static V mount(P p){
        float chest=expf(-sq((p.x-317)/198.f)-sq((p.y-292)/99.f));
        float sweep=(p.y-218.f)/392.f;
        float z=3.97f-.462f*chest+.49f*sweep-.33f*sq(sweep);
        // Bring the hooked tip into the hinge of the jaw. Its outer
        // edge is raised above the rounded breast and the wing plane.
        z-=.172f*ease(537.f,708.f,p.x);
        p=filmPoint(p);
        return V{(p.x-.5f*sx)/sy,(p.y-.5f*sy)/sy,1.f}*z;
    }
    static Q project(V v,Q lens,float aspect,bool back){
        float dx=v.x+(0.5f-lens.x)*(sx/sy)*v.z;
        float dy=v.y+(0.5f-lens.y)*v.z;
        float c=cos(lens.w),s=sin(lens.w);
        return Q{2*(c*dx+s*dy)/(aspect*lens.z),2*(s*dx-c*dy)/lens.z,
                 back?.9999f*v.z:v.z-.4f,v.z};
    }
    // The same eased local clock drives the clinker, its pressure wave,
    // and detached wing cells. Real time is measured in seconds.
    static float elapsed(float frame){
        if(frame<strike)return frame-strike;
        static constexpr float keys[]={0,.873f,1.893f,2.57f,3.981f,5.031f,6.182f,
                                       7.017f,7.131f,7.567f,8.136f,8.577f,9.091f};
        if(frame<3822)return keys[int(frame)-strike];
        float step=frame-3822.f;
        float cadence=.044f*step+.956f*(floorf(step/5.f)*5.f+min(2.f,fmodf(step,5.f))*2.5f);
        return 9.846f+.756f*cadence;
    }
    static float advance(float frame){
        float t=elapsed(frame)/60.f;
        if(t<0)return 5.291f*t;
        return .603f*(1.f-expf(-t*18.24f))+.143f*t;
    }
    void emit(const Cell& cell,float frame,Q lens,float aspect,bool back){
        int s=cell.seed;
        P centre=cell.centre;
        V pivot=mount(centre);
        float radius=simd_length((centre-P{603,288})*P{.89f,1.09f})/sy;
        float distance=radius+.042f*sn(s+12);
        float front=.17f+.329f*ease(3755.f,3815.f,frame);
        float heat=ease(.131f,-.096f,distance-front-.113f*sn(s+43));
        heat=max(heat,.889f*ease(563.f,643.f,centre.x));
        heat*=.971f+.216f*sn(s+3);
        float stress=ease(.086f,-.114f,distance-.072f-.014f*min(55.f,frame-3754));
        float clock=elapsed(frame);
        float lag=.579f+5.27f*radius+.871f*sn(s+8)-2.997f*ease(567.f,791.f,centre.x);
        float age=max(0.f,clock-max(0.f,lag))/60.f;
        float t=.0006f*age+.924f*(1.f-expf(-20.7f*age))/20.7f;
        float power=(4.7f+9.4f*rnd(s+19))*(1.02f-.4f*radius);
        V facing=norm(V{-.56f+.81f*sn(s+26),.57f*sn(s+11)+.0022f*(centre.y-283),
                        -.67f+.77f*sn(s+14)});
        V velocity=facing*power;
        float drag=1.04f+2.f*rnd(s+43);
        V grav=Y*(9.81f/drag);
        V travel=(velocity-grav)*((1.f-expf(-drag*t))/drag)+grav*t;
        float spin=(10.2f+29.6f*rnd(s+16))*t;
        V axis=norm(randomVec(s+6));
        float bevel=.018f+.051f*rnd(s+20);
        float thickness=cell.thickness;
        auto rigid=[&](P p,float dz){
            V ray=mount(p);
            V pos=ray*(1.f+dz/ray.z);
            if(back)return pos;
            return pivot+turn(pos-pivot,axis,spin)+travel;
        };
        if(!back&&frame>strike){
            // Non-penetration on the leading knuckle plane. Apply the
            // entire separating translation to the rigid cell, never
            // project individual vertices onto the moving surface.
            float first=point.x-advance(frame);
            float front=max(rigid(centre,-bevel).x,rigid(centre,thickness*.93f).x);
            for(P p:cell.border)front=max(front,max(rigid(p,0).x,rigid(p,thickness).x));
            float hit=max(0.f,front-first);
            travel.x-=hit*(1.079f+.491f*rnd(s+101));
        }
        V core=rigid(centre,-bevel);
        V reverse=rigid(centre,thickness*.93f);
        Q pulse={heat,t,stress,frame};
        auto face=[&](V a,P ua,float da,V b,P ub,float db,V c,P uc,float dc,float side){
            V n=norm(cross(b-a,c-a));
            if(n.z>0)n=-n;
            Q facet=vec(n,rnd(s+24));
            auto add=[&](V pos,P uv,float h){
                uv=filmPoint(uv);
                Q uvh={uv.x/sx,uv.y/sy,h,back?-1.f:side};
                mesh.push_back({project(pos,lens,aspect,back),uvh,facet,pulse});
            };
            add(a,ua,da);add(b,ub,db);add(c,uc,dc);
        };
        P a=cell.border.back();
        for(P b:cell.border){
            V A=rigid(a,0.f),B=rigid(b,0.f);
            float h=fabsf(area(a-centre,b-centre))/max(.01f,simd_length(b-a));
            face(A,a,0,B,b,0,core,centre,h,0);
            if(!back){
                // Extrude behind the curved outside surface. The thickness
                // stays constant while the cell tumbles away from the wing.
                V C=rigid(a,thickness),D=rigid(b,thickness);
                face(D,b,0,C,a,0,reverse,centre,h,2);
                face(A,a,0,C,a,9,D,b,9,1);
                face(D,b,9,B,b,0,A,a,0,1);
            }
            a=b;
        }
    }
    void build(int frame,Q lens,float aspect){
        mesh.clear();
        if(frame<3754||frame>=3848)return;
        if(cells.empty())carve();
        for(const auto& cell:cells)emit(cell,frame,lens,aspect,true);
        for(const auto& cell:cells)emit(cell,frame,lens,aspect,false);
    }
};
