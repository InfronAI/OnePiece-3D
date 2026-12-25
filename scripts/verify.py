"""Decode the deliverables, audit the edit and check the native picture/sound clocks."""
import argparse
import csv
from decimal import Decimal
import json
import hashlib
from pathlib import Path
import re
import subprocess as sp
import wave

import numpy as np

import collect
from edit import timeline, background
from cadence import sample_map
from guides import groups
from measure import aggregate, analyse, load, report
from produce import ROOT, OUT, CONFIG, check, inspect, schedule
import screening

LUMA=np.array([.2126,.7152,.0722])
Y_FILE=ROOT/'film'/'impacts.csv'
FF=['ffmpeg','-nostdin','-hide_banner','-nostats','-xerror']


def decode(path):
    # Do not use fps= here. The decoder must yield all real presentation
    # frames once, in order, even when the display clock is not divisible by 60.
    raw=sp.check_output([*FF,'-v','error','-threads','4','-i',str(path),'-map','0:v:0',
                         '-vf','scale=96:54:flags=area,format=rgb24','-an','-fps_mode','passthrough',
                         '-f','rawvideo','pipe:1'])
    return np.frombuffer(raw,dtype=np.uint8).reshape(-1,54,96,3)


def loudness(path):
    result=sp.run([*FF,'-i',str(path),'-map','0:a:0','-vn','-af','ebur128=peak=true:framelog=verbose',
                   '-f','null','-'],check=True,capture_output=True,text=True)
    tail=result.stderr.rsplit('Summary:',1)[-1]
    def reading(label):
        return float(re.search(label+r':\s+(-?[0-9.]+)',tail).group(1))
    return dict(integrated_lufs=reading('I'),lra_lu=reading('LRA'),true_peak_dbtp=reading('Peak'))


def wav(path,frames,fps):
    with wave.open(str(path)) as audio:
        rate,n,ch,bits=audio.getframerate(),audio.getnframes(),audio.getnchannels(),audio.getsampwidth()*8
        if (rate,n,ch,bits)!=(48000,frames*48000//fps,2,16):
            raise ValueError(f'{path.name}: WAV format or duration mismatch')
        samples=np.frombuffer(audio.readframes(n),dtype='<i2').reshape(n,ch).astype(float)/32768.
        peak=float(abs(samples).max())
        if not .08<peak<1 or np.min(np.std(samples,axis=0))<.001:
            raise ValueError(f'{path.name}: clipping or silent channel')
    return dict(sample_rate=rate,samples_per_channel=n,channels=ch,bit_depth=bits,
                peak_dbfs=round(20*np.log10(peak),2),
                rms_dbfs=round(10*np.log10(np.mean(samples*samples)),2),**loudness(path))


def verify_edit(name):
    with (OUT/(name+'-edit.csv')).open(encoding='utf-8') as f:
        rows=list(csv.DictReader(f))
    used=[(int(r['master_frame']),r['scene'],int(r['shot_frame']),r['source'],int(r['source_frame_24']))
          for r in rows]
    samples=[(int(r['from_24']),int(r['to_24']),float(r['phase'])) for r in rows]
    decisions=timeline(name)
    expected=[(x.number,x.scene,x.offset,x.take,x.local) for x in decisions]
    if used!=expected:raise ValueError('Master decision list is stale: '+name)
    if samples!=sample_map(decisions):raise ValueError('Cadence table is stale: '+name)
    layers=[(r['background'],int(r['background_frame_24'])) for r in rows]
    if layers!=[background(row) for row in decisions]:raise ValueError('Background table is stale: '+name)
    visible=sum(r[3]!='-' for r in used)
    intermediate=sum(a!=b for a,b,_ in samples)
    inputs={(r[3],frame) for r,(a,b,_) in zip(used,samples) if r[3]!='-' for frame in (a,b)}
    inputs.update((k,i) for k,i in layers if i>=0)
    return dict(decisions=len(used),layered_frames=sum(i>=0 for k,i in layers),model_takes=len({r[3] for r in used}-{'-','geometry'}),
                geometry_frames=sum(r[3]=='geometry' for r in used),
                held_or_direct_frames=visible-intermediate,intermediate_frames=intermediate,
                distinct_source_frames=len(inputs))


def peaks(measured,file):
    with Y_FILE.open(encoding='utf-8') as f:
        desired={int(r['frame']):float(r['target_luma']) for r in csv.DictReader(f)}
    frames=list(desired)
    luma=measured[:,1:4]@LUMA
    diff=np.abs(luma[frames]-np.array(list(desired.values())))
    if max(diff)>6.5 or np.mean(diff)>2.:
        raise ValueError(f'{file}: residual exposure {diff.max():.3f} at {frames[int(diff.argmax())]}')
    if not (luma[2486]<110<luma[2489] and luma[2499]>230 and luma[2496]<80):
        raise ValueError(f'{file}: incorrect hit direction or timing')
    return dict(frames=len(frames),mean_abs_error=round(float(diff.mean()),3),
                max_abs_error=round(float(diff.max()),3),worst_frame=frames[int(diff.argmax())])


def movie(name,variant):
    fps,w,h,stem,motion,title=CONFIG[name]
    shots=schedule(name)
    frames=shots[-1]['end']
    start=shots[-1]['first'] if shots[-1]['scene']=='black' else frames
    if variant=='motion':
        w,h,stem=(952 if name=='strait' else 960),540,motion
    elif variant=='anime':stem+='_anime'
    elif variant=='hevc':stem+='_HEVC'
    path=OUT/(stem+'.mp4')
    audible=variant!='motion'
    meta={}
    if variant=='hevc':
        meta.update(screening.audit(path))
        print('HEVC timestamp check passed',flush=True)
    else:
        check(path,w,h,fps,frames,audible)
        streams=inspect(path)
        if len(streams)!=int(audible)+1:raise ValueError('Unexpected tracks')
        vid=streams[0]
        if vid['codec_name']!='h264' or vid['start_pts'] or abs(float(vid['duration'])-frames/fps)>.00001:
            raise ValueError(f'Incorrect picture clock: {path.name}')
        if name=='strait' and vid['time_base']!='1/16000':
            raise ValueError('Long-form video needs the 16 kHz clock')
        ticks=int(vid['time_base'].split('/')[1])
        stamps=screening.packets(path,'v')
        if [n for n,k in stamps]!=[round(n*ticks/fps) for n in range(frames)]:
            raise ValueError(f'Gap in presentation timestamps: {path.name}')
        if audible:
            audio=streams[1]
            if (audio['codec_name'],int(audio['sample_rate']),audio['channels'],audio['start_pts'],
                audio['duration_ts'])!=('aac',48000,2,0,frames*48000//fps):
                raise ValueError('Incorrect audio encoding: '+path.name)
    if audible:
        meta.update(loudness(path))
        if meta['true_peak_dbtp']>=0:raise ValueError(f'Clipping: {path.name}')
    rgb=decode(path)
    stats=analyse(rgb,stride=1)
    black=np.where(np.max(stats[:,1:4],axis=1)<4)[0]
    if len(rgb)!=frames or not np.array_equal(black,np.arange(start,frames)):
        raise ValueError(f'{path.name}: unexpected length or black range {len(rgb)}, {black[:8]}')
    changes=stats[:,7]
    for s in shots:
        if s['scene']!='black' and changes[s['first']+1:s['end']].max()<.49:
            raise ValueError(f"{path.name}: no motion inside {s['scene']}")
    if audible:
        if name=='strait':
            meta['impact_luma_0_255']=peaks(stats,path.name)
        else:
            if min(changes[144:147])<60 or (stats[146:149,1:4]@LUMA).min()<245:
                raise ValueError('Clash timing changed')
            meta['contact_frame']=144
            meta['contact_frame_changes']=np.round(changes[144:147],2).tolist()
    coarse=None
    if name=='strait' and audible:
        coarse=aggregate(analyse(rgb[::4],stride=4))
        meta['shot_errors_15hz']=report(coarse,load(ROOT/'film/timing.csv'))
    with path.open('rb') as src:
        checksum=hashlib.file_digest(src,'sha256').hexdigest()
    return dict(file=path.name,sha256=checksum,width=w,height=h,fps=fps,frames=frames,picture_seconds=frames/fps,
                action_shots=sum(s['scene']!='black' for s in shots),black_frames=len(black),
                first_black_frame=int(black[0]) if len(black) else None,
                nonblack_mean_change=round(float(changes[1:start].mean()),3),**meta),coarse


def write_colors(variants):
    reference=load(ROOT/'film'/'timing.csv')
    runs={'ref':reference,'first':load(ROOT/'film'/'first-version.csv'),**variants}
    with (OUT/'color-review.csv').open('w',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['scene','title','first','end',*(k+'_'+c for k in runs for c in ('r','g','b','contrast','change'))])
        for s in schedule('strait')[:-1]:
            values=[float(x) for data in runs.values() for x in data[s['scene']][[0,1,2,3,6]]]
            w.writerow([s['scene'],s['title'],s['first'],s['end'],*(round(x,3) for x in values)])
    return {key:report(table,reference) for key,table in runs.items() if key!='ref'}


def verify_guides():
    for slug,cuts in groups():
        own=OUT/'guides'/slug
        for still in ['A.jpg','B.jpg','direction.txt']:
            if not (own/still).stat().st_size:raise ValueError(slug+' missing '+still)
        count=cuts[-1]['end']-cuts[0]['first']
        check(own/'motion.mp4',952,540,60,count,False)
        sp.run([*FF,'-v','error','-threads','3','-i',str(own/'motion.mp4'),'-f','null','-'],check=True)
    return len(list(groups()))


def verify_dubs():
    import cast
    import dub
    lines=cast.sheet()
    for lang,filename in dub.CAPTIONS.items():
        if (OUT/filename).read_text(encoding='utf-8')!=dub.captions(lines,lang):
            raise ValueError('Stale captions '+lang)
    mixes={}
    for stem in (dub.STEM,dub.WAVE):
        mixes[stem]=wav(OUT/stem,4551,60)
    audio=set()
    editions={}
    for movie,original in dub.PRINTS.items():
        path=OUT/movie
        check=dub.audit(path,OUT/original)
        check.update(loudness(path))
        if check['true_peak_dbtp']>=0:raise ValueError('Japanese audio clips')
        sound=sp.check_output([*FF,'-v','error','-i',str(path),'-map','0:a:0','-c:a','copy',
                               '-f','hash','-hash','sha256','pipe:1']).decode().strip()
        check['aac_hash']=sound
        audio.add(sound)
        editions[movie]=check
    if len(audio)!=1:raise ValueError('Dubbed versions have different audio')
    print('Japanese track, packet copies and both subtitle streams checked',flush=True)
    return dict(lines=len(lines),efforts=len(cast.sheet(efforts=True)),editions=editions,mixes=mixes)


def main(hevc=True):
    ledger=collect.verify()
    if Decimal(ledger['generation_usd'])>100:raise ValueError('Generation budget exceeded')
    data=dict(model=ledger)
    colors={}
    for name in CONFIG:
        fps,_,_,*_=CONFIG[name]
        count=schedule(name)[-1]['end']
        checks=dict(edit=verify_edit(name),mix=wav(OUT/(name+'.wav'),count,fps))
        if name=='strait':
            for track in ['score','foley']:
                checks[track]=wav(OUT/'audio'/('Strait_'+track+'.wav'),count,fps)
        for variant in ['anime','render','motion']+(['hevc'] if name=='strait' and hevc else []):
            checks[variant],coarse=movie(name,variant)
            if coarse:colors[variant]=coarse
        data[name]=checks
    if hevc:data['japanese']=verify_dubs()
    data['guide_reels']=verify_guides()
    data['shot_errors_15hz']=write_colors(colors)
    data['units']={'rgb':'shot mean absolute channel error on 0..255, not similarity',
                   'contrast':'absolute difference in luma standard deviation',
                   'motion':'mean absolute difference of within-shot frame change, 15 Hz',
                   'pp':'percentage points, centroids in normalized coordinates',
                   'sample':'96x54 area-downsampled RGB, shot means weighted by shot length, no black tail'}
    encoded=json.dumps(data,indent=2,ensure_ascii=False,allow_nan=False)+'\n'
    (OUT/'verification.json').write_text(encoded,encoding='utf-8')
    print('Verified',list(colors),'and 16 guides. See out/verification.json')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-hevc',action='store_true')
    main(hevc=not parser.parse_args().no_hevc)
