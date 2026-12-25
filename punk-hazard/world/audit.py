"""Decode every frame, check clocks and chapter boundaries, and measure within-shot continuity."""
import argparse,csv,json,subprocess as sp
import sys
from pathlib import Path
from fractions import Fraction
import numpy as np
from shoot import STEPS,MAXTIME,D,TMP
sys.path.insert(0,str(D.parent/'studio'))
from master import loudness

def probe(file,*args):
    return json.loads(sp.check_output(['ffprobe','-v','error','-of','json',*args,str(file)]))
def verify(file,verbose=True):
    data=probe(file,'-show_streams','-show_chapters','-show_format')
    video=next(s for s in data['streams'] if s['codec_type']=='video')
    sound=next(s for s in data['streams'] if s['codec_type']=='audio')
    subs=[s for s in data['streams'] if s['codec_type']=='subtitle']
    assert [s['tags']['language'] for s in subs]==['zho','jpn']
    assert all(s['disposition']['forced']==0 for s in subs)
    assert [s['disposition']['default'] for s in subs]==[1,0]
    assert len(data['chapters'])==len(STEPS)
    assert [float(ch['start_time']) for ch in data['chapters']]==[a for a,k in STEPS]
    assert [ch['tags']['title'] for ch in data['chapters']]==[k for a,k in STEPS]
    n=int(video['nb_frames'])
    fps=int(Fraction(video['r_frame_rate']))
    assert Fraction(video['avg_frame_rate'])==fps
    assert video['codec_name']=='h264' and video['pix_fmt']=='yuv420p'
    assert video['color_space']==video['color_primaries']==video['color_transfer']=='bt709'
    assert n==fps*MAXTIME and float(video['duration'])==MAXTIME
    assert sound['sample_rate']=='48000' and sound['channels']==2
    assert sound['codec_name']=='aac' and abs(float(sound['duration'])-MAXTIME)<.002
    assert float(video['start_time'])==float(sound['start_time'])==0
    pts=probe(file,'-select_streams','v:0','-show_entries','packet=pts,flags')['packets']
    scale=Fraction(video['time_base'])
    assert sorted(int(x['pts']) for x in pts)==[i/(fps*scale) for i in range(n)]
    keyframes={int(int(p['pts'])*scale*fps) for p in pts if 'K' in p['flags']}
    heads=[round(t*fps) for t,_ in STEPS]
    assert set(heads)<=keyframes
    levels=loudness(file)
    assert -18.0<=levels['LUFS']<=-15.7 and levels['dBTP']<-.8,levels
    print(file.name,n,'frames',fps,'fps',levels,'synchronized,',len(STEPS),'complete shots',flush=True)
    dim=288*162*3
    args=['ffmpeg','-v','error','-xerror','-nostdin','-threads','2','-i',str(file),'-an','-sn',
          '-vf','scale=288:162:flags=area','-f','rawvideo','-pix_fmt','rgb24','pipe:1']
    rows=[];prev=None
    with sp.Popen(args,stdout=sp.PIPE) as process:
        while True:
            raw=process.stdout.read(dim)
            if not raw:break
            i=len(rows)
            assert len(raw)==dim
            pix=np.frombuffer(raw,'uint8').reshape(-1,3).astype('f')
            y=pix[:,0]*.213+pix[:,1]*.715+pix[:,2]*.072
            diff=0 if prev is None else abs(pix-prev).mean()
            rows.append((i,i/fps,sum(i>=j for j in heads),float(diff),float(y.mean()),float(y.std()),
                         float((y<12).mean()),float((y>246).mean()),float(y.max())))
            prev=pix
        assert process.wait()==0
    assert len(rows)==n and min(x[3] for x in rows[1:])>.002
    assert max(x[6] for x in rows)<.93 and max(x[7] for x in rows)<.93
    TMP.mkdir(exist_ok=True)
    with open(TMP/(file.stem+'-frames.csv'),'w') as output:
        table=csv.writer(output)
        table.writerow(['frame','second','shot','delta','mean','sigma','black_share','white_share','brightest'])
        table.writerows(rows)
    result={'width':video['width'],'height':video['height'],'fps':fps,'frames':n,'seconds':MAXTIME,'audio':levels,'cuts':[]}
    for cut,(start,title) in enumerate(STEPS,1):
        group=[r for r in rows if r[2]==cut]
        item=max(group[1:],key=lambda x:x[3])
        low=min(group,key=lambda r:r[4]);high=max(group,key=lambda r:r[4])
        white=max(group,key=lambda r:r[7]);sigma=min(group,key=lambda r:r[5])
        result['cuts'].append({'shot':cut,'title':title,'time':start,'frames':len(group),
            'maximum_delta':round(item[3],3),'at':round(item[1],3),'luma':[round(low[4],1),round(high[4],1)],
            'white_fraction':round(white[7],4),'min_contrast':round(sigma[5],2)})
        if verbose:print(f'{cut:2}  delta {item[3]:5.1f} @ {item[1]:5.2f}   Y {low[4]:4.0f} – {high[4]:4.0f}   white {white[7]:.3f}  min σ {sigma[5]:4.1f} @ {sigma[1]:5.2f}')
    (TMP/(file.stem+'-audit.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    return result
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('file',type=Path,nargs='?',default=D/'Drift.mp4')
    args=cli.parse_args()
    verify(args.file)
