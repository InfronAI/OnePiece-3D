"""Publish the edit stems, dialogue-only audition and the short score suite."""
from lines import TMP,OUT,dialogue,TOTAL
from desk import *
from master import loudness

LABEL='第十日的汽笛'
def verify_lossless(path,src,stem):
    x,sr=pcm(src)
    assert sr==SR and x.shape==(N(TOTAL),2) and np.max(abs(x))<1,stem
    p=sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-f','f32le','-'])
    q=np.frombuffer(p,'<f4').reshape(-1,2)
    assert q.shape==x.shape and np.max(np.abs(x-q))<2.e-7,stem
    print(path.name,len(q),'sample pairs verified',flush=True)
def publish():
    for a in ['Kuzan','Sakazuki']:dialogue(a,a[0])
    for a in ['cast','action','tide','score','Kuzan','Sakazuki']:
        dest=OUT/'stems'/(a+'.flac')
        src=TMP/(a+'.wav')
        encode(src,dest,['-metadata','title='+LABEL+' · '+a,'-metadata','album='+LABEL+' · 分轨'])
        verify_lossless(dest,src,a)
    def track(who):return wavfile.read(TMP/(who+'.wav'),mmap=True)[1]
    assert np.max(abs(track('Kuzan')+track('Sakazuki')-track('cast')))<2e-7
    x=track('score')
    edit=np.concatenate([x[N(14.02):N(83.15)],x[N(103.45):]])
    suite=TMP/'Undertow.wav'
    wavfile.write(suite,SR,fades(edit,.17,.24))
    for src,mp3,dbv,title in [(suite,OUT/'Undertow.mp3',9.76,'回流 · 原创配乐'),
                             (TMP/'survey.wav',OUT/'samples'/'Casting.mp3',3.6,'日语选角　对白连听')]:
        encode(src,mp3,['-af','volume='+str(dbv)+'dB','-metadata','title='+title,'-metadata','album='+LABEL+' · 非官方同人作品'])
        level=loudness(mp3)
        print(mp3.name,level,flush=True)
        assert -19<=level['LUFS']<-15 and level['dBTP']<-.97
if __name__=='__main__':publish()
