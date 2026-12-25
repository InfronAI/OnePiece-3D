// Hardware VideoToolbox key-cel optical-flow deshutter & continuous retimer.
// Reads M raw BGRA frames (width x height) from stdin, removes stagnant on-2s / on-3s
// duplicate hold frames, and synthesizes N uniformly-timed fluid frames to stdout via
// VTFrameRateConversionConfigurationQualityPrioritizationQuality.
#import <Foundation/Foundation.h>
#import <VideoToolbox/VideoToolbox.h>
#import <CoreVideo/CoreVideo.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <vector>
#include <algorithm>
#include <simd/simd.h>

namespace {
using Bytes = std::vector<unsigned char>;

[[noreturn]] void fail(const char *msg, NSError *err = nil) {
    throw std::runtime_error(std::string(msg) + (err ? ": " + std::string(err.localizedDescription.UTF8String) : ""));
}

struct HalfBuffer {
    CVPixelBufferRef pixels = nullptr;
    int width, height;
    HalfBuffer(int w, int h) : width(w), height(h) {
        NSDictionary *opts = @{
            (__bridge NSString *)kCVPixelBufferIOSurfacePropertiesKey: @{},
            (__bridge NSString *)kCVPixelBufferMetalCompatibilityKey: @YES,
        };
        if (CVPixelBufferCreate(kCFAllocatorDefault, w, h, kCVPixelFormatType_64RGBAHalf,
                                (__bridge CFDictionaryRef)opts, &pixels) != kCVReturnSuccess)
            fail("Cannot allocate pixel buffer");
        CVBufferSetAttachment(pixels, kCVImageBufferColorPrimariesKey, kCVImageBufferColorPrimaries_ITU_R_709_2,
                              kCVAttachmentMode_ShouldPropagate);
        CVBufferSetAttachment(pixels, kCVImageBufferTransferFunctionKey, kCVImageBufferTransferFunction_ITU_R_709_2,
                              kCVAttachmentMode_ShouldPropagate);
    }
    HalfBuffer(const HalfBuffer &) = delete;
    HalfBuffer &operator=(const HalfBuffer &) = delete;
    ~HalfBuffer() { if (pixels) CVPixelBufferRelease(pixels); }

    VTFrameProcessorFrame *stamp(double pos) const {
        auto t = CMTimeMake(llround(pos * 60000.0), 24 * 60000);
        auto f = [[VTFrameProcessorFrame alloc] initWithBuffer:pixels presentationTimeStamp:t];
        if (!f) fail("Failed to stamp frame");
        return f;
    }

    void fromBGRA(const Bytes &in) {
        if (CVPixelBufferLockBaseAddress(pixels, 0)) fail("Lock failed");
        auto *base = (uint8_t *)CVPixelBufferGetBaseAddress(pixels);
        size_t stride = CVPixelBufferGetBytesPerRow(pixels);
        for (int y = 0; y < height; ++y) {
            auto *dst = (simd_half4 *)(base + stride * y);
            auto *row = (const simd_uchar4 *)(in.data() + 4 * width * y);
            for (int x = 0; x < width; ++x) {
                simd_float4 a = __builtin_convertvector(row[x].bgra, simd_float4) * (1.f / 255.f);
                a.w = 1.f;
                dst[x] = __builtin_convertvector(a, simd_half4);
            }
        }
        CVPixelBufferUnlockBaseAddress(pixels, 0);
    }

    void toBGRA(Bytes &out) {
        if (CVPixelBufferLockBaseAddress(pixels, kCVPixelBufferLock_ReadOnly)) fail("Lock out failed");
        auto *base = (const uint8_t *)CVPixelBufferGetBaseAddress(pixels);
        size_t stride = CVPixelBufferGetBytesPerRow(pixels);
        for (int y = 0; y < height; ++y) {
            auto *row = (const simd_half4 *)(base + stride * y);
            auto *dst = (simd_uchar4 *)(out.data() + 4 * width * y);
            for (int x = 0; x < width; ++x) {
                simd_float4 a = __builtin_convertvector(row[x].bgra, simd_float4);
                a = simd_clamp(a, 0.f, 1.f) * 255.f + .5f;
                a.w = 255.f;
                dst[x] = __builtin_convertvector(a, simd_uchar4);
            }
        }
        CVPixelBufferUnlockBaseAddress(pixels, kCVPixelBufferLock_ReadOnly);
    }
};

// Subsampled mean absolute luma difference (0..255 scale)
double frameDiff(const Bytes &a, const Bytes &b, int w, int h) {
    double sum = 0.0;
    long count = 0;
    for (int y = 0; y < h; y += 6) {
        const uint8_t *ra = a.data() + (size_t)y * w * 4;
        const uint8_t *rb = b.data() + (size_t)y * w * 4;
        for (int x = 0; x < w; x += 6) {
            int la = (ra[4 * x + 2] * 77 + ra[4 * x + 1] * 150 + ra[4 * x] * 29) >> 8;
            int lb = (rb[4 * x + 2] * 77 + rb[4 * x + 1] * 150 + rb[4 * x] * 29) >> 8;
            sum += std::abs(la - lb);
            ++count;
        }
    }
    return count ? (sum / count) : 0.0;
}

} // namespace

int main(int argc, char **argv) {
    @autoreleasepool {
        try {
            if (argc != 5) fail("Usage: deshutter width height in_frames out_frames");
            int w = std::stoi(argv[1]);
            int h = std::stoi(argv[2]);
            int inCount = std::stoi(argv[3]);
            int outCount = std::stoi(argv[4]);
            if (w < 128 || h < 128 || inCount < 1 || outCount < 1) fail("Bad arguments");

            size_t frameBytes = (size_t)w * h * 4;
            std::vector<Bytes> frames(inCount, Bytes(frameBytes));
            for (int i = 0; i < inCount; ++i) {
                size_t got = fread(frames[i].data(), 1, frameBytes, stdin);
                if (got != frameBytes) fail("Early EOF reading input frames");
            }

            // Extract unique key drawings: skip stagnant on-2s / on-3s holds (diff < 2.35)
            // up to 4 frames wide so characters never freeze mid-motion.
            std::vector<int> keys;
            keys.push_back(0);
            for (int i = 1; i < inCount - 1; ++i) {
                double d = frameDiff(frames[keys.back()], frames[i], w, h);
                if (d >= 2.35 || (i - keys.back()) >= 4) {
                    keys.push_back(i);
                }
            }
            if (inCount > 1 && keys.back() != inCount - 1) {
                keys.push_back(inCount - 1);
            }

            auto cfg = [[VTFrameRateConversionConfiguration alloc]
                initWithFrameWidth:w
                       frameHeight:h
                usePrecomputedFlow:NO
             qualityPrioritization:VTFrameRateConversionConfigurationQualityPrioritizationQuality
                          revision:VTFrameRateConversionConfigurationRevision1];
            if (!cfg) fail("VTFrameRateConversionConfiguration unavailable");
            NSError *err = nil;
            VTFrameProcessor *proc = [VTFrameProcessor new];
            if (![proc startSessionWithConfiguration:cfg error:&err]) fail("Cannot start VT session", err);

            HalfBuffer bufA(w, h), bufB(w, h), bufOut(w, h);
            Bytes outBytes(frameBytes);
            int loadedA = -1, loadedB = -1;

            double maxT = (double)(inCount - 1);
            for (int o = 0; o < outCount; ++o) {
                @autoreleasepool {
                    double t = (outCount == 1) ? 0.0 : (o * maxT / (double)(outCount - 1));
                    // Find bracketing key indices keys[r] <= t <= keys[r+1]
                    auto it = std::upper_bound(keys.begin(), keys.end(), (int)std::floor(t));
                    int r1 = (int)(it - keys.begin());
                    if (r1 >= (int)keys.size()) r1 = (int)keys.size() - 1;
                    int r0 = std::max(0, r1 - 1);
                    int k0 = keys[r0], k1 = keys[r1];
                    double phase = (k1 > k0) ? ((t - k0) / (double)(k1 - k0)) : 0.0;
                    phase = std::clamp(phase, 0.0, 1.0);

                    if (k0 == k1 || phase <= 0.015) {
                        if (fwrite(frames[k0].data(), 1, frameBytes, stdout) != frameBytes) fail("Write failed");
                        continue;
                    }
                    if (phase >= 0.985) {
                        if (fwrite(frames[k1].data(), 1, frameBytes, stdout) != frameBytes) fail("Write failed");
                        continue;
                    }
                    // Guard against cross-cut / blinding flash morphing (> 38 luma jump)
                    double jump = frameDiff(frames[k0], frames[k1], w, h);
                    if (jump > 38.0) {
                        int pick = (phase < 0.5) ? k0 : k1;
                        if (fwrite(frames[pick].data(), 1, frameBytes, stdout) != frameBytes) fail("Write failed");
                        continue;
                    }

                    if (loadedA != k0) { bufA.fromBGRA(frames[k0]); loadedA = k0; }
                    if (loadedB != k1) { bufB.fromBGRA(frames[k1]); loadedB = k1; }

                    auto params = [[VTFrameRateConversionParameters alloc]
                        initWithSourceFrame:bufA.stamp((double)r0)
                                  nextFrame:bufB.stamp((double)(r0 + 1))
                                opticalFlow:nil
                         interpolationPhase:@[@((float)phase)]
                             submissionMode:VTFrameRateConversionParametersSubmissionModeRandom
                          destinationFrames:@[bufOut.stamp((double)r0 + phase)]];
                    if (!params) fail("Bad VTFrameRateConversionParameters");
                    NSError *pErr = nil;
                    if (![proc processWithParameters:params error:&pErr]) fail("VT process failed", pErr);
                    bufOut.toBGRA(outBytes);
                    if (fwrite(outBytes.data(), 1, frameBytes, stdout) != frameBytes) fail("Write out failed");
                }
            }
            [proc endSession];
            return 0;
        } catch (const std::exception &e) {
            fprintf(stderr, "deshutter: %s\n", e.what());
            return 1;
        }
    }
}
