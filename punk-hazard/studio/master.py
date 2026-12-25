"""Render an offline stereo master. Preserve the designed silences and use linked true-peak protection."""
import re,json,sys,tempfile
from scipy.ndimage import maximum_filter1d,uniform_filter1d
from desk import *
from lines import TOTAL,TMP,OUT,actors

def loudness(path):
    r=sp.run(['ffmpeg','-v','info','-nostdin','-hide_banner','-i',str(path),
         '-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True,text=True)
    tail=r.stderr.rsplit('Summary:',1)[1]
    return {k:float(re.search(q+r'\s*(-?[\d\.]+)',tail)[1])
            for k,q in [('LUFS','I:'),('LRA','LRA:'),('dBTP','Peak:')]}
def stage(name,folder=TMP):
    sr,y=wavfile.read(folder/(name+'.wav'),mmap=True)
    assert sr==SR and y.shape==(N(TOTAL),2), name
    return y

# Keep the stomp before the freeze and the drop after the dialogue.
def faders(score):
    d=np.arange(0.,TOTAL+.011,.01)
    side=np.zeros(len(d))
    for row in actors():
        if not row['id'].isupper(): continue
        sr,z=pcm_fast(row['input'])
        a=row['at']
        b=a+len(z)/(sr*row['rate'])
        atten=1.0 if row['tail']>1.15 else .62
        side=np.maximum(side,atten*smooth((d-(a-.085))/.184)*smooth(((b+.235)-d)/.301))
    act=curve(d,(0,.2),(20.9,.2),(22,-.25),(25,-.25),(27,-1.24),(28,-.23),(32,-.16),(36,.41),
       (41,-.48),(46.7,-.78),(52,.22),(59,-.2),(63.35,-1.32),(69.51,-.22),(71.86,.21),
       (77,.77),(82,-.36),(85,.28),(90,.05),(97,.74),(112,.66),(120,.29),(129,.19))
    air=curve(d,(0,.3),(14.2,-.3),(19.7,-1.71),(22,.46),(32,-.86),(36,.57),(53.45,-.47),
       (69.6,-.37),(79.8,-2.1),(88,-.94),(103.9,.39),(111.6,.25),(119.,0),(129,0.))
    y={'cast':np.zeros_like(side),'action':act-side*3.05,'tide':air-1.33*side}
    if score:y['score']=-3.75*side
    return d,y

def pcm_fast(p):
    return wavfile.read(p,mmap=True)

def sumprint(score=True,solo=None,folder=TMP):
    d,f=faders(score)
    n=N(TOTAL)
    y=np.zeros((n,2),dtype='f')
    for file,bus in f.items():
        if solo and file not in solo:continue
        x=stage(file,folder)
        for i in range(0,n,SR*3):
            z=x[i:i+SR*3]
            t=(np.arange(len(z))+i)/SR
            y[i:i+len(z)]+=z*gain(np.interp(t,d,bus)).astype('f')[:,None]
    # Narrow 2:1 bus compressor for coinciding low-frequency effects.
    y=filter_(y,24,order=2)
    peaks=np.max(np.abs(y),axis=1)
    block=SR//200
    short=np.sqrt(np.maximum(0.,uniform_filter1d((peaks.reshape(-1,block)**2).mean(axis=1),11)))
    reduction=np.maximum(0.,db(short)+14.7)*.485
    reduction=uniform_filter1d(maximum_filter1d(reduction,14),20)
    y*=np.repeat(gain(-reduction).astype('f'),block)[:,None]
    assert np.isfinite(y).all()
    return y

def limit(y,boost,max_peak=-1.9):
    z=y*float(gain(boost))
    n=SR//1000
    # Stereo-linked 1ms blocks, 6ms lookahead with a 70ms return.
    pe=np.abs(z).reshape(-1,n*2).max(axis=1)
    need=np.maximum(0,db(pe)-max_peak)
    fast=maximum_filter1d(need,19)
    fast=uniform_filter1d(fast,8)
    slow=uniform_filter1d(maximum_filter1d(need,63,origin=24),44,origin=17)
    env=np.maximum(fast,.91*slow)
    for i in range(0,len(y),SR):
        b=np.arange(i,min(i+SR,len(y)))/n
        begin=int(b[0]);end=int(b[-1])+2
        segment=env[begin:end]
        a=np.interp(b,np.arange(begin,begin+len(segment))+.5,segment)
        z[i:i+SR]*=gain(-a).astype('f')[:,None]
    return z
def mastering(y,dest,label):
    wavfile.write(dest,SR,y)
    src=loudness(dest)
    print(label,'Pre',src,flush=True)
    boost=-16.6-src['LUFS']
    for turn in range(3):
        z=limit(y,boost)
        wavfile.write(dest,SR,z)
        del z
        final=loudness(dest)
        print(label,'Master',final,flush=True)
        if final['dBTP']> -1.38:
            boost+=-1.59-final['dBTP']
            continue
        if abs(-16.6-final['LUFS'])<.27:break
        boost+=-16.6-final['LUFS']
    return final
def print_master(wet=True,publish=True,preview=False):
    label='Whistle' if wet else 'Whistle-FX'
    dest=TMP/(label+'.wav')
    y=sumprint(wet)
    final=mastering(y,dest,label)
    del y
    title='第十日的汽笛 · 日语广播剧' if wet else '第十日的汽笛 · 无配乐版'
    meta=['-map_metadata','-1','-metadata','title='+title,'-metadata','album=庞克哈萨德 · 非官方同人作品',
          '-metadata','comment=Original fan audio drama with designed voices.']
    if publish:
        tgt=OUT if wet else OUT/'samples'
        stats={'mix':final}
        for suffix in (['.mp3','.wav'] if wet else ['.mp3']):
            f=tgt/(label+suffix)
            encode(dest,f,meta)
            stats[suffix]=loudness(f)
            print(f.name,stats[suffix],flush=True)
        (TMP/(label+'-levels.json')).write_text(json.dumps(stats,indent=2)+'\n')
    if preview:
        encode(dest,TMP/(label+'-test.mp3'),meta)
    return dest
if __name__=='__main__':
    print_master('--no-score' not in sys.argv,'--check' not in sys.argv,'--check' in sys.argv)
