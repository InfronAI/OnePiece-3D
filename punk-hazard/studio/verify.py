"""Release checks. Run from a clean directory using 'python studio/build.py verify'."""
import csv, json, re, os, sys, subprocess as sp, wave, struct
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
from pypdf import PdfReader
from book import R, data, dim, folio, lines, speakers, links
from listening import cues,mark
from chron import complete,combined,leaves
from listening_extra import long_reading,fill,SHORT,SPAN,layout
from readings import SELECTION,programme
from master import loudness
from lines import actors
from desk import np,SR
sys.path.insert(0,str(R/'world'))
from shoot import TRACKS,STEPS,MAXTIME
def file(path):
    p=(R/path).resolve()
    assert p.is_relative_to(R) and p.is_file() and p.stat().st_size>0,path
    return p
def raw(path):return file(path).read_text(encoding='utf-8')
def probe(path):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file(path))]))['streams']
def decode(path):
    buf=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(file(path)),'-map','0:a:0','-f','f32le','pipe:1'])
    y=np.frombuffer(buf,'<f4').reshape(-1,2)
    assert np.isfinite(y).all() and np.max(abs(y))<1.001,path
    return y
def track(path,seconds=None,depth=None,level=False,read=False):
    a=next(q for q in probe(path) if q['codec_type']=='audio')
    assert int(a['channels'])==2 and int(a['sample_rate'])==SR,path
    d=float(a['duration'])
    if seconds:assert abs(d-seconds)<.05,(path,d,seconds)
    if depth:assert int(a.get('bits_per_raw_sample',0))==depth,(path,a)
    if level:
        lv=loudness(file(path))
        assert -20<lv['LUFS']<-13.4 and lv['dBTP']<-.9,(path,lv)
        print(' ',Path(path).name,f"{d:.3f}s",lv,flush=True)
    if read:
        y=decode(path)
        if seconds:assert len(y)==round(SR*seconds),path
        return y
class Local(HTMLParser):
    def __init__(self,page):
        super().__init__();self.ids=set();self.refs=[];self.media=[];self.ident=None;self.blobs={}
        self.feed(raw(page));self.close()
    def handle_starttag(self,tag,attrs):
        elt=dict(attrs)
        if 'id' in elt:
            assert elt['id'] not in self.ids,elt['id']
            self.ids.add(elt['id'])
        if tag=='script' and elt.get('type')=='application/json':self.ident=elt['id']
        for k in ('src','href','poster'):
            if not elt.get(k):continue
            val=urlparse(elt[k])
            if val.scheme:
                assert tag=='a' and val.scheme=='https' and k=='href'
            elif val.path:self.refs.append(unquote(val.path))
            elif val.fragment:self.refs.append('#'+val.fragment)
        if tag in ('img','video','audio'):self.media.append(elt['src'])
    def handle_data(self,d):
        if self.ident is not None:self.blobs[self.ident]=json.loads(d)
    def handle_endtag(self,t):
        if t=='script':self.ident=None
def pages(require_film=True):
    specs=['index.html','ten-days.html','radio.html']+(['island.html'] if require_film else [])
    total=0
    for name in specs:
        q=Local(name)
        for url in q.refs:
            if url.startswith('#'):assert url[1:] in q.ids,url
            else:file(url)
            total+=1
        assert not any(s.startswith('/') for s in q.refs)
        if name=='index.html':
            assert sum(x.endswith('.png') for x in q.media)==20
            assert all('output/pdf/'+z+'.pdf' in q.refs for z in ('Whistle','TenDays'))
            assert all(c['id'] in q.ids for c in complete)
            assert [s for s in q.media if s.startswith(('sound/','world/'))]==['sound/TenDays.mp3']
            from soundbook import MASTER,VOICE,clips
            media=re.findall(r'data-sound="([^"]+)"',raw(name))
            assert len(media)==38 and set(media)=={MASTER,*(VOICE+k+'.mp3' for k in clips())}
            assert 'reader-player' in q.ids and 'soundbook.js' in q.refs and 'soundbook.css' in q.refs
            assert '<video' not in raw(name) and '<iframe' not in raw(name)
            for host in ('tsf-official.com/talent/takehito-koyasu/#voice',
                         'osawa-inc.co.jp/men/tachikifumihiko/#mp3jWrap_3'):
                assert raw(name).count('href="https://'+host+'"')==1
            assert 'web.src=link.href' in raw('soundbook.js')
            for item in media:file(item)
            assert raw(name).count('class="says ')==24
        if name=='island.html':
            assert q.blobs['cueData']['shots']==[list(step) for step in STEPS]
            assert 'world/Drift.mp4' in q.media
            assert not any(x.startswith(('sound/','art/')) for x in q.media)
            assert len(re.findall('data-cue=',raw(name)))==len(STEPS)==20
        if name in ('radio.html','ten-days.html'):
            rows,chapters=long_reading() if name=='ten-days.html' else (cues(),data('script/chapters-audio.json'))
            assert q.blobs['libretto']==dict(cues=rows,chapters=chapters)
            assert 'cast-reference' in q.ids and ('radio.html' if name=='ten-days.html' else 'ten-days.html') in q.refs
            assert q.blobs['marks']==programme()[0]
            assert [int(v) for v in re.findall(r'data-compare="(\d+)"',raw(name))]==list(range(12))
            assert not any(x.startswith(('art/','world/')) for x in q.media)
            for x in re.findall('data-track="([^"]+)"',raw(name)):file('sound/'+x)
            if name=='ten-days.html':
                assert 'roles' in q.ids
                for role,part in data('script/reels.json').items():
                    assert q.blobs['isolated-'+role]==part['lines']
                    assert 'sound/samples/'+part['file']+'.mp3' in q.media
                assert raw(name).count('data-sample=')==8
        if require_film:
            assert all(rel in q.refs for rel in specs if rel!='radio.html'),(name,q.refs)
    print(len(specs),'local pages,',total,'links, anchors and media paths',flush=True)
def book(long=False,edition=None):
    name='TenDays' if long else 'Whistle'
    pdf=PdfReader(edition or file('output/pdf/'+name+'.pdf'))
    folios=complete if long else folio
    script=combined if long else lines
    dest=[1,2,3,5,6,7,10,11,12,14,16,19,21,23,24] if long else [1,2,3,4,6,8,9,11,12]
    assert len(pdf.pages)==dest[-1] and not pdf.is_encrypted
    assert [pdf.get_destination_page_number(d)+1 for d in pdf.outline]==dest
    assert [d.title for d in pdf.outline[1:-1]]==[s['title'] for s in folios]
    compact=lambda v:re.sub(r'\s+','',v)
    pdftext=compact(''.join(p.extract_text() for p in pdf.pages))
    md=compact(raw('script/'+name+'.md'))
    cursor=count=0
    for c in folios:
        for item in c['copy']:
            for text in reversed(script[item[1:]]) if item.startswith('@') else [item.lstrip('＊')]:
                content=compact(text)
                assert content in md,text
                cursor=pdftext.index(content,cursor)+len(content)
                count+=1
    sizes=[]
    for p in pdf.pages:
        assert int(p.mediabox.width)==432 and int(p.mediabox.height)==612
        for pic in p['/Resources'].get('/XObject',{}).values():
            art=pic.get_object()
            if art['/Subtype']=='/Image':sizes.append((int(art['/Width']),int(art['/Height'])))
    artwork=[c['art'] for c in folios]+['Red-Meridian','Blue-Meridian']+(['First-Clash',*(q['art'] for q in leaves['ink'].values())] if long else [])
    assert len(sizes)==len(artwork) and sorted(sizes)==sorted(dim('art/'+v+'.png') for v in artwork)
    cited={v.get_object()['/A']['/URI'] for v in pdf.pages[-1]['/Annots'] if '/A' in v.get_object()}
    assert set(links.values())==cited
    print(len(pdf.pages),'PDF pages,',len(sizes),'original-resolution plates,',count,'passages in order, 8 citations',flush=True)
def captions():
    table=cues()
    keys=[entry[2] for entry in table if entry[2]]
    assert len(keys)==len(lines)==18 and len(table)==40
    assert [x[1] for x in data('script/chapters-audio.json')]==[c['id'] for c in folio]
    for lang in ['zh','ja','both']:
        s=raw('sound/Whistle.'+lang+'.srt').strip().split('\n\n')
        assert len(s)==40
        for i,(q,frame) in enumerate(zip(s,table),1):
            a,b,k,zh,ja=frame
            h,t,*sent=q.splitlines()
            assert (int(h),t)==(i,mark(a)+' --> '+mark(b))
            if lang!='ja':assert zh in sent[0]
            if lang!='zh':assert ja in sent[-1]
    with file('script/Recording.csv').open(encoding='utf-8-sig') as inp:
        rows=list(csv.DictReader(inp))
        assert [v['编号'] for v in rows]==keys
    info=data('script/design.json')
    assert {v['id'] for v in actors()}==set(info['edits'])
    assert {f.stem for f in (R/'sound'/'voices').glob('*.wav')}==set(info['edits'])
    allowed={k:(a,b) for a,b,k,*_ in table if k}
    timings=[]
    for row in actors():
        k=row['id'];clip=info['edits'][k]
        assert clip['source'] in info['sources']
        with wave.open(str(row['input'])) as w:
            assert (w.getnchannels(),w.getsampwidth(),w.getframerate())==(1,2,24000)
            assert abs(w.getnframes()-(clip['out_sec']-clip['in_sec'])*24000)<2,k
            x=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype('f')/32768
        assert .001<np.max(abs(x))<=1
        assert 0<=row['at']<row['at']+len(x)/24000/row['rate']<=129
        if k not in allowed:continue
        a,b=allowed[k]
        power=np.mean(x[:len(x)//240*240].reshape(-1,240)**2,axis=1)
        start,end=np.flatnonzero(power>power.max()*(.045**2))[[0,-1]]/(100*row['rate'])+row['at']
        assert start>=a-.025 and end<=b+.025,(k,round(start,3),round(end,3),a,b)
        timings.append((k,round(start,3),round(end,3),a,b))
    assert len(timings)==18
    print('40 timings x 3 subtitle editions, 18 spoken cues and',len(actors())-18,'nonverbal clips checked')
    return timings
def ten_days(timings):
    cues_long,chapters=long_reading()
    assert len(cues_long)==66 and len(chapters)==len(complete)==13
    assert [z[1] for z in chapters]==[c['id'] for c in complete]
    assert [z[2] for z in cues_long if z[2]]==list(combined)
    assert sorted(SPAN.values())==[14,18,22,28]
    cuts=layout()
    for (a,b,k,t),u in zip(cuts,[v[3] for v in cuts[1:]]+[211]):
        assert abs(t+b-a-u)<1.e-6 and 0<=a<b<=SPAN.get(k,129)
    offsets={k:t for a,b,k,t in cuts if k!='Whistle'}
    inside={q:(a,b) for a,b,q,*_ in cues_long if q}
    all_voice={}
    for key,start,stop,a,b in timings:
        offset=next(t-x for x,y,p,t in cuts if p=='Whistle' and x<=a and b<=y)
        all_voice[key]=[round(start+offset,3),round(stop+offset,3)]
    info=data('script/watch.json')
    synth=data('script/design.json')['sources']
    assert set(info['edits'])==set(p.stem for p in (R/'sound'/'watch').glob('*.wav'))
    for k,row in info['edits'].items():
        src=info['sources'][row['source']]
        assert src.get('instruct') or (src['base'][0] in synth and synth[src['base'][0]]['instruct'])
        with wave.open(str(file('sound/watch/'+k+'.wav'))) as f:
            assert (f.getframerate(),f.getnchannels(),f.getsampwidth())==(24000,1,2)
            assert abs(f.getnframes()-(row['out_sec']-row['in_sec'])*24000)<2
            x=np.frombuffer(f.readframes(f.getnframes()),'<i2').astype('f')/32768
        group='Watch' if k in ('K10','S10','K11','S11','sigh') else 'Brim'
        assert 0<=row['at']<row['at']+len(x)/24000/row['rate']<=SPAN[group]
        if not k.isupper():continue
        power=(x[:len(x)//240*240].reshape(-1,240)**2).mean(axis=1)
        lo,hi=np.flatnonzero(power>power.max()*.045**2)[[0,-1]]/(100*row['rate'])+row['at']+offsets[group]
        all_voice[k]=[round(float(lo),3),round(float(hi),3)]
    assert set(all_voice)==set(combined)
    with file('script/TenDays.csv').open(encoding='utf-8-sig') as f:
        recordings=list(csv.DictReader(f))
        assert [r['编号'] for r in recordings]==list(combined)
    log=[]
    for r in recordings:
        k=r['编号'];a,b=inside[k];start,stop=all_voice[k]
        assert a-.025<=start<stop<=b+.025,(k,a,start,stop,b)
        assert [r['日语'],r['中文']]==combined[k]
        assert [r['入点'],r['出点']]==[mark(t).replace(',','.') for t in (a,b)]
        log.append((k,start,stop,a,b))
    with (R/'.work/audible-ten.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['cue','in','out','caption_in','caption_out']);w.writerows(log)
    for file_id,rows in [('TenDays',cues_long),('Watch',fill(SHORT['Watch'])),('Brim',fill(SHORT['Brim']))]:
        for lang in ('zh','ja','both'):
            transcript=raw(f'sound/{file_id}.{lang}.srt').strip().split('\n\n')
            assert len(transcript)==len(rows)
            last=0
            for i,(unit,row) in enumerate(zip(transcript,rows),1):
                a,b,k,zh,ja=row
                assert last<=a<b<=SPAN.get(file_id,211)
                last=b
                num,span,*sent=unit.splitlines()
                assert num==str(i) and span==mark(a)+' --> '+mark(b)
                if lang!='ja':assert zh in sent[0]
                if lang!='zh':assert ja in sent[-1]
    print('TenDays: 24 speech regions, 66 captions, 13 chapters and both standalones, all language tracks checked',flush=True)
    for title,duration in [('Watch',28),('Brim',14),('Crosscurrent',42),('TenDays',211),('samples/TenDays-FX',211),('samples/TenDays-Cast',211)]:
        track('sound/'+title+'.mp3',duration,level=True,read=True)
    for title in ('TenDays','stems/TenDays-Cast','stems/TenDays-ME','stems/Crosscurrent'):
        y=track('sound/'+title+'.flac',42 if 'Crosscurrent' in title else 211,24,level=title=='TenDays',read=True)
        if title.endswith('-Cast'):
            for key,(a,b) in all_voice.items():
                assert np.max(abs(y[round(a*SR):round(b*SR)]))>.016,key
        del y

def voices():
    root='sound/'
    for name in ['Whistle.mp3','Whistle.wav','samples/Whistle-FX.mp3','samples/FirstCast.mp3']:
        track(root+name,129,24 if name.endswith('wav') else None,True)
    for name,sec in [('samples/Casting',None),('samples/Ninth-AB',22.8),('samples/Wharf-A',None),('samples/Wharf-B',None),('Undertow',None)]:
        track(root+name+'.mp3',sec,level=name not in ('samples/Wharf-A','samples/Wharf-B'))
    slots,total=programme()
    track(root+'samples/FirstLines.flac',sum((b-a) for k,a,b,n in SELECTION)/1000,24,read=True)
    y=track(root+'samples/Six-AB.mp3',total,read=True,level=True)
    parts=raw(root+'samples/Six-AB.srt').strip().split('\n\n')
    assert len(slots)==len(parts)==12
    for i,(k,v,a,b) in enumerate(slots):
        n,span,zh,ja=parts[i].splitlines()
        assert (n,span,ja)==(str(i+1),mark(a)+' --> '+mark(b),lines[k][0])
        assert speakers[k[0]] in zh and lines[k][1] in zh and ('新版' if v else '初版') in zh
        assert np.max(np.abs(y[round(SR*a):round(SR*b)]))>.02
    print('6 pairs of readings, 12 isolated cues and bilingual subtitles checked')
    stem=lambda s:track('sound/stems/'+s+'.flac',129,24,read=True)
    for s in ('action','score','tide','MusicEffects'):stem(s)
    mix=stem('cast').copy()
    mix-=stem('Kuzan');mix-=stem('Sakazuki')
    diff=float(np.abs(mix).max())
    assert diff<.0000005,diff
    print('7 aligned lossless tracks, 6,192,000 stereo pairs each. Peak sum error',diff,flush=True)
def score():
    for path in ('sound/Undertow.mid','world/Dawn.mid','sound/Crosscurrent.mid'):
        d=file(path).read_bytes()
        assert d[:4]==b'MThd'
        size,fmt,count,ppq=struct.unpack('>IHHH',d[4:14])
        assert (size,fmt)==(6,1) and count==d.count(b'MTrk') and ppq>0
    from overture import compose
    from passage import score as dawn
    assert len(compose())==708 and len(dawn())==631
    from current import compose as crosscurrent
    assert len(crosscurrent())==229
    print('Three MIDI scores, 708, 631 and 229 notes')
def coast():
    track('world/Dawn.flac',72,24,read=True)
    track('world/Coast.flac',72,24,level=True,read=True)
    track('world/Dawn.mp3',72)
    for lang,i in (('zh',1),('ja',2)):
        for ext in ('srt','vtt'):
            t=raw(f'world/Drift.{lang}.'+ext)
            assert t.count('-->')==4 and all(k[i] in t for k in TRACKS)
    for still in ['Before','After','Horizon']:
        v=probe('world/'+still+'.jpg')[0]
        assert (v['width'],v['height'])==(1920,1080)
    assert file('world/Before.jpg').read_bytes()!=file('world/After.jpg').read_bytes()
    from audit import verify
    p=file('world/Drift.mp4')
    v=probe(p)[0]
    assert (v['width'],v['height'],int(v['nb_frames']))==(1920,1080,1728)
    verify(p,False)
def isolate_checks():
    reel=data('script/reels.json')
    assert list(reel)==['K','S']
    for key,info in reel.items():
        sample='sound/samples/'+info['file']
        rows=info['lines']
        assert len(rows)==12 and [v[2] for v in rows]==[k for k in combined if k[0]==key]
        dry=track(sample+'.mp3',seconds=info['duration'],level=True,read=True)
        assert abs(loudness(file(sample+'.mp3'))['LUFS']+17.8)<.31
        assert np.max(abs(dry[:,0]-dry[:,1]))<.0004
        last=0
        for a,b,k,zh,ja in rows:
            assert last<a<b<=info['duration'] and combined[k]==[ja,zh]
            assert np.max(abs(dry[round(a*SR):round(b*SR)]))>.04
            last=b
        for code in ('zh','ja','both'):
            subtitles=raw(sample+'.'+code+'.srt').strip().split('\n\n')
            assert len(subtitles)==len(rows)
            for number,((a,b,k,zh,ja),text) in enumerate(zip(rows,subtitles),1):
                cue,times,*words=text.splitlines()
                assert int(cue)==number and times==mark(a)+' --> '+mark(b)
                if code!='ja':assert words[0].endswith(zh)
                if code!='zh':assert words[-1].endswith(ja)
    print('Two dry 12-line reels, exact programme order, six subtitle files and matched loudness checked')

def soundbook_checks():
    from soundbook import VOICE,clips
    from hashlib import sha256
    recorded=data(VOICE+'recordings.json')
    assert set(recorded)==set(clips())
    parts=long_reading()[1]
    for j,(a,key,_,_) in enumerate(parts):
        x=recorded[f'ch{j+1:02}']
        end=parts[j+1][0] if j+1<len(parts) else 211
        assert (x['id'],x['start'],x['stop'],x['n'])==(key,a,end,round((end-a)*SR))
    assert sum(x['n'] for k,x in recorded.items() if k.startswith('ch'))==211*SR
    for r in data('script/reels.json').values():
        for a,b,k,_,_ in r['lines']:
            assert recorded[k]['n']==round((b-a+.13)*SR)
    for k,record in recorded.items():
        path=file(VOICE+k+'.mp3')
        assert sha256(path.read_bytes()).hexdigest()==record['sha256']
        count=2 if k.startswith('ch') else 1
        assert count==record['channels']
        buf=sp.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(path),'-f','f32le','-'])
        x=np.frombuffer(buf,'<f4')
        assert len(x)==record['n']*count and np.isfinite(x).all() and .014<np.max(abs(x))<1
    print('Manual soundbook: 20 plates, 13 bounded scenes, 24 voices, one full audio track')

def main():
    if not __debug__:raise RuntimeError('Run verification with Python assertions enabled')
    partial='--reading' in sys.argv
    pages(not partial);book();book(True)
    timings=captions()
    root=R/'.work';root.mkdir(exist_ok=True)
    with (root/'audible.csv').open('w',newline='') as f:
        out=csv.writer(f);out.writerow(['cue','in','out','caption_in','caption_out']);out.writerows(timings)
    ten_days(timings);voices();isolate_checks();soundbook_checks();score()
    if not partial:coast()
    print('PASS', 'reading and sound' if partial else 'all editions',flush=True)
if __name__=='__main__':main()
