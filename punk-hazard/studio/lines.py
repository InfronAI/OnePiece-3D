"""The cast and the dialogue edit. Timings here are in seconds, files in 24 kHz mono."""
import json
from desk import *
from coloration import grit
OUT=ROOT/'sound'
TMP=ROOT/'.work'
TOTAL=129.
TMP.mkdir(exist_ok=True)
def table(name):return json.loads((ROOT/'script'/(name+'.json')).read_text())
def actors():
    lines=table('mix')
    for r in lines:
        r['role']=r['id'][0].upper()
        r['input']=OUT/'voices'/(r['id']+'.wav')
    return lines
def selected(r):
    v,sr=pcm(r['input'])
    assert sr==24000 and v.ndim==1 and np.max(abs(v))>.0004,r['id']
    performed=r['id'].isupper()
    x=vocal(v,sr,r['rate'],r['role'],r['db'],.0 if r['role']=='K' else .52)
    if not performed: x=fades(x,.026,.052)
    if r['id'] in ('K6','S5','K5','S4','S3','K7','S6'):
        x=.76*x+.24*np.tanh(x*2.2)*.62
    if r.get('grain',0):x=grit(x,r['grain'])
    return x
def spatial(m,r,at,x):
    m.put(at,x,p=r['pan'],reflections=(r['send'],r['tail']),seed=65 if r['role']=='K' else 67)
    if r['tail']>1.45:
        m.put(at+.196,filter_(x,209,2860)*.073,p=-r['pan']*2.7,reflections=(-7,1.48),seed=108)
def dialogue(stem='cast',role=None,workprint=False,include_efforts=True):
    rows=[r for r in actors() if (role is None or r['role']==role) and (include_efforts or r['id'].isupper())]
    m=Stage(TOTAL if not workprint else 100)
    t=0.32
    for r in rows:
        x=selected(r)
        at=t if workprint else r['at']
        spatial(m,r,at,x)
        if workprint:print(r['id'],f'{t:.3f}',end=' ')
        t+=len(x)/SR+.18
    if workprint:
        m.arr=m.arr[:N(t+.3)]
        print()
    m.save(TMP/(stem+'.wav'))
if __name__=='__main__':
    dialogue()
    dialogue('survey',workprint=True,include_efforts=False)
