"""Optional, manually submitted Infron shots. Rendering and playback stay offline.

Only inputs under build/infron/input are eligible. Task ids, upload ids and
receipts are local to the build directory. A failed/ambiguous POST is never
automatically repeated. The server's final cost replaces each reservation.
"""
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlparse
from getpass import getpass
import argparse
import base64
import csv
import fcntl
import hashlib
import json
import mimetypes
import os
import re
import subprocess
import time
import stat

if __name__ == "__main__" and not __package__:
    from trial_audio import audio_issue, with_sound
else:
    from scripts.trial_audio import audio_issue, with_sound

WORK = Path(__file__).resolve().parent.parent / "build" / "infron"
HISTORY = Path(__file__).resolve().parent.parent / "film" / "generation.csv"
CAP = Decimal("100")
API = "https://media.onerouter.pro/v1/"
MODELS = {
    "library": "bytedance/seedance-2.0/virtual-portrait-reference-to-video",
    "reference25": "bytedance/seedance-2.5/reference-to-video",
    "reference20": "bytedance/seedance-2.0/reference-to-video",
    "text25": "bytedance/seedance-2.5/text-to-video",
    "text20": "bytedance/seedance-2.0/text-to-video",
    "fast20": "bytedance/seedance-2.0/fast/reference-to-video",
}
RESERVE = {"480p": Decimal("0.55"), "720p": Decimal("1.00"), "1080p": Decimal("2.25")}

LOCAL_CONFIG = Path(__file__).resolve().parents[1] / ".env.local"


def configured_key(project=None):
    """Use the explicitly scoped, ignored configuration without exporting keys to child processes."""
    override = os.getenv("INFRON_KEY", "").strip()
    if override:
        return override
    try:
        fd = os.open(LOCAL_CONFIG, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, encoding="utf-8") as file:
            attrs = os.fstat(fd)
            if (not stat.S_ISREG(attrs.st_mode) or attrs.st_uid != os.getuid()
                    or attrs.st_mode & 0o077 or attrs.st_size > 65536):
                return ""
            values = {}
            for line in file:
                field, _, value = line.strip().partition("=")
                if field in ("INFRON_KEY", "INFRON_PROJECT"):
                    values[field] = value.strip().strip("'\"")
    except (OSError, UnicodeError):
        return ""
    if project is not None:
        scope = values.get("INFRON_PROJECT", "")
        if not re.fullmatch(r"[a-z0-9_-]+", scope) or project.resolve() != LOCAL_CONFIG.parent / "projects" / scope:
            return ""
    return values.get("INFRON_KEY", "")

def clean(s):
    return re.sub(r'data:[^,]+,[A-Za-z0-9+/=]+|https?://\S+|sk-[\w-]+','[redacted]',str(s))[:310]

def get_json(path):
    return json.loads(path.read_text())

def save(path,body):
    temp=path.with_suffix('.pending')
    temp.write_text(json.dumps(body,indent=2,ensure_ascii=False)+'\n')
    temp.replace(path)

def checked_name(name):
    if not re.fullmatch(r'[a-zA-Z0-9][\w.-]{0,91}',name):
        raise ValueError("Invalid job or input name")
    return name

def stage(name):
    file=WORK/'input'/checked_name(name)
    if file.is_symlink() or file.resolve().parent!=(WORK/'input').resolve() or not file.is_file():
        raise ValueError('Invalid staged input')
    if file.suffix.lower() not in {'.jpg','.png','.mp4','.webp'} or file.stat().st_size>50000000:
        raise ValueError("Please stage a smaller JPG, PNG, WebP or MP4 file")
    return file

def api(method,path,key,**kwargs):
    import requests
    resp=requests.request(method,API+path,headers={'Authorization': 'Bearer '+key},
                          timeout=(15,110),allow_redirects=False,**kwargs)
    try:
        body=resp.json()
    except ValueError:
        raise RuntimeError(f"Response {resp.status_code} was not JSON")
    if not resp.ok or str(body.get('code','200')) not in ('0','200','201'):
        note=body.get('message') or body.get('error') or body.get('msg') or 'Unknown response'
        raise RuntimeError(f"{method} {resp.status_code} {body.get('code')} {clean(note).replace(key,'[redacted]')}")
    return body.get('data',body)

def asset(key,model,file):
    digest=hashlib.sha256(file.read_bytes()).hexdigest()
    cache=WORK/'assets'/(hashlib.sha256((model+digest).encode()).hexdigest()+'.json')
    if not cache.exists() or time.time()-cache.stat().st_mtime>6*86400:
        mime=mimetypes.guess_type(file.name)[0]
        with file.open('rb') as f:
            entry=api('POST','upload/resources',key,data={'model':model},files={'file':(file.name,f,mime)})
        keep=['id','status','upstream_asset_uri','gcs_url','source_url','upstream_status','asset_type']
        save(cache,{k:entry[k] for k in keep if k in entry})
    info=get_json(cache)
    if info.get('id') and str(info.get("status")).lower() in ('pending','processing','created','submitted'):
        entry=api('GET','status/resources/'+checked_name(str(info['id'])),key)
        for k in ['id','status','upstream_asset_uri','gcs_url','source_url','upstream_status','asset_type']:
            if k in entry:info[k]=entry[k]
        save(cache,info)
    status=str(info.get('status',info.get('upstream_status'))).lower()
    print(file.name,status,'types',list(info))
    if status in ('rejected','failed','error','deleted'):
        raise RuntimeError("Infron asset processing failed")
    if status in ('pending','processing','created','submitted'):
        raise RuntimeError("Asset processing. Check again before submitting.")
    url=info.get('gcs_url') or info.get('source_url') or info.get('upstream_asset_uri')
    if not url or not url.startswith(('https://','asset://')):
        raise RuntimeError('Upload did not return a reference')
    return url

def ledger():
    # The portable project deliberately excludes task IDs and raw receipts.
    # Count settled jobs once, even after copying or cleaning the build folder.
    records={}
    with HISTORY.open(encoding='utf-8') as f:
        for job in csv.DictReader(f):
            tag=checked_name(job['take'])
            if tag in records:raise ValueError('Duplicate job in generation.csv')
            records[tag]=dict(name=tag,status=job['status'],model=job['model'],
                              duration=int(job['seconds']),resolution=job['resolution'],
                              cost=job['usd'],archived=True)
    for p in sorted((WORK/'receipts').glob('*.json')):
        row=get_json(p)
        if row['name']!=p.stem:raise ValueError('Receipt filename mismatch')
        frozen=records.get(row['name'])
        if frozen and (row.get('cost') is None or Decimal(str(row['cost']))!=Decimal(frozen['cost'])):
            raise ValueError('Local cost differs from frozen ledger')
        records[row['name']]=row
    rows=list(records.values())
    spent=open_amt=Decimal('0')
    for row in rows:
        settled=row.get('cost') is not None
        amount=Decimal(str(row['cost'] if settled else row['reserve']))
        if not amount.is_finite() or amount<0:raise ValueError('Invalid cost or reserve')
        if settled:spent+=amount
        else:open_amt+=amount
    return spent,open_amt,rows

def receipt(name):
    return WORK/'receipts'/(checked_name(name)+'.json')

def submit(name,key,limit):
    # Share one budget across concurrent command-line invocations.
    with (WORK/'budget.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        return submit_locked(name,key,limit)

def submit_locked(name,key,limit):
    limit=Decimal(str(limit))
    if not limit.is_finite() or not 0<limit<=CAP:
        raise ValueError('The cumulative project budget must be positive and at most USD 100')
    path=receipt(name)
    total,pending,rows=ledger()
    if path.exists() or any(r['name']==name for r in rows):
        raise ValueError('Job already exists. Never repeat a submitted job.')
    job=get_json(WORK/'jobs'/(name+'.json'))
    model=MODELS[job['model']]
    if job["model"]=="library":raise ValueError("The upload model cannot be submitted as a generation job")
    duration=int(job['duration'])
    size=job.get('resolution','720p')
    if not (4<=duration<=15) or size not in RESERVE:raise ValueError('Unsupported shot length or size')
    reserve=RESERVE[size]*duration
    if total+pending+reserve>limit:
        raise ValueError('Reservation exceeds budget')
    sound=job.get('generate_audio',True) is True
    payload=dict(model=model,prompt=with_sound(job['prompt']) if sound else job['prompt'],duration=str(duration),resolution=size,
                 aspect_ratio=job.get('aspect_ratio','16:9'),generate_audio=sound,
                 seed=int(job['seed']),n=1)
    for media in ['image','video']:
        sources=[stage(f) for f in job.get(media+'s',[])]
        if not sources:continue
        if job.get("inline"):
            payload[media+'_urls']=['data:'+mimetypes.guess_type(f.name)[0]+';base64,'+
                                   base64.b64encode(f.read_bytes()).decode('ascii') for f in sources]
        else:
            payload[media+'_urls']=[asset(key,MODELS.get(job.get('library'),model),file) for file in sources]
    if 'reference-to-video' in model and not ('video_urls' in payload or 'image_urls' in payload):
        raise ValueError('No reference provided')
    row=dict(name=name,model=model,reserve=str(reserve),status='submitting',duration=duration,generate_audio=sound,
             resolution=size,cost=None,created=int(time.time()))
    save(path,row)
    try:
        data=api('POST','videos/generations',key,json=payload)
    except RuntimeError as exc:
        if re.match(r'POST (?:200 4[0-9]{2}|4[0-9]{2} (?:4[0-9]{2}|None)) ',str(exc)) or 'upstream status=400' in str(exc) and 'InvalidParameter' in str(exc):
            row.update(status='rejected',cost='0',reason=clean(exc))
            save(path,row)
        raise
    row.update(task_id=checked_name(data['task_id']),status=data['status'])
    save(path,row)
    print(name,row['status'],'reserved',row['reserve'])

def download(url,path):
    import requests
    uri=urlparse(url)
    if uri.scheme!='https' or not uri.hostname or uri.username:
        raise ValueError('Expected an HTTPS output')
    tmp=path.with_suffix('.pending.mp4')
    # Never send Infron credentials to a CDN.
    with requests.get(url,stream=True,timeout=(15,180)) as response:
        if response.status_code!=200:raise RuntimeError('Output unavailable '+str(response.status_code))
        with tmp.open('wb') as f:
            for block in response.iter_content(1024*256):
                if f.tell()+len(block)>500000000:raise ValueError('Oversized clip')
                f.write(block)
    probe=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
              'stream=width,height,nb_frames,duration,r_frame_rate','-of','json',str(tmp)])
    stream=json.loads(probe)['streams'][0]
    issue=audio_issue(tmp)
    stream.update(audio=not issue,audio_issue=issue)
    tmp.replace(path)
    return stream

def status(name,key):
    path=receipt(name);row=get_json(path)
    output=WORK/'clips'/(name+'.mp4')
    if row.get('task_id') and not (row.get('status')=='completed' and output.is_file() and row.get('cost') is not None):
        data=api('GET','videos/tasks/'+checked_name(row['task_id']),key)
        row['status']=data['status']
        cost=(data.get('cost') or {}).get('total_cost')
        if cost is not None and row['status'] in ('completed','failed','cancelled','canceled'):
            row['cost']=str(cost)
        if data.get('fail_reason'):row['reason']=clean(data['fail_reason'])
        save(path,row)
        if row['status']=='completed' and not output.exists():
            link=data['outputs'][0]
            if isinstance(link,dict):link=link['url']
            row['stream']=download(link,output)
            row['sha256']=hashlib.sha256(output.read_bytes()).hexdigest()
            save(path,row)
    print(name,row['status'],'$',row.get('cost'),row.get('reason',''),row.get('stream',''))

def execute(command,key,limit):
    for sub in ['jobs','clips','receipts','assets','input']:(WORK/sub).mkdir(parents=True,exist_ok=True)
    op,*args=command
    if op=='asset':
        model,*files=args
        for f in files:asset(key,MODELS[model],stage(f))
    elif op=='submit':
        for name in args:submit(name,key,limit)
    elif op=='status':
        for name in args:status(name,key)
    elif op!='ledger':raise ValueError('Unknown operation')
    spent,pending,rows=ledger()
    print('USD',str(spent),'confirmed,',str(pending),'reserved,',len(rows),'submissions')
    if op=='ledger':
        for r in rows:print(r['name'],r['status'],r.get('cost'))

if __name__=='__main__':
    os.umask(0o077)
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('operation',choices=('asset','submit','status','ledger'))
    ap.add_argument('names',nargs='*')
    ap.add_argument('--budget',type=Decimal,default=Decimal('0'))
    args=ap.parse_args()
    if args.operation=='submit' and (not args.budget.is_finite() or not 0<args.budget<=CAP):
        ap.error('Set a positive cumulative budget up to USD 100')
    key='' if args.operation=='ledger' else configured_key() or getpass('Infron API key: ')
    execute([args.operation,*args.names],key,args.budget)
