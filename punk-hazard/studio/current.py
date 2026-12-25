"""Cross-current. Two original short orchestral cues. Play at 34.900 and 69.700.
The export contains 1s of tail after each section. Times are in seconds."""
import sys
from desk import *
from lines import TMP,OUT
from overture import midi,harm,meter
from acoustic import perform,room,acquire
LENGTH=42
def compose():
    notes=[]
    rng=rand(2124)
    def add(part,t,d,key,v):
        if key<0 or d<.042:return
        t+=rng.uniform(-.0066,.0066)
        assert 0<=t<t+d<LENGTH
        notes.append((round(t,6),part,round(d,6),int(key),int(np.clip(v+rng.uniform(-2,2),10,118))))
    def noteset(i,t,ds,ks,v):
        for j,(d,k) in enumerate(zip(ds,ks,strict=True)):
            add(i,t,d*.947,k,v-((3*j)%7))
            t+=d
    # The phrase the horns began on the quay. Answer in close, open fifths.
    noteset(1,.061,[.46,.52,.72],[59,62,55],65)
    noteset(3,.086,[1.87,1.9,1.89],[59,57,55],54)
    for i,h in enumerate(('g','es','e','a')):
        t=.052+i*2
        chord=harm[h]
        for ch,d,k,vol in [(0,1.797,chord[2],58),(5,1.437,chord[0],71),(15,1.57,chord[7],49)]:
            add(ch,t,d,k,vol)
        for j in [0,1,3,6]:
            add(12,t+.25*j,.177,chord[[4,6,4,3][j%4]],67-7*(j%2))
        if i in (0,1,3):add(8,t,.35,45,70+i*3)
        if i in (0,3):add(7,t,.19,43,73)
    noteset(14,2.343,[.47,.73,.45,.72,.51,.75],[67,64,62,64,59,64],62)
    for j in range(8):
        add(0,4.065+j*.25,.18,[40,47,52,56][j%4],54+5*j)
        add(9,5.033+.117*j,.094,38,35+j*6)
    noteset(6,6.106,[.76,1.54],[45,52],76)
    noteset(2,6.124,[1.48,1.79],[72,71],69)
    # Follow the six steps then listen twice: the last two notes travel backwards.
    noteset(11,8.041,[1.62,1.42,1.119],[64,60,59],49)
    for j,(k,at) in enumerate(zip([40,45,52,57,52,45],[9.49,9.919,10.316,10.689,11.07,11.467])):
        add(12,at,.216,k,56-j)
        add(4,at+.046,.45,k+12,48-3*j)
    add(0,11.994,.59,40,46)
    # The real clue is behind him, at 12.918. Give it the whole space.
    for i,n in enumerate([71,69,64,62,59,55]):
        add(4,14.012+i*.264,1.01,n,34+i*4)
    for ch,k in [(3,47),(3,55),(0,43),(2,62),(5,31)]:
        add(ch,14.88,2.85,k,46+ch)
    # Crossing the basalt. Each bar shorter, each phrase dropped one octave lower.
    for j,(at,h) in enumerate([(19.1,'f'),(21.213,'d'),(23.086,'b'),(24.495,'es')]):
        chord=harm[h]
        d=[2.113,1.873,1.409,1.48][j]
        t=d/8
        for k in range(8):
            if (j,k) in [(0,1),(0,5),(1,7),(3,6),(3,7)]:continue
            degree=[2,5,4,3,2,4,5,4][k]
            accent=int(k in (0,3,6))
            add(0,at+k*t,t*.78,chord[degree],58+j*4+12*accent)
            if j>0:add(2,at+k*t,t*.74,chord[degree]+12,35+5*j+11*accent)
            if accent:
                add(8,at+k*t,.175,chord[2],54+8*j)
                add(12,at+k*t+.018,.187,chord[3]+12,62+4*j)
        add(5,at,d-.152,chord[0],67+8*j)
        add(1,at+.018,d*.72,chord[4],53+9*j)
        add(3,at+.011,d*.8,chord[6],64)
    for ch,v,k in [(0,78,45),(1,89,60),(1,87,52),(5,83,33),(2,72,69),(6,76,45),(7,87,42),(8,94,45),(9,70,49)]:
        add(ch,25.986,1.43 if ch<7 else .21,k,v)
    noteset(2,27.399,[.52,.43,.96],[71,72,76],69)
    noteset(3,27.442,[1.4,1.45],[60,59],63)
    noteset(11,29.87,[1.37,.44,.23],[69,71,76],47)
    for j,k in enumerate([52,59,64,67,71,76]):
        add(4,30.991+.195*j,.589,k,51+1.8*j)
    # The blade snaps. The only pitched sound is the splinter of glass.
    for i,(at,h) in enumerate([(34.819,'e'),(35.55,'es'),(37.445,'a')]):
        chord=harm[h]
        dur=[.57,1.651,1.85][i]
        for ch,idx in [(0,2),(6,2),(1,4),(2,7),(5,0),(3,6),(8,2)]:
            add(ch,at,dur if ch!=8 else .272,chord[idx],70+9*i-2*ch)
        add(7,at,.239,44,91)
        if i>0:add(9,at,.394,57,63+3*i)
    noteset(2,37.473,[.693,.392,.277,.46,.56,.724],[84,81,76,72,71,69],73)
    return sorted(notes)

def generate(play=False,fetch=False):
    notes=compose()
    print('Cross-current',len(notes),'notes')
    midi(notes,OUT/'Crosscurrent.mid',[(0,500000)],[(0,'Empty sleeves'),(9.5,'Tracks'),(19,'Footing'),(29.5,'Reflection')],LENGTH,'CROSS-CURRENT / The Tenth Day')
    if not play:return
    if fetch:acquire()
    perform(notes,LENGTH,'new-ensemble')
    x,_=pcm(TMP/'new-ensemble.wav')
    x=band_eq(room(x),275,.802,-1.189)
    x=band_eq(x,2610,1.07,-1.231)
    for a,b in [(0,19),(19,42)]:
        y=x[N(a):N(b)]
        y[:]=fades(y,.061,.86)
    meter(x)
    assert np.max(abs(x))<1
    wavfile.write(TMP/'Crosscurrent.wav',SR,x.astype('f'))
    encode(TMP/'Crosscurrent.wav',OUT/'stems/Crosscurrent.flac',['-metadata','title=侧流 · 配乐分轨'])
if __name__=='__main__':generate('--perform' in sys.argv or '--fetch' in sys.argv,'--fetch' in sys.argv)
