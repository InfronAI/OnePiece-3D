"""Build and independently read back the portable project. No private work files."""
from __future__ import annotations
from pathlib import Path, PurePosixPath
import argparse
import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile, ZipInfo

from guides import groups
from produce import ROOT, CONFIG, OUT, registry, serialize
from nle import projects
import dub

DIR=ROOT/'release'
DEST=DIR/'Strait-project.zip'
PREFIX='Strait/'
ROOT_FILES=['.gitignore','README.md','index.html','Makefile','requirements.txt','requirements-cloud.txt']
CODE={'engine':{'.hpp','.metal','.mm','.cpp'},'scripts':{'.py'},
      'tests':{'.cpp','.py'},'viewer':{'.js','.css'},'film':{'.json','.csv'}}
MEDIA={'.mp4','.wav','.mid','.png','.jpg'}
SECRET=re.compile(rb'(?:sk-[A-Za-z0-9_-]{16,}|Bearer\s+[A-Za-z0-9_.-]{18,}|X-(?:Goog|Amz)-Signature=)',re.I)
CHUNK=1<<20


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def files():
    for path in ROOT_FILES:yield ROOT/path
    for folder,extensions in CODE.items():
        for path in (ROOT/folder).iterdir():
            if not path.name.startswith('.') and path.suffix in extensions:yield path
    art=ROOT/'film'/'art'
    for file in ['cast.png','strait.png','spirits.png','cast.txt','strait.txt','spirits.txt','README.md','clash-540.mp4']:
        yield art/file
    for file in ['fire.wav','ice.wav','fire-effort.wav','ice-effort.wav','levels.csv','lines.csv',
                 'efforts.csv','input.json','README.md']:
        yield ROOT/'film'/'voices'/file
    for file in dub.FILES:yield OUT/file
    for tag in json.loads((ROOT/'film/takes.json').read_text()):
        if not re.fullmatch(r'[a-zA-Z0-9-]+',tag):raise ValueError('Bad plate name')
        yield ROOT/'film'/'takes'/(tag+'.mp4')
    for name,(_,_,_,stem,motion,_) in CONFIG.items():
        for file in (stem+'.mp4',stem+'_anime.mp4',motion+'.mp4',name+'.wav',name+'-edit.csv'):
            yield OUT/file
        for prefix in (name,name+'-anime'):
            for suffix in ('-board.jpg','-poster.jpg'):yield OUT/(prefix+suffix)
    for path,_,_ in projects():yield path
    for file in ['timeline.js','levels.js','Strait_HEVC.mp4','verification.json','color-review.csv',
                 'audio/Strait.mid','audio/Strait_score.wav','audio/Strait_foley.wav','guides/segments.csv']:
        yield OUT/file
    if (OUT/'comparison.json').is_file():
        for name in ['comparison.json','shot-comparison.csv','frame-comparison.csv','review.md']:yield OUT/name
    for slug,_ in groups():
        for file in ['direction.txt','A.jpg','B.jpg','motion.mp4']:
            yield OUT/'guides'/slug/file


def checked_files():
    items={}
    for path in files():
        name=path.relative_to(ROOT).as_posix()
        if name in items or '..' in path.parts or path.resolve()!=path or path.is_symlink():
            raise ValueError('Untrusted release path: '+name)
        if not path.is_file() or path.stat().st_size==0:raise ValueError('Missing: '+name)
        if path.suffix not in MEDIA and SECRET.search(path.read_bytes()):
            raise ValueError('Possible private credential in '+name)
        items[name]=path
    report=json.loads((OUT/'verification.json').read_text(encoding='utf-8'))
    for title in CONFIG:
        for part in (['anime','render','motion','hevc'] if title=='strait' else ['anime','render','motion']):
            entry=report[title][part]
            if sha(OUT/entry['file'])!=entry['sha256']:
                raise ValueError('Movie changed since verification. Run make verify.')
    for name in dub.PRINTS:
        if report['japanese']['editions'][name]['sha256']!=sha(OUT/name):
            raise ValueError('Japanese print changed. Run make verify.')
    if (OUT/'comparison.json').is_file():
        compare=json.loads((OUT/'comparison.json').read_text(encoding='utf-8'))
        for name in dub.PRINTS:
            if compare['japanese'][name]['sha256']!=report['japanese']['editions'][name]['sha256']:
                raise ValueError('Dub comparison out of date. Run make report.')
        for kind in ('anime','render','hevc'):
            if compare[kind]['sha256']!=report['strait'][kind]['sha256']:
                raise ValueError('Stale comparison. Run make report.')
    return items


def manifest(hashes):
    return ''.join(f'{h}  {name}\n' for name,h in sorted(hashes.items())).encode('utf-8')


def audit(path):
    with ZipFile(path) as book:
        names=book.namelist()
        index=book.read(PREFIX+'SHA256SUMS').decode('utf-8').splitlines()
        catalog={name:h for h,name in (r.split('  ',1) for r in index)}
        if set(names)!={PREFIX+n for n in [*catalog,'SHA256SUMS']} or len(names)!=len(catalog)+1:
            raise ValueError('Inconsistent archive contents')
        allowed=set(p.relative_to(ROOT).as_posix() for p in files())
        if set(catalog)!=allowed:raise ValueError('Incorrect portable project contents')
        for name,h in catalog.items():
            member=book.getinfo(PREFIX+name)
            if stat.S_ISLNK(member.external_attr>>16) or PurePosixPath(name).is_absolute() or '..' in PurePosixPath(name).parts:
                raise ValueError('Invalid ZIP entry')
            with book.open(member) as stream:
                # Reading every stream to EOF also verifies the ZIP CRC.
                actual=hashlib.file_digest(stream,'sha256').hexdigest()
            if actual!=h:raise ValueError('Incorrect member checksum: '+name)
        player=book.read(PREFIX+'out/timeline.js').decode('utf-8')
        if player!=serialize(registry(local=False)) or 'reference/' in player:
            raise ValueError('Invalid portable viewer or external media path')
        print('Verified',len(names),'entries, CRC, SHA-256, local-only movie paths')
    return len(names)


def release():
    items=checked_files()
    DIR.mkdir(parents=True,exist_ok=True)
    size=sum(file.stat().st_size for file in items.values())
    if shutil.disk_usage(DIR).free<size+64*CHUNK:
        raise OSError(f'Release needs about {size//CHUNK+64} MiB of free space')
    overrides={'out/timeline.js':serialize(registry(local=False)).encode('utf-8')}
    hashes={}
    with tempfile.TemporaryDirectory(dir=DIR) as tmp:
        path=Path(tmp)/DEST.name
        with ZipFile(path,'w',allowZip64=True) as book:
            for name,file in sorted(items.items()):
                info=ZipInfo.from_file(file,PREFIX+name)
                info.external_attr=(stat.S_IFREG|0o644)<<16
                info.compress_type=ZIP_STORED if file.suffix.lower() in MEDIA else ZIP_DEFLATED
                digest=hashlib.sha256()
                with book.open(info,'w') as stream:
                    if name in overrides:
                        data=overrides[name];stream.write(data);digest.update(data)
                    else:
                        with file.open('rb') as source:
                            while block:=source.read(CHUNK):
                                stream.write(block);digest.update(block)
                hashes[name]=digest.hexdigest()
            book.writestr(PREFIX+'SHA256SUMS',manifest(hashes),compress_type=ZIP_DEFLATED)
        audit(path)
        main={n:v for n,v in hashes.items() if n.startswith('out/') and
              n.count('/')==1 and n.endswith(('.mp4','.wav','.otio','.json'))}
        main['release/'+DEST.name]=sha(path)
        sums=Path(tmp)/'SHA256SUMS'
        sums.write_bytes(manifest(main))
        path.replace(DEST)
        sums.replace(DIR/'SHA256SUMS')
    print(DEST,DEST.stat().st_size,'bytes')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='Verify the existing portable archive')
    if parser.parse_args().check:audit(DEST)
    else:release()
