// Interpolate only neighbouring frames inside a selected original video take.
// Each row maps to a lower frame in a concatenated BGRA pipe and a phase in
// [0,1]. Endpoints bypass the processor and remain exact source frames.
#import <Foundation/Foundation.h>
#import <VideoToolbox/VideoToolbox.h>
#import <CoreVideo/CoreVideo.h>
#include <cmath>
#include <cstdio>
#include <fstream>
#include <stdexcept>
#include <vector>
#include <chrono>
#include <algorithm>
#include <simd/simd.h>

namespace {
using Bytes = std::vector<unsigned char>;
struct Sample { int lower; float phase; };
[[noreturn]] void fail(const char *message, NSError *error=nil) {
    throw std::runtime_error(std::string(message)+(error ? ": "+std::string(error.localizedDescription.UTF8String) : ""));
}

struct Convertible {
    CVPixelBufferRef pixels=nullptr;
    int width,height;
    Convertible(int w,int h):width(w),height(h) {
        NSDictionary *options=@{(__bridge NSString*)kCVPixelBufferIOSurfacePropertiesKey:@{},
                                (__bridge NSString*)kCVPixelBufferMetalCompatibilityKey:@YES};
        CVReturn rc=CVPixelBufferCreate(kCFAllocatorDefault,w,h,kCVPixelFormatType_64RGBAHalf,
                                        (__bridge CFDictionaryRef)options,&pixels);
        if(rc!=kCVReturnSuccess)fail("Cannot allocate interpolation buffer");
        CVBufferSetAttachment(pixels,kCVImageBufferColorPrimariesKey,kCVImageBufferColorPrimaries_ITU_R_709_2,
                              kCVAttachmentMode_ShouldPropagate);
        CVBufferSetAttachment(pixels,kCVImageBufferTransferFunctionKey,kCVImageBufferTransferFunction_ITU_R_709_2,
                              kCVAttachmentMode_ShouldPropagate);
    }
    Convertible(const Convertible&)=delete;
    Convertible& operator=(const Convertible&)=delete;
    ~Convertible() { CVPixelBufferRelease(pixels); }
    VTFrameProcessorFrame *stamp(double position) const {
        auto t=CMTimeMake(llround(position*60000.),24*60000);
        auto frame=[[VTFrameProcessorFrame alloc] initWithBuffer:pixels presentationTimeStamp:t];
        if(!frame)fail("Failed to create a time-stamped frame");
        return frame;
    }
    void fromBGRA(const Bytes& in) {
        if(CVPixelBufferLockBaseAddress(pixels,0))fail("Cannot lock source buffer");
        auto *base=(uint8_t*)CVPixelBufferGetBaseAddress(pixels);
        size_t stride=CVPixelBufferGetBytesPerRow(pixels);
        for(int y=0;y<height;y++){
            auto *dest=(simd_half4*)(base+stride*y);
            auto *row=(const simd_uchar4*)(in.data()+4*width*y);
            for(int x=0;x<width;x++){
                simd_float4 a=__builtin_convertvector(row[x].bgra,simd_float4)*(1.f/255.f);
                a.w=1.f;
                dest[x]=__builtin_convertvector(a,simd_half4);
            }
        }
        CVPixelBufferUnlockBaseAddress(pixels,0);
    }
    void toBGRA(Bytes& out) {
        if(CVPixelBufferLockBaseAddress(pixels,kCVPixelBufferLock_ReadOnly))fail("Cannot lock intermediate buffer");
        auto *base=(const uint8_t*)CVPixelBufferGetBaseAddress(pixels);
        size_t stride=CVPixelBufferGetBytesPerRow(pixels);
        for(int y=0;y<height;y++){
            auto *row=(const simd_half4*)(base+stride*y);
            auto *dest=(simd_uchar4*)(out.data()+4*width*y);
            for(int x=0;x<width;x++){
                simd_float4 a=__builtin_convertvector(row[x].bgra,simd_float4);
                a=simd_clamp(a,0.f,1.f)*255.f+.5f;
                a.w=255.f;
                dest[x]=__builtin_convertvector(a,simd_uchar4);
            }
        }
        CVPixelBufferUnlockBaseAddress(pixels,kCVPixelBufferLock_ReadOnly);
    }
};
struct Window {
    Bytes bytes;
    Convertible rgba;
    int ordinal=-1;
    bool mapped=false;
    Window(int w,int h):bytes(w*h*4),rgba(w,h){}
    void read(int i) {
        if(fread(bytes.data(),1,bytes.size(),stdin)!=bytes.size())fail("Video pipe ended early");
        ordinal=i;mapped=false;
    }
    VTFrameProcessorFrame *asFrame() {
        if(!mapped){rgba.fromBGRA(bytes);mapped=true;}
        return rgba.stamp(ordinal);
    }
};
struct Converter {
    VTFrameProcessor *processor=nil;
    int width,height;
    Window a,b;
    Convertible dest;
    Bytes output;
    int count=0,made=0,readIndex=-1;
    Converter(int w,int h):width(w),height(h),a(w,h),b(w,h),dest(w,h),output(w*h*4){
        if(!VTFrameRateConversionConfiguration.isSupported)fail("This Mac does not offer frame rate conversion");
        auto config=[[VTFrameRateConversionConfiguration alloc] initWithFrameWidth:w frameHeight:h
                  usePrecomputedFlow:NO qualityPrioritization:VTFrameRateConversionConfigurationQualityPrioritizationQuality
                  revision:VTFrameRateConversionConfigurationRevision1];
        if(!config||![config.frameSupportedPixelFormats containsObject:@(kCVPixelFormatType_64RGBAHalf)])
            fail("Unsupported dimensions or pixel format");
        NSError *e=nil;
        processor=[VTFrameProcessor new];
        if(![processor startSessionWithConfiguration:config error:&e])fail("Cannot start conversion session",e);
    }
    ~Converter(){[processor endSession];}
    Window& slot(int index){return (index&1)?b:a;}
    Window& get(int index) {
        while(readIndex<index){++readIndex;slot(readIndex).read(readIndex);}
        auto &s=slot(index);
        if(s.ordinal!=index)fail("Backwards sample in conversion map");
        return s;
    }
    void send(const Bytes& bytes){
        if(fwrite(bytes.data(),1,bytes.size(),stdout)!=bytes.size())fail("Compositor closed early");
        ++count;
    }
    void process(Sample sample){
        int i=sample.lower;
        float t=sample.phase;
        if(i<0||t<0||t>1||!std::isfinite(t))fail("Invalid time");
        if(t==0||t==1){send(get(i+(t==1)).bytes);return;}
        auto& first=get(i);auto& second=get(i+1);
        // Treat each pair as an independent request. With the sequential
        // cache, isolated renders could disagree with a full timeline pass
        // on fast pans, even at the same two inputs and interpolation phase.
        auto mode=VTFrameRateConversionParametersSubmissionModeRandom;
        auto params=[[VTFrameRateConversionParameters alloc] initWithSourceFrame:first.asFrame()
             nextFrame:second.asFrame() opticalFlow:nil interpolationPhase:@[@(t)]
             submissionMode:mode destinationFrames:@[dest.stamp(i+double(t))]];
        if(!params)fail("Rejected conversion parameters");
        NSError *e=nil;
        if(![processor processWithParameters:params error:&e])fail("Intermediate frame conversion failed",e);
        dest.toBGRA(output);send(output);
        ++made;
    }
    void run(const char *file){
        std::ifstream stream(file);
        if(!stream)fail("Missing conversion map");
        auto start=std::chrono::steady_clock::now();
        Sample s;int prev=-1;
        while(stream>>s.lower){
            if(!(stream>>s.phase)||s.lower<prev)fail("Invalid conversion map");
            prev=s.lower;
            @autoreleasepool {process(s);}
        }
        if(!stream.eof()||!count)fail("Truncated conversion map");
        double elapsed=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        fprintf(stderr,"cadence: %d frames including %d intermediates in %.2fs\n",count,made,elapsed);
    }
};
}
int main(int argc,char **argv){
    @autoreleasepool {
        try {
            if(argc!=4)fail("cadence width height sample-list");
            int w=std::stoi(argv[1]),h=std::stoi(argv[2]);
            if(w<128||h<128||w>4096||h>4096)fail("Invalid dimensions");
            Converter process(w,h);process.run(argv[3]);
        } catch(const std::exception& e) {
            fprintf(stderr,"cadence: %s\n",e.what());return 1;
        }
    }
}
