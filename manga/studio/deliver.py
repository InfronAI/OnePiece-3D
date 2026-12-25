"""Build the two portable archives from an allowlist. No staging tree or server required."""
from pathlib import Path
import zipfile,hashlib,sys,re
from balloons import BASE, art
ROOT=BASE.parent
OUT=ROOT/'out'
DIST=ROOT/'release'
D=BASE/'dialogue'
TEXT={'.html','.js','.css','.txt','.md','.srt','.py','.cjs','.json','.csv'}
def digest(data):return hashlib.sha256(data).hexdigest()
def filehash(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def reading():
    files={p.name:p for p in [OUT/'HalfStep.html',BASE/'output/pdf/HalfStep_Cast.pdf',
                                    BASE/'先读这里.md',D/'HalfStep_Cast.csv']}
    for label,sub in [('Voices','Cast'),('Cut','Cut'),('Tenth','Tenth'),('Port','Port'),('Then','Then')]:
        p=OUT/f'HalfStep_{label}.mp3';files[p.name]=p
        for lang in ('zh','ja','both'):
            files[f'HalfStep_{label}.{lang}.srt']=D/f'HalfStep_{sub}.{lang}.srt'
    return files
def sources():
    files=[BASE/name for name in ('README.md','先读这里.md','requirements.txt','index.html','QA.json')]
    for pat in ['studio/*.py','studio/*.cjs','press/reader.html','press/reader.css','press/reader.js',
                'dialogue/*.txt','dialogue/*.csv','dialogue/*.json','dialogue/*.mid','dialogue/*.srt',
                'dialogue/stems/*.flac','output/pdf/HalfStep*.pdf','art/cast/*.jpg','art/cast/*.png']:
        files.extend(BASE.glob(pat))
    for i in range(25):
        p=art(i)
        files.extend([p,BASE/'press/web'/(p.stem+'.jpg'),BASE/'notes'/(p.stem+'.txt')])
    files.append(OUT/'HalfStep.html')
    files.extend(OUT/('HalfStep_'+n+'.mp3') for n in
      'Voices Cast Album JP Field Action Watch Then Tenth Cut Port Ninth After'.split())
    files.extend(OUT/('HalfStep_'+n+'.flac') for n in ['Cast','JP'])
    old=ROOT/'punk-hazard'
    names='desk master lines coloration chron extended breakwater watch foley frost water acoustic book listening listening_extra overture'.split()
    files.extend(old/'studio'/(n+'.py') for n in names)
    files.append(old/'studio/samples.json')
    files.extend(old.glob('script/*.json'))
    files.extend(old/'sound/stems'/(n+'.flac') for n in ['action','tide','score','Crosscurrent'])
    files.extend(old.glob('sound/voices/*.wav'))
    files.extend(old.glob('sound/watch/*.wav'))
    # Small pinned public-domain orchestral samples used in the closing cue.
    files.extend(x for x in (ROOT/'build/retake/takes').glob('*.wav') if re.fullmatch('[a-f0-9]{40}',x.stem))
    result={p.relative_to(ROOT).as_posix():p for p in files}
    assert len(files)==len(result)
    return result
def entry(name):
    i=zipfile.ZipInfo(name,date_time=(2026,12,19,0,0,0))
    i.compress_type=zipfile.ZIP_DEFLATED if Path(name).suffix.lower() in TEXT|{'.wav','.mid'} else zipfile.ZIP_STORED
    i.external_attr=0o100644<<16
    return i
def save(name,files):
    dest=DIST/(name+'.zip')
    part=dest.with_suffix('.zip.tmp')
    hashes={}
    with zipfile.ZipFile(part,'w',allowZip64=True,compresslevel=6) as z:
        for key,f in sorted(files.items()):
            assert f.is_file() and not f.is_symlink() and f.resolve().is_relative_to(ROOT.resolve()),key
            assert '..' not in Path(key).parts and not Path(key).is_absolute()
            assert f.suffix.lower() in TEXT|{'.mp3','.flac','.pdf','.jpg','.png','.wav','.mid'},key
            b=f.read_bytes()
            if f.suffix.lower() in TEXT:
                assert not re.search(rb'-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----',b) and not re.search(rb'\bsk-[A-Za-z0-9_-]{30,}',b),key
                assert not re.search(rb'/Users/[a-zA-Z0-9_-]+/',b),key
            z.writestr(entry(name+'/'+key),b)
            hashes[key]=digest(b)
        z.writestr(entry(name+'/SHA256SUMS.txt'),''.join(h+'  '+k+'\n' for k,h in hashes.items()).encode())
    with zipfile.ZipFile(part) as z:
        assert not z.testzip()
        assert len(z.namelist())==len(files)+1
        for k,h in hashes.items():
            with z.open(name+'/'+k) as fp:assert hashlib.file_digest(fp,'sha256').hexdigest()==h
    part.replace(dest)
    sig=filehash(dest)
    dest.with_suffix('.zip.sha256').write_text(sig+'  '+dest.name+'\n',encoding='utf-8')
    print(dest.name,len(files),'members + SHA256SUMS,',dest.stat().st_size,'bytes',sig,flush=True)
if __name__=='__main__':
    DIST.mkdir(exist_ok=True)
    save('HalfStep',reading())
    if '--reader-only' not in sys.argv:save('HalfStep-source',sources())
