"""Assemble the five-second test. Match native endpoints to the script's absolute frame bounds.
Pass only downloaded, checked outputs. The review files are silent to isolate picture timing.
"""
from pathlib import Path
from hashlib import sha256
from decimal import Decimal as D
import json,subprocess as sp,os,sys,shutil
here=Path(__file__).resolve().parent
root=here.parents[4]
build=root/'build/infron'
compare=here.parent/'compare'
rd=lambda p:json.loads(p.read_text())
def sha(p):return sha256(p.read_bytes()).hexdigest()
def run(*args):
 sp.run([str(x) for x in args],check=True)
def meta(f):
 info=json.loads(sp.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames,width,height,avg_frame_rate,duration','-of','json',str(f)]))
 return info['streams'][0]
def at_frames(j,video,missing_head):
 info=meta(video)
 n=int(info['nb_read_frames']); keep=j['end']-j['first']
 assert n>=keep-2 and float(info['duration'])>=j['request_seconds']-.16,(j['name'],info)
 if j['arm']=='B' and n==keep: ids=list(range(n))
 else: ids=[round((n-1)*k/(keep-1+missing_head))for k in range(missing_head,keep+missing_head)]
 assert len(ids)==keep and ids[-1]==n-1
 assert len(set(ids))==keep
 return dict(output=info,frames=ids)
def assemble(rows,dest):
 if dest.exists():
  assert int(meta(dest)['nb_read_frames'])==120
  return
 args=[];fx=[];tags=[]
 for j,v in enumerate(rows):
  args+=['-i',v['video']]
  tests=[f'eq(n,{i})'for i in v['frames']]
  filt='+'.join('('+'+'.join(tests[t:t+16])+')'for t in range(0,len(tests),16))
  fx.append(f"[{j}:v]select='{filt}',scale=1280:720:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos,pad=1280:720:-1:-1,setsar=1,format=yuv420p,settb=1/24,setpts=N[c{j}]")
  tags.append(f'[c{j}]')
 fx.append(''.join(tags)+f'concat=n={len(tags)}:v=1:a=0,settb=1/24,setpts=N[v]')
 tmp=dest.with_suffix('.tmp.mp4')
 run('ffmpeg','-v','error','-nostdin','-y',*args,'-filter_complex',';'.join(fx),'-map','[v]','-map_metadata','-1','-an','-r','24','-c:v','libx264','-preset','fast','-crf','14','-movflags','faststart',tmp)
 m=meta(tmp);assert m['avg_frame_rate']=='24/1' and int(m['nb_read_frames'])==120,(m,dest)
 tmp.replace(dest)
def run_edits():
 trials=rd(here/'trials.json')
 data=[];bill=D('0');pending=D('0')
 for k in ['k45','k40','sd2']:
  rows=[]
  for j in sorted([j for j in trials['jobs'] if j['profile']==k],key=lambda x:x['arm']):
   path=build/'receipts'/(j['name']+'.json')
   if not path.is_file():continue
   receipt=rd(path)
   assert receipt['model']==j['payload_local']['model']
   data_j=dict(arm=j['arm'],state=receipt['status'],cost=receipt.get('cost'),reserve=receipt['reserve'],request=j['request_seconds'])
   if receipt.get('cost') is None:pending+=D(receipt['reserve'])
   else:bill+=D(receipt['cost'])
   if receipt.get('sha256'):
    video=build/'clips'/(j['name']+'.mp4')
    assert sha(video)==receipt['sha256']
    data_j.update(sha256=receipt['sha256'],video=str(video.relative_to(root)),**at_frames(j,video,int(j['arm'] in ('A2','A3','A4'))))
   rows.append(data_j)
  qual=dict(key=k,label=j['label'],rows=rows,ready=False,ab=None)
  if len(rows)==5 and all(v.get('video') for v in rows):
   a=compare/(k+'-A.mp4');b=compare/(k+'-B.mp4')
   assemble([{**v,'video':root/v['video']}for v in rows[:4]],a)
   assemble([{**v,'video':root/v['video']}for v in rows[4:]],b)
   dest=compare/(k+'.mp4')
   if not dest.exists() or not dest.with_suffix('.jpg').exists():
    run('bash',compare/'pair.sh',k,a,b,'四段首尾拼接　 /　 '+j['label']+'　'+j['payload_local']['resolution'],'单次 5 秒生成　 /　 '+j['label']+'　'+j['payload_local']['resolution'])
   stats=meta(dest)
   assert stats['avg_frame_rate']=='24/1' and stats['nb_read_frames']=='120'
   qual.update(ready=True,ab=k+'.mp4',duration=5,sha256=sha(dest))
  data.append(qual)
  print(k,qual['ready'],[v['state']for v in rows],flush=True)
 out=here/'results.json'
 out.with_suffix('.tmp').write_text(json.dumps(dict(groups=data,billed=str(bill),reserved=str(pending)),ensure_ascii=False,indent=2)+'\n')
 out.with_suffix('.tmp').replace(out)
 print('USD',bill,pending)
if __name__=='__main__': run_edits()
