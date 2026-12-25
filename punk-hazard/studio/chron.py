"""Two independent readings share the same seven main chapters.
Changes in leaves.json apply exclusively to the long reading."""
from pathlib import Path
import json
from copy import deepcopy
R=Path(__file__).resolve().parents[1]
def data(path):return json.loads((R/path).read_text(encoding='utf-8'))
folio=data('script/chapters.json')
lines={k:[ja,zh] for k,ja,zh in data('script/dialogue.json')}
leaves=data('script/leaves.json')
extra={k:[ja,zh] for k,ja,zh in leaves['dialogue']}
speakers={'K':'青雉','S':'赤犬'}
def expand():
    revised=deepcopy(folio)
    for item in revised:
        for key,t in leaves['changes'].get(item['id'],{}).items():
            assert not item['copy'][int(key)].startswith('@')
            item['copy'][int(key)]=t
    new=leaves['inserts']
    result=revised[:2]+new[:2]+revised[2:3]+new[2:]+revised[3:]
    assert len({c['id'] for c in result})==len(result)==13
    order=[s[1:] for c in result for s in c['copy'] if s.startswith('@')]
    assert [k for k in order if k in lines]==list(lines)
    assert [k for k in order if k in extra]==list(extra)
    spoken=lines|extra
    return result,{k:spoken[k] for k in order}
complete,combined=expand()
original={c['id']:i for i,c in enumerate(folio,1)}
def sequence(chapters):return {ch['id']:i for i,ch in enumerate(chapters,1)}
