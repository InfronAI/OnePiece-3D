#pragma once
#include "flight.hpp"

// Guard's punch. The knuckles, ice and nails all use the same local
// coordinates in metres. Z follows the metacarpals, Y is the dorsum,
// X points towards the thumb. Only the wrist turns relative to the cuff.
struct Encase {
    static constexpr int first=2281,face=2338,stop=2344;
    enum Kind {CLOAK=141,GLOVE,HAND,GLAZE,SHARD,PACK};
    static constexpr float width=.0271f;
    struct Key {
        float f,x,y,span,spin,roll,tilt;
    };
    static float exposure(int f){
        // Two exposures into each hold. Accelerate out of the final
        // stepped pose into the continuous whip across the eyes.
        static constexpr float keys[][2]={
            {2281,2281.401f},{2282,2282.26f},{2286,2282.268f},
            {2287,2285.387f},{2288,2288.051f},{2290,2288.094f},
            {2291,2291.661f},{2292,2293.813f},{2296,2293.821f},
            {2297,2296.82f},{2298,2298.88f},{2300,2298.931f},
            {2301,2301.966f},{2302,2303.816f},{2306,2303.83f},
            {2307,2308.684f},{2308,2309.806f},{2310,2309.891f},
            {2311,2313.714f},{2312,2314.687f},{2316,2314.695f},
            {2317,2318.612f},{2318,2320.332f},{2320,2320.416f},
            {2321,2324.144f},{2322,2325.571f},{2326,2325.712f},
            {2327,2328.85f},{2328,2329.938f},{2330,2330.049f},
            {2331,2330.891f},{2332,2332.f},{2333,2332.483f},{2334,2332.819f},
            {2335,2333.641f},{2336,2335.138f},{2337,2337.373f},{2344,2344}};
        for(size_t i=1;i<sizeof(keys)/sizeof(*keys);i++){
            auto a=keys[i-1],b=keys[i];
            if(f<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],f));
        }
        return float(f);
    }
    static Key mark(float f){
        // Angles here are intrinsic. The shoulder and elbow counterturn
        // while the palm pitches down and rolls into a horizontal punch.
        static constexpr Key path[]={
            {2281,.45f,.619f,.207f, .473f,.353f,-.473f},
            {2282.26f,.464f,.641f,.201f,.484f,.411f,-.446f},
            {2288,.353f,.553f,.203f,.351f,.516f,-.443f},
            {2294.13f,.373f,.539f,.202f,.339f,.487f,-.467f},
            {2299,.377f,.532f,.203f,.379f,.451f,-.461f},
            {2304.42f,.389f,.523f,.198f,.446f,.404f,-.442f},
            {2309.83f,.404f,.512f,.195f,.53f,.353f,-.439f},
            {2314.55f,.412f,.51f,.187f,.672f,.292f,-.424f},
            {2320.13f,.41f,.504f,.173f,.591f,.28f,-.367f},
            {2325.33f,.391f,.511f,.155f,.563f,.287f,-.263f},
            {2330.02f,.364f,.514f,.141f,.496f,.294f,-.221f},
            {2331,.357f,.516f,.144f,.473f,.297f,-.217f},
            {2332,.333f,.528f,.161f,.432f,.32f,-.332f},
            {2335,.283f,.537f,.171f,.354f,.341f,-.384f},
            {2337,.248f,.481f,.216f,.177f,.287f,-.451f},
            {2338,.209f,.454f,.248f,-.134f,.312f,-.438f},
            {2339,.139f,.373f,.266f,-.181f,.301f,-.416f},
            {2341,.014f,.327f,.279f,-.212f,.211f,-.351f},
            {2342,-.143f,.293f,.307f,-.22f,.181f,-.284f},
            {2343,-.227f,.278f,.321f,-.219f,.167f,-.264f},
            {2344,-.241f,.259f,.339f,-.218f,.172f,-.207f}};
        for(size_t i=1;i<sizeof(path)/sizeof(*path);i++){
            auto a=path[i-1],b=path[i];
            if(f<=b.f){
                float t=ramp(a.f,b.f,f);
                return {f,mix(a.x,b.x,t),mix(a.y,b.y,t),mix(a.span,b.span,t),
                        mix(a.spin,b.spin,t),mix(a.roll,b.roll,t),mix(a.tilt,b.tilt,t)};
            }
        }
        return path[sizeof(path)/sizeof(*path)-1];
    }
    struct Bone {
        V a,b;
        float r;
    };
    struct Digit {
        V p[4];float r;
        Bone part(int j) const {return {p[j],p[j+1],r*(1.f-.074f*j)};}
    };
    static Digit knuckle(int i){
        // The little finger closes further into the palm than the index.
        constexpr float lengths[][3]={
            {.0344f,.0208f,.0163f},{.0417f,.0254f,.0173f},
            {.0447f,.0278f,.0183f},{.0421f,.0256f,.0176f}};
        float x=width*(i-1.5f)*.971f,u=sq(i-2.f);
        V a={x,.016f-.0007f*u,.003f-.0037f*u};
        auto segment=[&](int j,float angle){
            return norm(V{-1.26f*x,-cos(angle),-sin(angle)})*lengths[i][j];
        };
        V b=a+segment(0,-.231f+.028f*(3-i));
        V c=b+segment(1,1.349f+.039f*(3-i));
        V d=c+segment(2,2.791f+.079f*(3-i));
        return {{a,b,c,d},i==0?.0138f:.01512f};
    }
    static Digit thumb(){
        return {{{.026f,-.011f,-.065f},{.0464f,-.0262f,-.0331f},
                 {.0471f,-.0337f,.0099f},{.0131f,-.0321f,.0217f}},.0177f};
    }
    static V wrist(){return V{0,0,-.102f};}
    static V skin(){return admiralCast()?rgb(0xc89a78):rgb(0xf5b896);}
    static void phalanx(Scene &s,Bone bone,V dorsal,int j,bool thumbSide){
        V a=bone.a,b=bone.b,d=norm(b-a);
        V side=Scene::sideOf(d,dorsal),up=cross(side,d);
        float r=bone.r;
        V c=skin()*(1.f-.029f*j);
        s.loom(a,b,up,{{-.13f,r,r},{.239f,r*.98f,r*.916f},{.535f,r*.89f,r*.894f},
                        {.867f,r*.979f,r*.961f},{1.056f,r*.94f,r*.93f}},c,SKIN,21);
        s.oval(a,V{1.036f,1.013f,1.071f}*r,c,SKIN,d,side,up,20,12);
        V arc=a+up*r*1.044f;
        for(int i=0;i<2;i++){
            V p=arc+d*(r*i*.213f);
            float wide=r*(i?.439f:.771f);
            s.brush(p-side*wide-up*.0029f,p+d*.0034f+up*.0005f,p+side*wide-up*.003f,
                    i?.00031f:.00054f,rgb(0x944749),PEN,11,1);
        }
        if(j<2)return;
        s.oval(b,V{.839f,.952f,.931f}*r,c,SKIN,d,side,up,20,12);
        V nail=b-d*(r*.224f)+up*(r*.894f);
        float w=r*(thumbSide?.694f:.619f);
        s.oval(nail,{.843f*r,w,.127f*r},rgb(0xc27569),SKIN,d,side,up,21,8);
        s.oval(nail+up*(r*.046f),{.784f*r,w*.95f,.123f*r},rgb(0xffd6ba),SKIN,d,side,up,20,8);
        s.brush(nail+d*(.36f*r)-side*w*.776f,nail+d*(.939f*r)+up*r*.231f,
                nail+d*(.432f*r)+side*w*.76f,.00077f,rgb(0xffecde),EYE,9,.713f);
    }
    static V back(float t,float a){
        float x=cos(a),y=sin(a);
        float q=1.5f+x*1.977f;
        float ridge=.5f+.5f*cos(tau*q);
        float breadth=.0351f+.0184f*smooth(t)+.0037f*sin(t*kPi);
        float slope=powf(fabsf(y),.591f);
        float z=mix(-.122f,-.00371f*sq(q-2.f)-.0006f,t);
        float height=.0237f+.0034f*sin(kPi*t)+(.00271f*ridge-.0009f*sq(q-2.f))*t;
        float top=slope*(y<0?-.0194f:height)+.0056f*t;
        return V{breadth*x,top,z};
    }
    static void palm(Scene& s){
        Scene::Point old[85]{};
        for(int i=0;i<=19;i++){
            float t=i/19.f;
            Scene::Point prev={},left={};
            for(int j=0;j<=84;j++){
                float a=tau*(j%84)/84;
                V p=back(t,a);
                V tangent=back(t,a+.004f)-back(t,a-.004f);
                V along=back(t+.001f,a)-back(t-.001f,a);
                Scene::Point now={p,norm(cross(norm(tangent),norm(along)))},below=old[j];
                if(i&&j)s.patch(left,now,below,prev,skin(),SKIN);
                old[j]=now;left=now;prev=below;
            }
        }
        s.oval(V{.021f,-.008f,-.056f},V{.031f,.024f,.045f},skin(),SKIN,X,Y,Z,24,16);
        s.oval(V{-.0167f,-.006f,-.047f},V{.032f,.016f,.04f},skin(),SKIN,X,Y,Z,22,13);
        s.oval(V{.002f,.006f,-.013f},V{.048f,.0195f,.0185f},skin(),SKIN,X,Y,Z,23,14);
        for(int i=0;i<4;i++){
            auto k=knuckle(i);
            auto a=k.p[0];
            V start=wrist()+V{a.x*.589f,.0228f,0};
            V stop=a+Y*.0141f;
            s.brush(start,stop+Y*.0071f-Z*.0273f,stop,.00057f,rgb(0xa35c54),PEN,18,1);
            s.brush(start-X*.0041f,stop+Y*.0073f-Z*.0273f-X*.0035f,
                    stop-X*.0021f,.00147f,rgb(0xffd7b9),EYE,18,.947f);
            s.oval(a-Y*.001f-Z*.016f,V{.0146f,.0143f,.0241f},skin(),SKIN,X,Y,Z,17,11);
            for(int j=0;j<3;j++)phalanx(s,k.part(j),j==0?Z:j==1?-Y:-Z,j,false);
        }
        auto b=thumb();
        for(int j=0;j<3;j++)phalanx(s,b.part(j),j==0?X:j==1?X-Y*.71f:Z-Y*.451f,j,true);
    }
    // One closed volume surrounds the skin. At the freeze line the
    // advancing crystal surface is cut by a second scalar field. The
    // two sides meet on the same lattice, including between the fingers.
    struct Frost {
        static constexpr int nx=41,ny=39,nz=51;
        static constexpr float h=.0047f;
        struct Sample {float shape,arrival;};
        std::vector<Sample> lattice;
        static int index(int x,int y,int z){return (z*ny+y)*nx+x;}
        static V position(int x,int y,int z){
            return V{float(x-20),float(y-21),float(z-35)}*h;
        }
        static float soften(float a,float b,float blend){
            float d=max(0.f,blend-fabsf(a-b));
            return min(a,b)-.25f*d*d/blend;
        }
        static float capsule(V p,V a,V b,float start,float end){
            V v=b-a;
            float t=sat(dot(p-a,v)/dot(v,v));
            return len(p-a-t*v)-mix(start,end,t);
        }
        static float oval(V p,V center,V size){
            V q=(p-center)/size;
            return (len(q)-1.f)*min(size.x,min(size.y,size.z));
        }
        static float glove(V p){
            // Keep the fingers round at the corners of the distal joints,
            // with shallow valleys running up to the metacarpal heads.
            float s=oval(p,V{0,0,-.048f},V{.0681f,.044f,.072f});
            s=soften(s,oval(p,wrist()+Z*.008f,V{.049f,.039f,.043f}),.013f);
            s=soften(s,oval(p,V{0,-.023f,-.026f},V{.059f,.027f,.047f}),.0077f);
            for(int i=0;i<4;i++){
                auto k=knuckle(i);
                V a=k.p[0],b=k.p[1],c=k.p[2];
                float joint=i==0?.0203f:.0227f;
                V base=wrist()+V{.72f*a.x,.018f,.013f};
                float pad=capsule(p,a+V{0,.002f,.0041f},b+Z*.007f,joint+.001f,joint-.001f);
                pad=soften(pad,capsule(p,b,c,joint,.0213f),.0054f);
                pad=soften(pad,capsule(p,base,a+Y*.006f,.021f,joint+.001f),.008f);
                // Raised, individual ridges on the folded proximal digits.
                auto mid=mix(a,b,.453f)+Z*.0093f;
                pad=soften(pad,oval(p,mid,{.0171f,.028f,joint+.0005f}),.0051f);
                s=soften(s,pad,.0037f);
            }
            auto q=thumb();
            float thenar=capsule(p,q.p[0],q.p[1],.032f,.027f);
            thenar=soften(thenar,capsule(p,q.p[1],q.p[2],.0261f,.0231f),.007f);
            thenar=soften(thenar,capsule(p,q.p[2],q.p[3]+Z*.0034f,.0236f,.0223f),.004f);
            s=soften(s,thenar,.0041f);
            // Score four valleys into the ice between the proximal bones.
            // The back of the sheet stays continuous underneath the cuts.
            float u=(p.x+.052f*p.y*p.x/.038f)/(.971f*width);
            float groove=cos(tau*u);
            float fore=ease(-.008f,.026f,p.z)*ease(-.039f,-.024f,p.y);
            float across=1.f-ease(.049f,.062f,abs(p.x));
            s+=fore*across*(.0067f*sq(.5f+.5f*groove)-.0037f);
            float fold=-.0357f+.113f*p.x;
            float seam=expf(-sq((p.y-fold)*192.f))*ease(-.011f,.016f,p.x);
            return s+.0058f*seam*ease(.002f,.029f,p.z);
        }
        Frost():lattice(nx*ny*nz){
            for(int z=0;z<nz;z++)for(int y=0;y<ny;y++)for(int x=0;x<nx;x++){
                int i=index(x,y,z);
                V p=position(x,y,z);
                float wave=sin(147.f*p.x+111.f*p.y+67.f*p.z);
                float wave2=sin(-98.f*p.x+71.f*p.y+137.f*p.z);
                float flake=sn(i+8437);
                float grow=.051f+.664f*(p.y+.06f)/.118f+.31f*(.039f-p.z)/.166f-1.074f*p.x;
                grow+=.052f*wave+.031f*wave2+.021f*flake;
                float ridge=.000564f*flake+.00127f*wave+.0011f*wave2;
                lattice[i]={glove(p)+ridge,grow};
            }
        }
        static float distance(Sample a,float ice){
            float d=a.shape+.0037f*(1.f-ice);
            float freeze=(a.arrival-ice)*.115f;
            return -soften(-d,-freeze,.0031f);
        }
        void draw(Scene& s,float g)const{
            constexpr int step[]={1,nx,nx*ny};
            std::vector<float> depth(lattice.size());
            for(size_t i=0;i<depth.size();i++)depth[i]=distance(lattice[i],g);
            auto gradient=[&](int a){
                V n=O;
                for(int j=0;j<3;j++)n[j]=depth[a+step[j]]-depth[a-step[j]];
                return n;
            };
            // Use the same diagonal on either side of every cell wall.
            // A saddle near the thumb must not weld two unrelated edges.
            constexpr int tetra[6][4]={{0,1,3,7},{0,3,2,7},{0,2,6,7},
                                        {0,6,4,7},{0,4,5,7},{0,5,1,7}};
            for(int z=1;z<nz-2;z++)for(int y=1;y<ny-2;y++)for(int x=1;x<nx-2;x++){
                int i=index(x,y,z);
                int corner[]={i,i+1,i+nx,i+nx+1,i+nx*ny,i+nx*ny+1,i+nx*ny+nx,i+nx*ny+nx+1};
                unsigned bits=0;
                for(int j=0;j<8;j++)if(depth[corner[j]]<0)bits|=1u<<j;
                if(bits==0||bits==255)continue;
                V p[8],n[8];
                for(int j=0;j<8;j++){
                    p[j]=position(x+(j&1),y+((j>>1)&1),z+((j>>2)&1));
                    n[j]=gradient(corner[j]);
                }
                auto section=[&](int a,int b){
                    // Sort endpoints so both cells compute an identical
                    // position on their shared edge, down to the last bit.
                    if(a>b)std::swap(a,b);
                    float l=depth[corner[a]],r=depth[corner[b]];
                    float t=std::clamp(l/(l-r),.001f,.999f);
                    return Scene::Point{mix(p[a],p[b],t),norm(mix(n[a],n[b],t))};
                };
                for(auto& cell:tetra){
                    int inside[4],outside[4],m=0,k=0;
                    for(int a:cell){
                        if(bits&(1u<<a))inside[m++]=a;
                        else outside[k++]=a;
                    }
                    if(!m||!k)continue;
                    V out=p[outside[0]]-p[inside[0]];
                    auto tri=[&](Scene::Point a,Scene::Point b,Scene::Point c){
                        V face=norm(cross(1000.f*(b.p-a.p),1000.f*(c.p-a.p)));
                        if(dot(face,out)<0){std::swap(b,c);face=-face;}
                        for(auto& q:{a,b,c}){
                            V normal=norm(.647f*q.n+.353f*face);
                            s.vertices.push_back({q.p,normal,vec(rgb(white),ICE)});
                        }
                    };
                    if(m==2){
                        auto a=section(inside[0],outside[0]),b=section(inside[0],outside[1]);
                        auto c=section(inside[1],outside[1]),d=section(inside[1],outside[0]);
                        if(len(c.p-a.p)<len(d.p-b.p)){tri(a,b,c);tri(a,c,d);}
                        else{tri(a,b,d);tri(b,c,d);}
                    }else{
                        int start=m==1?inside[0]:outside[0];
                        auto end=m==1?outside:inside;
                        tri(section(start,end[0]),section(start,end[1]),section(start,end[2]));
                    }
                }
            }
        }
    };
    static float growth(float f){
        constexpr float keys[][2]={{2281,.051f},{2282.26f,.061f},{2285.387f,.166f},
            {2288,.238f},{2291.86f,.298f},{2294.13f,.337f},{2297.264f,.526f},
            {2299.04f,.633f},{2302.155f,.922f},{2304.417f,1.217f}};
        for(size_t i=1;i<sizeof(keys)/sizeof(*keys);i++){
            auto a=keys[i-1],b=keys[i];
            if(f<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],f));
        }
        return 1.217f;
    }
    static void glaze(Scene& s,float f){
        static const Frost surface;
        surface.draw(s,growth(f));
    }
    struct Arm {
        V x,y,z,hand,joint,elbow,shoulder;
        V vec3(V p)const{return x*p.x+y*p.y+z*p.z;}
        V place(V p)const{return hand+vec3(p*V{1.123f,1,1});}
        V unplace(V p)const{return local(p-hand)/V{1.123f,1,1};}
        V local(V p)const{return V{dot(p,x),dot(p,y),dot(p,z)};}
        Arm(Key k,float aspect){
            z=norm(V{sin(k.spin)*cos(k.tilt),sin(k.tilt),cos(k.spin)*cos(k.tilt)});
            x=turn(norm(cross(Y,z)),z,k.roll);y=cross(z,x);
            hand=V{(k.x-.5f)*aspect,.5f-k.y,0}*k.span;
            joint=place(wrist());
            float cock=.21f*ease(2281,2291,k.f)+.79f*ease(2283,2321,k.f),turn=ease(2297,2331,k.f);
            float settle=ease(2331,2339,k.f);
            V axis=norm(V{.317f-.27f*cock+.137f*turn-.181f*settle,-.374f+.193f*cock+.119f*turn-.128f*settle,.951f+.11f*turn});
            elbow=joint-Scene::forearm*axis;
            V upper=norm(V{-.873f+.224f*turn-.247f*settle,
                           -.148f+.037f*cock+.05f*turn+.041f*settle,.267f+.198f*turn});
            shoulder=elbow-Scene::upperArm*upper;
        }
    };
    // Registration with the shoulder on Art10a exposure 88. Project
    // the elbow joint through the sleeve and solve the ray/sphere
    // intersection at one forearm's length from the moving wrist.
    static Q portrait(int frame){
        static constexpr Q gaze[]={
            {.702f,.344f,.533f,1.62f},{.651f,.356f,.513f,4.27f},
            {.617f,.397f,.495f,.21f},{.563f,.434f,.45f,3.87f},
            {.483f,.488f,.427f,.093f},{.469f,.478f,.432f,2.81f}};
        int key=std::clamp(frame-face,0,stop-face-1);
        return gaze[key];
    }
    static V seat(int frame,float aspect,Key k,V eye,V joint){
        Q g=portrait(frame);
        float x=(.188f-(1.f-g.x))/g.z,y=(.383f-g.y)/g.z;
        V ray=norm(V{x*aspect*k.span,-y*k.span,-eye.z});
        V q=joint-eye;
        float d=dot(q,ray);
        float half=std::sqrt(max(0.f,sq(Scene::forearm)-dot(q,q)+d*d));
        return eye+ray*(d+half);
    }
    static void berg(Scene& s,float f){
        float move=ease(2281,2316,f),fall=ease(2296,2321,f);
        V shift={.173f*move,-.426f*fall-.061f*move,.022f*fall};
        V ridge=shift+V{-.439f,.232f,-1.126f};
        V slope={-.479f,.891f,.083f};
        for(int i=0;i<7;i++){
            int k=41+317*i;
            V top=ridge+V{.131f*i,-.103f*i-.043f*rnd(k+6),-.143f*rnd(k+1)};
            V height=slope*(1.173f-.084f*i);
            s.crag(top-height,height,X,Z,.246f+.071f*sn(k+4),.243f,false,k);
        }
        for(int j=0;j<13;j++){
            int k=j*195+317;
            V top=ridge+V{-.137f+.718f*rnd(k),-.281f-.423f*rnd(k+3),.181f+.189f*rnd(k+4)};
            V h=slope*(.814f-.196f*rnd(k+16));
            s.crag(top-h,h,X,Z,.164f+.074f*sn(k+5),.132f,false,k+1);
        }
    }
    static void jacket(Scene& s,const Arm& pose,float f){
        Scene::Dye d(false);
        V elbow=pose.elbow,shoulder=pose.shoulder;
        V face=norm(V{-.444f-.347f*ease(2298,2334,f),-.047f,.839f});
        V side=norm(cross(face,Y)),up=norm(cross(side,face));
        V collar=shoulder-side*.199f+Y*.083f-face*.074f;
        V head=collar+Y*.164f+face*.073f;
        V hip=collar-Y*.579f-face*.174f;
        // Close insert of the double-breasted coat. Sew the piping to
        // the loft itself so the folds cannot intersect a flat lapel.
        auto breast=[&](float t,float a){
            float chest=ease(.256f,.663f,t)*(1.f-ease(.834f,1.131f,t));
            float ripple=.0091f*sin(11.f*a+3.3f*t)+.0057f*cos(18.f*a-5.f*t);
            float breadth=.156f+.102f*chest+.027f*sq(1-t)+ripple;
            float depth=.129f+.037f*chest+ripple*.611f;
            V p=mix(hip,collar,t)+side*(breadth*sin(a))+face*(depth*cos(a));
            return p+face*(.018f*ease(.28f,.812f,t)*cos(2*a));
        };
        constexpr int cuts=84,rows=39;
        for(int j=0;j<rows;j++){
            float t=float(j)/rows,u=float(j+1)/rows;
            for(int i=0;i<cuts;i++){
                float seam=tau*(float(i)/cuts-.5f)+.071f;
                float a=seam+.594f-1.29f*(.79f-t),b=a+tau/cuts;
                float skew=1.29f*(u-t);
                bool pale=seam>-.43f&&seam<.054f;
                V fabric;
                if(admiralCast()){
                    fabric=pale?d.inner:d.cloth;
                    if(t<.246f)fabric=d.cloth;
                }else{
                    fabric=pale?d.lining:d.cloth;
                    if(seam>.054f&&seam<.126f)fabric=d.band;
                    if(t<.246f)fabric=t<.199f||t>.232f?d.boot:d.trim;
                }
                s.quad(breast(t,a),breast(u,a+skew),breast(u,b+skew),breast(t,b),fabric,FABRIC);
            }
        }
        for(int j=0;j<3;j++){
            float t=.738f-.177f*j,a=.069f+.21f*j;
            V p=breast(t,a);
            V n=norm(face*cos(a)+side*sin(a)),u=norm(cross(n,Y)),v=cross(u,n);
            s.oval(p+n*.003f,{.016f,.016f,.0057f},d.boot,HIDE,u,v,n,13,6);
            s.gem(p+n*.009f,{.0111f,.0111f,.0047f},d.trim,IRON,8,4,u,v,n);
        }
        s.neckwear(collar,Y,face,side,d,1.f);
        s.portrait(head,face,up,d,.784f,.141f);
        V axis=norm(elbow-shoulder);
        V across=Scene::sideOf(axis,Z);
        V front=cross(across,axis);
        s.oval(shoulder,{.131f,.113f,.124f},d.cloth,FABRIC,X,Y,Z,21,12);
        s.loom(shoulder,elbow,front,{{-.187f,.081f,.071f},{.05f,.127f,.119f},
             {.214f,.111f,.114f},{.43f,.1f,.103f},{.673f,.082f,.096f},{.787f,.09f,.107f},
             {.846f,.076f,.094f},{.919f,.091f,.099f},{1.044f,.062f,.066f}},
             d.cloth,FABRIC,32,.091f,.41f);
        if(admiralCast()){
            // Golden Admiral epaulette on Kuzan's close-up shoulder.
            s.oval(shoulder+Y*.082f,V{.095f,.038f,.078f},d.trim,IRON,X,Y,Z,18,10);
        }else{
            V edge=mix(shoulder,elbow,.277f);
            s.loom(edge,edge+axis*.044f,front,{{0,.123f,.121f},{.181f,.124f,.123f},
                   {.975f,.114f,.119f},{1,.108f,.099f}},d.band,FABRIC,25,.044f,.111f);
            s.loom(edge,edge+axis*.0063f,front,{{0,.124f,.123f},{1,.125f,.124f}},
                   d.trim,IRON,27,.033f);
        }
        for(int i=0;i<17;i++){
            float a=i*.745f,b=a+.365f*sn(i+3);
            V p=mix(shoulder,elbow,.93f-.081f*rnd(i+3))+turn(front,axis,a)*.094f;
            V z=mix(shoulder,elbow,.63f-.14f*rnd(i+27))+turn(front,axis,b)*.106f;
            s.brush(p,mix(p,z,.31f)+turn(front,axis,a)*.0117f,z,.0017f,
                i%3?rgb(0x345377):rgb(0xe7ecff),PEN,12,1.f);
        }
    }
    static void cuff(Scene& s,const Arm& pose){
        V e=pose.elbow,w=pose.joint;
        V axis=norm(w-e);
        V l=norm(cross(axis,Y)),up=cross(l,axis);
        V sleeveUnder=admiralCast()?rgb(0xdce5f2):rgb(0x11243d);
        V sleeveOver=admiralCast()?rgb(0xedf2f9):rgb(0xa5bcd8);
        s.loom(e,w,up,{{-.146f,.066f,.063f},{.007f,.093f,.081f},
                {.28f,.077f,.073f},{.66f,.059f,.057f},{.919f,.038f,.0331f},
                {1.021f,.0347f,.0297f}},sleeveUnder,admiralCast()?FABRIC:HIDE,23,.046f,.376f);
        s.loom(e,w,up,{{-.202f,.053f,.047f},{-.133f,.091f,.083f},
                {-.009f,.119f,.099f},{.076f,.101f,.101f},{.201f,.114f,.113f},
                {.289f,.091f,.087f},{.367f,.092f,.085f}},sleeveOver,FABRIC,27,.107f,.477f);
        for(int i=0;i<7;i++){
            float t=.312f+i*.087f;
            V a=mix(e,w,t);
            float r=.0769f-.0053f*i;
            auto color=i==2?0x164468:i%2?0x152740:0x20375b;
            s.loom(a,a+axis*.043f,up,{{-.02f,r,r*.946f},{.124f,1.017f*r,.981f*r},
                  {.816f,.934f*r,.881f*r},{1,.926f*r,.843f*r}},rgb(color),HIDE,27,.042f,.076f);
            s.loom(a,a+axis*.0031f,up,{{0,r*1.006f,.951f*r},{1,r*1.017f,.971f*r}},
                   rgb(0x0b142a),PEN,23,.035f,.03f);
        }
        s.loom(w-axis*.043f,w,up,{{0,.048f,.043f},{.129f,.0524f,.047f},{.746f,.0471f,.038f},
                {1,.041f,.033f}},rgb(0x233753),HIDE,32);
        for(float shift:{.91f,.96f}){
            V p=mix(e,w,shift);
            float r=shift>.93f?.0481f:.0523f;
            s.loom(p,p+axis*.0047f,up,{{0,r,.911f*r},{.26f,r+.001f,.933f*r},{1,r,.913f*r}},
                   rgb(0x6cebff),IRON,31);
        }
        s.oval(w,V{.037f,.029f,.021f},skin(),SKIN,pose.x,pose.y,pose.z,22,11);
    }
    static void cloudOfIce(Scene& s,float f){
        // Small chips follow ballistic arcs after breaking off the glove.
        for(int j=0;j<163;j++){
            int k=49*j+711;
            float t=(f-(2281.31f+46.f*rnd(k+3)))/60.f;
            if(t<0||t>.522f)continue;
            float a=tau*rnd(k+29);
            V radial=X*sin(a)+Y*cos(a);
            V offset=radial*(.028f+.029f*rnd(k+6))-Z*(.058f*rnd(k+7));
            V velocity=(.134f+.398f*rnd(k+9))*radial+Y*.373f+Z*(.327f*sn(k+27));
            V p=offset+velocity*t-Y*2.007f*sq(t);
            V n=turn(randomVec(k+2),radial,t*(5.71f+6.113f*rnd(k+14)));
            V u=Scene::sideOf(n,Z),v=cross(n,u);
            float w=(.00046f+.0041f*sq(rnd(k+12)))*ease(0,.049f,t)*(1.f-ease(.31f,.519f,t));
            if(w>.00038f)s.gem(p,V{.846f,1,1.47f}*w,rgb(white),GLASS,5,3,u,v,n,.194f);
        }
    }
    static void build(int frame,float aspect,Flight& v,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        auto& s=v.actor;
        float f=exposure(frame);
        Key k=mark(f);Arm a(k,aspect);
        v.aspect=aspect;v.tick=f;
        s.begin(frame,60,1902,1080,false);s.t=f/60;
        float distance=.376f+.11f*ease(2322,2341,f);
        s.camera(Z*distance,O,360.f/kPi*atanf(.5f*k.span/distance));
        auto swatch=[&](int kind){
            size_t start=mesh.size();
            v.emit(mesh,0);
            for(size_t i=start;i<mesh.size();i++)mesh[i].drawing.y=kind;
        };
        if(frame>=face){
            V shift=seat(frame,aspect,k,s.eye,a.joint)-a.elbow;
            a.elbow+=shift;a.shoulder+=shift;
        }
        if(frame<face){
            berg(s,f);v.emit(mesh,PACK);
            jacket(s,a,f);swatch(CLOAK);
        }
        cuff(s,a);swatch(GLOVE);
        // Paint creases in the hand's own coordinates, then rotate
        // positions, normals and texture coordinates together.
        auto pass=[&](int kind,auto draw){
            V eye=s.eye;s.eye=a.unplace(eye);
            draw(s);s.eye=eye;
            for(auto &p:s.vertices){p.p=a.place(p.p);p.n=norm(a.vec3(p.n/V{1.123f,1,1}));}
            if(kind==HAND){swatch(kind);return;}
            size_t start=mesh.size();
            v.emit(mesh,kind);
            for(size_t i=start;i<mesh.size();i++){
                auto& q=mesh[i];
                q.impulse=vec(a.unplace(q.impulse.xyz),f);
            }
        };
        pass(HAND,[](Scene& s){palm(s);});
        pass(GLAZE,[&](Scene& s){glaze(s,f);});
        pass(SHARD,[&](Scene& s){cloudOfIce(s,f);});
        v.tip=a.place(knuckle(2).p[1]);
        v.fist=a.hand;
        v.cues.clock={f,float(frame),growth(f),k.span};
        v.cues.hand=v.screen(v.fist);
        v.cues.beak=v.screen(v.tip);
        v.cues.centre=v.screen(a.joint);
        v.cues.wind=portrait(frame);
    }
};
