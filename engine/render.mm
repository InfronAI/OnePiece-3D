#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include "scene.hpp"
#include "direction.hpp"
#include "lighting.hpp"
#include <chrono>

static void require(bool flag, NSString *why){
    if(!flag)throw std::runtime_error(why.UTF8String ?: "Metal failure");
}
static const int chunk=4;
struct Film {
    Lighting lights{"film/light-render.csv"};
    Lighting pass{"film/trim-render.csv",true};
    id<MTLDevice> gpu;
    id<MTLCommandQueue> queue;
    id<MTLLibrary> lib;
    id<MTLRenderPipelineState> sky,solid,shell,air,post;
    id<MTLDepthStencilState> depthTest,depthRead;
    id<MTLTexture> paint,zbuf,noise;
    struct Slot {
        id<MTLBuffer> geometry, pixels, fog;
        id<MTLTexture> image;
        id<MTLCommandBuffer> cmd;
    } slots[chunk];
    int w,h;
    size_t pitch;
    Scene scene;
    id<MTLTexture> texture(MTLPixelFormat format,int tw,int th,bool mips=false,bool readable=false){
        auto *d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:format width:tw height:th mipmapped:mips];
        d.usage=MTLTextureUsageShaderRead|MTLTextureUsageRenderTarget;
        d.storageMode=readable?MTLStorageModeShared:MTLStorageModePrivate;
        return [gpu newTextureWithDescriptor:d];
    }
    id<MTLRenderPipelineState> pipeline(NSString *vert, NSString *frag,bool film=false,bool blend=false){
        auto *p=[MTLRenderPipelineDescriptor new];
        p.vertexFunction=[lib newFunctionWithName:vert];
        p.fragmentFunction=[lib newFunctionWithName:frag];
        p.colorAttachments[0].pixelFormat=film?MTLPixelFormatBGRA8Unorm:MTLPixelFormatRGBA16Float;
        if(!film)p.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
        if(blend){
            auto *color=p.colorAttachments[0];
            color.blendingEnabled=YES;
            color.sourceRGBBlendFactor=MTLBlendFactorSourceAlpha;
            color.destinationRGBBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
            color.sourceAlphaBlendFactor=MTLBlendFactorZero;
            color.destinationAlphaBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
        }
        NSError *e=nil;
        auto result=[gpu newRenderPipelineStateWithDescriptor:p error:&e];
        require(result!=nil,[e localizedDescription]);
        return result;
    }
    Film(int w,int h):w(w),h(h),pitch((w*4+255)&~255){
        gpu=MTLCreateSystemDefaultDevice();
        require(gpu!=nil,@"A Metal GPU is required");
        queue=[gpu newCommandQueue];
        NSError *e=nil;
        NSString *source=[NSString stringWithContentsOfFile:@"engine/paint.metal" encoding:NSUTF8StringEncoding error:&e];
        require(source!=nil,[e localizedDescription]);
        NSString *common=[NSString stringWithContentsOfFile:@"engine/color.metal" encoding:NSUTF8StringEncoding error:&e];
        require(common!=nil,[e localizedDescription]);
        lib=[gpu newLibraryWithSource:[common stringByAppendingString:source] options:nil error:&e];
        require(lib!=nil,[e localizedDescription]);
        sky=pipeline(@"screen",@"coast");
        solid=pipeline(@"project",@"cel");
        shell=pipeline(@"project",@"cel",false,true);
        air=pipeline(@"vapourQuad",@"atmosphere",false,true);
        post=pipeline(@"screen",@"grade",true);
        auto *dd=[MTLDepthStencilDescriptor new];
        dd.depthCompareFunction=MTLCompareFunctionLessEqual;
        dd.depthWriteEnabled=YES;
        depthTest=[gpu newDepthStencilStateWithDescriptor:dd];
        dd.depthWriteEnabled=NO;
        depthRead=[gpu newDepthStencilStateWithDescriptor:dd];
        paint=texture(MTLPixelFormatRGBA16Float,w,h,true);
        zbuf=texture(MTLPixelFormatDepth32Float,w,h);
        noise=texture(MTLPixelFormatRGBA8Unorm,512,512,false,true);
        std::vector<unsigned char> bytes(512*512*4);
        for(size_t i=0;i<bytes.size();i++)bytes[i]=(int)(rnd(i+100)*255);
        [noise replaceRegion:MTLRegionMake2D(0,0,512,512) mipmapLevel:0 withBytes:bytes.data() bytesPerRow:2048];
        for(auto &slot:slots){
            slot.image=texture(MTLPixelFormatBGRA8Unorm,w,h);
            slot.pixels=[gpu newBufferWithLength:pitch*h options:MTLResourceStorageModeShared];
        }
    }
    void flush(Slot& slot){
        if(!slot.cmd)return;
        [slot.cmd waitUntilCompleted];
        require(slot.cmd.status==MTLCommandBufferStatusCompleted,[slot.cmd.error localizedDescription]);
        const auto *p=(const char *)slot.pixels.contents;
        for(int y=0;y<h;y++)if(fwrite(p+pitch*y,4,w,stdout)!=size_t(w))throw std::runtime_error("Encoder pipe closed");
        slot.cmd=nil;
    }
    void draw(int n,int frame,const Shot &s,int fps,bool clay){
        auto &slot=slots[n%chunk];
        flush(slot);
        scene.begin(frame,fps,w,h,clay);
        scene.paint(s,frame,fps);
        scene.view.forward.w=clay?1:0;
        scene.view.light=(clay||fps!=60)?lights.neutral:lights.at(frame);
        scene.view.printGrade=(clay||fps!=60)?pass.neutral:pass.at(frame);
        auto &v=scene.vertices;
        size_t bytes=v.size()*sizeof(Vertex);
        if(bytes>slot.geometry.length)slot.geometry=[gpu newBufferWithLength:bytes+131072 options:MTLResourceStorageModeShared];
        if(bytes)memcpy(slot.geometry.contents,v.data(),bytes);
        id<MTLCommandBuffer> cmd=[queue commandBuffer];
        slot.cmd=cmd;
        auto *r=[MTLRenderPassDescriptor renderPassDescriptor];
        r.colorAttachments[0].texture=paint;
        r.colorAttachments[0].loadAction=MTLLoadActionDontCare;
        r.colorAttachments[0].storeAction=MTLStoreActionStore;
        r.depthAttachment.texture=zbuf;
        r.depthAttachment.loadAction=MTLLoadActionClear;
        r.depthAttachment.clearDepth=1;
        r.depthAttachment.storeAction=MTLStoreActionStore;
        auto enc=[cmd renderCommandEncoderWithDescriptor:r];
        [enc setFragmentBytes:&scene.view length:sizeof(View) atIndex:0];
        [enc setFragmentTexture:noise atIndex:0];
        [enc setRenderPipelineState:sky];
        [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        if(bytes){
            [enc setRenderPipelineState:solid];
            [enc setDepthStencilState:depthTest];
            [enc setVertexBuffer:slot.geometry offset:0 atIndex:0];
            [enc setVertexBytes:&scene.view length:sizeof(View) atIndex:1];
            size_t ordinary=std::min(scene.translucentStart,v.size());
            if(ordinary)[enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:ordinary];
            if(ordinary<v.size()){
                [enc setRenderPipelineState:shell];
                [enc setDepthStencilState:depthRead];
                [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:ordinary vertexCount:v.size()-ordinary];
            }
        }
        auto &veils=scene.veils;
        if(!veils.empty()){
            std::stable_sort(veils.begin(),veils.end(),[](const auto &a,const auto &b){return a.wind.z>b.wind.z;});
            size_t amount=veils.size()*sizeof(Scene::Vapour);
            if(slot.fog.length<amount)slot.fog=[gpu newBufferWithLength:amount+16384 options:MTLResourceStorageModeShared];
            memcpy(slot.fog.contents,veils.data(),amount);
            [enc setRenderPipelineState:air];
            [enc setDepthStencilState:depthRead];
            [enc setVertexBuffer:slot.fog offset:0 atIndex:0];
            [enc setVertexBytes:&scene.view length:sizeof(View) atIndex:1];
            [enc drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:4 instanceCount:veils.size()];
        }
        [enc endEncoding];
        auto b=[cmd blitCommandEncoder];
        [b generateMipmapsForTexture:paint];[b endEncoding];
        r=[MTLRenderPassDescriptor renderPassDescriptor];
        r.colorAttachments[0].texture=slot.image;
        r.colorAttachments[0].loadAction=MTLLoadActionDontCare;
        r.colorAttachments[0].storeAction=MTLStoreActionStore;
        enc=[cmd renderCommandEncoderWithDescriptor:r];
        [enc setRenderPipelineState:post];
        [enc setFragmentBytes:&scene.view length:sizeof(View) atIndex:0];
        [enc setFragmentTexture:noise atIndex:0];
        [enc setFragmentTexture:paint atIndex:1];
        [enc setFragmentTexture:zbuf atIndex:2];
        [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        [enc endEncoding];
        b=[cmd blitCommandEncoder];
        [b copyFromTexture:slot.image sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0)
            sourceSize:MTLSizeMake(w,h,1) toBuffer:slot.pixels destinationOffset:0
            destinationBytesPerRow:pitch destinationBytesPerImage:pitch*h];
        [b endEncoding];[cmd commit];
    }
};

int main(int argc,char **argv){
    @autoreleasepool {
        try{
            if(argc!=9 && argc!=10)throw std::runtime_error("Usage: film shots.csv fps width height first end stride clay [frame-list]");
            auto list=readShots(argv[1]);
            int fps=atoi(argv[2]),w=atoi(argv[3]),h=atoi(argv[4]);
            int first=atoi(argv[5]),end=atoi(argv[6]),step=atoi(argv[7]),n=0;
            if(first<0||end>list.back().end||first>=end||step<=0||fps<=0||w<32||h<32)throw std::runtime_error("Invalid render range");
            std::vector<int> frames;
            if(argc==10){
                std::stringstream input(argv[9]);std::string item;
                while(getline(input,item,',')){
                    int f=stoi(item);
                    if(f<first||f>=end)throw std::runtime_error("Frame outside requested range");
                    frames.push_back(f);
                }
                if(frames.empty())throw std::runtime_error("No frames selected");
            }else for(int f=first;f<end;f+=step)frames.push_back(f);
            Film film(w,h);
            auto then=std::chrono::steady_clock::now();
            for(int f : frames) @autoreleasepool {
                auto it=std::lower_bound(list.begin(),list.end(),f,[](const Shot &s,int frame){
                    return s.end<=frame;
                });
                film.draw(n++,f,*it,fps,atoi(argv[8]));
                if(n%90==0||n==1)fprintf(stderr,"frame %04d / %d  %s\n",f,end,it->slug.c_str());
            }
            for(int i=max(0,n-chunk);i<n;i++)film.flush(film.slots[i%chunk]);
            std::chrono::duration<double> total=std::chrono::steady_clock::now()-then;
            fprintf(stderr,"%d frames | %.2f s | %.1f fps\n",n,total.count(),n/total.count());
        }catch(std::exception &ex){fprintf(stderr,"%s\n",ex.what());return 1;}
    }
}
