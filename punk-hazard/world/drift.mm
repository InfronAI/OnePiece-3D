#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include "harbour.hpp"
#include "below.hpp"
#include "aerosol.hpp"

using Pipeline=id<MTLRenderPipelineState>;
using Texture=id<MTLTexture>;
using Commands=id<MTLCommandBuffer>;
using Encoder=id<MTLRenderCommandEncoder>;
using Depth=id<MTLDepthStencilState>;
using Buffer=id<MTLBuffer>;
static void check(bool ok,NSString *msg){if(!ok)throw std::runtime_error(msg.UTF8String ?:"Metal operation failed");}

struct Model {
    Buffer verts,idx;
    NSUInteger count=0;
    void load(const Mesh &m,id<MTLDevice> gpu){
        count=m.faces.size();
        if(!count)return;
        size_t vs=m.vertices.size()*sizeof(Vertex),is=count*sizeof(unsigned);
        if(verts.length<vs)verts=[gpu newBufferWithLength:vs+32768 options:MTLResourceStorageModeShared];
        if(idx.length<is)idx=[gpu newBufferWithLength:is+32768 options:MTLResourceStorageModeShared];
        memcpy(verts.contents,m.vertices.data(),vs);
        memcpy(idx.contents,m.faces.data(),is);
    }
    void draw(Encoder out){
        if(count==0)return;
        [out setVertexBuffer:verts offset:0 atIndex:3];
        [out drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:count indexType:MTLIndexTypeUInt32 indexBuffer:idx indexBufferOffset:0];
    }
};
constexpr auto HDR=MTLPixelFormatRGBA16Float;
constexpr auto ZBUF=MTLPixelFormatDepth32Float;
struct Lens {
    int w,h,q,size,shadowResolution,localResolution;
    NSUInteger pitch;
    id<MTLDevice> gpu;
    id<MTLCommandQueue> queue;
    id<MTLLibrary> lib;
    id<MTLComputePipelineState> cut,accumulate;
    int samples=1;
    float shutter=.47f,fps=24.f;
    Texture atlas,land,farMap,localMap,zbuf,color,canvas,final,mirror,reflectDepth,integrate;
    Buffer readback,depthPixels,media;
    std::vector<Puff> puffs;
    bool measure=getenv("DRIFT_SURVEY")!=nullptr;
    Pipeline sunGround,sunSolid,world,solid,ocean,backdrop,develop,publish,dust,submerged,ceiling;
    Depth solar,depth,atInf;
    Model district,current;
    Mesh transient;
    Lens(int width,int height,int quality):w(width),h(height),q(quality){
        gpu=MTLCreateSystemDefaultDevice();
        check(gpu!=nil,@"Metal device not found");
        queue=[gpu newCommandQueue];
        size=q>=2?1536:q?1024:672;
        shadowResolution=q>=2?3072:q?2048:1536;
        localResolution=q>=2?2048:q?1536:1024;
        pitch=(4*w+255)&~255;
        NSError *failure=nil;
        NSMutableString *src=[NSMutableString new];
        for(NSString *name in @[@"core.metal",@"basin.metal",@"weather.metal",@"ocean.metal",@"light.metal",@"optics.metal",@"plumes.metal",@"brine.metal"]){
            NSString *text=[NSString stringWithContentsOfFile:name encoding:NSUTF8StringEncoding error:&failure];
            check(text!=nil,[failure localizedDescription]);
            [src appendFormat:@"\n#line 1 \"%@\"\n%@\n",name,text];
        }
        lib=[gpu newLibraryWithSource:src options:nil error:&failure];
        check(lib!=nil,[failure localizedDescription]);
        cut=[gpu newComputePipelineStateWithFunction:[lib newFunctionWithName:@"basin"] error:&failure];
        check(cut!=nil,[failure localizedDescription]);
        accumulate=[gpu newComputePipelineStateWithFunction:[lib newFunctionWithName:@"accumulate"] error:&failure];
        check(accumulate!=nil,[failure localizedDescription]);
        if(auto *e=getenv("DRIFT_SAMPLES"))samples=std::clamp(atoi(e),1,96);
        if(auto *e=getenv("DRIFT_SHUTTER"))shutter=std::clamp(float(atof(e)),0.f,.95f);
        if(auto *e=getenv("DRIFT_FPS"))fps=std::clamp(float(atof(e)),1.f,144.f);
        if(measure)samples=1;
        sunGround=drawPipe(@"groundSun",nil,MTLPixelFormatInvalid,true);
        sunSolid=drawPipe(@"surveySun",nil,MTLPixelFormatInvalid,true);
        world=drawPipe(@"ground",@"gallery",HDR,true);
        solid=drawPipe(@"survey",@"gallery",HDR,true);
        submerged=drawPipe(@"survey",@"kelvin",HDR,true);
        ceiling=drawPipe(@"cover",@"surfaceLight",HDR,true);
        ocean=drawPipe(@"water",@"oceanPass",HDR,true);
        backdrop=drawPipe(@"cover",@"skyPass",HDR,true);
        dust=drawPipe(@"drift",@"plumeLight",HDR,false,true);
        develop=drawPipe(@"cover",@"develop",HDR,false);
        publish=drawPipe(@"cover",@"printFrame",MTLPixelFormatBGRA8Unorm,false);
        solar=depthSetup(MTLCompareFunctionLessEqual,true);
        depth=depthSetup(MTLCompareFunctionGreaterEqual,true);
        atInf=depthSetup(MTLCompareFunctionGreaterEqual,false);
        atlas=texture(512,512,MTLPixelFormatRGBA8Unorm,false,true);
        std::vector<uint8_t> texels(512*512*4);
        for(uint32_t i=0;i<512*512;++i){
            auto addr=(((((i>>9)+17)&511)<<9)|((i+37)&511));
            texels[4*i]=hash32(i+1892)&255;
            texels[4*i+1]=hash32(addr+1892)&255;
            texels[4*i+2]=hash32(i+1347093)&255;
            texels[4*i+3]=hash32(i+7742517)&255;
        }
        [atlas replaceRegion:MTLRegionMake2D(0,0,512,512) mipmapLevel:0 withBytes:texels.data() bytesPerRow:2048];
        land=texture(size,size,HDR,false,false,true);
        farMap=texture(shadowResolution,shadowResolution,ZBUF);
        localMap=texture(localResolution,localResolution,ZBUF);
        zbuf=texture(w,h,ZBUF);color=texture(w,h,HDR);
        mirror=texture(w/2,h/2,HDR,true);
        reflectDepth=texture(w/2,h/2,ZBUF);
        canvas=texture(w,h,HDR,true);final=texture(w,h,MTLPixelFormatBGRA8Unorm);
        if(samples>1){
            integrate=texture(w,h,HDR,true,false,true);
        }
        readback=[gpu newBufferWithLength:pitch*h options:MTLResourceStorageModeShared];
        if(measure)depthPixels=[gpu newBufferWithLength:pitch*h options:MTLResourceStorageModeShared];
        Mesh island;
        drydock(island);
        district.load(island,gpu);
        fprintf(stderr,"Metal %s    %dx%d q%d    %.1f MiB   %zu built triangles\n",
        gpu.name.UTF8String,w,h,q,gpu.currentAllocatedSize/1048576.,island.faces.size()/3);
    }
    Texture texture(int w,int h,MTLPixelFormat fmt,bool mips=false,bool shared=false,bool write=false){
        auto *d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:w height:h mipmapped:mips];
        d.storageMode=shared?MTLStorageModeShared:MTLStorageModePrivate;
        d.usage=MTLTextureUsageShaderRead|MTLTextureUsageRenderTarget|(write?MTLTextureUsageShaderWrite:MTLTextureUsageUnknown);
        auto to=[gpu newTextureWithDescriptor:d];
        check(to!=nil,@"Unable to allocate texture");
        return to;
    }
    Depth depthSetup(MTLCompareFunction compare,bool write){
        auto *d=[MTLDepthStencilDescriptor new];d.depthWriteEnabled=write;d.depthCompareFunction=compare;
        return [gpu newDepthStencilStateWithDescriptor:d];
    }
    Pipeline drawPipe(NSString* vs,NSString* fs,MTLPixelFormat fmt,bool z,bool composite=false){
        auto *desc=[MTLRenderPipelineDescriptor new];
        desc.vertexFunction=[lib newFunctionWithName:vs];
        if(fs){
            desc.fragmentFunction=[lib newFunctionWithName:fs];
            auto ca=desc.colorAttachments[0];ca.pixelFormat=fmt;
            if(composite){
                ca.blendingEnabled=YES;
                ca.sourceRGBBlendFactor=MTLBlendFactorOne;
                ca.destinationRGBBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
                ca.sourceAlphaBlendFactor=MTLBlendFactorOne;
                ca.destinationAlphaBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
            }
        }
        if(z)desc.depthAttachmentPixelFormat=ZBUF;
        NSError *error=nil;
        auto result=[gpu newRenderPipelineStateWithDescriptor:desc error:&error];
        check(result!=nil,error.localizedDescription);
        return result;
    }
    Encoder pass(Commands cmd,Texture target,Texture depthBuffer,const Frame& f){
        auto *desc=[MTLRenderPassDescriptor renderPassDescriptor];
        if(target){
            auto a=desc.colorAttachments[0];
            a.texture=target;a.loadAction=MTLLoadActionDontCare;a.storeAction=MTLStoreActionStore;
        }
        if(depthBuffer) {
            auto z=desc.depthAttachment;z.texture=depthBuffer;
            z.loadAction=MTLLoadActionClear;z.storeAction=MTLStoreActionStore;
            z.clearDepth=target==nil?1.:0.;
        }
        auto enc=[cmd renderCommandEncoderWithDescriptor:desc];
        [enc setVertexBytes:&f length:sizeof(f) atIndex:0];
        [enc setFragmentBytes:&f length:sizeof(f) atIndex:0];
        return enc;
    }
    void surface(Encoder enc,Pipeline terr,Pipeline structure,bool town=true){
        [enc setVertexTexture:land atIndex:0];
        [enc setRenderPipelineState:terr];
        [enc drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:size*2 instanceCount:size-1];
        if(town){
            [enc setRenderPipelineState:structure];
            district.draw(enc);current.draw(enc);
        }
    }
    void shadow(Commands cmd,const Frame &f,Texture target,F4 field){
        Encoder enc=pass(cmd,nil,target,f);
        [enc setVertexBytes:&field length:sizeof(field) atIndex:1];
        [enc setDepthStencilState:solar];
        [enc setDepthBias:0.000002 slopeScale:1.46 clamp:.00044];
        surface(enc,sunGround,sunSolid);
        [enc endEncoding];
    }
    void inverted(Commands cmd,Frame f){
        f.eye.y=-f.eye.y;f.look.y=-f.look.y;
        f.up.y=-f.up.y;f.right.y=-f.right.y;
        f.chart.z=-1.f;
        auto enc=pass(cmd,mirror,reflectDepth,f);
        [enc setDepthStencilState:depth];
        [enc setFragmentTexture:atlas atIndex:0];
        [enc setFragmentTexture:land atIndex:1];
        [enc setFragmentTexture:farMap atIndex:2];
        [enc setFragmentTexture:localMap atIndex:3];
        surface(enc,world,solid);
        [enc setDepthStencilState:atInf];
        [enc setRenderPipelineState:backdrop];
        [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        [enc endEncoding];
        auto mip=[cmd blitCommandEncoder];
        [mip generateMipmapsForTexture:mirror];
        [mip endEncoding];
    }
    void triptych(Commands cmd,const Frame &f){
        if(f.lens.y==16){
            auto enc=pass(cmd,color,zbuf,f);
            [enc setDepthStencilState:depth];[enc setFragmentTexture:atlas atIndex:0];
            [enc setRenderPipelineState:submerged];current.draw(enc);
            [enc setDepthStencilState:atInf];[enc setRenderPipelineState:ceiling];
            [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
            [enc endEncoding];
            return;
        }
        auto disc=[cmd computeCommandEncoder];
        [disc setComputePipelineState:cut];
        [disc setBytes:&f length:sizeof(f) atIndex:0];
        [disc setTexture:atlas atIndex:0];
        [disc setTexture:land atIndex:1];
        [disc dispatchThreads:MTLSizeMake(size,size,1) threadsPerThreadgroup:MTLSizeMake(16,16,1)];
        [disc endEncoding];
        shadow(cmd,f,farMap,f.shadow);
        shadow(cmd,f,localMap,f.nearSun);
        inverted(cmd,f);
        auto enc=pass(cmd,color,zbuf,f);
        [enc setDepthStencilState:depth];
        [enc setFragmentTexture:atlas atIndex:0];
        [enc setFragmentTexture:land atIndex:1];
        [enc setFragmentTexture:farMap atIndex:2];
        [enc setFragmentTexture:localMap atIndex:3];
        surface(enc,world,solid);
        [enc setRenderPipelineState:ocean];
        [enc setFragmentTexture:mirror atIndex:4];[enc setFragmentTexture:reflectDepth atIndex:5];
        uint32_t sea[2]={uint32_t(q>0?396:278),uint32_t(q>0?1152:736)};
        [enc setVertexBytes:sea length:sizeof(sea) atIndex:2];
        [enc drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:(sea[1]+1)*2 instanceCount:sea[0]];
        [enc setDepthStencilState:atInf];
        [enc setRenderPipelineState:backdrop];
        [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        [enc endEncoding];
    }
    void plate(Commands cmd,const Frame& f){
        auto enc=pass(cmd,canvas,nil,f);
        [enc setRenderPipelineState:develop];
        [enc setFragmentTexture:color atIndex:0];
        [enc setFragmentTexture:zbuf atIndex:1];
        [enc setFragmentTexture:atlas atIndex:2];
        [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        if(!puffs.empty()){
            [enc setRenderPipelineState:dust];
            [enc setVertexBuffer:media offset:0 atIndex:4];
            [enc setFragmentTexture:zbuf atIndex:0];
            [enc setFragmentTexture:atlas atIndex:1];
            [enc drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:4 instanceCount:puffs.size()];
        }
        [enc endEncoding];
    }
    void read(Commands cmd,const Frame &f){
        Texture result=(samples==1?canvas:integrate);
        auto mip=[cmd blitCommandEncoder];[mip generateMipmapsForTexture:result];[mip endEncoding];
        auto enc=pass(cmd,final,nil,f);
        [enc setRenderPipelineState:publish];
        [enc setFragmentTexture:result atIndex:0];[enc setFragmentTexture:atlas atIndex:1];
        [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];[enc endEncoding];
        auto blit=[cmd blitCommandEncoder];
        [blit copyFromTexture:final sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0)
           sourceSize:MTLSizeMake(w,h,1) toBuffer:readback destinationOffset:0 destinationBytesPerRow:pitch destinationBytesPerImage:pitch*h];
        if(measure){
            [blit copyFromTexture:zbuf sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0)
            sourceSize:MTLSizeMake(w,h,1) toBuffer:depthPixels destinationOffset:0 destinationBytesPerRow:pitch destinationBytesPerImage:pitch*h];
        }
        [blit endEncoding];
    }
    void add(Commands cmd,int sample){
        auto disc=[cmd computeCommandEncoder];
        float weight=1.f/float(sample+1);
        [disc setComputePipelineState:accumulate];
        [disc setBytes:&weight length:sizeof(weight) atIndex:0];
        [disc setTexture:canvas atIndex:0];
        [disc setTexture:integrate atIndex:1];
        [disc dispatchThreads:MTLSizeMake(w,h,1) threadsPerThreadgroup:MTLSizeMake(16,16,1)];
        [disc endEncoding];
    }
    static float halton(int i,int base){
        float p=1.f,u=0.f;
        while(i>0){p/=base;u+=float(i%base)*p;i/=base;}
        return u;
    }
    double render(float centre){
        double spent=0;
        for(int sample=0;sample<samples;sample++){ @autoreleasepool{
        float phase=(sample+.5f)/samples;
        int cutID=identify(centre);
        float t=std::clamp(centre+shutter*(phase-.5f)/fps,cuts[cutID].start,cuts[cutID].end-.00001f);
        float jx=0,jy=0;
        if(samples>1){
            jx=halton(sample+1,2)-.5f;
            jy=halton(sample+1,3)-.5f;
        }
        auto f=frame({t,w,h,size,q,jx,jy});
        if(samples>1 && (cutID==1 || cutID==15 || cutID==16)){
            float aperture=cutID==1?.0118f:.0056f;
            float focus=f.lens.z;
            if(cutID==1)focus-=.202f+ease(8.4f,9.79f,t)*.15f;
            if(cutID==15)focus-=.021f;
            if(cutID==16){aperture=.014f;focus-=.072f;}
            float a=2.399963f*sample;
            float r=aperture*sqrtf(phase);
            float u=r*cosf(a),v=r*sinf(a);
            f.eye.xyz+=f.right.xyz*u+f.up.xyz*v;
            f.film.z+=u/focus*w/(2*f.right.w);
            f.film.w+=v/focus*h/(2*f.look.w);
        }
        transient.vertices.clear();transient.faces.clear();
        if(f.lens.y==16)below::build(transient,t);
        else dynamics(transient,f);
        current.load(transient,gpu);
        puffs.clear();if(f.lens.y!=16)atmosphere(puffs,f);
        if(!puffs.empty()){
            size_t len=puffs.size()*sizeof(Puff);
            if(media.length<len)media=[gpu newBufferWithLength:len+32768 options:MTLResourceStorageModeShared];
            memcpy(media.contents,puffs.data(),len);
        }
        auto cmd=[queue commandBuffer];
        triptych(cmd,f);
        plate(cmd,f);
        if(samples>1)add(cmd,sample);
        if(sample+1==samples)read(cmd,f);
        [cmd commit];[cmd waitUntilCompleted];
        check(cmd.status==MTLCommandBufferStatusCompleted,cmd.error.localizedDescription);
        spent+=cmd.GPUEndTime-cmd.GPUStartTime;
        if(sample+1<samples)continue;
        if(measure){
            const float *buf=(const float*)depthPixels.contents;
            std::vector<float>a,b;
            float mx=0,mc=0;
            for(int i=0;i<h;i+=2)for(int j=0;j<w;j+=2){
                float z=buf[i*pitch/4+j];
                mx=max(z,mx);a.push_back(z);
                if(abs(i-h/2)<.163*h && abs(j-w/2)<.17*w){
                    mc=max(z,mc);b.push_back(z);
                }
            }
            std::sort(a.begin(),a.end());std::sort(b.begin(),b.end());
            auto at=[&](float z){return min(50000.f,f.up.w/max(.000001f,z));};
            printf("%.5f %d %.6g %.6g %.6g %.6g %.6g %.6g %.6g\n",t,identify(t),at(mx),at(a[a.size()*97/100]),at(a[a.size()/2]),at(mc),at(b[b.size()/2]),f.lens.z,f.eye.y);
            return cmd.GPUEndTime-cmd.GPUStartTime;
        }
        const char *ptr=(const char *)readback.contents;
        for(int i=0;i<h;i++)
            if(fwrite(ptr+pitch*i,4,w,stdout)!=size_t(w))throw std::runtime_error("Bad output stream");
        }}
        return spent;
    }
};
int main(int argc,const char **argv){
    @autoreleasepool{
        try{
            if(argc<5)throw std::runtime_error("usage: drift width height quality second [second ...]");
            int w=atoi(argv[1]),h=atoi(argv[2]),q=atoi(argv[3]);
            if(w<32||h<32||w>7680||h>4320||q<0||q>3)throw std::runtime_error("invalid render target");
            Lens l(w,h,q);
            for(int i=4;i<argc;++i){ @autoreleasepool{
                float t=std::stof(argv[i]);
                auto start=std::chrono::steady_clock::now();
                double sec=l.render(t);
                double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
                fprintf(stderr,"%7.3f    GPU %.2f ms    wall %.2f ms\n",t,sec*1000.,elapsed*1000.);
            }}
        }catch(const std::exception &e){
            fprintf(stderr,"drift: %s\n",e.what());return 1;
        }
    }
    return 0;
}
