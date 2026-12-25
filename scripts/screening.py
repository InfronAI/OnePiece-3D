"""Create a compact HEVC print with the reference delivery clock and the local score."""
import argparse
import os
import subprocess as sp
from pathlib import Path
import tempfile
import time

from produce import OUT, ROOT, BUILD, inspect

FF=['ffmpeg','-nostdin','-v','error','-xerror','-y']
TRACK_TIMESCALE=16000
MOVIE_TIMESCALE=7056000
N_VIDEO=4551
N_AUDIO=3268
N_SAMPLES=1024*N_AUDIO
# The reference container adds one tick to each of seven AAC packet intervals.
# This is timestamp rounding, not a second resampling operation.
AUDIO_TS='N*1024+floor((N+250)/500)'
AUDIO_BSF=('setts=pts='+AUDIO_TS+':dts='+AUDIO_TS+
           ':duration=1024+floor((N+251)/500)-floor((N+250)/500)')


def packets(path,kind):
    command=['ffprobe','-v','error','-select_streams',kind+':0','-show_packets','-show_entries',
             'packet=pts,flags','-of','csv=p=0',str(path)]
    rows=sp.check_output(command).decode().splitlines()
    return sorted((int(p[0]),'K' in p[1]) for row in rows
                  if row for p in [row.split(',')] if len(p)>1 and p[0].lstrip('-').isdigit())


def audit(path):
    v,a=inspect(path)
    expected={'codec_name':'hevc','codec_tag_string':'hvc1','width':1902,'height':1080,
              'pix_fmt':'yuv420p','color_space':'bt709','r_frame_rate':'60/1',
              'time_base':'1/16000','duration_ts':1213600,'nb_frames':str(N_VIDEO),'start_pts':0}
    expect_audio={'codec_name':'aac','channels':2,'sample_rate':'44100','time_base':'1/44100',
                  'duration_ts':N_SAMPLES+7,'nb_frames':str(N_AUDIO),'start_pts':0}
    for track,properties in ((v,expected),(a,expect_audio)):
        for k,x in properties.items():
            if track.get(k)!=x:
                raise ValueError(f'{path.name} {k}: expected {x}, got {track.get(k)}')
    frames=packets(path,'v')
    audio=packets(path,'a')
    if frames!=[(round(i*TRACK_TIMESCALE/60),i%300==0) for i in range(N_VIDEO)]:
        raise ValueError(f'Unexpected HEVC presentation timestamps or keyframes in {path}')
    if [t for t,k in audio]!=[i*1024+(i+250)//500 for i in range(N_AUDIO)]:
        raise ValueError(f'Unexpected AAC presentation timestamps in {path}')
    return dict(video_frames=len(frames),video_duration=float(v['duration']),video_clock=v['time_base'],
                keyframes=sum(k for _,k in frames),keyframe_interval=300,video_bps=int(v['bit_rate']),
                audio_packets=len(audio),audio_bps=int(a['bit_rate']),audio_duration=float(a['duration']),
                audio_clock=a['time_base'],audio_duration_ticks=int(a['duration_ts']),bytes=path.stat().st_size)


def encode_audio(wav,destination,bitrate='93100'):
    """Generate an AAC track with the exact number of padded samples."""
    sp.run([*FF,'-i',str(wav),'-af',
            f'aresample=44100,apad=whole_len={N_SAMPLES},atrim=end_sample={N_SAMPLES}',
            '-ar','44100','-ac','2','-c:a','aac','-b:a',bitrate,
            '-movie_timescale',str(MOVIE_TIMESCALE),str(destination)],check=True)


def encode(preset='slow'):
    os.chdir(ROOT)
    BUILD.mkdir(exist_ok=True)
    source=OUT/'Strait_anime.mp4'
    dest=OUT/'Strait_HEVC.mp4'
    wav=OUT/'strait.wav'
    if not source.is_file() or not wav.is_file():
        raise ValueError('Build Strait_anime.mp4 and strait.wav first')
    start=time.perf_counter()
    with tempfile.TemporaryDirectory(dir=BUILD,prefix='hevc-') as tmp:
        folder=Path(tmp)
        # Encode separately, then skip only the AAC priming packet at remux.
        encode_audio(wav,folder/'track.m4a')
        for stage in (1,2):
            print(f'HEVC pass {stage} of 2  |  elapsed {time.perf_counter()-start:.0f}s',flush=True)
            cmd=[*FF,'-progress','pipe:2','-stats_period','10','-threads','4','-i',str(source)]
            if stage==2:
                cmd+=['-ss','0','-i','track.m4a','-map','0:v:0','-map','1:a:0',
                      '-c:a','copy','-bsf:a',AUDIO_BSF]
            else:
                cmd+=['-map','0:v:0','-an']
            settings=(f'pools=6:frame-threads=3:log-level=error:pass={stage}:stats=dispatch.stats:'
                      'keyint=300:min-keyint=300:scenecut=0:open-gop=0:'
                      'aq-mode=3:aq-strength=0.83:slow-firstpass=0')
            cmd+=['-c:v','libx265','-preset',preset,'-tune','animation','-pix_fmt','yuv420p',
                  '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                  '-b:v','4869k','-x265-params',settings,'-fps_mode','passthrough']
            if stage==1:cmd+=['-f','null',os.devnull]
            else:cmd+=['-tag:v','hvc1','-video_track_timescale',str(TRACK_TIMESCALE),
                      '-movie_timescale',str(MOVIE_TIMESCALE),'-movflags','+faststart',
                      '-metadata','title=裂海 · HEVC','print.mp4']
            sp.run(cmd,cwd=folder,check=True)
        movie=folder/'print.mp4'
        print(audit(movie))
        movie.replace(dest)
    print(dest,'elapsed',round(time.perf_counter()-start),'s')
    return dest


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',type=Path,help='Audit the clock of an existing print')
    parser.add_argument('--preset',default='slow',choices=['slow','medium','fast','veryfast'])
    args=parser.parse_args()
    if args.check:print(audit(args.check))
    else:encode(args.preset)
