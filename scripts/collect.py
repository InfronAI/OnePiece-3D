"""Freeze selected original renders for an offline build. No account IDs or URLs."""
from decimal import Decimal
from pathlib import Path
import argparse
import csv
import hashlib
import json
import os
import re
import shutil

from produce import ROOT, BUILD, CONFIG, inspect
from edit import FILM, PLATES, timeline, validate

COST=FILM/'generation.csv'
INDEX=FILM/'takes.json'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def wanted():
    return {x.take for name in CONFIG for x in timeline(name) if x.take not in ('geometry','-')}


def pin(src,dest,checksum=None):
    if not src.is_file() or src.is_symlink():raise ValueError(src)
    checksum=checksum or digest(src)
    if dest.exists():
        if digest(dest)!=checksum:raise ValueError(f'{dest} has been changed locally')
        return
    if checksum!=digest(src):raise ValueError(f'{src} does not match original digest')
    try:os.link(src,dest)
    except OSError:shutil.copyfile(src,dest)


def freeze():
    from infron import ledger
    wd=BUILD/'infron'
    amount,holds,rows=ledger()
    if holds:raise RuntimeError('Unsettled jobs')
    if not rows or any(r.get('archived') for r in rows):
        raise RuntimeError('Freezing requires the complete set of local generation receipts')
    chosen=wanted()
    index={}
    PLATES.mkdir(exist_ok=True)
    for row in rows:
        tag=row['name']
        if tag not in chosen:continue
        if not re.fullmatch('[a-zA-Z0-9-]+',tag):raise ValueError(tag)
        path=wd/'clips'/(tag+'.mp4')
        if row['status']!='completed':raise ValueError(tag)
        pin(path,PLATES/path.name,row['sha256'])
        spec=json.loads((wd/'jobs'/(tag+'.json')).read_text())
        params={k:spec.get(k,[]) for k in ('images','videos','duration','seed','resolution','aspect_ratio','prompt')}
        if any(x not in ('cast.png','strait.png','spirits.png') for x in params['images']):
            raise ValueError(f'Unexpected style input in {tag}')
        for video in params['videos']:
            if video!='clash-540.mp4':raise ValueError('Unexpected video input')
            pin(wd/'input'/video,FILM/'art'/video)
        if re.search(r'https?://|sk-\w{12}|data:',json.dumps(params)):
            raise ValueError('Use only local asset names and plain prompts')
        index[tag]=dict(sha256=row['sha256'],model=row['model'],frames=int(row['stream']['nb_frames']),
                        **params)
    if set(index)!=chosen:raise ValueError(chosen-set(index))
    INDEX.write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with COST.open('w',encoding='utf-8') as stream:
        w=csv.writer(stream,lineterminator='\n')
        w.writerow(['take','status','selected','model','resolution','seconds','usd'])
        for r in sorted(rows,key=lambda r:(r['created'],r['name'])):
            w.writerow([r['name'],r['status'],int(r['name'] in chosen),r['model'],r['resolution'],
                        r['duration'],r['cost']])
    print('Local receipts settled',amount)


def verify():
    import cast
    cast.recordings(cast.SOURCE)
    index=json.loads(INDEX.read_text(encoding='utf-8'))
    if set(index)!=wanted():raise ValueError('Missing or unused takes in index')
    for tag,record in index.items():
        if digest(PLATES/(tag+'.mp4'))!=record['sha256']:
            raise ValueError(f'Damaged plate {tag}')
        for name in [*record['images'],*record['videos']]:
            if not (FILM/'art'/name).is_file():raise ValueError(f'Missing guide: {name}')
    for title in CONFIG:validate(timeline(title),PLATES)
    with COST.open(encoding='utf-8') as stream:
        rows=list(csv.DictReader(stream))
        costs=[Decimal(row['usd']) for row in rows]
        if any(not cost.is_finite() or cost<0 for cost in costs):
            raise ValueError('Invalid generation cost')
        total=sum(costs)
        if total>100 or len({r['take'] for r in rows})!=len(rows):
            raise ValueError('Budget exceeded or duplicate ledger row')
        if {r['take'] for r in rows if r['selected']=='1'}!=set(index):
            raise ValueError('Ledger selection differs from index')
    result=dict(selected=len(index),completed=sum(r['status']=='completed' for r in rows),
                rejected=sum(r['status']=='rejected' for r in rows),generation_usd=str(total))
    print(result)
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--freeze',action='store_true',help='Collect from local settled receipts')
    if p.parse_args().freeze:freeze()
    verify()
