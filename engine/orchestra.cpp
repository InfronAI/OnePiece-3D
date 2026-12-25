// An offline General MIDI player for the optional acoustic layers.
// No hardware audio device is opened. The event clock is in audio samples.
#include <AudioToolbox/AudioToolbox.h>
#include <AudioUnit/AudioUnit.h>
#include <array>
#include <vector>
#include <stdexcept>
#include <iostream>
#include <fstream>
#include <algorithm>
#include <cstdlib>
#include <cstdio>

static void check(OSStatus status,const char *op){
    if(status!=noErr)throw std::runtime_error(std::string(op)+" failed: "+std::to_string(status));
}

struct Note {int frame,status,data1,data2;};

int main(int argc,char **argv){
    AudioUnit synth=nullptr;
    try{
        if(argc!=3)throw std::runtime_error("Usage: orchestra samples list");
        const int total=std::stoi(argv[1]);
        if(total<1||total>48000*600)throw std::runtime_error("Invalid duration");
        std::ifstream file(argv[2]);
        std::vector<Note> events;
        Note e;
        while(file>>e.frame>>e.status>>e.data1>>e.data2){
            if(e.frame<0||(!events.empty()&&events.back().frame>e.frame)
               ||e.status<0x80||e.status>=0xf0||e.data1<0||e.data1>127||e.data2<0||e.data2>127)
                throw std::runtime_error("Invalid MIDI event");
            events.push_back(e);
        }
        if(events.empty()||!file.eof())throw std::runtime_error("Invalid score");
        AudioComponentDescription desc={kAudioUnitType_MusicDevice,kAudioUnitSubType_DLSSynth,kAudioUnitManufacturer_Apple,0,0};
        auto component=AudioComponentFindNext(nullptr,&desc);
        if(!component)throw std::runtime_error("System synthesizer not available");
        check(AudioComponentInstanceNew(component,&synth),"create");
        AudioStreamBasicDescription fmt={};
        fmt.mSampleRate=48000;fmt.mFormatID=kAudioFormatLinearPCM;
        fmt.mFormatFlags=kAudioFormatFlagIsFloat|kAudioFormatFlagIsPacked|kAudioFormatFlagIsNonInterleaved;
        fmt.mFramesPerPacket=1;fmt.mBytesPerPacket=fmt.mBytesPerFrame=sizeof(float);
        fmt.mChannelsPerFrame=2;fmt.mBitsPerChannel=32;
        check(AudioUnitSetProperty(synth,kAudioUnitProperty_StreamFormat,kAudioUnitScope_Output,0,&fmt,sizeof(fmt)),"sample rate");
        UInt32 offline=1;
        AudioUnitSetProperty(synth,kAudioUnitProperty_OfflineRender,kAudioUnitScope_Global,0,&offline,sizeof(offline));
        UInt32 off=0;
        AudioUnitSetProperty(synth,kMusicDeviceProperty_UsesInternalReverb,kAudioUnitScope_Global,0,&off,sizeof(off));
        check(AudioUnitInitialize(synth),"initialize");
        constexpr int n=512;
        std::array<float,n> left,right;
        std::array<float,n*2> stereo;
        alignas(AudioBufferList) char mem[sizeof(AudioBufferList)+sizeof(AudioBuffer)]{};
        auto b=reinterpret_cast<AudioBufferList *>(mem);
        size_t i=0;
        for(int sample=0;sample<total;){
            while(i<events.size()&&events[i].frame<=sample){
                auto m=events[i++];
                check(MusicDeviceMIDIEvent(synth,m.status,m.data1,m.data2,0),"MIDI");
            }
            int next=std::min(sample+n,total);
            if(i<events.size())next=std::min(next,events[i].frame);
            int count=next-sample;
            AudioTimeStamp t={};t.mSampleTime=sample;t.mFlags=kAudioTimeStampSampleTimeValid;
            AudioUnitRenderActionFlags flags=0;
            b->mNumberBuffers=2;
            b->mBuffers[0]={1,UInt32(count*sizeof(float)),left.data()};
            b->mBuffers[1]={1,UInt32(count*sizeof(float)),right.data()};
            check(AudioUnitRender(synth,&flags,&t,0,count,b),"synth render");
            for(int f=0;f<count;f++){
                stereo[2*f]=left[f];stereo[2*f+1]=right[f];
            }
            if(fwrite(stereo.data(),sizeof(float)*2,count,stdout)!=size_t(count))
                throw std::runtime_error("Output stream closed");
            sample=next;
        }
        AudioUnitUninitialize(synth);
        AudioComponentInstanceDispose(synth);
        return 0;
    }catch(const std::exception &e){
        if(synth)AudioComponentInstanceDispose(synth);
        fprintf(stderr,"orchestra: %s\n",e.what());return 1;
    }
}
