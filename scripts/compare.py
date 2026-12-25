"""Local reference review. No reference media is copied into the deliverables."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import math
import os
import subprocess as sp
import tempfile

import numpy as np

from produce import ROOT, BUILD, OUT, inspect, schedule
from screening import audit, packets
from dub import PRINTS
from verify import decode, loudness, LUMA, analyse

REFERENCE=ROOT/'reference'/'BV1MBmdzrEgv.mp4'
MASTERS={'anime':OUT/'Strait_anime.mp4','render':OUT/'Strait.mp4','hevc':OUT/'Strait_HEVC.mp4'}
N=4551
END=4314


def digest(path):
    with path.open('rb') as fp:
        return hashlib.file_digest(fp,'sha256').hexdigest()


def cache_pair(path):
    fingerprint=digest(path)
    # Numeric statistics only. The input pixels are not written to disk.
    prefix=BUILD/'comparison'
    prefix.mkdir(exist_ok=True,parents=True)
    file=prefix/(fingerprint+'.npy')
    if not file.exists():
        result=analyse(decode(path),stride=1)
        if result.shape!=(N,17):raise ValueError(f'{path.name}: mismatch in frame count')
        np.save(file,result)
    return fingerprint,np.load(file,allow_pickle=False)


def fields(line):
    return dict(x.split(':',1) for x in line.strip().split() if ':' in x)


def full_reference(left,right,left_hash,right_hash):
    cache=BUILD/'comparison'/('v1-'+left_hash+'-'+right_hash+'.npy')
    if cache.exists():return np.load(cache,allow_pickle=False)
    graph=('[0:v]settb=1/60,setpts=N,format=yuv420p,split=2[r1][r2];'
           '[1:v]settb=1/60,setpts=N,format=yuv420p,split=2[c1][c2];'
           '[c1][r1]psnr=stats_file=psnr.log:stats_version=2:shortest=1[p];'
           '[c2][r2]ssim=stats_file=ssim.log:shortest=1[s]')
    command=['ffmpeg','-nostdin','-hide_banner','-v','error','-xerror','-filter_complex_threads','4',
             '-threads','4','-i',str(left.resolve()),'-threads','4','-i',str(right.resolve()),
             '-filter_complex',graph,'-map','[p]','-map','[s]','-an','-f','null','-']
    with tempfile.TemporaryDirectory(dir=BUILD) as directory:
        folder=Path(directory)
        sp.run(command,cwd=folder,check=True)
        psnr=(folder/'psnr.log').read_text().splitlines()[1:]
        ssim=(folder/'ssim.log').read_text().splitlines()
    data=[]
    for frame,(p,s) in enumerate(zip(psnr,ssim,strict=True)):
        p,s=fields(p),fields(s)
        if p['n']!=s['n'] or int(s['n'])!=frame+1:raise ValueError('Missing full-size frames')
        data.append([float(p['mse_avg']),float(p['psnr_avg']),float(s['All']),float(s['Y'])])
    if len(data)!=N:raise ValueError('Incomplete full-resolution comparison')
    np.save(cache,np.array(data))
    return np.asarray(data)


def rounded(v):
    return round(float(v),5)


def motion_curve(stats):
    """Mean absolute RGB change per adjacent pair, in thousandths of a level."""
    return np.rint(stats[:,7]*1000.).astype(int).tolist()


def write_curves(reference_y,stats,matched=False,reference_change=None):
    curves={'reference':reference_y}
    for name,array in stats.items():
        curves[name]=np.rint(array[:,1:4]@LUMA).astype(int).tolist()
    if any(len(t)!=N or min(t)<0 or max(t)>255 for t in curves.values()):
        raise ValueError('Invalid luminance scale or length')
    if reference_change is not None:
        changes={'reference':reference_change,**{k:motion_curve(a) for k,a in stats.items() if k!='hevc'}}
        if any(len(t)!=N or t[0]!=0 or min(t)<0 or max(t)>255000 for t in changes.values()):
            raise ValueError('Invalid motion curve')
        curves['changes']=changes
    if matched:
        with (OUT/'frame-comparison.csv').open(encoding='utf-8') as table:
            rows=list(csv.DictReader(table))
        if len(rows)!=N:raise ValueError('Incomplete comparison')
        curves['review']={}
        for version in ('anime','render'):
            ssim=[int(round(float(r[version+'_ssim_yuv'])*1000000)) for r in rows]
            luma=[int(round(abs(float(r[version+'_y'])-float(r['reference_y']))*1000)) for r in rows]
            curves['review'][version]=dict(ssim=ssim,luma=luma)
    # Measurements only, never frame thumbnails or audio samples.
    (OUT/'levels.js').write_text('window.LIGHT_CURVES = '+json.dumps(curves,separators=(',',':'))+';\n')


def refresh_curves():
    """Regenerate curves without source media in a portable project."""
    ref=json.loads((ROOT/'film'/'reference-levels.json').read_text())
    stats={};hashes={}
    for kind,path in MASTERS.items():
        if not path.is_file():continue
        hashes[kind],stats[kind]=cache_pair(path)
    # The shipping comparison describes only the measured masters. Keep the
    # evidence separate if an offline edit changed them without a reference.
    data=OUT/'comparison.json'
    old=json.loads(data.read_text()) if data.is_file() else {}
    changed=any(hashes.get(k)!=old.get(k,{}).get('sha256') for k in MASTERS)
    if old:
        for filename in PRINTS:
            if not (OUT/filename).exists() or digest(OUT/filename)!=old.get('japanese',{}).get(filename,{}).get('sha256'):
                changed=True
    if old and changed:
        saved=BUILD/'previous-comparison'/digest(data)
        saved.mkdir(parents=True,exist_ok=True)
        for file in ['comparison.json','frame-comparison.csv','shot-comparison.csv','review.md']:
            if (OUT/file).is_file():(OUT/file).replace(saved/file)
        print('Master changed. Kept the previous comparison in',saved)
    change=json.loads((ROOT/'film'/'reference-change.json').read_text())
    write_curves(ref,stats,matched=bool(old and not changed and (OUT/'frame-comparison.csv').is_file()),
                 reference_change=change)


def summary(base,stats,full):
    if any(len(ar)!=N for ar in (base,stats,full)):raise ValueError('Invalid length')
    ref=base[:END]
    take=stats[:END]
    # Headers and end credits are deliberately outside the action window.
    y=take[:,1:4]@LUMA
    goal=ref[:,1:4]@LUMA
    delta=np.abs(y-goal)
    mse=full[:END,0].mean()
    out=dict(action_frames=END,action_psnr_yuv_db=rounded(10*math.log10(255**2/mse)) if mse else 'inf',
             action_ssim_yuv=rounded(full[:END,2].mean()),action_ssim_y=rounded(full[:END,3].mean()),
             equal_action_frames=int(np.isinf(full[:END,1]).sum()),
             frame_mean_rgb_mae=rounded(np.abs(take[:,1:4]-ref[:,1:4]).mean()),
             frame_mean_y_mae=rounded(delta.mean()),frame_mean_y_p95=rounded(np.percentile(delta,95)),
             frame_mean_y_correlation=rounded(np.corrcoef(y,goal)[0,1]),
             frame_mean_y_peak_error=rounded(delta.max()),worst_y_frame=int(delta.argmax()),
             consecutive_change_mae=rounded(abs(take[1:,7]-ref[1:,7]).mean()),
             frame_change_variation=rounded(np.abs(np.diff(take[1:,7])).mean()),
             reference_change_variation=rounded(np.abs(np.diff(ref[1:,7])).mean()),
             black_tail_frames=N-END,black_tail_ssim_yuv=rounded(full[END:,2].mean()))
    return out


def seconds_db(path):
    """RMS of the first 75 complete seconds in stereo. Keep no samples."""
    # Sample-count trim after conversion. A container timestamp trim can discard
    # two samples because of the seven isolated AAC timestamp adjustments.
    command=['ffmpeg','-v','error','-nostdin','-xerror','-i',str(path),'-vn',
             '-ac','2','-af','aresample=12000,atrim=end_sample=900000','-f','f32le','pipe:1']
    pcm=np.frombuffer(sp.check_output(command),dtype='<f4')
    if pcm.size!=1800000:raise ValueError(f'Too little audio to measure 75 seconds of {path.name}')
    audio=pcm.reshape(75,24000)
    return 10*np.log10(1e-10+np.mean(audio**2,axis=1))


def camera(path):
    tracks=inspect(path)
    v,a=tracks[:2]
    times=packets(path,'v')
    scale=int(v['time_base'].split('/')[1])
    ms=np.array([i for i,k in times])*1000./scale
    starts=[index for index,(_,key) in enumerate(times) if key]
    return dict(sha256=digest(path),file=path.name,video_pts_count=len(times),
                video_clock=v['time_base'],keyframes=starts,audio_clock=a['time_base'],
                audio_packets=int(a['nb_frames']),audio_duration=float(a['duration']),
                video_seconds=float(v['duration']),**loudness(path)),ms


def output(ref,variants,details):
    # Reports, CSV and the offline peak buttons must break ties identically.
    # Keep raw floating point precision for averages and the overall metrics.
    review={k:np.rint(np.column_stack((a[:,1:4]@LUMA,a[:,7]))*1000.).astype(int)
            for k,a in [('reference',ref),*((k,t[0]) for k,t in variants.items())]}
    frames=[]
    shot_rows=[]
    for s in schedule('strait'):
        first,end=s['first'],s['end']
        frames.extend([s['scene']]*(end-first))
        record=dict(scene=s['scene'],title=s['title'],first=first,end=end)
        goal=ref[first:end,1:4]@LUMA
        for k,(ts,full) in variants.items():
            d=abs(ts[first:end,1:4]@LUMA-goal)
            record[k+'_y_mae']=round(float(d.mean()),3)
            record[k+'_ssim']=rounded(full[first:end,2].mean())
            gaps=abs(review[k][first:end]-review['reference'][first:end])
            record[k+'_peak_error_frame']=first+int(gaps[:,0].argmax())
            # The first frame measures the cut to a new shot. Report activity
            # inside each shot separately so that a cut cannot mask the action.
            error=abs(ts[first+1:end,7]-ref[first+1:end,7])
            record[k+'_within_shot_change_mae']=round(float(error.mean()),3)
            record[k+'_peak_change_error_frame']=first+1+int(gaps[1:,1].argmax())
        shot_rows.append(record)
    with (OUT/'shot-comparison.csv').open('w',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(shot_rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(shot_rows)
    with (OUT/'frame-comparison.csv').open('w',encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['frame','scene','seconds','reference_y','reference_change',
                    *(k+'_'+field for k in variants for field in ('y','psnr_yuv_db','ssim_yuv','ssim_y','change'))])
        for i in range(N):
            w.writerow([i,frames[i],round(i/60,7),*(review['reference'][i]/1000.),
                        *(x for k,(_,full) in variants.items()
                          for x in (review[k][i,0]/1000.,*full[i,1:],review[k][i,1]/1000.))])
    write_curves(np.rint(ref[:,1:4]@LUMA).astype(int).tolist(),
                 {k:t[0] for k,t in variants.items()},matched=True,reference_change=motion_curve(ref))
    (OUT/'comparison.json').write_text(json.dumps(details,ensure_ascii=False,allow_nan=False,indent=2)+'\n')


def compare(path=REFERENCE,hevc=True):
    if not path.is_file():
        raise FileNotFoundError('Place the 60 fps reference MP4 in reference/ or pass --reference PATH')
    audit(path)
    base_hash,base=cache_pair(path)
    original,clock=camera(path)
    ref_audio=seconds_db(path)
    black=np.where(base[:,1:4].max(axis=1)<4)[0]
    if not np.array_equal(black,np.arange(END,N)):raise ValueError('Reference tail mismatch')
    details=dict(reference=original,
                 notes=['Native-size FFmpeg PSNR and SSIM in 8-bit YUV 4:2:0, frame to frame by display order.',
                        'The 4314-frame action window excludes 237 black frames.',
                        'Mean colour and brightness use 96x54 area-reduced RGB on a 0 to 255 scale.',
                        'A correlation or SSIM value is not a percentage of reproduction.',
                        'Frame change variation is the average absolute difference of successive RGB change magnitudes.',
                        'Audio level errors use the 75 full one-second stereo RMS windows sampled at 12 kHz.'])
    variants={}
    for k,master in MASTERS.items():
        if k=='hevc' and not hevc:continue
        print('Checking',master.name,flush=True)
        right_hash,stats=cache_pair(master)
        full=full_reference(path,master,base_hash,right_hash)
        variants[k]=stats,full
        meta,times=camera(master)
        sound=seconds_db(master)
        meta['audio_level_mae_db']=rounded(abs(sound-ref_audio).mean())
        meta['audio_level_correlation']=rounded(np.corrcoef(sound,ref_audio)[0,1])
        meta['max_abs_display_time_error_ms']=rounded(np.abs(times-clock).max())
        meta['identical_keyframe_positions']=meta['keyframes']==original['keyframes']
        if k=='hevc':
            audit(master)
            meta['identical_aac_timestamps']=packets(path,'a')==packets(master,'a')
            if not meta['identical_aac_timestamps'] or not np.array_equal(times,clock):
                raise ValueError('Screening print has different presentation times')
        details[k]={**meta,**summary(base,stats,full)}
        print(k,details[k]['frame_mean_y_mae'],details[k]['action_ssim_yuv'],flush=True)
    if hevc:
        h,a=MASTERS['hevc'],MASTERS['anime']
        quality=full_reference(a,h,details['anime']['sha256'],details['hevc']['sha256'])
        details['compression_vs_anime']={'action_psnr_yuv_db':rounded(10*math.log10(255**2/quality[:END,0].mean())),
                                         'action_ssim_yuv':rounded(quality[:END,2].mean())}
    from dub import audit as check_dub
    details['japanese']={}
    for name,base_name in PRINTS.items():
        p=OUT/name
        if not p.is_file() or not hevc and base_name=='Strait_HEVC.mp4':continue
        check_dub(p,OUT/base_name)
        data,times=camera(p)
        sound=seconds_db(p)
        data.update(unmodified_video_from=base_name,
                    audio_level_mae_db=rounded(abs(sound-ref_audio).mean()),
                    audio_level_correlation=rounded(np.corrcoef(sound,ref_audio)[0,1]),
                    max_abs_display_time_error_ms=rounded(abs(times-clock).max()),
                    identical_keyframe_positions=data['keyframes']==original['keyframes'],
                    identical_aac_timestamps=packets(path,'a')==packets(p,'a'))
        if not data['identical_aac_timestamps'] or not np.array_equal(times,clock):
            raise ValueError('Incorrect dubbed presentation times')
        details['japanese'][name]=data
    output(base,variants,details)
    from report import write
    write(details)
    return details


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference',type=Path,default=REFERENCE)
    parser.add_argument('--no-hevc',action='store_true')
    parser.add_argument('--levels-only',action='store_true',help='Refresh the viewer without the reference movie')
    opts=parser.parse_args()
    if opts.levels_only:refresh_curves()
    else:compare(opts.reference,not opts.no_hevc)
