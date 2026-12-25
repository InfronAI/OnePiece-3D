"""Assemble the standalone project using an explicit allow-list. Never include local recordings."""
from __future__ import annotations
import argparse, hashlib, os, re, shutil, subprocess, sys
import zipfile
from pathlib import Path, PurePosixPath
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
PREFIX='punk-hazard/'
MANIFEST='SHA256SUMS'
DEST=ROOT.parent/'release'/'Punk-Hazard.zip'
STORED={'.png','.jpg','.flac','.mp4','.mp3','.pdf'}
SCAN={'.css','.js','.md','.txt','.py','.html','.hpp','.mm','.metal','.sh','.svg','.json','.srt','.vtt','.csv'}
SENSITIVE=re.compile(br'(?i)(?:sk-[A-Za-z0-9_\-]{24,}|bearer\s+[a-z0-9\-_.]{20,}|api[-_]?key\s*[=:]\s*["\x27]?[^\s]{18,}|/[Uu]sers/[a-z0-9_.-]+/|file:[/]{2}|BEGIN [A-Z ]*PRIVATE KEY)')
def files():
    out=[]
    def group(folder,block):
        for name in block.split():
            rel=(PurePosixPath(folder)/name).as_posix()
            if rel in out or rel.startswith('/') or '..' in PurePosixPath(rel).parts:raise ValueError(rel)
            out.append(rel)
    group('','''index.html radio.html ten-days.html island.html read.js radio.js island.js page.css radio.css island.css
        seal.svg README.md requirements.txt .gitignore''')
    group('','soundbook.css soundbook.js')
    group('studio','reader_audio.py soundbook.py')
    from soundbook import clips
    group('sound/reader','recordings.json '+' '.join(k+'.mp3' for k in clips()))
    group('output/pdf','Whistle.pdf TenDays.pdf')
    group('art','First-Clash.png')
    group('art/inserts','''README.md 01-Chain.png 02-Coat.png 03-Tracks.png 04-Flood.png
        05-Stepping-Stone.png 06-Blade.png 07-Wall.png 08-Brim.png 09-Span.png 10-Loop.png''')
    group('script','leaves.json watch.json TenDays.csv TenDays.md')
    group('sound','Watch.mp3 Brim.mp3 TenDays.mp3 TenDays.flac Crosscurrent.mid Crosscurrent.mp3')
    for name in ('Watch','Brim','TenDays'):
        group('sound',' '.join(name+'.'+code+'.srt' for code in ('zh','ja','both')))
    group('sound/watch','sigh.wav smile.wav K10.wav S10.wav K11.wav S11.wav K12.wav S12.wav')
    group('sound/stems','Crosscurrent.flac TenDays-Cast.flac TenDays-ME.flac')
    group('sound/samples','TenDays-Cast.mp3 TenDays-FX.mp3')
    group('script','reels.json')
    for stem in ('Ice','Cinder'):
        group('sound/samples',' '.join(stem+'.'+ext for ext in ('mp3','zh.srt','ja.srt','both.srt')))
    group('studio','reels.py pocket.py chron.py current.py listening_extra.py extended.py watch.py breakwater.py')
    group('art','''README.md The-Decision.png The-Anchor.png Red-Meridian.png Blue-Meridian.png Fault-Line.png
        The-Ninth-Tide.png The-Return.png The-Last-Order.png No-Return-Ticket.png''')
    group('script','''Recording.csv Whistle.md captions.json chapters-audio.json chapters.json
        design.json dialogue.json mix.json''')
    group('sound','Undertow.mid Undertow.mp3 Whistle.both.srt Whistle.ja.srt Whistle.zh.srt Whistle.mp3 Whistle.wav')
    group('sound/stems','Kuzan.flac Sakazuki.flac cast.flac score.flac tide.flac action.flac MusicEffects.flac')
    group('sound/samples','Casting.mp3 Wharf-A.mp3 Wharf-B.mp3 FirstCast.mp3 Whistle-FX.mp3 Ninth-AB.mp3 FirstLines.flac Six-AB.mp3 Six-AB.srt')
    ids=[role+str(k) for role in 'KS' for k in range(1,10)]
    ids+=['k%02d'%k for k in range(1,13)]+['s01','s02','s03','s05']
    group('sound/voices',' '.join(k+'.wav' for k in ids))
    group('studio','''acoustic.py book.py booth.py build.py coloration.py desk.py dub.py foley.py frost.py
        landscape.py lines.py listening.py master.py overture.py press.py publish.py readings.py samples.json scenes.py
        stems.py verify.py water.py''')
    group('world','''After.jpg Before.jpg Horizon.jpg Coast.flac Dawn.flac Dawn.mid Dawn.mp3
        Drift.ja.srt Drift.ja.vtt Drift.zh.srt Drift.zh.vtt Drift.mp4
        aerosol.hpp audit.py basin.metal below.hpp brine.metal camera.hpp clearance.py core.metal drift.mm floes.hpp forces.hpp
        fracture.hpp frame.hpp harbour.hpp heading.hpp light.metal make.sh mesh.hpp ocean.metal optics.metal
        passage.py plumes.metal quay.hpp refinery.hpp shoot.py stills.py tide.py vessel.hpp weather.metal''')
    return sorted(out)
def catalog():
    paths=files()
    result={}
    for rel in paths:
        f=ROOT/rel
        if f.resolve()!=f or not f.is_file() or f.stat().st_size==0:raise FileNotFoundError(rel)
        if f.suffix in SCAN and SENSITIVE.search(f.read_bytes()):raise ValueError('Possible private value in '+rel)
        with f.open('rb') as s:result[rel]=hashlib.file_digest(s,'sha256').hexdigest()
    return result
def manifest(result):
    return ''.join(v+'  '+k+'\n' for k,v in sorted(result.items())).encode()
def check(path,expected=None):
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        items=z.read(PREFIX+MANIFEST).decode().splitlines()
        specs={f:s for s,f in (v.split('  ',1) for v in items)}
        if expected is not None and specs!=expected:raise ValueError('Manifest drift')
        if set(specs)!=set(files()) or sorted(names)!=sorted(PREFIX+n for n in [*specs,MANIFEST]):
            raise ValueError('Archive member mismatch')
        for rel,hexd in specs.items():
            member=PREFIX+rel
            if (z.getinfo(member).external_attr>>16)&0o170000!=0o100000:raise ValueError('Non-file entry: '+rel)
            with z.open(member) as s:
                if hashlib.file_digest(s,'sha256').hexdigest()!=hexd:raise ValueError('Corrupt: '+rel)
        print('Checked',len(names),'ZIP members, allow-list, CRC and SHA-256',flush=True)
def write(path,hashes):
    path.parent.mkdir(exist_ok=True,parents=True)
    size=sum((ROOT/k).stat().st_size for k in hashes)
    if shutil.disk_usage(path.parent).free<size+2**24:raise OSError('Insufficient space for complete ZIP')
    stage=path.with_suffix('.pending.zip')
    stamp=datetime.fromtimestamp(int(os.getenv('SOURCE_DATE_EPOCH','1797658200')),tz=timezone.utc)
    def entry(rel):
        name=zipfile.ZipInfo(PREFIX+rel,stamp.timetuple()[:6])
        name.create_system=3
        name.external_attr=(0o100755 if rel.endswith('.sh') else 0o100644)<<16
        name.compress_type=zipfile.ZIP_STORED if Path(rel).suffix in STORED else zipfile.ZIP_DEFLATED
        return name
    with zipfile.ZipFile(stage,'w',allowZip64=True) as z:
        for rel in hashes:
            with (ROOT/rel).open('rb') as src,z.open(entry(rel),'w') as dest:shutil.copyfileobj(src,dest,2**20)
        z.writestr(entry(MANIFEST),manifest(hashes))
    check(stage,hashes)
    stage.replace(path)
    with path.open('rb') as s:sha=hashlib.file_digest(s,'sha256').hexdigest()
    path.with_suffix('.zip.sha256').write_bytes(manifest({path.name:sha}))
    print(path.name,path.stat().st_size,sha,flush=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check',action='store_true',help='Verify an existing ZIP')
    ap.add_argument('--output',type=Path,default=DEST)
    a=ap.parse_args()
    if a.output.suffix.lower()!='.zip':ap.error('--output must be a ZIP file')
    if a.check:check(a.output)
    else:
        subprocess.run([sys.executable,'-u',str(ROOT/'studio/verify.py')],cwd=ROOT,check=True)
        write(a.output,catalog())
