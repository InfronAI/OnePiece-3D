// A field of fractured floes. The top and the cliff face are joined along
// the same edge. A slab can pitch, split or be shot from underneath.
float notch(float u,int seed){
    return .59f*sin(u*9.23f+seed*.34f)+.27f*sin(u*23.31f+seed*.19f)+.14f*cos(u*49+seed);
}
void floe(V top,V across,V along,V normal,float width,float depth,float thick,int seed,bool fire=false,float rough=.11f){
    if(width<.004f||depth<.004f||thick<.003f)return;
    float dim=min(width,depth);
    V surface=rgb(fire?0x372c3a:0x8bd5ee);
    int topMat=fire?BASALT:SURFACE;
    auto pos=[&](float x,float z){
        float off=notch(x,seed)*.47f+notch(z,seed+59)*.53f;
        float dx=rough*(notch(z,seed+91)*(.46f+x*.31f)+.11f*off);
        float dz=rough*notch(x,seed-28)*(.51f-z*.28f);
        return top+across*((x-.5f)*width+dim*dx)+along*((z-.5f)*depth+dim*dz)
             +normal*(rough*thick*(off+.15f*sin(27*(x+z))));
    };
    constexpr int N=14;
    V prev[N+1]{};
    for(int i=0;i<=N;i++){
        V prior{},old{};
        for(int j=0;j<=N;j++){
            float x=float(j)/N,z=float(i)/N;
            V pt=pos(x,z),stale=prev[j];
            if(j&&i){
                V k=surface*(.87f+.156f*rnd(i*19+j+seed));
                quad(old,stale,pt,prior,k,topMat);
            }
            prev[j]=pt;old=stale;prior=pt;
        }
    }
    V bot=top-normal*thick;
    for(int edge=0;edge<4;edge++){
        V v0{},v1{},v2{},v3{};
        for(int j=0;j<=N;j++){
            float u=float(j)/N;
            V p=edge==0?pos(u,0):edge==1?pos(1,u):edge==2?pos(1-u,1):pos(0,1-u);
            int k=seed*29+(edge*N+j)%(4*N);
            V radial=norm(p-top);
            float w=thick*(.84f+.29f*rnd(k));
            V q=p-normal*(w*(.074f+.16f*rnd(k+76)))+radial*(w*(.047f+rough*.54f*sn(k)));
            V r=p-normal*w*(.66f+.149f*sn(k*3))-radial*(w*rough*sn(k+29));
            V b=p-normal*w-radial*(.22f*w);
            if(j){
                float v=rnd(k+191);
                V pigment=fire?rgb(0x342637):mix(rgb(0x267eb1),rgb(0xbceafa),v);
                int mat=fire?BASALT:SHELF;
                quad(v0,p,q,v1,fire?pigment:rgb(0xb7edff),mat);
                quad(v1,q,r,v2,pigment,mat);
                quad(v2,r,b,v3,pigment*.79f,mat);
                tri(v3,b,bot,pigment*.72f,mat);
                if(!fire&&j%3==0){
                    V rim=radial*min(.019f,thick*.014f);
                    brush(p+rim,q+rim*1.45f,r+rim,.006f*thick,rgb(0xbfecff),EYE,9,1);
                }
            }
            v0=p;v1=q;v2=r;v3=b;
        }
    }
}
void crag(V root,V height,V across,V inward,float w,float depth,bool fire,int seed){
    V axis=norm(height);
    float h=len(height);
    if(h<.003f)return;
    V peak=root+height;
    V old[6]{};
    constexpr int facets=11;
    for(int i=0;i<=facets;i++){
        int k=i%facets;int id=seed+63*k;
        float a=tau*k/facets;
        V rad=across*(w*cos(a))+inward*(depth*sin(a));
        float ridge=sn(id)*.096f+cos(a)*.14f;
        V row[6]={root+rad*(1.13f+.24f*sn(id+1)),root+rad*(1.18f+.26f*sn(id+7))+height*(.26f+.2f*sn(id+11)),
            root+rad*(.91f+.17f*sn(id+2))+height*(.59f+.13f*sn(id+33)),
            root+rad*(.81f+.11f*sn(id+66))+height*(.79f+ridge),
            root+rad*(.62f+.12f*sn(id+8))+height*(.92f+ridge*.57f),
            peak+rad*(.29f+.12f*sn(id+72))+height*ridge*.26f};
        if(i){
            for(int layer=0;layer<5;layer++){
                float v=.28f+.12f*layer+.21f*sn(id+layer*33);
                V pigment=fire?rgb(0x393142):mix(rgb(0x086198),rgb(0xc0e9f8),v);
                quad(old[layer],row[layer],row[layer+1],old[layer+1],pigment,fire?BASALT:SHELF);
            }
            tri(old[5],row[5],peak+axis*(.044f*h),fire?rgb(0x1d2036):rgb(0xc4f5ff),fire?BASALT:SURFACE);
            if(!fire&&k%2){
                float r=min(w,h)*.005f;
                V off=norm(rad)*.016f;
                for(int l=1;l<5;l++)slash(row[l]+off,row[l+1]+off,r,rgb(0xace3ff),EYE);
            }
        }
        for(int l=0;l<6;l++)old[l]=row[l];
    }
}
void bank(int sign,float x,float length,float height,float progress=1,float z0=0,bool allIce=false){
    bool fire=sign>0&&!allIce;
    const float step=length/14.f;
    for(int j=0;j<16;j++){
        int k=301+37*j+(sign>0?739:0);
        float grow=.055f+.945f*ease(0,.57f,progress-.31f*rnd(k+532));
        float h=height*(.57f+.57f*rnd(k+210))*grow;
        float r=min(height*.253f,x*.228f);
        float z=z0+step*(j-11.61f);
        float outward=sign*(.13f+.21f*sn(k+716));
        V a={sign*(x+r*.71f*sn(k*51)),-.063f-.123f*h,z};
        V b=Y*(h*1.22f)+X*(h*outward)+Z*(step*.38f*sn(k+41));
        crag(a,b,Z,X*sign,step*1.04f,r*1.31f,fire,k);
        if(fire){
            crag(a+X*sign*r*1.2f-Z*.34f*step,b*(1.f+.48f*rnd(k)),Z,X*sign,step*1.09f,r*1.46f,true,k+1193);
            if(j%3==1)mist(a+Y*(h*.68f)+X*(sign*r*.37f),step*.92f,height*(.68f+.38f*rnd(k)),k,true,10);
            for(int i=0;i<3;i++){
                V v=a+Z*(step*.49f*sn(k+i+53))-X*sign*r*1.1f+Y*h*.29f;
                V c=v+X*(outward*h*.61f)+Y*(h*(.19f+.56f*rnd(k+i+11)));
                brush(v,mix(v,c,.65f)+Z*(.36f*sn(k+i)),c,min(.041f,r*.048f),rgb(red),EMBER,8,1);
            }
        }else{
            V near=a-X*sign*r*.59f+Z*step*.48f;
            crag(near,b*(.43f+.34f*rnd(k+3)),Z,X*sign,step*.79f,r*.95f,false,k+613);
            if(j%3)crystal(near+Y*.06f,near+b*.83f-X*sign*r*.63f,r*.38f,sn(k),k+97);
        }
    }
}
void coast(float scale=1,float spread=1){
    bank(-1,6*spread,24*scale,4.1f*scale);
    bank(1,6.7f*spread,24*scale,3.48f*scale);
}
