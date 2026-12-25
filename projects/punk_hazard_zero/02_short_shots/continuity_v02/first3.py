"""Create a read-only snapshot of the approved source material and the current draft prompts."""
from pathlib import Path
import hashlib,json
here=Path(__file__).resolve().parent
project=here.parents[1]
raw=(here.parent/'plan.json').read_bytes()
doc=json.loads(raw)
key=hashlib.sha256(raw).hexdigest()
review=json.loads((project/'project_state.json').read_text())['steps']['short_shots']
reviews=review['reviews'] if review['plan_key']==key else {}
shots=doc['clips'][:3]
assert [x['id'] for x in shots]==['D01-01','D01-02','D01-03']
for c in shots:
    item=reviews.get(c['id'],{})
    for model,text in item.get('edits',{}).items():
        c['profiles'][model]['payload']['prompt']=text
    for profile in c['profiles'].values():
        assert profile['payload']['prompt'] and all((project/x['rel']).is_file() for x in profile['inputs'])
bundle=dict(version=doc['version'],plan_key=key,fps=doc['fps'],submitted=False,models=doc['models'],clips=shots)
(here/'first3.json').write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+'\n')
text=[]
for c in shots:
    text.extend([c['id']+'　'+c['title']+'　'+c['timecode'],c['camera'],''])
    for k,v in c['profiles'].items():
        text.append('【'+doc['models'][k]['label']+'】　请求 '+str(v['request_seconds'])+' 秒，取前 '+str(c['seconds'])+' 秒')
        text.extend(f"{i['tag']}　{i['caption']}　{i['rel']}" for i in v['inputs'])
        text.extend(['',v['payload']['prompt'],'',''])
(here/'first3.txt').write_text('\n'.join(text))
