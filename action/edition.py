"""Assemble and check the Strait physical performance. Run from any directory."""
import argparse, csv, hashlib, json, os, subprocess as sp, sys, tempfile
from pathlib import Path
import numpy as np
from accent import ROOT, OUT, W, FF, meter, read, N, STEP
from produce import inspect
from screening import packets
from dub import optional_subtitles,picture_duration
from remix import video_hash

SOURCE=OUT/'Strait_JP_v2.mp4'
CLEAN=W/'picture.mp4'
ARCHIVE=OUT/'Strait_JP_v3.mp4'
PORTABLE=OUT/'Strait_JP_v3_HEVC.mp4'
LOCALE=[('jpn','日语 · 动作版'),('zxx','音乐与音效 · 动作版'),
        ('jpn','日语 · 第二版'),('jpn','日语 · 初版')]
SUBS=[('zho','简体中文'),('jpn','日本語')]
OLD_HASH='73d13dc6250f5b2e5c235d4e71b97543cbec8156bb8b1e4ef78b38b454aa71cb'
def sha(path):
    with path.open('rb') as handle:return hashlib.file_digest(handle,'sha256').hexdigest()
def acmd(path,stream):
    return [*FF,'-i',path,'-map',stream]
def audio_packet(source,n):
    return sp.check_output([*acmd(source,'0:a:'+str(n)),'-c','copy','-f','hash','-hash','sha256','-'])
def srtdump(path,n):
    return sp.check_output([*acmd(path,'0:s:'+str(n)),'-f','srt','-'])
def labels():
    args=[]
    for kind,tracks in [('a',LOCALE),('s',SUBS)]:
        for i,(language,title) in enumerate(tracks):
            args += ['-metadata:s:%s:%d'%(kind,i),'language='+language,
                     '-metadata:s:%s:%d'%(kind,i),'handler_name='+title,
                     '-disposition:%s:%d'%(kind,i),'default' if kind=='a' and i==0 else '0']
    return args+['-metadata','title=裂海 · 动作修订版',
            '-metadata','comment=Original characters and synthetic Japanese voices. Contains rapid flashes.',
            '-video_track_timescale','16000','-movie_timescale','7056000','-movflags','+faststart']
def combine(picture,dest):
    assert sha(SOURCE)==OLD_HASH,'The original V2 has changed'
    assert dest.resolve()!=SOURCE.resolve()
    cmd=[*FF,'-i',picture]
    if dest==PORTABLE:
        cmd+=['-i',ARCHIVE,'-map','0:v:0','-map','1:a','-map','1:s',
              '-map_metadata','-1','-map_chapters','-1','-c','copy','-tag:v','hvc1']
    else:
        cmd+=['-i',OUT/'Strait_JP_v3.wav','-i',OUT/'audio/Strait_v3_ME.flac','-i',SOURCE,
              '-map','0:v:0','-map','1:a:0','-map','2:a:0','-map','3:a:0','-map','3:a:1','-map','3:s',
              '-map_metadata','-1','-map_chapters','-1','-c','copy',
              '-c:a:0','aac','-b:a:0','256k','-c:a:1','aac','-b:a:1','256k']
    tmp=W/('joined-'+dest.name)
    video_filter=picture_duration()
    if dest!=PORTABLE:
        video_filter+=',h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1'
    sp.run([*cmd,'-bsf:v',video_filter,'-color_primaries:v','bt709','-color_trc:v','bt709',
            '-colorspace:v','bt709',*labels(),tmp],check=True)
    optional_subtitles(tmp)
    assert video_hash(tmp)==video_hash(picture) and packets(tmp,'v')==packets(picture,'v')
    verify(tmp,False,hevc=dest==PORTABLE)
    tmp.replace(dest)
    print(dest.name,'ready',dest.stat().st_size,flush=True)
def portable(preset='medium'):
    # Keep software decode compatibility on desktop, and a small second
    # print for mobile. Fixed GOP cadence plus closed GOP for random access.
    with tempfile.TemporaryDirectory(dir=W,prefix='x265-') as folder:
        bitstream=Path(folder)/'video.mp4'
        for turn in [1,2]:
            print('HEVC pass',turn,flush=True)
            knobs=f'pools=6:frame-threads=3:log-level=error:pass={turn}:stats=pass.log:colorprim=bt709:transfer=bt709:colormatrix=bt709:keyint=240:min-keyint=240:scenecut=0:open-gop=0:aq-mode=3:aq-strength=0.87:slow-firstpass=0'
            cmd=[*FF,'-stats_period','15','-progress','pipe:1','-threads','5','-i',ARCHIVE,'-map','0:v:0','-an',
                 '-c:v','libx265','-tune','animation','-preset',preset,'-pix_fmt','yuv420p',
                 '-color_primaries','bt709','-colorspace','bt709','-color_trc','bt709','-b:v','5450k',
                 '-x265-params',knobs,'-fps_mode','passthrough','-tag:v','hvc1',
                 '-video_track_timescale','16000','-movie_timescale','7056000']
            cmd += ['-f','null',os.devnull] if turn==1 else [bitstream]
            sp.run(cmd,cwd=folder,check=True)
        combine(bitstream,PORTABLE)
def corr(x,y):
    x=x.astype('d').ravel();y=y.astype('d').ravel()
    return float((x@y)/np.sqrt((x@x)*(y@y)))
def decode(path,index):
    raw=sp.check_output([*acmd(path,'0:a:'+str(index)),'-f','f32le','-'])
    return np.frombuffer(raw,'<f4').reshape(-1,2)[:N]
def check_images(path):
    # Scan every decoded picture. One byte per pixel is enough for the
    # silhouette test. The complete 237-frame tail is deliberate.
    pix=sp.check_output([*acmd(path,'0:v:0'),'-vf','scale=124:70:flags=area,format=gray',
                         '-fps_mode','passthrough','-f','rawvideo','-'])
    frames=np.frombuffer(pix,'u1').reshape(-1,70,124)
    assert len(frames)==4551
    maximum=frames.max((1,2))
    assert maximum[4314:].max()<=4
    assert not np.any(maximum[0:4308]<4),np.where(maximum[0:4308]<4)
    d=np.mean(abs(np.diff(frames.astype('i2'),axis=0)),axis=(1,2))
    runs=[]
    for first,stop in [(25,101),(568,638),(638,712),(1488,1577),(2191,2281),
                       (2372,2448),(2756,2825),(2825,2904),(2904,3066)]:
        change=d[first:stop-1]
        runs.append({'first':first,'stop':stop,'unchanged':int((change==0.).sum()),
                     'median_abs_change':round(float(np.median(change)),4)})
    assert all(r['unchanged']==0 for r in runs),runs
    return {'tail_start':4314,'tail_frames':237,'sampled_luma_peak_tail':int(maximum[4314:].max()),'motion':runs}
def verify(path,full=True,hevc=False):
    s=inspect(path)
    v=s[0]
    assert [x['codec_type'] for x in s]==['video']+['audio']*4+['subtitle']*2
    assert (v['width'],v['height'],v['time_base'],v['duration_ts'])==(1902,1080,'1/16000',1213600)
    assert v['codec_name']==('hevc' if hevc else 'h264')
    assert v['pix_fmt']=='yuv420p' and v['color_space']=='bt709' and v['color_transfer']=='bt709'
    assert v['r_frame_rate']=='60/1' and v['nb_frames']=='4551' and v['start_pts']==0
    assert not hevc or v['codec_tag_string']=='hvc1'
    pts=packets(path,'v')
    assert [x for x,_ in pts]==[round(i*16000/60) for i in range(4551)]
    for i,(code,name) in enumerate(LOCALE):
        t=s[i+1]
        assert t['tags']['language']==code and t['tags']['handler_name']==name
        assert t['codec_name']=='aac' and t['duration_ts']==N and t['time_base']=='1/48000' and t['channels']==2
        assert t['disposition']['default']==int(i==0) and t['start_pts']==0
    for i,(code,name) in enumerate(SUBS):
        t=s[i+5]
        assert t['codec_name']=='mov_text' and t['tags']['language']==code
        assert not t['disposition']['default'] and not t['disposition']['forced']
        actual=srtdump(path,i)
        assert actual==srtdump(SOURCE,i) and actual.count(b'-->')==17
    for i in [0,1]:
        assert audio_packet(path,2+i)==audio_packet(SOURCE,i)
        if hevc:assert audio_packet(path,i)==audio_packet(ARCHIVE,i)
    if not full:return
    print('Inspecting every frame and sound channel in',path.name,flush=True)
    sp.run([*FF,'-i',path,'-map','0:v','-map','0:a','-f','null','-'],check=True)
    movies={k:v[k] for k in ('codec_name','width','height','time_base','duration_ts','nb_frames','r_frame_rate')}
    voice=read(OUT/'Strait_JP_v3.wav')
    jp=decode(path,0)
    correlations=[corr(voice,jp),corr(read(OUT/'audio/Strait_v3_ME.flac'),decode(path,1))]
    with (ROOT/'redub/session.csv').open(encoding='utf-8') as f:lines=list(csv.DictReader(f))
    assert len(lines)==24
    checks=[]
    for line in lines:
        idx=slice(STEP*int(line['first']),STEP*int(line['end']))
        checks.append(corr(voice[idx],jp[idx]))
    assert min(checks)>.98 and min(correlations)>.99
    loud=meter(path)
    assert loud['dBTP']<=-1. and -15<loud['LUFS']<-13,loud
    data={'file':path.name,'bytes':path.stat().st_size,'sha256':sha(path),'video':movies,
       'video_payload':video_hash(path).decode(),'seconds':75.85,'codec_tags':[t['tags']['language'] for t in s[1:]],
       'samples':N,'cues':sum(bool(line['ja'])for line in lines),'efforts':sum(not line['ja']for line in lines),
       'subtitle_counts':[17,17],'legacy_dubs_unchanged':True,'audio':loud,
       'correlations':[round(x,6) for x in correlations],'minimum_cue_correlation':round(min(checks),6),
       'pictures':check_images(path)}
    if not hevc:
        assert video_hash(SOURCE)!=video_hash(path)
        if CLEAN.exists():assert video_hash(CLEAN)==video_hash(path)
    print(loud,'AAC similarity',data['correlations'],flush=True)
    return data
def audit():
    report={'master':verify(ARCHIVE),'compact':verify(PORTABLE,hevc=True),
            'mix':json.loads((W/'accent.json').read_text())}
    (OUT/'Strait_v3-audit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('step',nargs='?',default='all',choices=['master','portable','verify','all'])
    p.add_argument('--preset',default='medium',choices=['fast','medium','slow'])
    args=p.parse_args()
    W.mkdir(parents=True,exist_ok=True)
    if args.step in ('all','master'):combine(CLEAN,ARCHIVE)
    if args.step in ('all','portable'):portable(args.preset)
    if args.step in ('all','verify'):audit()
