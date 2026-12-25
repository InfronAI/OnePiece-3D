"""Local-only contract checks. No requests, upload or authentication."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter

def check(project,book):
    models=book['models']; duration=Counter(); photos=set(); drawings=[]; cuts=0;count=0;cursor=0;voices=0
    expected={'seedance','kling','horse','veo','pixverse','hailuo','wan','h3'}
    assert set(models)==expected and book['state']=='draft' and not book['submitted']
    art=json.loads((project/'01_charter/art_direction.json').read_text())
    art_paths={im['rel_proj'] for im in art['references']}
    assert art['revision']==book['art_revision'] and art['confirmed']
    script=json.loads((project/'02_script/screenplay.json').read_text())
    assert script['status']=='confirmed' and book['production_key']==script['published_key']
    scenes={s['id']:s for s in script['document']['scenes']}
    for sid,s in book['scenes'].items():
        assert scenes[sid]['body']==s['original_body']
        for p in s['parts']:
            cuts+=1
            assert set(p['profiles'])==expected and p['start']==cursor
            cursor=round(cursor+p['seconds'],2); assert cursor==p['end']
            voices+=len(p['ja']); assert len(p['ja'])==len(p['zh'])
            assert all(b['text'] in s['original_body'] for b in p['beats'])
            assert all(x['rel'] in art_paths for x in p['art'])
            drawings.extend(x['number'] for x in p['boards'])
            assert all(i['rel'].startswith(book['storyboard']+'/')for i in p['boards'])
            assert len({r['payload']['prompt'] for r in p['profiles'].values()})==len(expected)
            for k,r in p['profiles'].items():
                body=r['payload'];sec=r['request_seconds'];duration[k]+=sec;count+=1
                assert sec>=p['seconds'] and round(sec-r['trim_tail'],2)==p['seconds']
                assert int(str(body['duration']).rstrip('s'))==sec
                if k not in {'hailuo','pixverse'}:assert body['model']==models[k]['model']
                slots=[i['slot']for i in r['inputs']]
                assert len(slots)==len(set(slots))
                if k in {'seedance','horse'}:assert slots==body['image_urls'] and 1<=len(slots)<=9
                elif k in {'kling','wan','h3'}:
                    assert slots==[body['start_image_url']]+body.get('image_urls',[])+([body['end_image_url']]if 'end_image_url'in body else [])
                    assert len(slots)<=(10 if k=='kling'else 2)
                else:assert slots==[body['image_url']]
                if k=='veo':assert body['duration'] in ('4s','6s','8s')
                elif k=='seedance':
                    assert type(body['duration'])is str and 4<=sec<=15
                    assert all(f'@图片{i}' in body['prompt'] for i in range(1,len(slots)+1))
                elif k=='hailuo':assert body['duration'] in ('6','10')and len(body['prompt'])<=2000 and 'resolution' not in body
                else:assert type(body['duration'])is int and 4<=sec<=15
                if k=='pixverse':assert len(body['prompt'].encode())<=2048 and len(body['negative_prompt'].encode())<=2048
                if k=='wan':assert body['resolution']=='720P'
                if k=='h3':assert body['resolution']=='768P'
                if k not in {'h3','hailuo'}:assert all(x.split('「')[1][:-1]in body['prompt'] for x in p['ja'])
                # Simulate the transport using reserved, non-routable names in memory only.
                template=json.dumps(body)
                for x in r['inputs']:
                    rel=x['rel'];source=project/rel
                    assert source.is_file()and source.resolve().is_relative_to(project.resolve())
                    assert rel in art_paths or rel.startswith(book['storyboard']+'/')
                    if rel in art_paths:photos.add(rel)
                    assert template.count(x['slot'])==1
                    template=template.replace(x['slot'],'https://example.invalid/'+source.name)
                assert '{{image_'not in template and json.loads(template)['prompt']==body['prompt']
    assert cursor==300 and cuts==54 and count==432 and voices==36
    assert drawings==list(range(1,161)) and dict(duration)==book['model_seconds']
    return dict(status='checked_offline',network_calls=0,submitted=False,scenes=len(scenes),segments=cuts,
        template_count=count,dialogue_lines=voices,boards=len(drawings),references_used=len(photos),timeline_seconds=cursor,requested_seconds=duration)

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    print(json.dumps(check(Path(sys.argv[1]),json.loads(Path(sys.argv[2]).read_text())),indent=2))
