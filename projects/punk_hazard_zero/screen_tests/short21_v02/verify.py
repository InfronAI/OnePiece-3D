"""Offline checks for the revision, all usable sources, timecodes and the review media."""
from pathlib import Path
from decimal import Decimal
from hashlib import sha256
import subprocess as sp,json,numpy as np
h=Path(__file__).resolve().parent;p=h.parents[1];root=p.parents[1]
read=lambda f:json.loads(f.read_text())
hashfile=lambda f:sha256(f.read_bytes()).hexdigest()
old=h.parent/'short21_v01'
b=read(h/'trials.json');m=read(h/'manifest.json');refs=read(h/'sources.json');notes=read(h/'benchmark.json')
assert hashfile(old/'manifest.json')==b['base_sha256'] and not m['approved'] and m['version']=='02'
for k,f in [('script','02_script/screenplay.json'),('art','01_charter/art_direction.json'),('plan','02_short_shots/plan.json')]:
 assert hashfile(p/f)==b[k+'_sha256']
assert m['plan_key']==b['plan_sha256']
for f,expected in m['outputs'].items():assert hashfile(h/f)==expected,f
for seq in [m['edit'],m['clips']]:
 assert seq[0]['start']==0 and seq[-1]['end']==720
 assert all(c['end']>c['start'] for c in seq) and all(q['end']==r['start']for q,r in zip(seq,seq[1:]))
assert len(m['clips'])==21
assert 'shoulder' not in refs
for i,x in enumerate(m['clips']):
 assert (h/f'stills/{i+1:02}.jpg').stat().st_size>512
 assert x['id']==read(old/'manifest.json')['clips'][i]['id']
for k,j in refs.items():
 assert k==j['name'].split('-')[-1]
 assert j['payload_local']['model']=='kling/kling-4.0/image-to-video'
 for f in j['input_map']:
  assert hashfile(p/f['rel'])==f['sha256']
 assert j['payload_local']==read(root/'build/infron/jobs'/(j['name']+'.json'))['payload_local']
 r=read(root/'build/infron/receipts'/(j['name']+'.json'))
 assert r['status']=='completed' and hashfile(root/'build/infron/clips'/(j['name']+'.mp4'))==r['sha256']
 for e in [e for e in m['edit']if e['take']==k]:
  idx=e['used_frames']
  assert len(idx)==e['end']-e['start'] and idx==sorted(set(idx)) and 0<=min(idx) and max(idx)<int(r['stream']['nb_frames'])
assert all(e['take']in refs for e in m['edit'])
assert len(m['receipts'])==len(b['jobs'])==8
bill=Decimal(0)
for j,r in zip(b['jobs'],m['receipts']):
 d=read(root/'build/infron/receipts'/(j['name']+'.json'))
 assert r['name']==j['name'] and r['status']==d['status'] and r['cost']==d['cost']
 assert read(root/'build/infron/jobs'/(j['name']+'.json'))['prompt_book_sha256']==hashfile(h/'trials.json')
 bill+=Decimal(r['cost']or'0')
assert bill==Decimal(m['billed']) and bill+Decimal(m['reserved'])<=Decimal('4.32')
assert len(notes['rows'])==5 and sum(z[1]for z in notes['rubric'])==100
for row in notes['rows']:
 cfg=row['settings']
 assert cfg['prompt']==notes['prompt'] and cfg.get('start_image_url',cfg.get('image_url'))==notes['entry']['rel']
def raw(f):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(h/f),'-an','-vf','scale=160:90,format=gray','-f','rawvideo','-']),np.uint8).reshape(-1,90,160).astype(float)
def audio(f):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(h/f),'-vn','-ar','48000','-ac','2','-f','f32le','-']),np.float32).reshape(-1,2)
data={}
for fname,n in [('preview.mp4',720),('clean.mp4',720),('pair.mp4',720),('opening3.mp4',72),('rescue.mp4',192)]:
 info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,nb_frames,duration,avg_frame_rate,sample_rate,channels','-of','json',str(h/fname)]))
 v,a=info['streams']
 assert int(v['nb_frames'])==n and v['avg_frame_rate']=='24/1' and v['codec_name']=='h264' and a['codec_name']=='aac'
 assert v['width']==(1920 if fname=='pair.mp4' else 1280) and a['channels']==2 and a['sample_rate']=='48000'
 assert all(abs(float(i['duration'])-n/24)<.002 for i in [a,v]),(fname,info)
 x=raw(fname);data[fname]=x
 assert len(x)==n and np.min(x.std((1,2)))>8
 motion=np.abs(np.diff(x,axis=0)).mean((1,2));assert all(motion[i:i+10].max()>.25 for i in range(n-10))
 y=audio(fname);assert len(y)>=n*2000 and np.abs(y).max()<1 and np.std(y)>.005
 print(fname,n,'frames','peak',round(np.abs(y).max(),3))
assert np.abs(data['opening3.mp4']-data['preview.mp4'][:72]).mean()<1
assert np.abs(data['rescue.mp4']-data['preview.mp4'][156:348]).mean()<1
assert np.array_equal(audio('preview.mp4'),audio('clean.mp4'))
for line in read(h/'subtitles/titles.json'):
 k=(line['start']+line['end'])//2
 assert abs(data['preview.mp4'][k,78:88]-data['clean.mp4'][k,78:88]).mean()>1
print('21 beats, 5 captions, fee',bill,'new takes used',sum(v['used']for v in m['receipts']))
