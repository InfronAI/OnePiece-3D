"""Read-only source, render, dialogue and receipt checks. No model submission."""
import json,subprocess as sp,hashlib
from pathlib import Path
from decimal import Decimal
import numpy as np
h=Path(__file__).resolve().parent;p=h.parents[1];repo=p.parents[1]
doc=lambda f:json.loads(f.read_text())
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
a=doc(h/'trials.json');m=doc(h/'manifest.json');b=doc(h/'pickups/trials.json')
assert m['plan_key']==a['plan_sha256']==b['plan_sha256']==sha(p/'02_short_shots/plan.json')
assert a['script_sha256']==sha(p/'02_script/screenplay.json')
assert a['art_sha256']==sha(p/'01_charter/art_direction.json')
assert a['opening_sha256']==sha(h.parent/'d01_ab_v01/compare/mix.mp4')
assert sha(repo/a['local_reference']['path'])==a['local_reference']['sha256']
assert len(m['clips'])==21 and len(m['receipts'])==m['submitted']==17 and not m['approved']
for f,d in m['outputs'].items(): assert sha(h/f)==d,f
for item in a['assets']+b['assets']:
 assert item['rel'].endswith('.png') and sha(p/item['rel'])==item['sha256'],item['rel']
for v in [m['clips'],m['edit']]:
 assert v[0]['start']==0 and v[-1]['end']==720
 assert all(x['end']==y['start'] for x,y in zip(v,v[1:]))
for i,c in enumerate(m['clips']):
 assert c['id']==a['cuts'][i]['id'] and c['start']==a['cuts'][i]['start'] and c['end']==a['cuts'][i]['end']
 assert (h/f'stills/{i+1:02}.jpg').stat().st_size>900
 assert c['takes'] and (p/c['ref']).is_file()
for t in m['edit']:
 seq=t['used_frames']
 assert len(seq)==t['end']-t['start'] and seq==sorted(set(seq))
 assert t['take']=='mix' or any(x['name'].endswith('-'+t['take']) and x['status']=='completed' and int(x['stream']['nb_frames'])>max(seq) for x in m['receipts'])
total=Decimal(0)
for j,r in zip(a['jobs']+b['jobs'],m['receipts']):
 assert j['name']==r['name'] and j['payload_local']['model']==r['model']
 stored=doc(repo/'build/infron/jobs'/(r['name']+'.json'))
 receipt=doc(repo/'build/infron/receipts'/(r['name']+'.json'))
 assert r['cost']==receipt['cost'] and j['payload_local']==stored['payload_local']
 assert stored['prompt_book_sha256']==sha(h/('pickups/trials.json' if '30-02-' in r['name'] else 'trials.json'))
 if r['status']=='completed':assert sha(repo/r['raw'])==r['sha256']
 total+=Decimal(r['cost'] or '0')
assert total==Decimal(m['billed'])
def raws(f,k=720):
 cmd=['ffmpeg','-loglevel','error','-xerror','-nostdin','-i',str(f),'-an','-vf','scale=160:90,format=gray','-frames:v',str(k),'-f','rawvideo','-']
 return np.frombuffer(sp.check_output(cmd),dtype=np.uint8).reshape(k,90,160).astype(np.float32)
def sound(f):
 return np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-xerror','-nostdin','-i',str(f),'-vn','-ar','48000','-ac','2','-f','f32le','-']),np.float32).reshape(-1,2)
data=[]
for f in ['preview.mp4','clean.mp4']:
 q=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height,nb_frames,duration,avg_frame_rate,sample_rate,channels','-of','json',str(h/f)]))['streams']
 v,z=q
 assert [v[x] for x in ('codec_name','width','height','nb_frames','avg_frame_rate')]==['h264',1280,720,'720','24/1']
 assert z['codec_name']=='aac' and z['channels']==2 and z['sample_rate']=='48000'
 assert abs(float(v['duration'])-30)<.0002 and abs(float(z['duration'])-30)<.001
 frames=raws(h/f)
 assert frames.std(axis=(1,2)).min()>8
 diff=abs(np.diff(frames,axis=0)).mean(axis=(1,2));assert all(diff[i:i+10].max()>.27 for i in range(0,710))
 audio=sound(h/f);assert len(audio)>=1440000 and np.abs(audio).max()<1
 assert min(np.std(audio[c['start']*2000:c['end']*2000])for c in m['clips'])>.001
 data.append((frames,audio))
 print(f,'720 frames | 1280 x 720 | 24 fps | 48 kHz stereo | 30 s')
original=raws(h.parent/'d01_ab_v01/compare/mix.mp4',120)
assert abs(original-data[1][0][:120]).mean()<1
assert np.array_equal(data[0][1],data[1][1])
for text in doc(h/'subtitles/titles.json'):
 k=(text['start']+text['end'])//2
 assert abs(data[0][0][k,78:88]-data[1][0][k,78:88]).mean()>1.1
print(f"21 beats | {m['completed']} successful sources | ${total} USD | 5 caption cues | same audio")
