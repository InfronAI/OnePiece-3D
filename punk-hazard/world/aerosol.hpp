#pragma once
#include "forces.hpp"
#include "heading.hpp"
// Emitted steam, ash, foam, haze, ice flour and cinders all occupy measured world volumes.
struct Air {
    std::vector<Puff> &buf;
    const Frame &f;
    float t;
    void puff(int kind,F3 pos,float radius,F3 tone,float mass,int seed,F3 ratio=F3{1.f,1.f,1.f}){
        if(mass<.001f||radius<.00021f)return;
        F3 rel=pos-f.eye.xyz;
        float z=dot(rel,f.look.xyz);
        float l=radius;
        if(kind!=6&&kind!=7&&kind!=8)l*=max(max(ratio.x,ratio.y),ratio.z);
        if(z+l<.13f||fabsf(dot(rel,f.right.xyz))>z*f.right.w+l*1.57||
           fabsf(dot(rel,f.up.xyz))>z*f.look.w+l*1.57)return;
        if(kind!=6&&kind!=7&&kind!=8)mass*=.066f+.934f*ease(1.f,3.64f,len(rel)/max(l,.001f));
        if(mass<.002f)return;
        buf.push_back({v4(pos,radius),v4(tone,mass),v4(ratio,kind+.967f*fr(seed+801))});
    }
    void spray(F3 p,F3 v,float size,F3 tint,float alpha,int kind=6){
        puff(kind,p,size,tint,alpha,0,v);
    }
    void glow(F3 p,float radius,F3 tint,float strength){
        puff(8,p,radius,tint,strength,0,zero);
    }
    void stackRise(F3 mouth,float delay,float height,float radius,F3 wind,int kind,F3 tone,
                   int count,float cycle,float mass,int seed,int vintage=0){
        float play=t-delay;
        if(play<0)return;
        for(int i=0;i<count;i++){
            int k=seed+i*143;
            float no=(i+.51f*fr(k))/float(count);
            float period=cycle*(.91f+.19f*fr(k+917));
            float phase=play/period-no;
            if(phase<0&&!vintage)continue;
            int loop=int(floorf(phase));
            k+=loop*7919;
            float u=phase-loop;
            float hot=kind==2||kind==3;
            float scale=.75f+.5f*fr(k+85);
            float h=u*height*(1.f+.12f*fs(k+5));
            float z=radius*scale*(hot?(.66f+.71f*u):(.31f+.91f*sqrtf(u)));
            float drift=(sinf(u*3.61f+fr(k+771)*4.48f)+.6f*fs(k*3+61))*radius*(.31f+.43f*u);
            F3 centre=mouth+h*yAxis+u*wind*(.38f+.62f*u);
            centre+=compass(fr(k+57)*twopi)*(radius*(.096f+.29f*u))+drift*xAxis;
            centre+=zAxis*radius*.28f*sinf(u*7.4f+fs(k)*6.25f);
            float a=ease(.0,.078,u)*ease(1,.64,u)*mass;
            puff(kind,centre,z,tone,a,k,F3{1.14f,.96f+.36f*fr(k+176),1.14f});
        }
    }
    void detonate(F3 at,float moment,float diameter,int seed,float duration=2.71f,bool hot=true){
        float u=(t-moment)/duration;
        if(u<0||u>=1.f)return;
        float start=ease(0,.037,u);
        if(hot){
            glow(at+yAxis*.21f*diameter,diameter*(.39f+1.87f*sqrtf(u)),F3{6.f,2.4f,.27f},
                    start*ease(.48,.03f,u));
            for (int i=0;i<19;i++){
                int k=seed+i*416;
                F3 dir=sphere(k+932);dir.y=fabsf(dir.y)+.136f;
                F3 p=at+dir*diameter*sqrtf(u)*(.28f+.39f*fr(k+122));
                float r=diameter*(.16f+.22f*fr(k+177))*ease(0,.108f,u);
                puff(2,p,r,F3{1.f,.89f,.716f},1.86f*start*ease(.62,.16,u),k);
            }
        }
        for(int j=0;j<32;j++){
            int k=seed+j*417;
            F3 dir=compass(twopi*(j+fs(k)*.6f)/32.f);
            float side=.79f+.33f*fr(k+364);
            F3 p=at+dir*(diameter*side*(.26f+.89f*sqrtf(u)))+yAxis*diameter*(.036f+.264f*u);
            p.x+=14.7f*u;
            float radius=diameter*(.075f+.217f*fr(k+36))*(.33f+sqrtf(u));
            puff(hot?5:4,p,radius,F3{1.24,1.15,1.1},2.27f*ease(1,.26,u)*start,k,F3{1.1f,.557f+.67f*fr(k),1.1f});
        }
        for (int j=0;j<18;j++){
            int k=seed+j*113;
            F3 dir=sphere(k);dir.y=fabsf(dir.y)+.14f;
            F3 p=at+dir*diameter*(.087f+.56f*u)+yAxis*diameter*(.11f+.77f*u);
            p.x+=u*28.f;
            puff(hot?1:5,p,diameter*(.25f+.26f*fr(k+119))*(.29f+.71f*sqrtf(u)),
                 F3{1.06f,1.09f,1.19f},1.82f*ease(.01,.19,u)*ease(1.,.67,u),k);
        }
    }
    void gale(){
        // A narrow sheet of suspended salt crosses the coast in the prevailing wind.
        for(int j=0;j<51;j++){
            int k=j*449+1782;
            F3 center={1289.f*fs(k+559)+52.f*sinf(t*.195f+k),18.f+35.f*fr(k+923),1137.f*fs(k)};
            center.x-=63.f;
            center.x+=47.f*sinf(.094f*t+k);
            float radius=136.f+123.f*fr(k+98);
            float mass=.137f+.154f*fr(k-2);
            if(f.lens.y==19)mass*=.49f;
            if(f.lens.y==17 || f.lens.y==18)mass*=.42f;
            if(f.lens.x<1)mass*=.81f;
            puff(9,center,radius,F3{.767,.898,1.13},mass,k,F3{1.46f,.174f,.72f});
        }
        if(t>10.f){
            for(int i=0;i<61;i++){
                int s=3871+i*176;
                float z=-880+1851.f*fr(s+16);
                bool fired=(i%4==1);
                float x=channel(z)+fs(s)*96.f;
                float y=26.f+85.f*fr(s+3);
                float h=38.f+92.f*fr(s+177);
                float rise=ease(28.f+(900.f-z)*.0022f,31.f+(900.f-z)*.0023f,t);
                float fade=rise*(.095f+.237f*ease(33.18f,35.1f,t)-.256f*ease(52.f,55.3f,t));
                F3 c={x+26.f*sinf(.23f*t+float(s)),y,z};
                puff(fired?0:9,c,h,F3{1.22f,1.16f,1.06f},(.28f+.41f*fr(s+552))*fade,s,F3{1.96f,.553f,.88f});
            }
        }
    }
    void sulphur(){
        if(t<21.15f)return;
        F3 hot=F3{1,.89,.75};
        F3 ash=F3{1.03,.986,.92};
        F3 breeze={452,0,27};
        for(int j=0;j<3;j++){
            F3 base=j==0?origin(0):j==1?origin(1):F3{584,164,266};
            float scale=j==0?1.f:j==1?.757f:.599f;
            float a=j==0?21.84f:j==1?22.42f:27.38f;
            float b=t-a;
            if(b<-.47f)continue;
            float burst=1.f+1.01f*ease(0,.83,b)*ease(4.9,1.21,b);
            stackRise(base-yAxis*18.f,a-.47f,577.f*scale,118.f*scale,breeze*scale,1,ash,41,8.17,2.44f,1192+j*9931);
            stackRise(base+yAxis*11.f,a,128*scale*burst,37.f*scale*burst,breeze*.12f,3,hot,14,2.19,1.96f,734+j*2851);
            stackRise(base+yAxis*16.f,a+.32f,277.f*scale,73.f*scale,breeze*.52f,1,ash,12,4.03f,1.79f,5163+j*1997);
            glow(base+yAxis*37.f,117*scale*burst,F3{2.63f,.491f,.04f},ease(-.12,.52,b)*.96f);
        }
        for(int j=0;j<17;j++){
            int k=9137+j*61;
            float z=-669.f+1372.f*fr(k+827);
            float x=218.f+694.f*fr(k+32);
            F3 p={x,82,z};
            if(j<6)p=F3{channel(z)+110.f,47.f,z};
            float height=106.f+176.f*fr(k);
            float width=34.f+29.f*fr(k+152);
            stackRise(p,24.f+fr(k+3)*8.74f,height,width,breeze*(height/449.f),j%3?1:0,
                j%3?F3{.85,.79,.81}:F3{1.3f,1.17f,1.04f},11,4.72,1.76f,k+6146);
        }
    }
    void trails(){
        if(t<21.92f||t>33.4f)return;
        for(int j=0;j<26;j++){
            float a=startBomb(j),b=stopBomb(j);
            float radius=roundSize(j);
            if(t<a)continue;
            int count=j==0?43:18;
            for(int i=0;i<count;i++){
                int k=716+j*6697+i*279;
                float age=1.75f*i/count;
                float past=t-age;
                if(past<a||past>b)continue;
                F3 p=route(j,past);
                p+=sphere(k)*(.38f+.91f*age)*radius;
                p.x+=age*22.f;p.y+=age*13.f;
                float r=radius*(.872f+.892f*age)*(.883f+.336f*fr(k+14));
                if(age<.61f)puff(2,p,r,F3{1.13f,.96f,.81f},1.27f*ease(.61,.31,age),k);
                else puff(1,p,r*1.47f,F3{1.7f,1.46f,1.38f},1.135f*ease(1.77,.76,age),k);
            }
            if(t<b){
                F3 p=route(j,t);
                glow(p,radius*4.27f,F3{1.48f,.409f,.057f},.621f);
                F3 speed=unit(route(j,t+.02f)-route(j,t-.02f));
                for(int i=0;i<(j==0?174:15);i++){
                    int k=j*814+i*35+114;
                    float age=fmodf(.787f*t+fr(k),1.f);
                    F3 h=route(j,t-.648f*age)+sphere(k)*radius*(1.32f+1.91f*age);
                    spray(h,speed*(1.77f+2.1f*age),radius*.03f,F3{8.f,3.3f,.35f},.88f*ease(.97f,.4f,age),7);
                }
            }
            if(j<10 && t>b)detonate(impact(j),b,j==0?122.f:(j==1?74.f:39.f),j*618+327,j==0?4.5f:2.58f);
        }
    }
    void events(){
        if(t>18 && t<21){
            F3 p={-54,89,351};
            stackRise(p,19.04,50.f,14.63f,F3{15,0,6},4,F3{1.4,1.51,1.73},24,1.53,1.71,3814);
            stackRise(p+F3{-3.f,7,1},19.17,42.f,9.7f,F3{-2.f,0,11},0,F3{1.7,1.75,1.8},21,1.04,2.31,1074);
            detonate(p,19.22,22.f,814,1.87,false);
        }
        if(t>=36.f&&t<40.5f){
            detonate(F3{-31,64,226},36.14,228,8218,4.62,false);
            for (int k=0;k<7;k++){
                F3 p={-37,48.f,577.f-166.f*k};
                stackRise(p,36.f+k*.17,230,104,F3{172,0,-17},0,F3{1.34,1.32,1.31},12,3.94,1.94f*ease(40.49f,38.14f,t),4914+k*336);
            }
        }
        if(t>=48.f&&t<54.f){
            detonate(pipeCenter,49.37,68.f,145,2.73,true);
            detonate(F3{24,1,178},51.26,91,421,2.43,false);
            detonate(F3{79,3,177},51.744,68,4542,2.13,false);
        }
        detonate(stackBase+75*yAxis,59.32f,35.f,513,2.46,false);
        detonate(F3{31,63,-65},62.02,164,2677,5.83,false);
    }
    void bore(){
        if(t<29.26f||t>34.44f)return;
        float onset=ease(29.4f,29.98f,t)*ease(34.39f,33.47f,t);
        float lead=626.f-988.f*ramp(29.76f,33.9f,t);
        float x=channel(lead);
        for(int j=0;j<79;j++){
            int k=j*431+11667;
            float off=(j/78.f-.5f)*212.f;
            float zz=lead+off*off*.002f+11.2f*sinf(off*.08f+.62f*t)+8.7f*cosf(off*.093f-1.17f*t);
            float height=38.f+6.7f*sinf(.096f*off-2.7f*t)+4.9f*sinf(.31f*off+t);
            F3 p=F3{x+off,height*onset,zz-.53f*fs(k)*13.f-10.f};
            float size=3.32f+9.11f*fr(k+14);
            float life=.386f+.486f*fr(k+19);
            float u=fmodf(t/life+fr(k+681),1.f);
            float rise=(4.f*u*(1.f-u))*17.3f;
            float alpha=ease(0,.216,u)*ease(1.,.667,u)*onset;
            puff(4,p+yAxis*rise+zAxis*(u*48.f-13.f),size,F3{1.19,1.48,1.68},
                 1.10f*alpha,k,F3{.97f,.68f+.72f*fr(k+3),1.384f});
            puff(4,p+zAxis*(4.f+fs(k)*5.f),size*.79f,F3{1.44,1.546,1.55},1.35f*onset,k+31,F3{1.1,.69,1.09});
            for(int l=0;l<17;l++){
                int seed=k+l*67;
                float ht=29.f*fr(seed+654)*fr(seed+872);
                float v=fmodf(t*1.17f+fr(seed+341),1.f);
                F3 dir=unit(sphere(seed)*.61f+yAxis);
                F3 q=p+dir*(ht*4.69f*v)-yAxis*(v*v*102.f)-zAxis*(v*133.f)+sphere(seed+9212)*10.f;
                float sz=.16f+fr(seed+71)*.593f;
                spray(q,zAxis*2.27f+dir*fs(seed)*1.78f,sz,F3{1.3,1.64,1.91},onset*.86f*ease(.89,.56,v)*ease(.0,.18,v));
            }
        }
        for(int i=0;i<61;i++){
            int k=i*151+229;
            float v=(t-29.56f)-fr(k)*3.25f;
            if(v<0.f||v>1.26f)continue;
            float zz=626.f-988.f*ramp(29.76f,33.9f,t-v);
            int side=i%2?1:-1;
            F3 p={channel(zz)+side*(91.f+14.f*fs(k+63)),22.f+v*(50.f+58.f*fr(k)),zz-11.f*v};
            puff(4,p,15.f+14.33f*fr(k+8),F3{1.13,1.26,1.43},1.37f*ease(.01,.266,v)*ease(1.26,.54,v),k,
                    F3{.669f,1.52f,1.44f});
        }
    }
    void weathering(){
        if(t>7.97f&&t<17.9f){
            float u=ease(8.,8.29,t);
            if(t<10.f){
                for(int j=0;j<59;j++){
                    int k=j*421+98;
                    float v=fmodf(fr(k+941)+t*.86f,1.f);
                    F3 p=pier+compass(fr(k+17)*twopi)*(.381f+.64f*v);
                    p.y+=.763f-.73f*v;
                    float m=.46f*ease(.04,.182,v)*ease(1.,.56,v)*u;
                    puff(4,p,.124f+.17f*fr(k+152),F3{1.08,1.2,1.36},m,k,F3{1.13,.473,1.033});
                }
                for(int j=0;j<385;j++){
                    int k=j*71+583;
                    float v=t-(8.11f+fr(k+96)*1.54f);
                    if(v<=0.f || v>.81f)continue;
                    F3 a=sphere(k);
                    a.y=fabsf(a.y);
                    F3 p=pier+compass(twopi*fr(k*5))*.39f+yAxis*.817f+
                         (a*(v*2.34f)-yAxis*(4.6f*v*v));
                    if(p.y<pier.y)continue;
                    spray(p,a*.0081f,.00568f,F3{1.45,1.89,2.26},.93f*ease(.67,.17,v));
                }
            }else{
                float r=344.f*ease(9.46,13.76,t)+386.f*ease(13.36,17.3,t);
                for(int j=0;j<152;j++){
                    int k=415+j*34;
                    F3 dir=compass(twopi*fr(k+14));
                    float d=min(1.f,r/147.f);
                    F3 p=pier+dir*r*(.79f+.29f*fr(k+116));
                    p.y=1.42f+7.4f*fr(k+22);
                    if(p.z>1275||p.x>137)continue;
                    float mass=.39f*ease(9.93,10.671,t)*ease(15.75,12.42,t)*ease(2.15f,4.2f,len(p-f.eye.xyz)/(3.43f+d*19.1f));
                    puff(4,p,3.43f+d*19.1f,F3{1.39,1.498,1.531},mass,k,F3{1.39f,.84f,1.16f});
                }
            }
        }
        if(t>=33.15f&&t<=40.46f){
            for(int i=0;i<106;i++){
                int k=4447+i*51;
                float z=-491.f+1112.f*fr(k+723);
                float v=t-(33.28f+(479.f-z)/365.f+fs(k+63)*.21f);
                if(v<0||v>2.35f)continue;
                float rise=ease(0.,.83,v)*ease(2.35,.22,v);
                F3 p={channel(z)-86.f+fs(k)*22.f,35.f+(71.f+87.f*fr(k+19))*sqrtf(v*.79f),z+6.f*v};
                float s=11.1f+17.f*fr(k+91);
                puff(4,p,s,F3{1.38,1.647,1.78},.86f*rise,k,F3{1.026,1.62,.98});
            }
        }
        if(t>=54.f&&t<=57.f){
            for(int j=0;j<43;j++){
                int k=j*432+166;
                float x=-3.f+j*.142f;
                float v=t-54.22f-(x+3.f)/2.594f;
                if(v<0.f||v>1.28f)continue;
                F3 p=pier+F3{x+.16f*sinf(v*2.3f+k),.141f+.58f*v,.808f+x*.079f};
                float m=.67f*ease(.03,.27,v)*ease(1.24,.33,v);
                puff(0,p,.136f+.11f*v,F3{1.06,1.04,.93},m,k,F3{1.f,2.13f,1.f});
                if(v<.39f){
                    for(int h=0;h<7;h++){
                        F3 d=sphere(k+76*h);
                        d.y=fabsf(d.y)+.37f;
                        F3 u=p+d*v-yAxis*(3.f*v*v);
                        spray(u,d*.009f,.0039f,F3{4.96,1.04,.09},ease(.39,.04,v),7);
                    }
                }
            }
        }
    }
    void flurry(){
        // A wind field shared by the snow on the cold side and sparks above the cut.
        if(t<40.5f || t>=54.)return;
        F3 local=f.eye.xyz;
        F3 wind={12.8,-7.7,4.6};
        for(int j=0;j<4707;j++){
            int k=98741+46*j;
            float reach=117.6f;
            F3 mid=sphere(k+1863)*reach+wind*t;
            F3 cell=(mid-local)/(2.f*reach)+.5f;
            F3 p=mid-2.f*reach*F3{floorf(cell.x),floorf(cell.y),floorf(cell.z)};
            p.x+=4.66f*sinf(t*2.136f+fr(k)*6.28f);
            float z=dot(p-local,f.look.xyz);
            float fade=ease(3.,26.,z)*ease(106.,71.,len(p-local))*.62f;
            if(fade<.01f)continue;
            bool ash=(fr(k+2)>.75f && p.x>channel(p.z)-42.);
            float spice=fr(k*5);
            spray(p,wind*(.012f+.007f*spice),(.023f+.108f*spice),
                   ash?F3{3.3,.56,.078}:F3{.69,.86,1.},fade,ash?7:6);
        }
        for(int i=0;i<1423;i++){
            int j=16438+177*i;
            float xz=-584.f+1268.f*fr(j+538);
            float v=fmodf(t*(.14f+.17f*fr(j+3))+fr(j),1.f);
            F3 p={channel(xz)+73.f+48.f*fr(j+23)+v*17.f,12.f+v*124.f,xz+31.f*sinf(2.03f*v+fr(j+332)*6.28f)};
            float fade=ease(.01,.172,v)*ease(1.,.536,v);
            spray(p,F3{.296,.847,.08},.286f+.19f*fr(j+87),F3{6.11,1.41,.12},.92f*fade,7);
        }
    }
    void wake(){
        auto s=steamship(t);
        // Exhaust drifts along the deck as the ship makes way.
        for(int j=0;j<2;j++){
            stackRise(s.world(-16.f+9.f*j,0,30.48f),0.f,31.8f,11.3f,
                      -s.bow*109.f+7.3f*xAxis,5,F3{.54,.69,.74},47,5.2f,.286f,7861+376*j,1);
        }
        for(int sign:{-1,1}){
            for (int i=0;i<18;i++){
                float v=fmodf(1.33f*t+i/18.f,1.f);
                float u=1.f-v;
                F3 p=s.world(51.f-23.f*v,(6.f+9.3f*v)*sign,.35f+3.f*v*u);
                puff(4,p,2.71f+1.24f*v,F3{.88,1.06,1.18},.72f*ease(0,.27,v)*ease(0,.49,u),
                     672*i+634*sign,F3{1.21,.73f,1.04f});
            }
            for(int i=0;i<318;i++){
                int k=i*576+9324*sign;
                float v=fmodf(t*(.78f+fr(k)*.232f)+fr(k+56),1.f);
                float x=53.f-(24.f+fr(k+12)*5.5f)*v;
                float z=6.f+(9.4f+fr(k+3)*3.f)*v;
                float h=(13.3f+fr(k+227)*7.f)*v*(1-v)-.7f;
                F3 p=s.world(x,z*sign,h);
                spray(p,(-s.bow*22.f+s.port*13.f*sign+yAxis*(1.f-2.f*v)*18.f)*.009f,
                            .088f+.173f*fr(k+987),F3{.94,1.15,1.3},.91f*ease(1,.64,v));
            }
        }
    }
    // Puffs and ballistic fragments keep their birth positions after the front
    // passes. A jet of depressurising steam escapes from the joint, not the lens.
    void joint(){
        if(t<44.23f || t>51.02f)return;
        constexpr float collision=fracture::contact;
        F3 cold={.31f,1.18f,2.23f},heat={5.3f,1.12f,.091f};
        for(int s:{-1,1}){
            bool ice=s<0;
            float start=ice?fracture::freeze:fracture::flow;
            if(t<start)continue;
            F3 front=fracture::seat(s,fracture::approach(s,t))+yAxis*18.f+zAxis*20.f;
            float exposure=ease(start,start+.45f,t)*ease(collision+.743f,collision-.05f,t);
            glow(front,49,ice?cold:heat,.22f*exposure);
            // Fine cinders and chips trail the advancing front in an expanding fan.
            for (int j=0;j<1430;j++){
                int k=177831+j*271+s;
                float born=blend(start,collision-.02f,fr(k+1));
                float age=t-born;
                float life=.21f+.94f*fr(k+17);
                if(age<0 || age>life)continue;
                float u=age/life;
                bool under=fr(k+916)<.254f;
                F3 heel=fracture::seat(s,fracture::approach(s,born))+F3{
                    s*(7.f+fs(k+812)*6.5f),under?-11.8f:13.4f,fs(k+273)*23.f};
                F3 v={-s*(47.f+53.f*fs(k+17)),(under?-1.f:1.f)*(11.f+fr(k+37)*57.f),47.f*fs(k+118)};
                F3 p=heel+v*age-yAxis*32.62f*age*age;
                v.y-=65.24f*age;
                float opacity=ease(1.f,.4f,u)*(.46f+.41f*fr(k+90))*ease(0,.039f,u);
                F3 fill=ice?F3{.87,1.73,2.97}:F3{7.72,2.83,.315};
                spray(p,v*.012f,.112f+.564f*sq(fr(k+281)),fill,opacity,7);
            }
            // Blowing snow and furnace smoke have distinct densities and shear.
            for(int j=0;j<164;j++){
                int k=669127+j*219+s;
                float born=blend(start,collision-.08f,fr(k+7));
                float age=t-born;
                float life=.71f+.92f*fr(k+23);
                if(age<0.f || age>life)continue;
                float u=age/life;
                bool under=fr(k+820)<.38f;
                F3 v={fs(k+6)*12.f+12.7f,(under?-1.f:1.f)*(12.f+fr(k+133)*(ice?16.f:29.f)),17.f*fs(k+71)};
                F3 p=fracture::seat(s,fracture::approach(s,born))+F3{0.f,under?-10.f:10.f,18.1f*fs(k+87)}
                     +v*(age*(1.f-.18f*u))+xAxis*4.8f*age*age;
                float density=(.33f+.62f*fr(k+61))*ease(.0f,.19f,u)*ease(.96f,.34f,u);
                float r=(6.2f+11.4f*fr(k+60))*(.49f+sqrtf(u));
                if(ice)puff(4,p,r,F3{.67,2.23,2.61},density*.72f,k,F3{1.27,.71,.83});
                else {
                    puff(5,p,r,F3{1.17,.854,.852},density*1.43f,k,F3{1.2f,1.01f,1.f});
                    if(u<.55f)puff(3,p,r*.67f,F3{1.,.748,.336},density*.81f*ease(.55,.21,u),k+750);
                }
            }
        }
        const F3 joint=pipeCenter+F3{0,10,2};
        for (int pass=0;pass<2;pass++){
            float dt=t-(pass==0?collision-.024f:48.574f);
            if(dt<0 || dt>2.42f)continue;
            float mag=pass==0?1.f:.61f;
            glow(joint+zAxis*39,102.f*mag,F3{1.551,1.87,2.49},
                 mag*ease(0,.113,dt)*ease(.45,.131,dt));
            // A radial curtain of condensed droplets. Part of this blows below
            // the truss; the expanding central hollow opens the view of the pipe.
            for(int j=0;j<94;j++){
                int k=6631+j*153+pass*1992;
                float age=dt-.286f*fr(k+722);
                float life=mag*(1.17f+1.09f*fr(k+574));
                if(age<0 || age>=life)continue;
                float u=age/life;
                float ang=twopi*(j+fs(k+2813)*.41f)/94;
                F3 n=unit(F3{fs(k+788)*.42f,cosf(ang),sinf(ang)});
                float r=mag*(11.4f+13.4f*fr(k+541))*(.43f+1.23f*sqrtf(u));
                float travel=mag*(11.f+(24.f+157.f*fr(k+31))*(1.f-expf(-age*1.51f)));
                F3 pos=joint+n*travel+F3{10.f,13.6f,4.34f}*age;
                float a=(.72f+1.07f*fr(k+317))*ease(0,.112,u)*ease(.98f,.35f,u)*mag;
                if(n.z>.62f && n.y>-.15f)a*=.64f;
                F3 tint=blend(F3{2.34f,2.18f,1.96f},F3{3.36f,1.73f,1.04f},ease(-.39,.45,n.x));
                puff(4,pos,r,tint*(.58f+.79f*expf(-2.37f*age)),a*.87f,k,F3{.76f,1.36f,1.18f});
            }
            for(int j=0;j<770;j++){
                int k=8271+j*433+1513*pass;
                float age=dt-.153f*fr(k+341);
                float life=.38f+.91f*fr(k+2813);
                if(age<0 || age>life)continue;
                bool ice=fr(k+1139)<.47f;
                float u=age/life;
                F3 direction=sphere(k+2459);
                direction.x*=.62f;
                F3 v=direction*mag*(42.f+135.f*fr(k+1281));
                F3 p=joint+direction*17.6f+v*age-yAxis*age*age*45.71f;
                v.y-=91.42f*age;
                float velocity=.008f+.022f*fr(k+26);
                float opacity=ease(1.f,.28f,u)*ease(0,.044f,u);
                spray(p,v*velocity,.078f+.61f*sq(fr(k+118)),ice?F3{.74f,1.67f,2.43f}:F3{7.5,2.07,.31},opacity,7);
            }
        }
    }
    void collect(){
        if(underway(t))wake();
        gale();
        bore();
        weathering();
        flurry();
        sulphur();
        trails();
        events();
        joint();
        std::stable_sort(buf.begin(),buf.end(),[&](const Puff &a,const Puff &b){
            return dot(a.pos.xyz,f.look.xyz)>dot(b.pos.xyz,f.look.xyz);
        });
    }
};
inline void atmosphere(std::vector<Puff> &buf,const Frame&f){Air{buf,f,f.eye.w}.collect();}
