"""Offline checks on this project's edit, prompt slots and continuity references."""
from collections import Counter
import json
from pathlib import Path
import re

from prepare import HERE, MODELS, P, compile_plan, frame

def verify():
    plan=json.loads((HERE/'plan.json').read_text())
    assert plan == compile_plan(), '剧本、参考图或拆解来源有变动，请检查后再更新计划'
    shots=plan['clips']
    assert len(shots)==225 and len(shots)*len(MODELS)==1350
    assert len(plan['frames'])==160 and len(plan['legacy'])==29 and plan['stale_count']==114
    assert all((P/x['rel']).is_file() for x in plan['legacy'])
    assert len({s['title'] for s in shots})==len(shots)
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
                assert refs[0]['rel']==plan['frames'][c['lead']-1]['rel']
            if k in ('wan','kling','h3') and c['end_board']:
                assert refs[-1]['rel']==plan['frames'][shots[num+1]['lead']-1]['rel']
            for r in refs:
                if r['rel'] is not None:
                    assert r['rel'] in plan['files']
                else:
                    assert c['start_from'] and r['from_clip']==c['start_from']
    assert coverage=={l['id']:l['stop']-l['start']for l in plan['lines']}
    assert shots[-1]['out_frame']==plan['seconds']*plan['fps']==7200
    assert Counter(c['join']for c in shots)==dict(cut=198,continuation=24,match=3)
    print(len(shots),'short shots,',len(coverage),'dialogue cues,',len(prompts),'unique prompt templates. Offline checks passed.')

if __name__=='__main__':
    verify()
