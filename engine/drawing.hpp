// Camera-independent contours, smooth normals and swept solids for people,
// fabric and creatures. Every vertex lives in the same 3D space as the action.
struct Point { V p,n; };
void patch(Point a,Point b,Point c,Point d,V color,int mat){
    const Q k=vec(color,float(mat));
    auto push=[&](Point v){vertices.push_back({v.p,v.n,k});};
    push(a);push(b);push(c);push(a);push(c);push(d);
}
static V sideOf(V axis,V ref){
    if(fabsf(dot(axis,ref))>.985f)ref=fabsf(axis.y)<.85f?Y:X;
    return norm(cross(axis,ref));
}
static V bez(V a,V b,V c,V d,float u){
    float m=1-u;
    return a*(m*m*m)+b*(3*m*m*u)+c*(3*m*u*u)+d*(u*u*u);
}
static V bez(V a,V b,V c,float u){return a*sq(1-u)+b*(2*(1-u)*u)+c*sq(u);}
void brush(V a,V b,V c,float weight,V color,int mat=PEN,int n=7,float taper=.6f){
    V prev1=O,prev2=O;
    for(int i=0;i<=n;i++){
        float u=float(i)/n;
        V p=bez(a,b,c,u);
        V tangent=mix(b-a,c-b,u);
        V off=norm(cross(tangent,eye-p))*weight*(1-taper*sq(2*u-1));
        if(i>0)quad(prev1,prev2,p+off,p-off,color,mat);
        prev1=p-off;prev2=p+off;
    }
}
struct Ring {float z,r,d,offset=0;};
void loom(V a,V b,V reference,std::initializer_list<Ring> profile,V c,int mat,
          int count=14,float folds=0,float twist=0,float seed=0){
    V axis=norm(b-a);
    if(len(axis)<.01f)return;
    V x=sideOf(axis,reference),y=cross(x,axis);
    Point prev[48]{};
    count=std::clamp(count,4,48);
    int row=0;
    for(auto it=profile.begin();it!=profile.end();it++){
        const Ring &ring=*it;
        const Ring &bef=it==profile.begin()?*it:*(it-1),&aft=(it+1==profile.end())?*it:*(it+1);
        float slope=(aft.r-bef.r)/max(.0001f,(aft.z-bef.z)*len(b-a));
        V origin=mix(a,b,ring.z)+y*ring.offset;
        Point first=prev[0],last={},past={};
        for(int j=0;j<=count;j++){
            int k=j%count;
            float theta=tau*k/count+twist*ring.z;
            float ripple=folds*(.69f*sin(theta*5+ring.z*3.5f+seed)+.28f*cos(theta*9-ring.z*6));
            V p=origin+(x*ring.r*cos(theta)+y*ring.d*sin(theta))*(1+ripple);
            float ang=theta+.32f*folds*sin(theta*5-ring.z*5);
            V normal=norm(x*(cos(ang)*ring.d)+y*(sin(ang)*ring.r)-axis*(ring.d*slope));
            if(len(normal)<.1f)normal=axis*(ring.z>.5f?1.f:-1.f);
            Point now={p,normal},before=k==0?first:prev[k];
            if(j&&row)patch(last,now,before,past,c,mat);
            if(j&&(!row||it+1==profile.end()))tri(p,last.p,origin,c,mat,axis);
            if(j<count)prev[j]=now;
            past=before;last=now;
        }
        row++;
    }
}
void oval(V center,V size,V c,int mat,V x=X,V y=Y,V z=Z,int count=14,int rows=8){
    Point prev[40]{};count=std::clamp(count,4,40);
    size=simd_max(size,V{.00001f,.00001f,.00001f});
    for(int i=0;i<=rows;i++){
        float a=kPi*(float(i)/rows-.5f);
        Point first=prev[0],last={},past={};
        for(int k=0;k<=count;k++){
            int j=k%count;float b=tau*j/count;
            float dx=cos(a)*cos(b),dy=sin(a),dz=cos(a)*sin(b);
            V p=center+x*(size.x*dx)+y*(size.y*dy)+z*(size.z*dz);
            V normal=norm(x*(dx/size.x)+y*(dy/size.y)+z*(dz/size.z));
            Point now{p,normal},before=!j?first:prev[j];
            if(i&&k)patch(last,now,before,past,c,mat);
            if(k<count)prev[j]=now;
            past=before;last=now;
        }
    }
}
// Curved locks, feathers and tapered crests, built as solid four-sided strips.
void blade(V root,V control,V tip,V widthAxis,V normal,float w,V col,int mat,int n=7,float bow=.33f){
    V top=O,low=O,p1=O,p2=O;
    for(int i=0;i<=n;i++){
        float v=float(i)/n;
        V mid=bez(root,control,tip,v);
        float wi=w*(.69f+.68f*sin(kPi*v))*(1-v);
        V k=normal*wi*bow,A=mid+widthAxis*wi,B=mid-widthAxis*wi;
        if(i){
            quad(p1,A,mid+k,top,col,mat);
            quad(top,mid+k,B,p2,col*.86f,mat);
            quad(low,mid-k,A,p1,col*.73f,mat);
            quad(p2,B,mid-k,low,col*.63f,mat);
        }
        top=mid+k;low=mid-k;p1=A;p2=B;
    }
}
