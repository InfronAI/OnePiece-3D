"""Offline stereo guide, 48 kHz. Reuse the approved opening and time the new lines by ear."""
from pathlib import Path
import wave, subprocess as sp, numpy as np
from scripts.sound import Score, SR
here=Path(__file__).resolve().parent
sc=Score(30)
t=sc.time(30);P=sc.play;N=sc.noise;T=sc.time
rng=np.random.default_rng(207)
def lin(t,*pt):
 x,y=zip(*pt);return np.interp(t,x,y)
def S(phase):return np.sin(2*np.pi*phase)
def wav(f,channels):
 return np.frombuffer(sp.check_output(['ffmpeg','-nostdin','-loglevel','error','-i',str(f),'-vn','-ar',str(SR),'-ac',str(channels),'-f','f32le','-']),np.float32)
def voice(ref,at,dur,pan=0,pitch=1.):
 x=wav(here/'voice'/('L0'+ref+'.aiff'),1)
 ix=np.flatnonzero(abs(x)>.002)
 x=x[max(0,ix[0]-650):ix[-1]+720]
 target=round(dur*SR)
 def stretch(speed):
  flt='highpass=f=70,asetrate='+str(round(SR*pitch))+',aresample=48000,atempo=%.6f,lowpass=f=11200,equalizer=f=2900:t=q:w=1:g=1.3'%speed
  return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-ar','48000','-ac','1','-f','f32le','-i','-','-af',flt,'-f','f32le','-'],input=x.tobytes()),np.float32)
 k=len(x)/target/pitch
 y=stretch(k)
 if abs(len(y)-target)>600:y=stretch(k*len(y)/target)
 y=y[:target].copy()
 y*=np.minimum(np.linspace(0,1,len(y))*400,1)*np.minimum(np.linspace(1,0,len(y))*59,1)
 y=.82*np.tanh(y*(.228/np.std(y)))
 P(at,y,pan)
 for delay,gain,s in [(.057,.059,-.38),(.096,.045,.59),(.183,.027,-.72),(.229,.013,.76)]:
  P(at+delay,y*gain,s)
 print('read',ref,round(at,3),round(at+len(y)/SR,3))
def cloth(at,d,vol,pan,f=6350):
 x=T(d)
 P(at,vol*(.58*N(x,f)+.48*N(x,1350)+.34*N(x,390))*np.sin(np.pi*x/d)**1.4*(.7+.43*N(x,46)),pan)
def sea(at,d,vol,pan):
 x=T(d)
 P(at,vol*(.44*N(x,149)+.83*N(x,540)+.43*N(x,3100)+.27*N(x,11000))*np.sin(np.pi*x/d)**1.36*(.67+.17*N(x,40)+.18*S(1.25*x)),pan,True)
def bell(at,freq,dt,vol,pos):
 x=T(dt)
 P(at,vol*(1-np.exp(-320*x))*np.exp(-6*x/dt)*(.7*S(x*freq)+.33*S(1.85*freq*x)+.28*S(3.49*freq*x)),pos)
def droplet(at,p,vol,fr):
 x=T(.2)
 P(at,vol*(S(fr*x*(1+5*x))+.53*N(x,7800)*np.exp(-87*x))*np.exp(-81*x)*215*x,p)
sc.wind()
for k in range(16):
 sea(10+k*1.18,.98+1.98*rng.uniform(),rng.uniform(.028,.073),(-1)**k*.58)
# Hull restarts. The broad propeller wash narrows as the ship turns away.
phase=np.cumsum(lin(t,(0,22),(18.88,24),(19.91,33),(21.1,46),(25,39),(30,30)))/SR
load=lin(t,(0,0),(12,.021),(15,.01),(19,.032),(20.64,.077),(24,.046),(27,.023),(30,.014))
P(0,load*(S(phase)+.48*S(phase*2)+.33*S(phase*3.002)+.22*N(t,160)),lin(t,(0,.5),(20,.51),(25,.29),(30,0)),True)
sc.bed*=lin(t,(0,0),(11.78,0),(12.48,.69),(14.31,.45),(14.83,.19),(15.5,.17),(15.98,.96),(17.5,.77),(19.2,.54),(20.7,.88),(21.16,.58),(24.5,.43),(29.9,.39))[:,None]
cloth(12.61,.29,.045,-.13,2200);cloth(13.12,.415,.052,.03,2500)
# Silence before the small finger straightens. Breath and the brim being caught.
cloth(14.25,.28,.031,-.18,4200)
cloth(14.84,.57,.029,.23,3900)
cloth(15.53,.5,.058,.14,2600)
for at,v in [(15.75,.096),(15.93,.057),(16.25,.051),(16.346,.04),(16.76,.051),(17.661,.043),(18.29,.079),(18.72,.04),(19.62,.061)]:
 cloth(at,.149,v,-.08)
cloth(17.84,.261,.045,.18,4600)
droplet(17.54,.13,.074,1110)
# The low answer to the salute and the rain of ice chips.
bell(19.815,328,.24,.042,.57)
for k in range(28):
 x=float(rng.random())
 at=20.06+.62*x
 bell(at,rng.uniform(840,3340),rng.uniform(.18,.55),rng.uniform(.016,.054),x*1.2-.75)
 cloth(at,.076,rng.uniform(.029,.055),x*1.2-.75)
for k in range(42):
 droplet(20.42+rng.uniform(0,.69),rng.uniform(-.82,.35),rng.uniform(.012,.042),rng.uniform(600,2300))
sea(20.29,1.46,.114,-.36)
sea(20.51,1.9,.063,.57)
sea(21.77,2.42,.04,.1)
for a,d,vol,p in [(24.42,.29,.034,-.46),(24.6,.49,.043,-.21),(25.49,.29,.031,-.35),(27.48,.22,.029,.45),(27.88,.6,.034,-.41),(28.49,.18,.045,-.31)]:cloth(a,d,vol,p)
bell(23.65,136,3.42,.027,-.41)
bell(24.08,204,2,.019,-.42)
voice('2-0',12.67,1.73,.065,.955)
voice('3-0',20.985,1.489,.076,.955)
voice('3-1',22.56,1.875,.076,.955)
voice('4-0',24.53,.65,-.126,1.022)
voice('4-1',25.43,1.939,-.126,1.022)
voice('5-0',27.485,2.368,.078,.955)
guide=wav(here.parent/'short10_v01/preview.mp4',2).reshape(-1,2)
op=wav(here.parent/'d01_ab_v01/compare/mix.mp4',2).reshape(-1,2)
K=round(4.87*SR)
guide=guide.copy()
guide[:K]=op[:K]
out=np.tanh(1.28*(sc.fx+sc.bed))*.93
out[:len(guide)]+=guide
out*=np.clip((30-t)*10,0,1)[:,None]
print('stereo peak',out.max(),out.min(),'sample count',len(out))
assert len(out)==1440000
with wave.open(str(here/'voice/harbor30.wav'),'wb')as f:
 f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR)
 f.writeframes(np.rint(np.clip(out,-.998,.998)*32767).astype('<i2').tobytes())
