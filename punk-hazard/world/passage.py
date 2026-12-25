"""Original instrumental score for Strait at Dawn. Playback uses a cached stereo print.
Use --perform only to perform an edit to the score, --fetch to cache the CC0 samples."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'studio'))
from desk import *
from lines import TMP
from overture import midi,meter
import acoustic
from master import loudness
WORLD=ROOT/'world'
DURATION=72.
CLOCK=[(0,750000),(6,500000),(21,416667),(36,750000),(40.5,625000),(48,500000),(54,750000)]
MARKS=[(0,'Harbour'),(6,'A stud link'),(10,'The bay'),(18,'Cooling water'),(21,'Eruption'),
       (27.23,'Breach'),(30,'The wild tide'),(33,'Ice shelf'),(36,'The divide'),(40.5,'A moon across the strait'),
       (48,'Fall'),(54,'Back along the chain'),(60,'Silence'),(63,'Dawn')]
def score():
    rng=rand(1723)
    notes=[]
    def hit(ch,t,d,k,v,r=.007):
        if k is None:return
        t=round(t+rng.uniform(-r,r),6)
        v=int(np.clip(round(v+rng.uniform(-2.68,2.64)),1,120))
        assert t>=0 and t+d<DURATION
        notes.append((t,ch,d,k,v))
    def chord(ch,t,d,p,v,delay=.008):
        for j,k in enumerate(p):hit(ch,t+delay*j,d,k,v-2*j)
    def line(ch,t,p,events,v):
        for e in events:
            a,b,key=e[:3]
            hit(ch,t+a*p,b*p,key,v+(e[3] if len(e)==4 else 0))
    def roll(t,span,n,v):
        for i in range(n):
            hit(8,t+span*i/n,.115,45,v*(.482+.519*(i/n)**1.9))
    def low(t,b,d,v):
        hit(5,t,d,b,v)
        hit(0,t+.044,d*.967,b+12,v*.83)
    # D - A - E - F: the sea rises in fifths and then closes by a half step.
    low(.59,38,4.662,44)
    chord(3,1.46,3.88,[50,52,57],38)
    line(4,1.533,.75,[(0,2,50),(.69,2,57),(2.02,2.12,64),(3.5,1.76,65,-6)],45)
    line(14,2.46,.75,[(0,1.15,62),(1.46,1.927,69,-2),(3.51,.79,64,-7)],48)
    hit(10,5.015,.817,62,42)
    # The rattle of the link fills the missing eighth notes.
    for i,row in enumerate([(38,45,50,52,57,62,65,69),(34,41,46,50,53,57,62,65),
                            (31,38,43,46,50,53,58,62),(33,40,45,49,52,57,61,64),
                            (38,45,50,53,57,62,65,69),(29,36,41,45,48,53,57,60),
                            (36,43,48,52,55,60,64,67)]):
        at=6.+i*2.
        v=[40,51,82,71,79,66,61][i]
        hit(5,at,1.82,row[0],v)
        chord(3,at+.03,1.81,row[2:5],v*.77)
        for j,x in enumerate([2,1,3,4,2,3,4,5]):
            if i==0 and j in (1,4,6): continue
            if i==1 and j<3:continue
            if i==6 and j>3:break
            q=at+.25*j
            hit(0,q,.171,row[x],v*(1.05 if j%3==0 else .741))
            if i in (2,3,4) and j%2==1:hit(12,q+.036,.195,row[4],v*.7)
        if i>1:
            hit(7,at,.46,43,v*.742)
            if i<5:hit(7,at+1.52,.24,47,v*.517)
        if i in (2,4):chord(1,at,.83,row[1:3],v*.94)
    line(2,9.915,.5,[(0,1.81,62),(2,2.44,69),(4.5,1.26,76),(6,1.93,77),(8,2.23,74),
        (10.5,1.416,72),(12,3.82,69),(16,1.9,67),(18,2.3,64)],65)
    for i,k in enumerate([38,45,50,57,62,65,69,76]):hit(4,13.565+i*.117,1.12,k,45+i*3)
    hit(9,14.14,.148,49,47)
    roll(19.61,1.34,13,79)
    # Two 3+3 patterns displaced relative to the slower churn below the cloud deck.
    progression=[
       [38,45,50,53,57,64,65,69],[38,45,50,53,57,62,65,69],
       [34,41,46,50,53,57,62,65],[31,38,43,46,50,55,58,62],
       [33,40,45,48,52,57,60,64],[34,41,46,50,53,58,62,65],
       [38,45,50,52,57,62,65,69],[36,43,48,52,55,60,64,67],
       [34,41,46,50,53,58,62,65],[31,38,43,46,50,55,58,62],
       [33,40,45,50,52,58,62,64],[33,40,45,49,52,57,61,64]]
    pulse=5/12
    for i,h in enumerate(progression):
        a=21+i*1.25
        v=[63,96,72,82,81,107,94,78,93,87,92,102][i]
        hit(5,a,1.18,h[0],v*.976)
        if i in (0,1,4,5,6,8,10,11):
            hit(7,a,.425,43,v*.89)
            chord(6,a+.017,.458,h[1:3],v*.778)
        if i in (1,5,9,11):
            hit(8,a,.48,h[2],v*.84)
            hit(9,a,.24,49,v*.69)
        if i>=4:chord(3,a,1.103,h[3:5],v*.74)
        if i in (1,4,5,8,9,11):chord(1,a+.042,.786,h[3:5],v*.71)
        for k,x in enumerate([2,3,1,4,3,1]):
            if i==5 and k==1:continue
            q=a+k*.5*pulse
            hit(0,q,.159,h[x],v*(.91 if k%3==0 else .637))
            if i>1:hit(2,q+.023,.134,h[x]+12,v*.68)
            if i>2 and k in (0,3,5):hit(9,q,.11,38,v*(.64 if k==0 else .48))
        if i in (2,4,7,8,10):
            for k in range(6):hit(4,a+.44+k*.135,.83,h[k+2],54+k*3)
    line(1,21.086,pulse,[(0,1.88,50),(2,1.38,57),(3.63,1.35,64),(5,3.56,65),(9,.74,62),
         (10,1.68,60),(12,1.44,57),(14,.51,60),(15,1.6,65),(17,2.72,62),(21,2.43,67),
         (24,.84,65),(25,1.77,62),(27,2.33,58),(30,1.761,57),(32,3.68,61)],87)
    line(15,23.52,pulse,[(0,2.72,69),(3,1.63,70),(5,.81,72),(6,2.67,76),(9,2.8,77),
         (12,3.72,74),(16,1.68,72),(18,2.63,70),(21,1.63,67),(23,1.96,65),(25,2.18,64),(27,2.76,61)],71)
    roll(34.45,1.45,13,95)
    # The steam is the loudest thing moving here. The orchestra drops out to a single reed.
    low(36.08,38,2.55,82)
    chord(2,36.115,2.42,[69,74,77],70)
    chord(1,36.229,1.4,[50,57],74)
    hit(9,36.044,.19,57,69)
    line(14,38.15,.75,[(0,2.92,69),(3.27,2.64,65),(6.61,1.91,64),(9.12,1.41,62)],49)
    for i,ch in enumerate([[38,45,50,57,64],[34,41,46,53,62],[33,40,45,53,58]]):
        a=40.5+2.5*i
        hit(5,a,2.429,ch[0],49+i*7)
        chord(3,a+.018,2.256,ch[1:4],47+i*5)
        for j in range(4):
            hit(12,a+.625*j,.329,ch[1+j%3],43+i*8)
            if j in (0,3):hit(10,a+.625*j,.58,ch[4],37+i*8)
    line(0,43.12,.625,[(0,2.7,46),(3,1.17,53),(4.5,1.23,52),(6.,1.51,49)],57)
    roll(46.94,.99,8,83)
    # The two halves of the bridge fall at different instants.
    for i,h in enumerate([[38,45,50,53,57,62],[34,41,46,50,53,57],[33,40,45,49,52,57]]):
        a=48.+2*i
        hit(5,a,1.81,h[0],96)
        chord(6,a,.762,h[1:3],91)
        chord(1,a,.91,h[3:5],78)
        for j,x in enumerate([2,1,3,4,2,5,2,3]):
            hit(0,a+j*.25,.172,h[x],88 if j%3==0 else 57)
            hit(2,a+j*.25,.148,h[x]+12,76 if j%3==0 else 59)
        hit(7,a,.481,43,85)
        hit(7,a+1.5,.245,47,67)
    hit(9,49.366,.27,57,98)
    hit(8,51.375,.55,45,92)
    line(2,48,.5,[(0,1.413,74),(1.5,.4,72),(2,1.529,70),(4,3.27,69),(8,1.78,65),(10,1.61,64)],76)
    low(54.12,33,3.652,44)
    for i in range(6):hit(12,54.259+.387*i,.149,57 if i%2 else 52,36+i*6.5)
    chord(3,57.052,2.58,[45,49,52,58],45)
    # Coda. A long violin over cor anglais and the upper notes of the opening D minor.
    for i,h in enumerate([[38,45,50,53,57,62,65],[34,41,46,50,53,57,62],[38,45,50,52,57,62,64]]):
        a=63.+i*3
        low(a,h[0],2.89 if i!=2 else 2.031,72-i*6)
        chord(3,a+.026,2.74 if i!=2 else 2.07,h[2:5],58-i*4)
        for j in range(5):
            hit(4,a+.16+j*.21,1.16,h[2+j],50-i*3+j*2)
        if i<2:chord(1,a+.13,2.36,h[2:4],58-i*6)
    line(11,63.03,.75,[(0,1.72,62),(2,1.36,69),(3.5,2.32,64),(6,1.74,65),(8,2.83,62,-9)],56)
    line(2,63.12,.75,[(0,2.04,69),(2.09,2.18,74),(4.5,2.37,77),(7,1.58,76),(8.64,2.1,74)],57)
    hit(10,69.393,.9,62,45)
    hit(10,69.878,.68,69,38)
    return sorted(notes)
def render_score():
    notes=score()
    midi(notes,WORLD/'Dawn.mid',CLOCK,MARKS,DURATION,'DAWN / A New Strait')
    acoustic.perform(notes,DURATION,'dawn-band')
    y,_=pcm(TMP/'dawn-band.wav')
    y=acoustic.room(y)
    y=band_eq(y,256,.88,-.84)
    y=band_eq(y,2360,.85,-.84)
    y=band_eq(y,5760,1.,-.79)
    dest=TMP/'dawn-score.wav'
    wavfile.write(dest,SR,fades(y,.33,.91))
    encode(dest,WORLD/'Dawn.flac',['-metadata','title=海峡初生 · 配乐分轨'])
    print('Dawn.flac',len(notes),'notes',loudness(WORLD/'Dawn.flac'),flush=True)
if __name__=='__main__':
    if '--fetch' in sys.argv:acoustic.acquire()
    if '--perform' in sys.argv:render_score()
    else:midi(score(),WORLD/'Dawn.mid',CLOCK,MARKS,DURATION,'DAWN / A New Strait')
