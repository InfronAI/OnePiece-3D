"""Offline checks on this project's edit, prompt slots and continuity references."""
from collections import Counter
import json
from pathlib import Path
import re

from prepare import HERE, MODELS, P, compile_plan, frame, sha

def verify():
    plan=json.loads((HERE/'plan.json').read_text())
    assert plan == compile_plan(), '剧本、参考图或拆解来源有变动，请检查后再更新计划'
    shots=plan['clips']
    assert len(shots)==225 and len(shots)*len(MODELS)==1350
    assert len(plan['frames'])==160 and len(plan['legacy'])==29 and plan['stale_count']==114
    assert all((P/x['rel']).is_file() for x in plan['legacy'])
    assert len({s['title'] for s in shots})==len(shots)
    previous=json.loads((HERE/'versions/V06-01/plan.json').read_text())
    assert plan['version']=='V06-02' and plan['frames']==previous['frames']
    assert shots[10:]==previous['clips'][10:] and shots[9]['out_frame']==302
    assert shots[4]['out_frame']-shots[4]['in_frame']==72 and shots[5]['cast']=='KM'
    assert [c['cast'] for c in shots[:10]]==['','M','M','M','KS','KM','KSM','SM','SM','SM']
    for c in shots[:10]:
        assert c['composition']['source']==plan['frames'][c['key']-1]['code']
        assert ''.join(x['actor'] for x in c['performers'])==c['cast']
        for name,profile in c['profiles'].items():
            prompt=profile['payload']['prompt']
            inputs={x['rel'] for x in profile['inputs']}
            assert len(inputs)==len(profile['inputs'])
            assert all(x['gesture'] in prompt for x in c['performers'])
            assert c['camera'] in prompt
            if name in ('horse','seedance'):
                assert all(x['rel'] in inputs for x in c['performers'])
            if c.get('opening_pose'):
                assert c['opening_pose']['rel'] in inputs
                assert (c['composition']['rel'] in inputs)==(name!='veo')
    work=HERE/'continuity_v02'
    assert (P/plan['opening']['path']).is_file()
    assert plan['opening']['archive_key']==sha(HERE/'versions/V06-01/plan.json')
    view=json.loads((work/'shots.js').read_text().strip().removeprefix('const shots=').removesuffix(';'))
    assert len(view)==plan['opening']['count']==10
    for v,c in zip(view,shots):
        assert all(v[k]==c[k] for k in v if k!='detail')
        assert all(x in c['art'] for x in v['detail'])
    art=json.loads((work/'prompts.json').read_text())
    images=set()
    for row in art:
        output=work/row['asset']
        assert row['prompt'] and sha(output)==row['sha256']
        assert row['inputs'] and all(sha(P/x['rel'])==x['sha256'] for x in row['inputs'])
        if output.parent==work/'art':
            images.add(str(output.relative_to(P)))
    selected={c[k]['rel'] for c in shots[:10] for k in ('composition','opening_pose') if k in c}
    assert images==selected-set(previous['files']) and len(images)==7
    assert len(selected)==11 and selected.issubset(plan['files'])
    coverage=Counter()
    prompts=set()
    for num,c in enumerate(shots):
        assert c['in_frame']==frame(c['start']) and c['out_frame']==frame(c['stop'])
        assert c['in_frame']==(shots[num-1]['out_frame'] if num else 0)
        assert c['lead'] in c['boards'] and c['key'] in c['boards']
        for line in c['audio']:
            coverage[line['id']]+=min(c['stop'],line['stop'])-max(c['start'],line['start'])
        for k,profile in c['profiles'].items():
            refs=profile['inputs']
            payload=profile['payload']
            slots=re.findall(r'\{\{image_\d+\}\}',json.dumps(payload))
            assert slots==[r['slot']for r in refs]
            assert payload['model']==plan['models'][k]['model']
            duration=int(str(payload['duration']).rstrip('s'))
            assert duration==profile['request_seconds'] and duration>=c['seconds']
            assert round(duration-c['seconds'],1)==profile['trim_tail']
            assert c['action'] in payload['prompt'] and c['exit'] in payload['prompt']
            assert payload['prompt'] not in prompts
            prompts.add(payload['prompt'])
            if c['start_from']:
                assert [x['from_clip'] for x in refs if x.get('from_clip')]==[shots[num-1]['id']]
            elif k not in ('seedance','horse'):
                assert refs[0]['rel']==(c.get('opening_pose') or c.get('composition') or plan['frames'][c['lead']-1])['rel']
            if k in ('wan','kling','h3') and c['end_board']:
                assert refs[-1]['rel']==plan['frames'][shots[num+1]['lead']-1]['rel']
            for r in refs:
                if r['rel'] is not None:
                    assert r['rel'] in plan['files']
                else:
                    assert c['start_from'] and r['from_clip']==c['start_from']
    assert coverage=={l['id']:l['stop']-l['start']for l in plan['lines']}
    assert shots[-1]['out_frame']==plan['seconds']*plan['fps']==7200
    assert Counter(c['join']for c in shots)==dict(cut=199,continuation=23,match=3)
    print(len(shots),'short shots,',len(coverage),'dialogue cues,',len(prompts),'unique prompt templates. Offline checks passed.')

if __name__=='__main__':
    verify()
