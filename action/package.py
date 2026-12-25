"""Subset packages for the offline Strait action cut. Never traverse work files."""
from pathlib import Path
from zipfile import ZipFile,ZIP_STORED,ZIP_DEFLATED
import argparse, hashlib, re, sys, os, shutil, tempfile
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'scripts'))
from edit import timeline,underpaintings
release=R/'release'
large={'.mp4','.zip','.flac','.jpg','.mp3','.wav'}
def inputs():
    yield from ['action/'+p for p in (
        'README.md','accent.py','compare.py','contacts.csv','diction.py','edition.py',
        'labels.swift','mechanics.cpp','preview.py','requirements.txt','voice-control.csv','package.py')]
    for p in sorted((R/'engine').glob('*')):
        if p.suffix in {'.metal','.hpp','.mm','.cpp'}:yield p.relative_to(R).as_posix()
    for p in ['edit','balance','measure','produce','sound','finish','cadence','cast','dub','mix','remix','screening']:
        yield f'scripts/{p}.py'
    for p in ['edit.json','strait.csv','clash.csv','anime.csv','accents.csv','impacts.csv','palette.csv',
              'light-anime.csv','trim-anime.csv','lens.json','holds.csv','voices/levels.csv']:
        yield 'film/'+p
    rows=timeline('strait')
    takes=sorted({r.take for r in [*rows,*underpaintings(rows)] if r.take!='-'})
    assert len(takes)==32
    for take in takes:
        assert re.fullmatch('art[0-9][0-9][ab]',take)
        yield 'film/takes/'+take+'.mp4'
    yield from ['redub/session.csv','tests/geometry.cpp','out/Strait_JP_v2.mp4','out/Strait_JP_v2.wav',
                'out/strait.wav','out/Strait.zh.srt','out/Strait.ja.srt','out/audio/Strait_v2_Cast.flac',
                'out/audio/Strait_v2_Ice.flac','out/audio/Strait_v2_Fire.flac']
def movies():
    for p in ['Strait_JP_v3.mp4','Strait_JP_v3_HEVC.mp4','Strait_Action.mp4',
              'Strait_Action_AB.mp4','Strait.zh.srt','Strait.ja.srt','Strait_Action.zh.srt','Strait_Action.ja.srt',
              'Strait_JP_v3.wav','audio/Strait_v3_Foley.flac','audio/Strait_v3_ME.flac',
              'Strait_v3-audit.json','strait-action-board.jpg']:yield 'out/'+p
    yield from ['action/README.md','action/contacts.csv','action/voice-control.csv','redub/session.csv']
def sha(p):
    with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def makefile():
    old=(R/'Makefile').read_text()
    header='# Standalone action edition\n.DEFAULT_GOAL := performance\n'
    header+='PYTHON ?= python3.11\nCXX := clang++\nCXXFLAGS := -std=c++17 -O3 -Wall -Wextra -Wno-unused-parameter -fobjc-arc\n\n'
    blocks=old[old.index('build/geometry:'):old.index('build/orchestra:')]
    return (header+blocks+old[old.index('build/cadence:'):]).encode()
def safe(name,content):
    assert not Path(name).is_absolute() and '..' not in Path(name).parts
    assert not re.search(rb'(?:sk-[0-9A-Za-z_-]{23,}|Bearer\s+[0-9A-Za-z._-]{24,}|/Users/[a-zA-Z._-]+/)',content),name
def pack(source):
    name='Strait-Action'+('-source' if source else '')
    release.mkdir(parents=True,exist_ok=True)
    members=list(inputs() if source else movies())
    extra={'README.md':(R/'action/README.md').read_bytes()}
    if source:extra['Makefile']=makefile()
    dest=release/(name+'.zip')
    temp=release/(name+'.building')
    sums={}
    with ZipFile(temp,'w',allowZip64=True) as z:
        for p in sorted([*members,*extra]):
            assert p not in sums
            path=R/p
            arc=name+'/'+p
            if path.suffix in large:
                assert path.is_file() and not path.is_symlink(),path
                sums[p]=sha(path)
                z.write(path,arc,compress_type=ZIP_STORED)
            else:
                data=extra[p] if p in extra else path.read_bytes()
                safe(p,data)
                sums[p]=hashlib.sha256(data).hexdigest()
                z.writestr(arc,data,compress_type=ZIP_DEFLATED)
        z.writestr(name+'/SHA256SUMS',''.join(f'{d}  {p}\n' for p,d in sums.items()))
    with ZipFile(temp) as z:
        assert len(z.namelist())==len(sums)+1
        for p,expected in sums.items():
            with z.open(name+'/'+p) as h:
                assert hashlib.file_digest(h,'sha256').hexdigest()==expected,p
    temp.replace(dest)
    digest=sha(dest)
    dest.with_suffix('.zip.sha256').write_text(digest+'  '+dest.name+'\n')
    print(len(sums),'checked',dest.name,dest.stat().st_size,'bytes',digest)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('mode',choices=['source','movies','all'],default='all',nargs='?')
    mode=ap.parse_args().mode
    if mode in ('source','all'):pack(True)
    if mode in ('movies','all'):pack(False)
