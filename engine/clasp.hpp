#pragma once
#include "plunge.hpp"

// Close camera at the far side of the extended arm. Dimensions here
// are metres. X runs from fist to shoulder. The thumb lies to the
// left of the four proximal joints on the near (dorsal) side.
struct Clasp {
    static constexpr int first=25,stop=101,touch=31,freeze=38;
    enum Kind {SLEEVE=108,SKIN_SIDE,RIND,SPLINTER,FORGE,CUFF};
    static constexpr float sleeve=.103f;
    static V out(float a){return V{0,sin(a),cos(a)};}
    struct Chain {
        V joint[4];
        V radial;
        float radius;
    };
    static float exposure(int frame){
        static constexpr float keys[][2]={
            {25,24.87f},{26,26.252f},{27,27.296f},{28,28.169f},{29,29.059f},{30,29.554f},
            {31,31},{32,31.341f},{36,31.341f},{37,32.649f},
            {38,38},{39,39.07f},{40,40.371f},{41,42.609f},{42,43.831f},
            {46,44.697f},{47,46.151f},{48,47.296f},{50,47.951f},
            {51,49.091f},{52,50.693f},{56,51.971f},{57,53.267f},{58,54.393f},{60,55.978f},
            {61,57.181f},{62,59.103f},{66,60.43f},{67,63.719f},{68,65.091f},{70,66.41f},
            {71,67.411f},{72,68.18f},{75,70.667f},{79,74.76f},{80,77.261f},{83,82.71f},
            {85,83.601f},{87,85.19f},{92,89.453f},{96,90.363f},{98,92.51f},{99,93.817f},{100,95.003f}};
        for(size_t i=1;i<sizeof(keys)/sizeof(keys[0]);i++){
            auto a=keys[i-1],b=keys[i];
            if(frame<=b[0])return mix(a[1],b[1],ramp(a[0],b[0],frame));
        }
        return 100;
    }
    static V shift(float f){
        float t=1.f-ramp(25,31,f);
        V reach={-.082f*t,-.173f*t,.119f*t+.017f*sq(sin(t*kPi))};
        if(performancePass()&&f>31.5f){
            float tension=ease(32.45f,46.f,f)-.37f*ease(48.f,58.f,f)+.37f*ease(65.4f,81.f,f)-ease(83.3f,94.6f,f);
            reach+=V{-.008f,.0167f,.0119f}*tension;
        }
        return reach;
    }
    static float loose(float f){return 1.f-ease(26.3f,31,f);}
    static float pressure(float f,int i){
        // Ulnar fingers lead, the index follows; a shorter second pull
        // opposes the hot front. No independent motion on the held cel.
        float delay=(3-i)*1.107f;
        return .22f*ease(27.2f,31.f,f)+.78f*ease(35.1f+delay,44.f+delay,f)
              -.38f*ease(49.f+delay,61.f+delay,f)+.38f*ease(67.f+delay,82.f+delay,f)
              -.175f*ease(87.1f+delay,94.7f,f);
    }
    static Chain finger(float f,int i){
        // Wrapping each fixed length phalanx around the sleeve defines
        // the closed pose. The last joint puts the pad on the cylinder.
        float span=i==3?.787f:i==2?.936f:i==0?.921f:1.f;
        float pad=i==3?.00893f:i==2?.01077f:.01111f;
        float length[]={.043f*span,.0276f*span,.0219f*span};
        float radius[]={sleeve+.0191f,sleeve+.0169f,sleeve+.0137f,sleeve+pad};
        float splay[]={-.287f,-.117f,.157f,.439f};
        float root[]={-.0358f,-.011f,.0143f,.0379f};
        float angle[]={.063f,.102f,.033f,-.041f};
        float x=root[i],a=angle[i];
        V p=X*x+out(a)*radius[0];
        Chain c{};
        c.joint[0]=p+shift(f);
        for(int j=0;j<3;j++){
            float dx=length[j]*splay[i]*cos(.47f*j);
            float u=radius[j],v=radius[j+1];
            a+=acosf((sq(u)+sq(v)+sq(dx)-sq(length[j]))/(2.f*u*v));
            x+=dx;
            V q=X*x+out(a)*v;
            c.joint[j+1]=c.joint[j]+turn(q-p,X,loose(f)*(.293f+.237f*j));
            p=q;
        }
        c.radius=pad;c.radial=out(a);
        if(performancePass()){
            // Solve the middle joint *backwards* from a fixed contact
            // after rolling the distal joint over the fingertip. This is
            // a three-link chain; the pad is never moved through the arm.
            float load=pressure(f,i);
            float curl=.051f*span;
            V fixed[4];
            fixed[0]=c.joint[0]-(f<31.f?shift(f):O);
            c.radial=out(a-curl);
            fixed[3]=X*x+c.radial*radius[3];
            V ray=norm(fixed[3]-fixed[0]);
            V high=norm(c.radial-ray*dot(c.radial,ray));
            float hook=.52f+.181f*load+11.1f*max(0.f,shift(f).y);
            V distal=ray*cos(hook)-high*sin(hook);
            fixed[2]=fixed[3]-distal*length[2];
            auto hinge=Scene::solve(fixed[0],fixed[2],high+X*(i-1.5f)*.113f*load,
                                    length[0],length[1]);
            fixed[1]=hinge.mid;
            if(len(fixed[2]-hinge.end)>.000002f)throw std::runtime_error("Finger beyond reach");
            for(int j=0;j<3;j++){
                float idle=loose(f)*(1.+.081f*(1.5f-i));
                c.joint[j+1]=c.joint[j]+turn(fixed[j+1]-fixed[j],X,idle*(.183f+.281f*j));
            }
        }
        return c;
    }
    static Chain thumb(float f){
        V shift0=shift(f);
        Chain c{};
        V points[]={{-.031f,-.048f,.123f},{-.059f,-.041f,.119f},
                    {-.084f,-.042f,.114f},{-.108f,-.064f,.096f}};
        c.radius=.0128f;c.radial=out(-.269f);
        points[3]=X*(-.104f)+c.radial*(sleeve+c.radius);
        c.joint[0]=points[0]+shift0;
        if(performancePass()&&f>31.f){
            // The thumb opposes rather than following the four fingers.
            // The near pad stays put while the first metacarpal rocks.
            c.joint[3]=points[3];
            float a=len(points[1]-points[0]),b=len(points[2]-points[1]),d=len(points[3]-points[2]);
            V chord=c.joint[3]-c.joint[0];
            V ray=norm(chord),side=norm(Z-ray*dot(Z,ray));
            float scale=len(chord);
            float lim=acosf(std::clamp((sq(scale)+sq(d)-sq(a+b-.00064f))/(2*scale*d),-1.f,1.f));
            float curl=min(lim,.284f+18.f*shift0.y);
            c.joint[2]=c.joint[3]-(ray*cos(curl)-side*sin(curl))*d;
            c.joint[1]=Scene::solve(c.joint[0],c.joint[2],Z+Y*.24f,a,b).mid;
            return c;
        }
        for(int j=0;j<3;j++)
            c.joint[j+1]=c.joint[j]+turn(points[j+1]-points[j],Y,(.157f+.16f*j)*loose(f));
        return c;
    }
    static void nail(Scene& s,V p,V dir,V normal,float r){
        V side=norm(cross(dir,normal)),axis=norm(cross(side,dir));
        V origin=p+axis*(.947f*r)-dir*(.39f*r);
        s.oval(origin,V{.892f,.557f,.132f}*r,rgb(0xd09285),SKIN,dir,side,axis,18,7);
        s.oval(origin+axis*(.071f*r),V{.827f,.519f,.132f}*r,rgb(0xffc8ae),SKIN,dir,side,axis,18,6);
        s.brush(origin+(dir*.517f+side*.431f+axis*.133f)*r,origin+(dir*.837f+axis*.176f)*r,
                origin+(dir*.547f-side*.46f+axis*.133f)*r,r*.054f,rgb(0xffe6cf),EYE,9,.61f);
    }
    static void digit(Scene &s,const Chain &chain,bool thumbSide){
        V skin=admiralCast()?rgb(0xc89a78):rgb(0xf3b89c);
        float width=chain.radius;
        for(int j=0;j<3;j++){
            V a=chain.joint[j],b=chain.joint[j+1];
            V n=norm(V{0,a.y,a.z});
            V d=norm(b-a),side=norm(cross(d,n)),top=norm(cross(side,d));
            float r=width*(1.203f-.108f*j);
            V bone=skin*(.981f+.009f*j);
            s.loom(a,b,n,{{0,r,r},{.263f,r*.967f,r*.91f},{.617f,r*.863f,r*.892f},
                          {.911f,r*.967f,r*.96f},{1.f,r*.941f,r*.967f}},bone,SKIN,20);
            s.oval(a,V{1.131f,1.031f,1.f}*r,bone,SKIN,d,side,top,16,10);
            if(j>0){
                V line=a+top*(r*1.006f);
                s.brush(line-side*r*.713f-top*.0028f,line-d*r*.25f+top*.0007f,line+side*r*.689f-top*.0021f,
                        .000474f,rgb(0xa86257),PEN,7,.731f);
                s.brush(line+side*.0063f-top*.001f+d*.0021f,line+top*.0003f+d*.0017f,
                        line-side*.0047f+d*.0021f,.00021f,rgb(0xb87264),PEN,5,.931f);
            }
        }
        V p=chain.joint[3],d=norm(p-chain.joint[2]);
        V normal=chain.radial,side=norm(cross(d,normal)),fore=norm(cross(normal,side));
        s.oval(p,V{.982f,.977f,1.f}*width,skin,SKIN,fore,side,normal,20,10);
        nail(s,p,d,thumbSide?norm(normal+Y*.269f):normal,width*(thumbSide?1.022f:1.f));
    }
    static V arch(float r,float z,float t){
        // Four metacarpal ridges under a single continuous sheet of skin.
        // Their ends follow the knuckles, leaving a web between digits.
        float j=1.5f+2.04f*r;
        float bone=.5f+.5f*cos(tau*j);
        float web=.011f-.0037f*sq(j-1.f)-.0042f*(1.f-bone);
        float x=mix(-.032f+.0327f*r,.0008f+.0477f*r,t)+r*.0076f*sin(kPi*t);
        float y=mix(-.105f,web,t)+.008f*r*sq(1.f-t);
        float ridge=(.00116f*bone+.00141f*sq(bone)*ease(.62f,.823f,t))*ease(.131f,.537f,t);
        float depth=.021f-.0118f*sq(t)+.0034f*sin(kPi*t)-.0011f*r;
        float d=pow(fabsf(z),.533f)*(z>0?depth+ridge:-depth);
        return {x,y,.1219f+.0011f*sin(kPi*t)+d};
    }
    static V loop(float a,float t){return arch(cos(a),sin(a),t);}
    static V crest(V home,float r,float t){
        float a=acosf(std::clamp(r,-.995f,.995f));
        return home+loop(a,t)+Z*.00028f;
    }
    static void rear(Scene& s,V home,V skin){
        constexpr int N=104;
        Scene::Point prev[N]{};
        for(int i=0;i<=17;i++){
            Scene::Point last{},down{},start=prev[0];
            float t=i/17.f;
            for(int j=0;j<=N;j++){
                int k=j%N;float a=tau*k/N;
                V pt=home+loop(a,t);
                V up=loop(a,t+.001f)-loop(a,t-.001f);
                V side=loop(a+.007f,t)-loop(a-.007f,t);
                V n=norm(cross(up*100.f,side*100.f));
                Scene::Point p={pt,n},q=j==N?start:prev[k];
                if(i&&j)s.patch(down,last,p,q,skin,SKIN);
                if(i==17&&j)s.tri(last.p,p.p,home+Z*.1219f-Y*.006f,skin,SKIN);
                last=p;down=q;
                if(j<N)prev[k]=p;
            }
        }
    }
    static void line(Scene& s,V home,float r,float begin,float stop,float slope,float bow,float w,V c,int mat=PEN){
        V left=O,right=O;
        for(int j=0;j<=18;j++){
            float u=j/18.f,t=mix(begin,stop,u);
            float x=r+(u-.5f)*slope+bow*u*(1.f-u);
            float width=w*(.08f+.92f*sin(kPi*pow(u,1.35f)));
            V a=crest(home,x-width,t),b=crest(home,x+width,t);
            if(j)s.quad(left,right,b,a,c,mat);
            left=a;right=b;
        }
    }
    static void palm(Scene& s,float f){
        size_t firstVertex=s.vertices.size();
        V home=shift(f);
        V wrist=home+V{-.032f,-.117f,.126f},base=home+V{-.0231f,-.078f,.121f};
        V skin=admiralCast()?rgb(0xc89a78):rgb(0xf4bb9e);
        s.loom(wrist,base,Z,{{-.16f,.031f,.022f},{.53f,.033f,.019f},{1.11f,.034f,.019f}},skin,SKIN,27);
        rear(s,home,skin);
        V saddle=home+V{-.046f,-.039f,.118f};
        s.oval(saddle,V{.023f,.032f,.0177f},skin,SKIN,X,Y,Z,21,14);
        V thumbBase=home+V{-.059f,-.039f,.119f};
        s.oval(thumbBase,V{.021f,.025f,.0151f},skin,SKIN,norm(V{.711f,-.702f,0}),
               norm(V{.702f,.711f,0}),Z,20,12);
        for(int j=0;j<4;j++){
            auto c=finger(f,j);
            V root=c.joint[0];
            digit(s,c,false);
            V radial=norm(root-home-X*(root-home).x);
            V u=norm(cross(radial,X));
            V bone=root+radial*.00191f-u*.0039f;
            s.oval(bone,V{.012f,.0169f,.0111f},skin,SKIN,X,u,radial,20,12);
            V high=bone+radial*.0112f;
            s.brush(high-X*.0063f+u*.0021f-radial*.0011f,high-u*.0017f+radial*.0006f,
                    high+X*.0063f+u*.0025f-radial*.0017f,.000483f,rgb(0xba7057),PEN,12,.64f);
            s.brush(high-X*.0051f+u*.0051f-radial*.0013f,high+u*.0031f+radial*.0006f,
                    high+X*.0049f+u*.0067f-radial*.0013f,.000677f,rgb(0xffdfbc),EYE,12,.69f);
            float r=(j-1.5f)/2.04f;
            line(s,home,r+.067f,.453f+.037f*j,.847f,.071f,.076f,.0163f,rgb(0xbb715c));
            line(s,home,r-.061f,.427f+.049f*j,.783f,-.011f,.079f,.018f,rgb(0xffdfb9),EYE);
            if(j<3){
                V next=finger(f,j+1).joint[0];
                V web=mix(next,root,.5f);
                s.oval(web-Y*.007f,V{.0127f,.014f,.0107f},skin,SKIN,X,Y,Z,18,10);
            }
        }
        if(performancePass()){
            // Short fan of crease strokes over extensor tendons. The
            // reflected ridge and dark lower edge share a metacarpal.
            for(int j=0;j<4;j++){
                float p=pressure(f,j);
                float r=(j-1.5f)/2.04f;
                for(int i=0;i<4;i++){
                    float begin=.781f+.037f*i-.014f*sn(j*4+i);
                    line(s,home,r-.15f+.036f*i,begin,begin+.038f+.043f*p,
                         .026f,.024f,.0055f+.007f*p,rgb(0xaa614e));
                }
            }
        }
        digit(s,thumb(f),true);
        if(!admiralCast()){
            for(int j=0;j<3;j++){
                float r=(j-1.19f)*.197f;
                line(s,home,r,.336f+j*.026f,.684f-.027f*j,.164f,.163f,.053f,rgb(0x1b5977),HIDE);
                line(s,home,r-.013f,.36f+j*.026f,.663f-.029f*j,.157f,.161f,.021f,rgb(0x4bb6ca),HIDE);
            }
        }
        // The cloth is taut here. Flatten just the soft pad against its
        // surface, leaving each bone's axis and length unchanged.
        for(size_t k=firstVertex;k<s.vertices.size();k++){
            V& p=s.vertices[k].p;
            V radial=p-X*p.x;
            float r=fabricRadius(p.x,atan2f(p.y,p.z));
            if(len(radial)<r)p=X*p.x+norm(radial)*r;
        }
    }
    static void cuff(Scene& s,float f){
        V end=shift(f)+V{-.031f,-.097f,.12f};
        V axis=norm(V{.916f,1.f,-.461f});
        V elbow=end-axis*.364f;
        s.loom(end,elbow,Z,{{.101f,.044f,.037f},{.129f,.064f,.061f},{.171f,.061f,.053f},
            {.461f,.076f,.058f},{.64f,.071f,.073f},{.71f,.091f,.087f},{1.08f,.105f,.12f}},
            rgb(0x436983),FABRIC,32,.116f,.243f);
        // Lapped folds turn under a double bias binding.
        V side=norm(cross(axis,Z)),dorsal=norm(cross(side,axis));
        for(int j=0;j<2;j++){
            V rim=end-axis*(.047f+.0083f*j);
            float r=.066f-.0017f*j;
            s.loom(rim+axis*.004f,rim-axis*.0077f,Z,{{0,r*.94f,r*.91f},{.24f,r,r*.931f},
                   {.83f,r+.001f,r*.96f},{1,r,r*.947f}},j==0?rgb(0xc6edf4):rgb(0x497896),j==0?EYE:HIDE,32,.091f);
        }
        for(int i=0;i<3;i++){
            float a=-.813f+i*.813f;
            V b=side*sin(a)+dorsal*cos(a);
            V l=side*cos(a)-dorsal*sin(a);
            V u=end-axis*.062f+b*.0547f;
            V v=end-axis*.097f+b*.061f;
            V x=end-axis*.17f+b*.064f;
            s.blade(u-l*.009f,v-l*.0061f,x+l*.001f,l,b,.0067f,rgb(0x4b7497),HIDE,14,.19f);
            s.blade(u+l*.007f,v+l*.005f,x+l*.002f,l,b,.0032f,rgb(0xe8fdff),EYE,14,.13f);
        }
        Scene::Dye d(false);
        if(admiralCast()){
            // Crisp white Marine Admiral suit cuff on Kuzan's grabbing wrist.
            V p=end;
            s.loom(p+axis*.014f,p-axis*.165f,Z,{{0,.042f,.038f},{.18f,.051f,.045f},{.85f,.056f,.050f},{1,.058f,.052f}},
                   d.cloth,FABRIC,26,.024f);
            s.loom(p+axis*.014f,p-axis*.005f,Z,{{0,.044f,.040f},{1,.045f,.041f}},rgb(0xc8d4e6),FABRIC,24);
        }else{
            for(int k=0;k<2;k++){
                V p=end-axis*(k*.029f);
                float w=.0419f+.0047f*k;
                s.loom(p+axis*.011f,p-axis*.021f,Z,{{0,w-.001f,w*.853f},{.173f,w*1.063f,w*.913f},
                    {.837f,w+.002f,w*.837f},{1,w-.001f,w*.891f}},k==0?d.boot:d.inner,HIDE,26,.024f);
            }
            V p=end-axis*.019f;
            s.loom(p+axis*.0041f,p-axis*.0041f,Z,{{0,.048f,.042f},{.511f,.051f,.044f},{1,.048f,.042f}},
                   d.trim,IRON,24);
        }
    }
    static void torso(Scene& s,float f){
        Scene::Dye dye(true);
        V collar={.284f,-.013f,-.169f},hip=collar-Y*.582f+X*.194f;
        V face=norm(V{-.914f,-.309f,.396f});
        V side=norm(cross(Y,face)),up=norm(cross(face,side));
        V head=collar+Y*.173f+face*.038f;
        s.coat(hip,collar,face,side,1.119f,dye,.873f,V{.731f,.21f,-.318f});
        s.neckwear(collar,Y,face,side,dye,1.136f);
        s.portrait(head,face,up,dye,.797f,.173f);
        if(admiralCast()){
            // Crisp white Marine Justice Coat shoulder + golden braided Admiral epaulette with hanging gold tassels!
            V origin={.271f,.037f,-.043f};
            V axis=norm(V{.371f,-1.f,.136f});
            s.loom(origin-axis*.117f,origin+axis*.267f,Z,
                {{0,.068f,.056f},{.14f,.121f,.104f},{.317f,.141f,.152f},{.691f,.184f,.136f},
                 {1,.202f,.114f}},dye.lining,FABRIC,37,.067f,.31f);
            V epCenter={.215f,.064f,.028f};
            s.oval(epCenter,V{.092f,.044f,.080f},dye.trim,IRON,X,Y,Z,22,12);
            s.oval(epCenter+Y*.018f,V{.074f,.025f,.062f},rgb(0xf4da74),IRON,X,Y,Z,18,10);
            for(int i=0;i<14;i++){
                float a=float(i)/13.f-.5f;
                V r=epCenter+V{-.050f+a*.106f,-.010f,.056f+.022f*cos(a*2.8f)};
                V mid=r+V{-.018f+a*.018f,-.058f,.016f+.008f*sin(i*1.9f)};
                V tip=r+V{-.038f+a*.034f,-.112f-.016f*cos(i*2.3f),.006f};
                s.blade(r,mid,tip,X,Z,.011f,i%2?dye.trim:rgb(0xc8952a),IRON,8,.28f);
            }
            s.oval(V{.186f,.014f,-.026f},V{.124f,.141f,.124f},dye.cloth,FABRIC,X,Y,Z,31,19);
        }else{
            // Shoulder guard folded over the mantle. Its ridges are hammered
            // into the same brass as the two binding rings.
            V origin={.271f,.037f,-.043f};
            V axis=norm(V{.371f,-1.f,.136f}),rise=norm(cross(axis,Z));
            s.loom(origin-axis*.117f,origin+axis*.267f,Z,
                {{0,.059f,.047f},{.14f,.111f,.094f},{.317f,.127f,.139f},{.691f,.169f,.122f},
                 {1,.189f,.101f}},dye.cloth,FABRIC,37,.067f,.31f);
            for(int i=0;i<3;i++){
                V p=origin-axis*(.087f-.043f*i);
                float span=.112f+.014f*i;
                s.loom(p,p+axis*.069f,Z,{{0,span-.01f,span*.91f},{.777f,span+.011f,span*1.073f},
                      {1,span+.0117f,span*1.09f}},dye.inner,HIDE,37,.021f);
                s.loom(p+axis*.053f,p+axis*.0693f,Z,{{0,span+.013f,span*1.073f},{1,span+.013f,span*1.113f}},
                       dye.trim,IRON,39,.021f);
                s.oval(p+Z*(span*1.036f)+axis*.039f-rise*.019f,V{.006f,.007f,.0047f},dye.trim,IRON,X,Y,Z);
            }
            s.oval(V{.186f,.014f,-.026f},V{.124f,.141f,.124f},dye.inner,FABRIC,X,Y,Z,31,19);
            for(int i=0;i<2;i++){
                V p=V{.174f+i*.026f,0,0};
                s.loom(p,p+X*.023f,Y,{{0,.118f,.119f},{.131f,.1274f,.13f},
                    {.86f,.13f,.135f},{1,.121f,.131f}},dye.trim,IRON,32,.017f);
            }
        }
    }
    static float fabricRadius(float x,float a){
        float release=ease(.092f,.171f,x)+ease(-.124f,-.264f,x);
        float bulge=.012f*sin(16.3f*x+.091f);
        float roll=cos(78.f*x+1.871f*sin(a*2.f)+1.398f*sin(a-.61f));
        float fold=sin(141.f*x+3.116f*sin(a*3.f)+.197f)*.003f;
        return sleeve+release*(bulge+fold+.0083f*roll-.017f*pow(.5f+.5f*cos(6*a+x*15.f),11.f));
    }
    static Scene::Point seam(float x,float a){
        V p=X*x+out(a)*fabricRadius(x,a);
        V u=X*.0006f+out(a)*(fabricRadius(x+.0006f,a)-fabricRadius(x,a));
        V v=out(a+.002f)*fabricRadius(x,a+.002f)-out(a)*fabricRadius(x,a);
        return {p,norm(cross(u,v))};
    }
    static void fabric(Scene& s,float startX=-.544f,float stopX=.234f){
        constexpr int N=56;
        Scene::Point prev[N]{};
        for(int i=0;i<=130;i++){
            float x=mix(startX,stopX,i/130.f);
            Scene::Point last{},down{},start=prev[0];
            for(int j=0;j<=N;j++){
                int k=j%N;
                Scene::Point p=seam(x,k*tau/N),q=j==N?start:prev[k];
                if(i&&j)s.patch(down,last,p,q,O,FABRIC);
                last=p;down=q;
                if(j<N)prev[k]=p;
            }
        }
    }
    static float extent(float f){
        if(f<freeze)return 0;
        return .038f+.085f*ramp(38.f,44.27f,f)+.143f*ramp(43.f,49.379f,f)
               +.148f*ramp(49.38f,59.31f,f)+.125f*ramp(55.7f,72.69f,f);
    }
    static float freedom(float x,float a){
        float across=ease(.083f,.142f,x)+ease(-.121f,-.158f,x);
        float wrap=ease(.51f,.122f,cos(a));
        return mix(across,1.f,wrap);
    }
    static float thickness(float x,float a,float reach){
        float at=fabsf(x+.066f)-.061f+.042f*(1.f-cos(a));
        at+=.0247f*sin(4.f*a+28.3f*x)+.0089f*sin(13.f*a-50.1f*x);
        float w=ease(-.0071f,.109f,reach-at)*freedom(x,a);
        float striation=.031f+.018f*sin(a*7.f+16.f*x)+.013f*cos(a*5.f-x*35.f);
        float depth=.007f+striation+.032f*ease(0,.44f,reach-at);
        float shoulder=ease(.288f,.221f,x-.017f*sin(6.f*a));
        return w*shoulder*(depth+.029f*ease(.083f,.194f,x))-.002f;
    }
    static void rind(Scene& s,float f){
        float reach=extent(f);
        if(reach<=0)return;
        constexpr int N=32;
        V previous[N]{};
        for(int i=0;i<=60;i++){
            V last=O,down=O,start=previous[0];
            for(int j=0;j<=N;j++){
                int k=j%N,seed=9569+73*i+523*k;
                float x=mix(-.531f,.312f,i/60.f)+.0059f*sn(seed);
                float a=tau*(k+.27f*sn(seed+1))/N;
                float r=fabricRadius(x,a);
                float h=thickness(x,a,reach);
                V p=X*x+out(a)*(r+h*(1.f+.241f*sn(seed+2)));
                V q=j==N?start:previous[k];
                if(i&&j&&x<reach+.031f&&-x<reach+.166f&&freedom(x,a)>.007f)
                    s.quad(down,last,p,q,O,ICE);
                last=p;down=q;
                if(j<N)previous[k]=p;
            }
        }
        // Successive groups take root on both sides of the hand, then
        // continue past the shoulder. Keep a channel for the fingers.
        for(int j=0;j<248;j++){
            int k=7589+401*j;
            float dir=j%2==0?-1.f:1.f;
            float a=tau*rnd(k),x=-.019f+dir*(.1141f+(dir>0?.119f:.203f)*rnd(k+1));
            float at=fabsf(x+.065f)-.064f+.069f*(1.f-cos(a))+.061f*sn(k+2);
            float growth=ease(at,at+.115f,reach)*freedom(x,a);
            if(growth<.007f)continue;
            V radial=out(a),base=X*x+radial*(fabricRadius(x,a)-.003f);
            float scale=growth*(.071f+.101f*rnd(k+3));
            V tip=base+(X*(dir*(.34f+.477f*rnd(k+4)))+radial*(.41f+.49f*rnd(k+5))+
                      out(a+1.57f)*(.33f*sn(k+6)))*scale;
            s.crystal(base,tip,scale*(.051f+.156f*rnd(k+7)),a,k);
        }
    }
    static void dust(Scene& s,float f){
        if(f<freeze)return;
        for(int j=0;j<81;j++){
            int k=5879+139*j;
            float age=(f-37.f-18.1f*rnd(k))/60.f;
            if(age<=0||age>.417f)continue;
            float dir=(j%2?-1.f:1.f),a=tau*rnd(k+1);
            float r=.001f+.0037f*rnd(k+2);
            V p=X*(dir*.079f)+out(a)*sleeve;
            V velocity=X*(dir*(.531f+rnd(k+3)))+out(a)*(.471f+.761f*rnd(k+4))+Z*.19f;
            p+=velocity*age-Y*(4.905f*sq(age));
            s.crystal(p,p+norm(velocity-Y*(9.81f*age))*(r*3.12f),r,age*5.3f,k);
        }
    }
    static void sleevePressure(Flight::Mesh& mesh,size_t start,float f){
        Chain grip[5]={finger(f,0),finger(f,1),finger(f,2),finger(f,3),thumb(f)};
        // The signed distance, in metres, travels with the sleeve, not
        // with the camera. Do the capsule tests once on the coarse cloth.
        for(size_t n=start;n<mesh.size();n++){
            auto &v=mesh[n];
            V p=v.impulse.xyz;
            float near=.06f;
            if(p.x>-.235f&&p.x<.161f&&p.z>-.005f){
                for(auto &c:grip)for(int j=0;j<3;j++){
                    V a=c.joint[j],b=c.joint[j+1],d=b-a;
                    V diff=p-a-d*sat(dot(p-a,d)/dot(d,d));
                    near=min(near,len(diff)-c.radius*(1.12f-.06f*j));
                }
                V home=shift(f);
                float palm=len((p-home-V{-.013f,-.042f,.119f})*V{.56f,.43f,1.f})-.024f;
                near=min(near,palm);
            }
            v.impulse.w=near;
        }
    }
    static void pigment(Flight& view,Flight::Mesh& mesh,int kind){
        size_t start=mesh.size();
        view.emit(mesh,2);
        for(size_t k=start;k<mesh.size();k++)mesh[k].drawing.y=kind;
    }
    static void build(int frame,float ratio,Flight& view,Flight::Mesh& mesh){
        mesh.clear();
        if(frame<first||frame>=stop)return;
        float f=exposure(frame);
        Scene& s=view.actor;
        s.begin(frame,60,1902,1080,false);
        s.t=f/60.f;view.tick=f;view.aspect=ratio;
        float grip=ease(25.f,31.151f,f);
        float frost=ease(36.f,60.f,f),reach=extent(f);
        float surge=ramp(75.71f,100.27f,f),tap=ease(30.72f,31.f,f)*ease(31.579f,31.f,f);
        float slide=.189f*ramp(37.f,43.711f,f)+.341f*ramp(42.51f,53.099f,f)+.47f*ramp(52.f,71.7f,f);
        V eye={-.071f+.038f*grip+.157f*slide,.121f+.047f*slide,.743f-.016f*grip-.012f*slide};
        float u=.423f+.041f*grip-.064f*slide+.0037f*tap;
        float v=.413f-.001f*grip+.082f*slide+.0061f*tap;
        float bank=-.087f+.011f*grip+.063f*slide-.011f*tap;
        float lens=34.313f-2.037f*grip-.414f*tap-4.931f*slide+.77f*surge;
        V aim={-.011f,.007f,.117f};
        if(performancePass()){
            // Follow in from slightly above the forearm, dropping below
            // the pads to show the curl and the thumb in opposition.
            float press=pressure(f,2);
            float pivot=ease(31.9f,58.8f,f);
            float release=ease(67.f,98.f,f);
            eye+=Y*(.119f-.487f*pivot+.179f*release)+X*(.116f*press);
            lens-=3.17f*press;
            bank+=.091f*pivot-.073f*release;
            aim+=Y*(.008f*press);
        }
        Plunge::frameAt(view,eye,aim,u,v,lens,bank);
        torso(s,f);pigment(view,mesh,FORGE);
        size_t woven=mesh.size();
        fabric(s);view.emit(mesh,SLEEVE);
        if(performancePass())sleevePressure(mesh,woven,f);
        palm(s,f);pigment(view,mesh,SKIN_SIDE);
        cuff(s,f);pigment(view,mesh,CUFF);
        rind(s,f);view.emit(mesh,RIND);
        dust(s,f);view.emit(mesh,SPLINTER);
        V gripPoint=V{-.009f,-.016f,.131f}+shift(f);
        view.cues={view.screen(gripPoint),view.screen({.119f,.014f,.135f}),
                   view.screen(thumb(f).joint[3]),{f,float(frame),reach,surge},
                   {bank,slide,frost,grip}};
    }
};
