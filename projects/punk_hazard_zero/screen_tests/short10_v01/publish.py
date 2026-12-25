"""Finalize the review copy. All paths are relative to this cut, except source art paths relative to the project."""
from pathlib import Path
import hashlib,json,subprocess as sp
here=Path(__file__).resolve().parent
project=here.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
source=project/'02_short_shots/versions/V06-01/plan.json'
key=sha(source)
assert key.startswith('633c4560f88153')
m=here/'manifest.json'
doc=json.loads(m.read_text())
doc['plan_key']=key
prompts=json.loads((here/'prompts.json').read_text())
schedule=json.loads(source.read_text())['clips'][:10]
assert len(doc['clips'])==len(prompts)==len(schedule)==10
for a,b,r in zip(doc['clips'],prompts,schedule):
    assert a['id']==b['id']==r['id']
    assert a['in_frame']==r['in_frame'] and a['out_frame']==r['out_frame']
    assert sha(here/a['video'])==a['sha256']
    assert (here/a['thumb']).is_file()
    a['sheet_sha256']=sha(here/a['sheet'])
    a['prompt_key']=b['id']
    for f in b['referenced_image_paths']:
        assert (project/f).is_file()
meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_chapters','-show_streams','-of','json',str(here/'preview.mp4')]))
assert len(meta['chapters'])==10
for r,c in zip(schedule,meta['chapters']):
    assert abs(float(c['start_time'])-r['in_frame']/24)<.002
    assert abs(float(c['end_time'])-r['out_frame']/24)<.002
assert sha(here/doc['video'])==doc['sha256']
assert doc['video_api_submissions']==0
m.write_text(json.dumps(doc,indent=2,ensure_ascii=False))
page=(here/'watch.html.in').read_text().replace('__SHOTS__',json.dumps(doc['clips'],ensure_ascii=False).replace('</','<\\/'))
(here/'index.html').write_text(page)
print('10 clips & chapters checked.',doc['frames'],doc['seconds'],doc['sha256'][:12])
