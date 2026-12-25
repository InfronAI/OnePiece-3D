"""Offline checks of the two print & reading editions and the actual decoded audio.
Run without -O. A ZIP checksum alone cannot catch dropped words or mislinked plates.
"""
from pathlib import Path
import csv, base64, subprocess as sp, json, re, hashlib, unicodedata
from collections import Counter
from xml.etree import ElementTree as xml
from itertools import chain
from pypdf import PdfReader
from PIL import Image
import numpy as np
from balloons import BASE, art
from album import validate
from remaster import decode, measure
from castbook import EXCERPTS
from radiotext import time

if not __debug__:raise RuntimeError('Do not use python -O for verification')
ROOT=BASE.parent
OUT=ROOT/'out'
D=BASE/'dialogue'
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def parse(p):return json.loads(p.read_text(encoding='utf-8'))
def parts(p):
    pre,mid,body=p.read_text(encoding='utf-8').partition('<script id="data" type="application/json">')
    data,end,post=body.partition('</script>')
    assert mid and end and not re.search(r'\b(?:src|poster)="(?:https?:|//)',pre+post)
    assert not re.search(r'<(?:video|iframe)\b|\bfetch\(|XMLHttpRequest|\bautoplay\b',pre+post,re.I)
    return pre+post,json.loads(data)
def plain(s):return re.sub(r'[\s\W]+','',unicodedata.normalize('NFKC',s))
def tracks():
    shell,a=parts(BASE/'index.html')
    portable=OUT/'HalfStep.html'
    shell2,b=parts(portable)
    assert shell==shell2 and set(a)==set(b)
    paths=[]
    for section,count in (('art',25),('photos',4),('audio',4)):
        x,y=a.pop(section),b.pop(section)
        assert len(x)==len(y)==count
        if section=='art':
            assert [Path(f).stem for f in x]==[art(n).stem for n in range(25)]
            items=zip(x,y,strict=True)
        else:items=((x[k],y[k]) for k in x)
        for fn,uri in items:
            path=(BASE/fn).resolve()
            assert path.is_relative_to(ROOT.resolve()) and path.is_file()
            prefix,v=uri.split(',',1)
            assert prefix.startswith('data:') and prefix.endswith(';base64')
            assert base64.b64decode(v,validate=True)==path.read_bytes(),fn
            if section!='audio':
                with Image.open(path) as im:
                    if section=='art':assert im.size==(1024,1536)
                    im.verify()
            paths.append(fn)
    assert len(set(paths))==33 and a==b
    for n in range(25):
        with Image.open(art(n)) as im:assert im.size==(1024,1536);im.verify()
    return a,{'sha256':sha(portable),'embedded_media':len(paths),'bytes':portable.stat().st_size}

def inspect_script(pack,cast):
    data=parse(D/('cast.json' if cast else 'book.json'))
    pages,words=data['pages'],data['words']
    views=pack['live' if cast else 'pages']
    assert len(pages)==len(views)==24 and words==pack['takes' if cast else 'words']
    assert pages[0]['a']==0 and pages[-1]['b']==236
    expected={'参考片喊招':8,**({'节目原句':17,'动画原句':6} if cast else {'合成试配':20})}
    assert Counter(w['source'] for w in words.values())==expected
    assert Counter(chain.from_iterable(p['lines'] for p in pages))==Counter(words.keys())
    last=0
    for i,(p,v) in enumerate(zip(pages,views,strict=True),1):
        assert i==p['no'] and p['a']==last and p['a']<p['b']
        assert {k:x for k,x in v.items() if k not in ('ink','vertical')}==p
        last=p['b']
        for key,lang in [('ink','zh'),('vertical','ja')]:
            t=plain(''.join(xml.fromstring(v[key]).itertext()))
            prev=p['a']
            for k in p['lines']:
                w=words[k]
                assert prev<=w['start']<w['end']<=last,(k,prev,w)
                assert plain(w[lang]) in t,(k,lang)
                prev=w['end']
    if cast:assert pack['credits']==data['sources'] and len(data['sources'])==7
    file=D/('HalfStep_Cast.csv' if cast else 'HalfStep.csv')
    with file.open(encoding='utf-8-sig',newline='') as src:rows=list(csv.DictReader(src))
    assert len(rows)==len(words) and {r['编号'] for r in rows}==set(words)
    for r in rows:
        k=r['编号'];w=words[k]
        assert r['中文']==w['zh'] and r['日语']==w['ja']
        assert r['本篇入点' if cast else '起点']==time(w['start'],'.')
        assert r['本篇出点' if cast else '终点']==time(w['end'],'.')
        if cast:
            assert k in pages[int(r['页'])-1]['lines']
            assert r['链接']==pack['credits'][str(w['origin'])][2]
            assert r['来源类别']==w['source']
    pdf=BASE/'output/pdf'/('HalfStep_Cast.pdf' if cast else 'HalfStep.pdf')
    doc=PdfReader(pdf,strict=True)
    assert len(doc.pages)==len(doc.outline)==28
    assert [doc.get_destination_page_number(x) for x in doc.outline]==list(range(28))
    links=[len(p.get('/Annots',[])) for p in doc.pages]
    assert links==[0,26]+[1]*24+[2,9 if cast else 3]
    ids=[x.indirect_reference.idnum for x in doc.pages]
    assert [a.get_object()['/Dest'][0].idnum for a in doc.pages[1]['/Annots']]==ids[2:]
    urls=set()
    for i,page in enumerate(doc.pages):
        xobj=[a.get_object() for a in page['/Resources'].get('/XObject',{}).values()]
        if i==0 or 2<=i<=25:
            assert [(x['/Width'],x['/Height']) for x in xobj]==[(1024,1536)]
        if i==26:assert len(xobj)==4
        if i>=26:
            for link in page['/Annots']:
                if '/Dest' in link.get_object():
                    assert link.get_object()['/Dest'][0].idnum==ids[1]
                    continue
                url=link.get_object()['/A']['/URI']
                assert url.startswith('https://')
                urls.add(url)
        if 2<=i<=25:
            assert page['/Annots'][0].get_object()['/Dest'][0].idnum==ids[1]
            content=''.join(page.extract_text().split());p=pages[i-2]
            assert ''.join(p['title'].split()) in content
            for k in p['lines']:assert ''.join(words[k]['zh'].split()) in content,(i,k,content)
    if cast:assert {v[2] for v in data['sources'].values()}<=urls
    master,tag=('Cast','Voices') if cast else ('JP','Album')
    marks=validate(pages,OUT/f'HalfStep_{master}.mp3',OUT/f'HalfStep_{tag}.mp3')
    return {'story_pages':len(pages),'lines':expected,'chapters':marks,'print_pages':len(doc.pages),
        'pdf_links':sum(links),'pdf_sha256':sha(pdf),'album_sha256':sha(OUT/f'HalfStep_{tag}.mp3')}

def media():
    durations={'After':27.,'Action':64.52,'Ninth':18.5,'Watch':55.74,'JP':236.,'Field':236.,
               'Cast':236.,'Album':236.,'Voices':236.,'Port':20.36,'Tenth':49.76,'Then':58.2,'Cut':55.08}
    for label,_,ranges in EXCERPTS:
        assert round(sum(b-a for a,b in ranges)-.23*(len(ranges)-1),3)==durations[label]
    sources={OUT/f'HalfStep_{k}.mp3':t for k,t in durations.items()}
    stems=list((D/'stems').glob('*.flac'))
    assert {s.stem for s in stems}=={'music','effects','recorded','dialogue'}
    sources.update({f:236. for f in stems+[OUT/'HalfStep_JP.flac',OUT/'HalfStep_Cast.flac']})
    levels=parse(D/'levels.json')
    report={}
    for path,seconds in sources.items():
        probe=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','a',
                   '-show_entries','stream=channels,sample_rate,bits_per_raw_sample','-of','json',path]))
        info,=probe['streams']
        assert info['channels']==2 and info['sample_rate']=='48000'
        if path.suffix=='.flac':assert info['bits_per_raw_sample']=='24',path
        samples=decode(path)
        assert samples.shape==(round(seconds*48000),2), (path,samples.shape,seconds)
        peak=float(np.abs(samples).max())
        assert .001<peak<1 and np.isfinite(samples).all(),(path,peak)
        del samples
        record={'seconds':seconds,'sha256':sha(path)}
        if path.name in levels:
            m=measure(path)
            assert m['dBTP']<=-1.0 and -17.2<=m['LUFS']<=-16.2,(path,m)
            for k,v in levels[path.name].items():assert abs(m[k]-v)<.16,(path,k,m,v)
            record.update(m)
        report[path.name]=record
    assert set(levels)<=set(report)
    return report,durations

def subtitles(durations):
    result={}
    for p in sorted(D.glob('*.both.srt')):
        name=p.name.split('.')[0];label=name[9:]
        def read(mode):
            cues=[]
            total=round(1000*durations[label])
            def ms(s):
                h,m,s,f=map(int,re.split(r'[:,]',s))
                assert 0<=m<60 and 0<=s<60 and 0<=f<1000
                return ((h*60+m)*60+s)*1000+f
            last=0
            for i,row in enumerate((D/f'{name}.{mode}.srt').read_text(encoding='utf-8-sig').strip().split('\n\n'),1):
                j,span,*lines=row.splitlines()
                assert int(j)==i and len(lines)==(2 if mode=='both' else 1) and all(lines)
                a,b=map(ms,span.split(' --> '))
                assert last<=a<b<=total,(p,i,last,a,b,total)
                last=b
                cues.append((a,b,lines))
            return cues
        combined=read('both')
        for (a,b,zj),(c,d,zh),(e,f,ja) in zip(combined,read('zh'),read('ja'),strict=True):
            assert (a,b)==(c,d)==(e,f) and zj[0]==zh[0] and ja[0].endswith(zj[1])
        if label in ['Cast','JP']:
            ref=parse(D/('cast-transcript.json' if label=='Cast' else 'transcript.json'))
            for (a,b,lines),(tin,tout,k,z,j) in zip(combined,ref,strict=True):
                assert a==round(tin*1000) and b==round(tout*1000)
                assert lines[0].endswith(z) and lines[1]==j
        result[label]=len(combined)
    assert result['Cast']==85 and result['JP']==79 and result['Action']==8
    return result

def verify():
    data,html=tracks()
    r={'reader':html,'default':inspect_script(data,True),'alternate':inspect_script(data,False)}
    print('Embedded media, both scripts and languages, chapter markers, PDF links and printed dialogue verified.',flush=True)
    r['media'],durations=media()
    r['subtitle_cues_per_language']=subtitles(durations)
    report=BASE/'QA.json'
    report.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(report.name,len(r['media']),'decoded audio files,',3*len(r['subtitle_cues_per_language']),'subtitle files')
if __name__=='__main__':verify()
