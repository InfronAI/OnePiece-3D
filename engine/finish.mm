// The decoder writes whole BGRA source frames on stdin. The decision list
// specifies which source frame to display at each output tick. Frames are
// never blended across a cut. Output is a second, tightly packed BGRA pipe.
#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#include <simd/simd.h>
#include <cstdio>
#include <fstream>
#include <stdexcept>
#include <vector>
#include <chrono>
#include <cmath>
#include "debris.hpp"
#include "shelf.hpp"
#include "pinions.hpp"
#include "bastion.hpp"
#include "parry.hpp"
#include "delivery.hpp"
#include "ricochet.hpp"
#include "turnkick.hpp"
#include "splinters.hpp"
#include "skimming.hpp"
#include "intercept.hpp"
#include "counterturn.hpp"
#include "hatch.hpp"
#include "uplift.hpp"
#include "snap.hpp"
#include "breakline.hpp"
#include "bore.hpp"
#include "ridgerun.hpp"
#include "plunge.hpp"
#include "vault.hpp"
#include "downpour.hpp"
#include "shorebreak.hpp"
#include "whitecap.hpp"
#include "subglacial.hpp"
#include "breakoff.hpp"
#include "uphill.hpp"
#include "narrows.hpp"
#include "landfall.hpp"
#include "glide.hpp"
#include "gust.hpp"
#include "skydive.hpp"
#include "salvo.hpp"
#include "bowspray.hpp"
#include "reentry.hpp"
#include "shatter.hpp"
#include "clasp.hpp"
#include "rupture.hpp"
#include "takeoff.hpp"
#include "encase.hpp"
#include "outrush.hpp"
#include "hammerblow.hpp"
#include "lighting.hpp"

static void require(bool ok,NSString *why){
    if(!ok)throw std::runtime_error(why.UTF8String ?: "Metal failure");
}
// Compose the offline Metal library once per print. Failing at the
// include site gives the editor the missing module name before compilation.
static NSString *shader(NSString *name){
    NSError *error=nil;
    NSString *path=[NSString stringWithFormat:@"engine/%@.metal",name];
    NSString *body=[NSString stringWithContentsOfFile:path encoding:NSUTF8StringEncoding error:&error];
    require(body!=nil,error.localizedDescription);
    return body;
}
static NSString *insertModule(NSString *body,NSString *key,NSString *module){
    NSString *marker=[@"// " stringByAppendingString:key];
    require([body containsString:marker],[@"Missing Metal include " stringByAppendingString:key]);
    return [body stringByReplacingOccurrencesOfString:marker withString:module];
}
static NSString *printSource(){
    NSString *storm=insertModule(shader(@"storm"),@"SURGE",shader(@"surge"));
    NSString *flight=shader(@"flight");
    for(NSString *name in @[@"bastion",@"parry",@"delivery",@"ricochet",@"convergence",@"turnkick",@"hammerblow",@"outrush",@"encase",@"takeoff",@"rupture",@"clasp",@"reentry",@"salvo",@"bowspray",@"skydive",@"gust",@"glide",@"landfall",@"narrows",@"uphill",@"breakoff",@"subglacial",@"whitecap",@"shorebreak",@"downpour",@"vault",@"plunge",@"ridgerun",@"bore",@"breakline",@"snap",@"uplift",@"hatch",@"descent",@"counterturn",@"grip",@"intercept",@"skimming",@"splinters"])
        flight=insertModule(flight,name.uppercaseString,shader(name));
    NSString *rime=insertModule(shader(@"rime"),@"FLIGHT",flight);
    for(NSString *name in @[@"shelf",@"pinions"])
        rime=insertModule(rime,name.uppercaseString,shader(name));
    NSString *body=insertModule(shader(@"finish"),@"SURFACE_EFFECTS",storm);
    body=insertModule(body,@"MULTIPLANE",shader(@"hook"));
    for(NSString *name in @[@"breaker",@"overhang"])
        body=insertModule(body,name.uppercaseString,shader(name));
    body=insertModule(body,@"RIME",rime);
    NSString *base=[[shader(@"color") stringByAppendingString:shader(@"spray")] stringByAppendingString:body];
    if(sakugaPass())base=[@"#define SAKUGA_2D_PASS 1\n" stringByAppendingString:base];
    return performancePass()? [@"#define PERFORMANCE_PASS 1\n" stringByAppendingString:base] : base;
}
using P=simd_float4;
struct Cue{
    P trim;           // per-channel exposure, S curve
    P lens;           // center of crop, inverse magnification, rotation
    P action;         // output frame, ray blur, peripheral streaks, glow
    P hit;            // mode, exposed area, warmth, mix
    P light;          // dynamic light and saturation
    P pivot;          // impact center, exposure fade, vignette
    P printGrade;     // final colour bias and contrast
    P sampling;       // x: drawing phase, y: one-based clean plate, zero for single layer
};
struct Printer {
    Lighting lights{"film/light-anime.csv"};
    Lighting pass{"film/trim-anime.csv",true};
    static constexpr int N=3;
    struct Slot {
        id<MTLTexture> image;
        id<MTLBuffer> pixels,fragments,offsets,indices,prisms;
        id<MTLCommandBuffer> work;
        int index=-1;
    } slots[N];
    int iw,ih,w,h;
    Debris atmosphere;
    Rime crystal;
    Shelf shelf;
    Flight flight;
    id<MTLRenderPipelineState> raster;
    id<MTLDepthStencilState> depthState;
    id<MTLTexture> rimeColour,rimeDepth,rimeResolve,overlapResolve;
    id<MTLTexture> drawingMs,drawingResolve;
    int readIndex=-1,number=0;
    id<MTLDevice> device;
    id<MTLCommandQueue> queue;
    id<MTLComputePipelineState> compute;
    id<MTLTexture> eddies;
    std::vector<id<MTLTexture>> plates;
    std::vector<uint8_t> frame;
    Printer(int iw,int ih,int w,int h):iw(iw),ih(ih),w(w),h(h),atmosphere(w,h),frame(iw*ih*4){
        device=MTLCreateSystemDefaultDevice();
        require(device!=nil,@"Metal device missing");
        queue=[device newCommandQueue];
        NSError *e=nil;
        auto lib=[device newLibraryWithSource:printSource() options:nil error:&e];
        require(lib!=nil,e.localizedDescription);
        compute=[device newComputePipelineStateWithFunction:[lib newFunctionWithName:@"printFilm"] error:&e];
        require(compute!=nil,e.localizedDescription);
        auto spec=[MTLRenderPipelineDescriptor new];
        spec.vertexFunction=[lib newFunctionWithName:@"rimeVertex"];
        spec.fragmentFunction=[lib newFunctionWithName:@"rimeFragment"];
        spec.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA8Unorm;
        if(performancePass())spec.colorAttachments[1].pixelFormat=MTLPixelFormatRGBA16Float;
        spec.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
        spec.rasterSampleCount=4;
        raster=[device newRenderPipelineStateWithDescriptor:spec error:&e];
        require(raster!=nil,e.localizedDescription);
        auto z=[MTLDepthStencilDescriptor new];
        z.depthCompareFunction=MTLCompareFunctionLess;
        z.depthWriteEnabled=YES;
        depthState=[device newDepthStencilStateWithDescriptor:z];
        require(depthState!=nil,@"Cannot allocate prism depth state");
        // Fixed 64^3 lattice. Trilinear samples follow the three-dimensional
        // trajectories in the fluid shader. Never seed from the wall clock.
        auto volume=[MTLTextureDescriptor new];
        volume.textureType=MTLTextureType3D;
        volume.width=volume.height=volume.depth=64;
        volume.pixelFormat=MTLPixelFormatRGBA8Unorm;
        volume.storageMode=MTLStorageModeShared;
        volume.usage=MTLTextureUsageShaderRead;
        eddies=[device newTextureWithDescriptor:volume];
        require(eddies!=nil,@"Cannot allocate flow volume");
        std::vector<unsigned> lattice(64*64*64);
        unsigned state=0x1644af59u;
        for(auto& q:lattice){
            state^=state<<13;state^=state>>17;state^=state<<5;q=state;
        }
        [eddies replaceRegion:MTLRegionMake3D(0,0,0,64,64,64) mipmapLevel:0 slice:0
                  withBytes:lattice.data() bytesPerRow:256 bytesPerImage:16384];
        auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatBGRA8Unorm
                                                  width:iw height:ih mipmapped:YES];
        d.usage=MTLTextureUsageShaderRead;
        d.storageMode=MTLStorageModeShared;
        for(auto &s:slots){
            s.image=[device newTextureWithDescriptor:d];
            s.pixels=[device newBufferWithLength:w*h*4 options:MTLResourceStorageModeShared];
            require(s.image&&s.pixels,@"Could not allocate frame slot");
        }
    }
    // The render + compute pair is ordered on one queue. Only vertex data
    // needs buffering per slot as the CPU prepares the following shutter.
    bool crystals(Slot& s,id<MTLTexture> guard,Cue &params,bool overlap=false){
        int frame=int(params.action.x);
        if(frame>=3635&&frame<Reentry::first){
            auto location=Pinions::contact(frame);
            params.pivot.x=location.x;
            params.pivot.y=location.y;
        }
        if(frame>=Shelf::first&&frame<Shelf::stop)
            shelf.build(frame,float(w)/h,crystal.mesh);
        else if(frame>=Crossing::first&&frame<Crossing::stop)
            Crossing::build(frame,float(w)/h,flight,crystal.mesh);
        else if(!overlap&&frame>=Pinions::first&&frame<Reentry::first)
            Pinions::build(frame,params.lens,float(w)/h,crystal.mesh);
        else if(frame>=Flight::first&&frame<Flight::stop)
            flight.build(frame,float(w)/h,crystal.mesh);
        else if(frame>=Bastion::first&&frame<Bastion::stop)
            Bastion::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Parry::first&&frame<Parry::stop)
            Parry::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=TurnKick::first&&frame<TurnKick::stop)
            TurnKick::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Splinters::first&&frame<Splinters::stop)
            Splinters::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Ricochet::first&&frame<Ricochet::stop)
            Ricochet::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Skimming::first&&frame<Skimming::stop)
            Skimming::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Intercept::first&&frame<Intercept::stop)
            Intercept::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Grip::first&&frame<Counterturn::stop)
            Counterturn::build(frame,float(w)/h,flight,crystal.mesh,true);
        else if(frame>=Hatch::first&&frame<Hatch::stop)
            Hatch::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Uplift::first&&frame<Uplift::stop)
            Uplift::build(frame,float(w)/h,flight,crystal.mesh,params.lens,overlap);
        else if(frame>=Snap::first&&frame<Snap::stop)
            Snap::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Breakline::first&&frame<Breakline::stop)
            Breakline::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Bore::first&&frame<Bore::stop)
            Bore::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Pursuit::first&&frame<Pursuit::stop)
            Pursuit::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Plunge::first&&frame<Plunge::stop)
            Plunge::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Vault::first&&frame<Vault::stop)
            Vault::build(frame,float(w)/h,flight,crystal.mesh,overlap);
        else if(frame>=Downpour::first&&frame<Downpour::stop)
            Downpour::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Shorebreak::first&&frame<Shorebreak::stop)
            Shorebreak::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Whitecap::first&&frame<Whitecap::stop)
            Whitecap::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Subglacial::first&&frame<Subglacial::stop)
            Subglacial::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Breakoff::first&&frame<Breakoff::stop)
            Breakoff::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Uphill::first&&frame<Uphill::stop)
            Uphill::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=(overlap?Narrows::preRoll:Narrows::first)&&frame<Narrows::stop)
            Narrows::build(frame,float(w)/h,flight,crystal.mesh,overlap);
        else if(frame>=Landfall::first&&frame<Landfall::stop)
            Landfall::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Glide::first&&frame<Glide::stop)
            Glide::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Gust::first&&frame<Gust::stop)
            Gust::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Skydive::first&&frame<Skydive::stop)
            Skydive::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Bowspray::first&&frame<Bowspray::stop)
            Bowspray::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Salvo::first&&frame<Salvo::stop)
            Salvo::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=(overlap?Reentry::preRoll:Reentry::first)&&frame<Reentry::stop)
            Reentry::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Clasp::first&&frame<Clasp::stop)
            Clasp::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Rupture::first&&frame<Rupture::stop)
            Rupture::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Takeoff::first&&frame<Takeoff::stop)
            Takeoff::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Encase::first&&frame<Encase::stop)
            Encase::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Outrush::first&&frame<Outrush::stop)
            Outrush::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Confront::first&&frame<Confront::stop)
            Confront::build(frame,float(w)/h,flight,crystal.mesh);
        else if(frame>=Delivery::first&&frame<Delivery::stop)
            Delivery::build(frame,float(w)/h,flight,crystal.mesh,overlap);
        else if(params.sampling.y>.5f&&frame>=3754&&frame<3848){
            crystal.build(frame,params.lens,float(w)/h);
            Shatter::append(frame,params.lens,float(w)/h,flight,crystal);
        }
        else return false;
        if(!rimeResolve){
            auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm
                                                  width:w height:h mipmapped:NO];
            d.storageMode=MTLStorageModePrivate;
            d.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
            rimeResolve=[device newTextureWithDescriptor:d];
            d.textureType=MTLTextureType2DMultisample;
            d.sampleCount=4;
            d.usage=MTLTextureUsageRenderTarget;
            d.storageMode=MTLStorageModeMemoryless;
            rimeColour=[device newTextureWithDescriptor:d];
            d.pixelFormat=MTLPixelFormatDepth32Float;
            rimeDepth=[device newTextureWithDescriptor:d];
            require(rimeResolve&&rimeColour&&rimeDepth,@"Crystal targets unavailable");
            if(performancePass()){
                d.pixelFormat=MTLPixelFormatRGBA16Float;
                drawingMs=[device newTextureWithDescriptor:d];
                d.textureType=MTLTextureType2D;
                d.sampleCount=1;
                d.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
                d.storageMode=MTLStorageModePrivate;
                drawingResolve=[device newTextureWithDescriptor:d];
                require(drawingMs&&drawingResolve,@"Drawing targets unavailable");
            }
        }
        if(overlap&&!overlapResolve){
            auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm
                                                  width:w height:h mipmapped:NO];
            d.storageMode=MTLStorageModePrivate;
            d.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
            overlapResolve=[device newTextureWithDescriptor:d];
            require(overlapResolve!=nil,@"Could not allocate dissolve surface");
        }
        // A second exposure has its own vertex buffer. The command buffer
        // owns it until the extra pass has finished, even on random seeks.
        auto vertices=stage(overlap?nil:s.prisms,crystal.mesh);
        if(!overlap)s.prisms=vertices;
        auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
        auto layer=pass.colorAttachments[0];
        layer.texture=rimeColour;
        layer.resolveTexture=overlap?overlapResolve:rimeResolve;
        layer.storeAction=MTLStoreActionMultisampleResolve;
        layer.loadAction=MTLLoadActionClear;
        layer.clearColor=MTLClearColorMake(0,0,0,0);
        if(performancePass()){
            auto drawing=pass.colorAttachments[1];
            drawing.texture=drawingMs;
            drawing.resolveTexture=drawingResolve;
            drawing.loadAction=MTLLoadActionClear;
            drawing.storeAction=overlap?MTLStoreActionDontCare:MTLStoreActionMultisampleResolve;
            if(overlap)drawing.resolveTexture=nil;
            drawing.clearColor=MTLClearColorMake(0,0,0,0);
        }
        pass.depthAttachment.texture=rimeDepth;
        pass.depthAttachment.clearDepth=1;
        pass.depthAttachment.loadAction=MTLLoadActionClear;
        pass.depthAttachment.storeAction=MTLStoreActionDontCare;
        auto enc=[s.work renderCommandEncoderWithDescriptor:pass];
        [enc setRenderPipelineState:raster];
        [enc setDepthStencilState:depthState];
        [enc setVertexBuffer:vertices offset:0 atIndex:0];
        [enc setFragmentTexture:guard atIndex:0];
        [enc setFragmentBytes:&shelf.cues length:sizeof(Shelf::Cues) atIndex:0];
        [enc setFragmentTexture:eddies atIndex:1];
        [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:crystal.mesh.size()];
        [enc endEncoding];
        return true;
    }
    void readUnderpainting(){
        if(fread(frame.data(),1,frame.size(),stdin)!=frame.size())
            throw std::runtime_error("Missing underpainting");
        auto d=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatBGRA8Unorm
                                                        width:iw height:ih mipmapped:YES];
        d.usage=MTLTextureUsageShaderRead;
        d.storageMode=MTLStorageModeShared;
        id<MTLTexture> underpainting=[device newTextureWithDescriptor:d];
        require(underpainting!=nil,@"Cannot allocate underpainting");
        plates.push_back(underpainting);
        [underpainting replaceRegion:MTLRegionMake2D(0,0,iw,ih) mipmapLevel:0
                              withBytes:frame.data() bytesPerRow:iw*4];
        auto command=[queue commandBuffer];
        auto blit=[command blitCommandEncoder];
        [blit generateMipmapsForTexture:underpainting];
        [blit endEncoding];
        [command commit];
        [command waitUntilCompleted];
        require(command.status==MTLCommandBufferStatusCompleted,command.error.localizedDescription);
    }
    void flush(Slot &s){
        if(!s.work)return;
        [s.work waitUntilCompleted];
        require(s.work.status==MTLCommandBufferStatusCompleted,s.work.error.localizedDescription);
        if(fwrite(s.pixels.contents,4,w*h,stdout)!=size_t(w*h))throw std::runtime_error("Encoder closed early");
        s.work=nil;
    }
    template<typename T>
    id<MTLBuffer> stage(id<MTLBuffer> buffer,const std::vector<T>& data){
        size_t bytes=sizeof(T)*data.size();
        if(!buffer||buffer.length<bytes)buffer=[device newBufferWithLength:bytes+16384 options:MTLResourceStorageModeShared];
        require(buffer!=nil,@"No effects buffer");
        if(bytes)memcpy(buffer.contents,data.data(),bytes);
        return buffer;
    }
    void send(int n,Cue params){
        auto &s=slots[number%N];
        flush(s);
        if(n<readIndex&&n>=0)throw std::runtime_error("Non-monotone input frame");
        while(readIndex<n){
            if(fread(frame.data(),1,frame.size(),stdin)!=frame.size())throw std::runtime_error(
                "Source ended before mapped index "+std::to_string(n));
            ++readIndex;
        }
        auto command=[queue commandBuffer];s.work=command;
        if(n<0){
            auto enc=[command blitCommandEncoder];
            [enc fillBuffer:s.pixels range:NSMakeRange(0,w*h*4) value:0];[enc endEncoding];
        }else{
            if(s.index!=n){
                [s.image replaceRegion:MTLRegionMake2D(0,0,iw,ih) mipmapLevel:0
                          withBytes:frame.data() bytesPerRow:iw*4];
                auto blit=[command blitCommandEncoder];
                [blit generateMipmapsForTexture:s.image];[blit endEncoding];
                s.index=n;
            }
            atmosphere.build(int(params.action.x));
            s.fragments=stage(s.fragments,atmosphere.chips);
            s.offsets=stage(s.offsets,atmosphere.offsets);
            s.indices=stage(s.indices,atmosphere.indices);
            int layer=int(params.sampling.y);
            auto guard=layer>0?plates.at(layer-1):s.image;
            int f=int(params.action.x);
            int overlap=sakugaPass()?-1:(f==23||f==24?25:f==101?100:f==150?149:f==201?200:
                f>=289&&f<=291?292:f>Vault::first&&f<Vault::stop?f:
                f>Uplift::wide&&f<Uplift::stop?f:
                f==1417?1418:f>=1520&&f<=1521?1522:f==637?638:f==1067?1068:f==1131?1130:f==1239?1240:f==1329?1330:
                f==2371?2372:f==2430?2431:Delivery::sampleBoth(f)?f:f==2485?2484:f==3635?3634:f>=Reentry::preRoll&&f<Reentry::first?f:
                f>=Narrows::preRoll&&f<Narrows::first?f:-1);
            Flight::Cues adjacent{};
            if(overlap>=0){
                Cue second=params;
                second.action.x=float(overlap);
                require(crystals(s,guard,second,true),@"Missing dissolve geometry");
                adjacent=flight.cues;
            }
            const bool fractured=sakugaPass()?false:crystals(s,guard,params);
            auto enc=[command computeCommandEncoder];
            simd_uint2 size={(unsigned)w,(unsigned)h};
            [enc setComputePipelineState:compute];
            [enc setTexture:s.image atIndex:0];
            [enc setTexture:eddies atIndex:1];
            [enc setTexture:guard atIndex:2];
            [enc setTexture:(fractured?rimeResolve:s.image) atIndex:3];
            [enc setTexture:(overlap>=0?overlapResolve:s.image) atIndex:4];
            if(performancePass())[enc setTexture:(fractured?drawingResolve:s.image) atIndex:5];
            [enc setBuffer:s.pixels offset:0 atIndex:0];
            [enc setBytes:&params length:sizeof(Cue) atIndex:1];
            [enc setBytes:&size length:sizeof(size) atIndex:2];
            [enc setBuffer:s.fragments offset:0 atIndex:3];
            [enc setBuffer:s.offsets offset:0 atIndex:4];
            [enc setBuffer:s.indices offset:0 atIndex:5];
            [enc setBytes:&shelf.cues length:sizeof(Shelf::Cues) atIndex:6];
            [enc setBytes:&flight.cues length:sizeof(Flight::Cues) atIndex:7];
            [enc setBytes:&adjacent length:sizeof(Flight::Cues) atIndex:8];
            [enc dispatchThreads:MTLSizeMake(w,h,1) threadsPerThreadgroup:MTLSizeMake(16,8,1)];
            [enc endEncoding];
        }
        [command commit];
        if(number%300==0)fprintf(stderr,"print %d  timeline %.0f  source %d\n",number,params.action.x,n);
        ++number;
    }
    void run(const char *path){
        std::ifstream map(path);
        if(!map)throw std::runtime_error("Missing decision list");
        int n;
        while(map>>n){
            @autoreleasepool{
                Cue cue{};
                for(P* point:{&cue.trim,&cue.lens,&cue.action,&cue.hit,&cue.pivot}){
                    float x,y,z,w;
                    if(!(map>>x>>y>>z>>w)||!std::isfinite(x+y+z+w))throw std::runtime_error("Invalid cue");
                    *point=P{x,y,z,w};
                }
                cue.light=lights.at(int(cue.action.x));
                cue.printGrade=pass.at(int(cue.action.x));
                float phase;
                if(!(map>>phase)||!std::isfinite(phase)||phase<0||phase>1)
                    throw std::runtime_error("Invalid interpolation phase");
                float layers=0;
                if(!(map>>layers)||!std::isfinite(layers)||floorf(layers)!=layers||layers<0||layers>float(plates.size()))
                    throw std::runtime_error("Missing or inconsistent layer flag");
                cue.sampling=P{phase,layers,0,0};
                send(n,cue);
            }
        }
        if(!map.eof()||number==0)throw std::runtime_error("Invalid decision list");
        for(int i=0;i<N;i++)flush(slots[(number+i)%N]);
        if(fflush(stdout)||fgetc(stdin)!=EOF)throw std::runtime_error("Unconsumed source frames or bad output");
    }
};
int main(int argc,char **argv){
    @autoreleasepool{
        try{
            bool layered=argc==8&&std::string(argv[6])=="--plates";
            if(argc!=6&&!layered)
                throw std::runtime_error("finish inputWidth inputHeight width height map [--plates count]");
            int count=layered?std::stoi(argv[7]):0;
            if(count<0||count>16)throw std::runtime_error("Invalid plate count");
            int sizes[4];
            for(int i=0;i<4;i++){
                sizes[i]=std::stoi(argv[i+1]);
                if(sizes[i]<16||sizes[i]>8192)throw std::runtime_error("Bad frame size");
            }
            auto t=std::chrono::steady_clock::now();
            Printer film(sizes[0],sizes[1],sizes[2],sizes[3]);
            for(int i=0;i<count;++i)film.readUnderpainting();
            film.run(argv[5]);
            double secs=std::chrono::duration<double>(std::chrono::steady_clock::now()-t).count();
            fprintf(stderr,"%d frames in %.2fs  %.1f fps\n",film.number,secs,film.number/secs);
            return 0;
        }catch(const std::exception &e){fprintf(stderr,"finish: %s\n",e.what());return 1;}
    }
}
