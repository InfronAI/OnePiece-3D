"""Print an audio drama, an alternate score with just the eight source calls,
and two short listening cuts. No motion picture is produced or read here.
"""
from voices import playback, splice, print_mix, CUTS, CUES
from after import CACHE, OUT, HERE, LENGTH, CUT, DUR, tail, play
from beat import detail
from desk import *
from master import loudness
import json,sys

def tracks():
    takes,live,fx,score=playback()
    fx+=detail()
    musicTail=play('--fetch' in sys.argv)
    soundTail=tail()
    theatre=musicTail+soundTail
    print_mix(theatre,'HalfStep_After','半步 · 第二声',note='An independent score and sound design.')
    def extend(arr,tag=None,lev=0):
        z=np.zeros((N(LENGTH),2),'f')
        z[:len(arr)]=arr
        if tag is not None:z[N(CUT):]+=tag*float(gain(lev))
        return z
    return (extend(takes),extend(live),extend(fx,soundTail,3.76),extend(score,musicTail,3.91))

def render():
    va,calls,fx,mus=tracks()
    assert all(len(v)==N(LENGTH) for v in (va,calls,fx,mus))
    y=fx+mus+calls
    print_mix(splice(y,[CUTS[-1]]),'HalfStep_Ninth','半步 · 冰雉与红莲')
    print_mix(splice(y,CUTS),'HalfStep_Action','半步 · 八招')
    print_mix(y,'HalfStep_Field','半步 · 现场版',False,note='Original score and foley with eight reference calls, no synthetic lines.')
    print_mix(va+y,'HalfStep_JP','半步 · 全剧',True,note='Fan audio drama. Eight reference attack calls and twenty synthetic spoken lines. No actor endorsement.')
    print_mix(splice(va+y,[(90.94,119.64),(208.45,235.9)],.41),'HalfStep_Watch','半步 · 两次换班',False,note='Synthetic dialogue and an original epilogue.')
    # Export pre-master tracks for level rides, all aligned at sample 0. Sum at unity.
    # Keep pan, tails and room, no soloed copies of individual source lines.
    for name,stem in [('dialogue',va+calls),('effects',fx),('music',mus)]:
        out=HERE/'dialogue'/'stems'/(name+'.flac')
        v=stem.astype('f')
        assert abs(v).max()<1,(name,float(abs(v).max()))
        temp=CACHE/(name+'-bus.wav')
        wavfile.write(temp,SR,v)
        encode(temp,out,['-map_metadata','-1','-metadata','title=半步 · '+name])
        print(name,float(db(abs(v).max())),flush=True)
    report={f.name:loudness(f) for f in sorted(OUT.glob('HalfStep_*')) if f.suffix in ['.mp3','.flac'] and f.stem not in ('HalfStep_Album','HalfStep_Voices')}
    (HERE/'dialogue'/'levels.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':render()
