"""Verify local cut decisions, actual provider inputs, output media and receipt totals without submitting."""
from pathlib import Path
from hashlib import sha256
from decimal import Decimal as D
import json,subprocess as sp,re
h=Path(__file__).resolve().parent
p=h.parents[1]
read=lambda path:json.loads(path.read_text())
sha=lambda path:sha256(path.read_bytes()).hexdigest()
q=read(h/'comparison.json')
s=read(h/'story.json')
r=read(h/'pilot/results.json')
tr=read(h/'pilot/trials.json')
assert q['plan_key']==s['source_key']==tr['plan_sha256']==sha(p/'02_short_shots/plan.json')
assert len(s['clips'])==12 and s['clips'][0]['first']==0 and s['clips'][-1]['end']==384
assert all(v['end']==u['first'] for v,u in zip(s['clips'],s['clips'][1:]))
assert len(s['anchors'])==8 and s['submitted']==False
assert len(tr['jobs'])==15 and tr['bounds']==[0,34,72,96,120]
for a in tr['assets']:
 assert sha(p/a['rel'])==a['sha256']
tot=reserve=D(0)
n=0
for group in r['groups']:
 jobs=sorted([j for j in tr['jobs']if j['profile']==group['key']],key=lambda j:j['arm'])
 assert len(jobs)==5 and [j['arm']for j in jobs]==['A1','A2','A3','A4','B']
 configs=[j['payload_local']for j in jobs]
 assert len({(x['model'],x['resolution'])for x in configs})==1
 assert all(x['end_image_url']==y['start_image_url']for x,y in zip(configs[:3],configs[1:4]))
 assert configs[0]['start_image_url']==configs[-1]['start_image_url'] and configs[3]['end_image_url']==configs[-1]['end_image_url']
 assert all(not re.search(r'库赞|青雉|萨卡斯基|赤犬',x['prompt'])for x in configs)
 for row,j in zip(group['rows'],jobs,strict=True):
  assert row['arm']==j['arm']
  if row['state']=='completed':
   n+=1
   tot+=D(row['cost'])
   assert len(row['frames'])==j['end']-j['first'] and row['frames'][-1]==int(row['output']['nb_read_frames'])-1
   assert sha(h.parents[3]/row['video'])==row['sha256']
  else:
   assert row['state']=='failed' and group['key']=='sd2' and row['cost'] is None
   reserve+=D(row['reserve'])
 if group['ready']: assert sha(h/'compare'/group['ab'])==group['sha256']
assert n==q['completed'] and tot==D(q['billed']) and reserve==D(q['reserved']) and tot+reserve<=200
for name,v in q['outputs'].items():
 f=h/'compare'/name
 assert sha(f)==v
 streams=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,avg_frame_rate,nb_frames,duration','-of','json',str(f)]))['streams']
 video=next(x for x in streams if x['codec_type']=='video')
 if name!='sd2-A1.mp4':
  assert video['avg_frame_rate']=='24/1' and float(video['duration'])==5 and int(video['nb_frames'])==120
 assert any(x['codec_type']=='audio'for x in streams)==(name=='mix.mp4')
 sp.run(['ffmpeg','-nostdin','-xerror','-loglevel','error','-i',str(f),'-f','null','-'],check=True)
for f in h.glob('*.json'):
 assert not re.search(r'sk-\w{15}|Bearer [A-Za-z0-9]+|data:image/[^;]+;base64',f.read_text())
print('All checks passed.',len(q['outputs']),'videos;',n,'completed;',tot,'settled +',reserve,'reserved.')
