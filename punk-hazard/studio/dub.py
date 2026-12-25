"""Patch finished, isolated spoken takes into the audio drama.
No identification, synthesis or model training. IDs in Recording.csv cover 18 lines. Use --long for all 24 in TenDays.csv.
Example: python studio/dub.py --takes my-lines --name take-02
Example: python studio/dub.py --long --book --takes day-seven --name watch
Example: python studio/dub.py --omit K --name learn-k
"""
from pathlib import Path
import argparse, json, re, tempfile, shutil, subprocess as sp
from desk import SR,N,rms,gain,db,np,wavfile,Stage,encode,vocal
from lines import TOTAL,ROOT,OUT,TMP,actors,selected,spatial,table
from master import mastering,sumprint,loudness
def load_file(path):
    args=['ffmpeg','-v','error','-nostdin','-xerror','-i',str(path),'-map','0:a:0',
          '-t','25','-ar',str(SR),'-ac','1','-f','f32le','pipe:1']
    raw=sp.check_output(args)
    x=np.frombuffer(raw,'<f4')
    if len(x)<N(.18) or len(x)>=N(24.999) or not np.isfinite(x).all() or rms(x)<.00004:
        raise ValueError(f'{path.name}: expected one audible line, less than 25 seconds.')
    return x
def edit(x,budget,key):
    # Keep both fricatives. Only remove low-energy padding at the very ends.
    step=N(.005)
    y=np.pad(x,(0,(-len(x))%step)).reshape(-1,step)
    env=np.sqrt(np.mean(y*y,axis=1))
    hit=np.flatnonzero(env>env.max()*float(gain(-36)))
    if len(hit)<8:raise ValueError(key+' has no clear onset')
    a=max(0,int(hit[0])*step-N(.033))
    b=min(len(x),(int(hit[-1])+1)*step+N(.056))
    src=x[a:b]
    v=src
    rate=1.
    if len(src)>N(budget):
        rate=(len(src)/SR+.026)/budget
        if rate>1.13:
            raise ValueError(f'{key}: take lasts {len(src)/SR:.3f}s. Record within {budget:.2f}s or revise the performance.')
        for _ in range(2):
            args=['ffmpeg','-v','error','-nostdin','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0',
                '-af','atempo=%.6f'%rate,'-f','f32le','pipe:1']
            v=np.frombuffer(sp.check_output(args,input=src.tobytes()),'<f4')
            if len(v)<=N(budget):break
            rate*=1.008
    if not N(.08)<=len(v)<=N(budget):raise ValueError(key+' does not fit, take kept intact.')
    return v,round(rate,4)
FORMATS={'.m4a','.aiff','.aif','.mp3','.wav','.flac','.ogg'}
def gather(folder,slots):
    found={}
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() not in FORMATS:continue
        key=path.stem.upper()
        if key not in slots:continue
        if key in found:raise ValueError('Two inputs for '+key)
        if path.is_file():found[key]=path
    if not found:raise ValueError('No matching dialogue takes in '+str(folder))
    return found
def prepare(takes,omit,long):
    """Decode each new line once, before doing any processing of music or sound effects."""
    timeline=table('captions')
    local=list(timeline)
    info={row['id']:(row['role'],row['db']) for row in actors()}
    if long:
        from listening_extra import long_reading,SHORT
        from watch import TAKES
        timeline=long_reading()[0]
        for t in SHORT.values():local.extend(t)
        info.update({k:(r['source'][0].upper(),r['db']) for k,r in TAKES.items()})
    slots={k:(a,b) for a,b,k,*_ in timeline if k}
    starts={k:a for a,b,k,*_ in local if k}
    assert len(starts)==len(slots)==(24 if long else 18)
    found=gather(takes,slots) if takes else {}
    if takes and not long and any(p.stem.upper() in {'K10','K11','K12','S10','S11','S12'}
                                    and p.suffix.lower() in FORMATS for p in takes.iterdir()):
        raise ValueError('This folder contains lines from the extended edition. Use --long.')
    rows=[]
    clips={}
    for key in slots:
        if key not in found:continue
        a,b=slots[key]
        clip,rate=edit(load_file(found[key]),b-a,key)
        role,level=info[key]
        x=vocal(clip,SR,1.,role,level)
        assert len(x)<=N(b-a) and np.isfinite(x).all()
        clips[key]=(starts[key],x)
        rows.append({'cue':key,'at':a,'end':round(a+len(x)/SR,4),'tempo':rate})
    def take(key,t,x):
        # For inserts t is relative to the room, while the log always uses the programme clock.
        # Exertions (k01, k02, sigh, smile...) are distinct from uppercase dialogue IDs.
        if key in clips:return clips[key]
        return t,None if info[key][0] in omit else x
    return take,rows

def run(takes,omit,base,long=False,check=False,book=False):
    if book and (not long or not takes or omit):
        raise ValueError('Use --book with --long and --takes, without --omit.')
    target=ROOT/'recast'/base
    if not check and target.exists():raise FileExistsError('Take already exists. Pick another --name: '+base)
    label='TenDays' if long else 'Whistle'
    take,rows=prepare(takes,omit,long)
    log={'edition':label,'takes':rows,'omitted_stock':sorted(omit)}
    if check:
        print(json.dumps(log,ensure_ascii=False,indent=2))
        return log
    target.parent.mkdir(exist_ok=True)
    TMP.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=TMP) as folder:
        folder=Path(folder)
        work=folder/'result';work.mkdir()
        if long:
            from extended import mix,filter_
            cast,effects,music=mix(take)
            wavfile.write(folder/'cast.wav',SR,cast)
            y=filter_(cast+effects+music,25.7)
            del cast,effects,music
        else:
            m=Stage(TOTAL)
            for row in actors():
                t,x=take(row['id'],row['at'],selected(row))
                if x is not None:spatial(m,row,t,x)
            m.save(folder/'cast.wav')
            del m
            for ch in ['action','tide','score']:
                sp.run(['ffmpeg','-nostdin','-y','-v','error','-i',str(OUT/'stems'/(ch+'.flac')),
                    '-c:a','pcm_f32le',str(folder/(ch+'.wav'))],check=True)
            y=sumprint(folder=folder)
        pending=folder/'new.wav'
        mastering(y,pending,'Print')
        meta=['-metadata','title=第十日的汽笛 · 录音试混']
        for suffix in ['.wav','.mp3']:encode(pending,work/(label+suffix),meta)
        encode(folder/'cast.wav',work/'cast.flac',['-metadata','title=第十日的汽笛 · 本次人声分轨'])
        for lang in ['zh','ja','both']:
            sub=OUT/(label+'.'+lang+'.srt')
            shutil.copy2(sub,work/sub.name)
        log['print']=loudness(work/(label+'.wav'))
        if book:
            from reader_audio import recast_book
            recast_book(work,folder,rows,take)
            log['soundbook']='TenDays_Soundbook.html'
        (work/'takes.json').write_text(json.dumps(log,indent=2)+'\n')
        if target.exists():raise FileExistsError(target)
        work.rename(target)
    print(len(rows),'recorded lines; print:',target,flush=True)
    return log
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--takes',type=Path,help='Local folder of finished line recordings')
    ap.add_argument('--name',default='rehearsal',help='New output name inside recast/')
    ap.add_argument('--omit',nargs='+',choices=['K','S'],default=[],help='Mute all remaining synthetic takes of these roles')
    ap.add_argument('--long',action='store_true',help='Use the 211-second audio drama, including K10 through S12')
    ap.add_argument('--book',action='store_true',help='Also export an offline illustrated book. Requires --long --takes without --omit.')
    ap.add_argument('--check',action='store_true',help='Check timings and print a cue report without writing a mix')
    a=ap.parse_args()
    if not a.takes and not a.omit:ap.error('Choose --takes or --omit')
    if not re.fullmatch(r'[\w-]{1,64}',a.name):ap.error('Use letters, digits, dash or underscore for --name')
    if a.book and (not a.long or not a.takes or a.omit):ap.error('--book requires --long and --takes, without --omit.')
    run(a.takes,set(a.omit),a.name,a.long,a.check,a.book)
