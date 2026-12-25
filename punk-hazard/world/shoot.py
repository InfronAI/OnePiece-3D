"""Offline renderer and editor for 'The New Strait'. Run in a terminal on a Metal Mac."""
import argparse,hashlib,json,os,shutil,subprocess as sp,time,sys,re
from pathlib import Path
from contextlib import nullcontext
from fractions import Fraction
THIS=Path(__file__).resolve()
D=THIS.parent
TMP=D.parent/'.work'
MEDIA=TMP/'shots'
STEPS=[(0,'第一日　离港'),(6,'系船柱'),(10,'封湾'),(14,'白潮'),
       (18,'第四日　冷却管'),(21,'两座火山'),(24,'火雨'),(27,'地陷'),(30,'海水倒灌'),(33,'冰墙'),(36,'海峡'),
       (40.5,'第九夜　月升'),(44,'断管桥'),(48,'桥面断裂'),(51,'落水'),
       (54,'第十日　锚链'),(55.5,'水下折返'),(57,'日出'),(60,'倾倒'),(64,'冰火两岸')]
MAXTIME=72
TRACKS=[
    (0,'第一日　旧港','初日　旧港'),
    (18,'第四日　冷却管','四日目　冷却管'),
    (40.5,'第九夜　断管桥','九日目の夜　配管橋'),
    (54,'第十日　破晓','十日目　夜明け')]
def caption(sec):
    n=round(sec*1000)
    return '00:%02d:%02d,%03d'%(n//60000,(n//1000)%60,n%1000)
def titles():
    for k,loc in enumerate(['zh','ja']):
        blocks=[f'{n+1}\n{caption(t+.28)} --> {caption(t+3.56)}\n{o[k]}' for n,(t,*o) in enumerate(TRACKS)]
        (D/('Drift.'+loc+'.srt')).write_text('\n\n'.join(blocks)+'\n',encoding='utf-8')
        (D/('Drift.'+loc+'.vtt')).write_text('WEBVTT\n\n'+'\n\n'.join(blocks).replace(',','.')+'\n',encoding='utf-8')
    meta=[';FFMETADATA1','title=海峡初生','comment=Original environment short • no dialogue']
    for i,(a,title) in enumerate(STEPS):
        b=STEPS[i+1][0] if i+1<len(STEPS) else MAXTIME
        meta+=['[CHAPTER]','TIMEBASE=1/1000','START='+str(round(a*1000)),'END='+str(round(b*1000)),'title='+title]
    (TMP/'island.ffmeta').write_text('\n'.join(meta)+'\n')
def configure():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--preset',default='full',choices=['test','draft','full','fine'])
    p.add_argument('--output',type=Path,help='Path to MP4. Defaults to world/Drift.mp4 for full, otherwise .work/.')
    p.add_argument('--samples',type=int,help='Override the temporal and aperture sample count')
    p.add_argument('--quality',type=int,choices=range(3))
    p.add_argument('--fps',type=int,choices=[24,30,48,60],default=24)
    p.add_argument('--size',type=int,choices=[640,960,1280,1920,2560,3840],help='16:9 width in pixels')
    p.add_argument('--start',type=float,default=0)
    p.add_argument('--stop',type=float,default=MAXTIME)
    p.add_argument('--silent',action='store_true')
    p.add_argument('--titles-only',action='store_true')
    p.add_argument('--cache',action='store_true',help='Keep manually inspected passes with matching source signature')
    p.add_argument('--still',type=float,help='Write one PNG at this second to --output')
    p.add_argument('--skip-build',action='store_true')
    q=p.parse_args()
    if not 0<=q.start<q.stop<=MAXTIME:p.error('start or stop out of range')
    if q.still is not None and not 0<=q.still<=MAXTIME:p.error('second out of range')
    width,samples,quality,crf={'test':(640,1,0,18),'draft':(960,4,1,16),'full':(1920,16,2,14),'fine':(1920,28,2,13)}[q.preset]
    q.samples=q.samples or samples
    if not 1<=q.samples<=96:p.error('Sample count must be between 1 and 96')
    q.width=q.size or width
    q.height=q.width*9//16
    q.quality=quality if q.quality is None else q.quality
    q.crf=crf
    if q.still is not None:
        q.output=q.output or MEDIA/('t%.3f.png'%q.still)
    if q.output is None:
        q.output=D/'Drift.mp4' if q.preset in ('full','fine') and (q.start,q.stop)==(0,72) and not q.silent else TMP/('Drift-'+q.preset+'.mp4')
    q.output=q.output.resolve()
    q.output.parent.mkdir(parents=True,exist_ok=True)
    if q.still is None and q.output.suffix.lower()!='.mp4':p.error('expected .mp4')
    if q.still is not None and q.output.suffix.lower()!='.png':p.error('expected .png')
    return q
def render(q,ts,encoder,log,samples,shutter):
    env=dict(os.environ,DRIFT_FPS=str(q.fps),DRIFT_SAMPLES=str(samples),DRIFT_SHUTTER=str(shutter))
    cmd=[str(TMP/'drift'),str(q.width),str(q.height),str(q.quality),*['%.8f'%s for s in ts]]
    raw=['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','bgra',
            '-s',f'{q.width}x{q.height}','-framerate',str(q.fps),'-i','pipe:0','-an']
    with sp.Popen(cmd,env=env,cwd=D,stdout=sp.PIPE,stderr=log) as child:
        try:
            with sp.Popen(raw+encoder,stdin=child.stdout,stderr=log) as enc:
                child.stdout.close()
                encode=enc.wait()
        finally:
            if not child.stdout.closed:child.stdout.close()
        gpu=child.wait()
    if gpu or encode:raise RuntimeError(f'Metal ({gpu}) or encoder ({encode}) failed. Check {log.name}.')
def probe(file):
    return json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
           'stream=nb_frames,width,height,avg_frame_rate,duration','-of','json',file]))['streams'][0]
def valid(file,q,n):
    if not file.is_file():return False
    try:
        values=probe(file)
        return int(values['nb_frames'])==n and int(values['width'])==q.width and int(values['height'])==q.height and Fraction(values['avg_frame_rate'])==q.fps
    except (ValueError,KeyError,IndexError,sp.CalledProcessError):return False
def encode(q,n,dest):
    slow='veryfast' if q.preset in ('test','draft') else 'medium'
    return ['-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
              '-vcodec','libx264','-preset',slow,'-crf',str(q.crf),'-threads','4','-tune','animation','-color_range','tv',
              '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g',str(q.fps),'-bf','2',
              '-keyint_min',str(q.fps),'-sc_threshold','0','-video_track_timescale',str(q.fps*1000),'-an',str(dest)]
def assemble(q,seg,folder,start,end):
    meta=(TMP/'island.ffmeta').resolve()
    listing=folder/'to-concat.txt'
    listing.write_text(''.join("file '"+v.name+"'\n" for v in seg))
    target=q.output.with_suffix('.pending.mp4')
    cmd=['ffmpeg','-v','error','-nostdin','-y','-f','concat','-safe','1','-i',str(listing)]
    maps=['-map','0:v:0','-c:v','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:sample_aspect_ratio=1/1','-video_track_timescale',str(q.fps*1000)]
    if not q.silent:
        cmd+=['-ss',str(start/q.fps),'-t',str((end-start)/q.fps),'-i',str(D/'Coast.flac')]
        maps+=['-map','1:a:0','-c:a','aac','-b:a','288k','-ar','48000','-metadata:s:a:0','language=zxx']
    if start==0 and end==MAXTIME*q.fps:
        index=1+int(not q.silent)
        cmd+=['-f','ffmetadata','-i',str(meta),'-i',str(D/'Drift.zh.srt'),'-i',str(D/'Drift.ja.srt')]
        maps+=['-map_metadata',str(index),'-map_chapters',str(index),
              '-map',f'{index+1}:s:0','-map',f'{index+2}:s:0','-c:s','mov_text',
              '-metadata:s:s:0','language=zho','-metadata:s:s:1','language=jpn',
              '-metadata:s:s:0','handler_name=中文 · 日次','-metadata:s:s:1','handler_name=日文 · 日付',
              '-disposition:s:0','default','-disposition:s:1','0']
    sp.run(cmd+maps+['-movflags','+faststart',str(target)],check=True)
    if not valid(target,q,end-start):raise RuntimeError('Invalid muxed frame count or format')
    sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-threads','3','-i',str(target),'-f','null','-'],check=True)
    target.replace(q.output)
    print('Delivered',q.output,q.output.stat().st_size,'bytes',probe(q.output),flush=True)
def main():
    q=configure()
    TMP.mkdir(exist_ok=True); MEDIA.mkdir(exist_ok=True)
    titles()
    if q.titles_only:return
    if not q.silent and q.still is None and not (D/'Coast.flac').exists():
        raise FileNotFoundError('The mix is missing. Use tide.py to recreate Coast.flac')
    if not q.skip_build:sp.run(['sh','make.sh'],cwd=D,check=True)
    if q.still is not None:
        with open(TMP/'still.log','wb') as log:
            render(q,[q.still],['-frames:v','1','-pix_fmt','rgb24','-threads','1',str(q.output)],log,q.samples,0.)
        return
    signature=hashlib.sha256()
    for file in sorted([THIS,*D.glob('*.mm'),*D.glob('*.metal'),*D.glob('*.hpp')]):
        signature.update(file.read_bytes())
    folder=TMP/(f'cut-{q.preset}-{q.width}-{q.quality}-{q.fps}-{q.samples}-'+signature.hexdigest()[:12])
    folder.mkdir(exist_ok=True)
    first=round(q.start*q.fps);end=round(q.stop*q.fps)
    seg=[];start=time.monotonic()
    with open(folder/'render.log','ab') as log:
        for cut,(a,title) in enumerate(STEPS,1):
            b=STEPS[cut][0] if cut<len(STEPS) else MAXTIME
            lower=max(first,round(a*q.fps))
            upper=min(end,round(b*q.fps))
            if lower>=upper:continue
            if shutil.disk_usage(folder).free<1300*1024*1024:raise OSError('Less than 1.3 GB free disk space')
            file=folder/f'shot-{cut:02}-{lower:05}-{upper:05}.mp4'
            ts=[(n+.5)/q.fps for n in range(lower,upper)]
            s=q.samples
            if s>=8 and cut in (2,16,17):s=min(s*2,96)
            shutter=.321 if cut in (3,6,7,8,9,10,14,15,16,17,19) else .468
            if not (q.cache and valid(file,q,len(ts))):
                for trial in range(3):
                    part=file.with_suffix('.pending.mp4')
                    try:
                        render(q,ts,encode(q,len(ts),part),log,s,shutter)
                        if not valid(part,q,len(ts)):raise ValueError('Lost frame in '+file.name)
                        part.replace(file)
                        break
                    except (RuntimeError,ValueError):
                        if trial==2:raise
                        print('Retrying cut',cut,flush=True)
            seg.append(file)
            print(f'{cut:02} {title}  {upper-first:4}/{end-first}   {time.monotonic()-start:.1f}s',flush=True)
    assemble(q,seg,folder,first,end)
if __name__=='__main__':main()
