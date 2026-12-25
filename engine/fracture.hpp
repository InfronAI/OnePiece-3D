// A single jagged boundary is evaluated by both banks: the edges fit when
// closed. A lower water plane remains visible between them as the gap opens.
float crackAt(float z){
    return .184f*sin(1.47f*z)+.162f*sin(z*.81f+.61f)+.081f*sin(z*4.71f+.13f);
}
float edgeAt(float z,float side,float gap){
    return crackAt(z)+side*gap*(1+.121f*notch(z*.107f,74));
}
void shelfSide(int sign,float gap,float y,float z0,float extent,float depth,float melt,int id){
    constexpr int N=44,tiles=9;
    V prev[tiles+1]{};
    V side=X*sign;
    V old1=O,old2=O,old3=O;
    for(int i=0;i<=N;i++){
        float u=float(i)/N,z=z0+(u-.5f)*extent;
        float x=edgeAt(z,sign,gap);
        float height=y+.19f*notch(u,id+33)+.073f*sn(i*72+id);
        V a={x,height,z};
        bool fire=melt>.13f&&melt>.51f+.21f*notch(u,id+420)+.21f*u;
        V b=a-side*(.061f+.21f*gap*.14f*sn(i+63))-Y*(.29f+.21f*sn(i+4));
        V c=b+side*(.18f*sn(i*19)+.13f)-Y*(.48f+.46f*height);
        V d=c+side*(.09f+.19f*sn(i*39+id));d.y=-.16f;
        V last=O,before=O;
        for(int j=0;j<=tiles;j++){
            float v=float(j)/tiles;
            V p=a+side*(depth*v*(1.f+.053f*sn(i+3))+v*sn(247*j+i)*.27f);
            p.y+=v*(.28f*sn(i+j*69)+.176f*sin(u*17)+.24f*v*melt);
            p.z+=v*.35f*sn(i*77+36*j);
            if(j==tiles)p.y-=.81f*y;
            V prevZ=prev[j];
            if(i&&j){
                bool hot=fire || (melt>.1f && melt>1.17f-v*.87f+.11f*notch(u,id+j)+.025f*sn(i+31*j));
                V col=hot?rgb(0x452e2b):rgb(0x88cbf3);
                quad(last,p,prevZ,before,col,hot?BASALT:SURFACE);
                if(!hot&&rnd(i*192+j)<.43f){
                    V a1=last+Y*.018f,b1=prevZ+Y*.024f;
                    slash(a1,b1,.013f,rgb(0xa0e5fd),EYE);
                }
                if(hot&&rnd(j*651+i)<.084f){
                    haze(p,rnd(i+9)*.31f+.31f,1.4f,.27f,GLOW,.74f,i+78,1);
                    haze(p+Y*.47f,.47f,.77f,.2f,SOOT,.64f,i+j,.64f);
                }
            }
            prev[j]=p;last=p;before=prevZ;
        }
        if(i){
            V e;
            // previous point at the seam, including the top row noise
            float q=float(i-1)/N,zz=z0+(q-.5f)*extent;
            e=V{edgeAt(zz,sign,gap),y+.19f*notch(q,id+33)+.073f*sn((i-1)*72+id),zz};
            int mat=fire?BASALT:SHELF;
            V color=mix(rgb(0x0d5799),rgb(0x75bce1),rnd(i*17+id));
            quad(e,a,b,old1,rgb(0x9cd4f6),mat);
            quad(old1,b,c,old2,color,mat);
            quad(old2,c,d,old3,color*.72f,mat);
            if(!fire&&i%2==0)brush(a-side*.014f,b-side*.051f,c-side*.036f,.014f,rgb(0xa6ddfc),EYE,9,1);
        }
        old1=b;old2=c;old3=d;
    }
}
void fracture(float u){
    float drift=ease(.0f,.88f,u),sink=ease(.43f,.83f,u);
    float gap=.083f+1.96f*drift;
    V left={edgeAt(.92f,-1,gap)-1.62f,1.94f,1.13f+2.23f*u};
    V rightSide={edgeAt(-.81f,1,gap)+1.62f,1.82f-.88f*sink,-.86f+1.96f*u};
    V focus=mix(left,rightSide,.47f)+Y*(.46f-.69f*u);
    V camera=focus+V{-4.83f+.89f*u,6.87f+.73f*sin(kPi*u),6.9f+.75f*u};
    establish(camera,focus,46,-.084f+.18f*u,.14f,.012f*expf(-sq((u-.32f)*9)));
    view.weather.x=.46f*(1-drift);
    shelfSide(-1,gap,1.95f,0,27.5f,17.31f,0,94);
    shelfSide(1,gap,1.89f-.91f*sink,0,27.5f,16.5f,ease(.25f,.71f,u)*1.14f,147);
    Act strand{.22f,.33f*(1-sink),.41f,.21f};
    strand.turn=-.73f+.64f*u;strand.tilt=.24f*sin(5*u);strand.yield=.56f;
    fighter(false,left,norm(rightSide-left),strand);
    Act slip{.21f,.28f,.2f+.66f*sink,.31f+.29f*sink};
    slip.lean=-.33f+.41f*u;slip.turn=.36f;
    rightSide.y+=.41f*sin(kPi*u);
    V fist=fighter(true,rightSide,norm(left-rightSide),slip);
    plume(fist,fist+Y*(.34f+.25f*sin(t*7)),.072f+.16f*sink,811,8);
    for(int i=0;i<23;i++){
        float fall=sat(u*1.83f-.67f*rnd(i));
        V p={sn(17*i)*1.19f*gap,1.79f+sn(97*i)*.61f-.33f*i/23-2.42f*fall*fall,6.39f*sn(104*i)};
        if(p.y<.03f)continue;
        gem(p,{.22f,.22f,.29f},rgb(0x75c7eb),SHELF,6,4,turn(X,Z,u*4+i),turn(Y,Z,u*4+i),Z,.24f);
    }
    if(drift>.09f){
        roller({0,0,.57f},Z,X,13.86f,.31f+.49f*drift,4.62f*t,402,true);
        float spray=ease(.24f,.71f,u);
        if(spray>.035f){
            jet({0,.08f,-2.16f},Y,4.16f*spray,gap*1.06f,1.31f*u,328);
            mist({0,1.04f,-1.91f},gap*.89f,1.64f*spray,337,false,12);
            jet({.24f,.09f,1.04f},Y,1.39f*spray,gap*.74f,1.91f*u,382);
        }
    }
    view.cold=vec(left+Y*.23f,.41f);
    view.hot=vec(fist,.094f+.86f*sink);
}
void aftershock(float u){
    float m=smooth(u),r=ease(.04f,.81f,u);
    V here={-.14f,.6f,-.16f};
    V cam={-8.84f+4.63f*u,6.81f+m*3.35f,15.81f+u*1.54f};
    establish(cam,here+Y*.19f,43,.054f-.17f*u,.13f,.04f*(1-u));
    view.weather.x=.0f;
    shelfSide(-1,.137f+u*.31f,.54f,-7.89f,21.63f,6.34f,0,35);
    shelfSide(1,.137f+u*.31f,.55f,-6.72f,28.17f,9.74f,1.43f,50);
    for(int i=0;i<8;i++){
        V top={5.14f+1.37f*sn(i+99),.55f,-2.31f*i+2.2f};
        crag(top,Y*(.67f+.57f*rnd(193*i)),Z,X,1.44f,1.09f,true,91+i);
        if(i%2==0)mist(top+Y*.54f,1.21f,2.46f+1.71f*rnd(i+9),295+i*31,true,16);
    }
    V edge=norm(-X+.25f*Y-.26f*Z);
    floe(here+edge*3.58f+Y*.031f,edge,norm(cross(edge,Y)),norm(Y+.25f*X),7.06f,.87f,.79f,662);
    for(int i=0;i<11;i++){
        V d=turn(-X,Y,i*.37f-2.03f);
        V p=here+d*(1.51f+r*6.44f);
        float amount=sinf(kPi*sat(u*1.07f-.16f*rnd(i)));
        jet(p,d*.48f+Y,amount*(1.59f+1.72f*rnd(i+34)),.83f,r*.88f,853+i);
    }
    jet(here,Y,.86f+3.74f*r,1.09f,r,111);
    view.hot=vec(here,1.12f*(1-r));
    view.cold=vec(here,.37f);
    view.fx.z=.838f*(1-ease(.017f,.045f,u));
}
