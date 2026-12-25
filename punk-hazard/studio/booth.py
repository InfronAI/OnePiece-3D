"""Create the short casting comparison, the timing sheet and music/effects print."""
from lines import *
from master import sumprint, loudness, limit
import csv
from listening import mark
TITLES=[
 '像叫住一位老同事，船字后留半拍，话还没问完。',
 '听到船便打断对方，最后一个字立刻收住。',
 '轻轻吐一口气。开头像在开玩笑，后半句收起笑意。',
 '让他把话说完。压低声音，尾音不拖。',
 '停顿以后才作决定。海軍两个字要让对方听清。',
 '右手被冻住，话从牙缝里挤出来。重音落在脚下。',
 '退到码头边，视线落到铁链上。仍然从容。',
 '抬头向上出拳。火山两字跟着拳头冲出去。',
 '先说冰，手按入水面后再说出下半句。',
 '气息已经不稳。两半招式之间留出冰翼展开的时间。',
 '隔岸回击。犬噛向前压，紅蓮短促落下。',
 '近到不用喊也能听见。说烧到腿时再给他一次机会。',
 '先吸气再顶回去，只剩最后一口气。',
 '停住拳头。压低声音，像给熟人一个交代。',
 '靠着柱子，喘息后问得很轻。最后一个字让气息散掉。',
 '前半句还在解释。停顿，后半句把话说死。',
 '两人之间隔着海风。喊名字，等一拍，再说船要走了。',
 '先回应他。后半句松下来，转身已经要走。']
def sheet():
    cues={k:(a,b) for a,b,k,*_ in table('captions') if k}
    rows={r['id']:r for r in actors()}
    lines=table('dialogue')
    file=ROOT/'script'/'Recording.csv'
    with file.open('w',encoding='utf-8-sig',newline='') as f:
        tab=csv.writer(f)
        tab.writerow(('编号','角色','日语','中文','入点','出点','可用秒数','表演提示'))
        for (k,jp,zh),direction in zip(lines,TITLES,strict=True):
            a,b=cues[k]
            who='青雉' if k[0]=='K' else '赤犬'
            tab.writerow((k,who,jp,zh,mark(a).replace(',','.'),mark(b).replace(',','.'),f'{b-a:.2f}',direction))
    print(file.name,len(rows),'clip edits,',len(lines),'lines',flush=True)
def comparison():
    dest=OUT/'samples'/'Ninth-AB.mp3'
    ff=['ffmpeg','-v','error','-y','-nostdin']
    for f in (OUT/'samples/FirstCast.mp3',OUT/'Whistle.mp3'):
        ff+=['-ss','54.6','-t','11.1','-i',str(f)]
    fade='afade=d=0.1,afade=t=out:st=10.7:d=0.4'
    graph=f'[0:a]{fade},apad=pad_dur=0.6[a];[1:a]{fade}[b];[a][b]concat=n=2:v=0:a=1[ear]'
    sp.run(ff+['-filter_complex',graph,'-map','[ear]','-codec:a','libmp3lame','-b:a','256k',
               '-metadata','title=第九夜 · 前后对照','-metadata','album=第十日的汽笛 · 试配',str(dest)],check=True)
    print(dest.name,loudness(dest),flush=True)
def music_effects():
    # Same automation as the final mix but with both voices and all exertions removed.
    f=TMP/'MusicEffects.wav'
    y=sumprint(solo={'score','action','tide'})
    wavfile.write(f,SR,y)
    pre=loudness(f)
    x=limit(y,-18.8-pre['LUFS'],-2.4)
    wavfile.write(f,SR,x)
    d=OUT/'stems'/'MusicEffects.flac'
    encode(f,d,['-metadata','title=第十日的汽笛 · 配乐与拟音'])
    print(d.name,loudness(d),flush=True)
def readings():
    """Match perceived loudness of the two readings in isolation before joining them."""
    from readings import SELECTION,programme
    import tempfile
    def samples(path):
        src=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),
                             '-ar',str(SR),'-ac','2','-f','f32le','pipe:1'])
        return np.frombuffer(src,'<f4').reshape(-1,2)
    old=samples(OUT/'samples'/'FirstLines.flac')
    assert len(old)==sum((b-a)*48 for _,a,b,_ in SELECTION)
    latest={'K':samples(OUT/'stems'/'Kuzan.flac'),'S':samples(OUT/'stems'/'Sakazuki.flac')}
    words={k:(jp,zh) for k,jp,zh in table('dialogue')}
    slots,total=programme()
    reel=np.zeros((N(total),2),dtype='f')
    subs=[]
    off=0
    with tempfile.TemporaryDirectory(dir=TMP) as work:
        src=Path(work)/'matched.wav'
        def level(y):
            wavfile.write(src,SR,y)
            return loudness(src)
        for i,(k,a,b,_) in enumerate(SELECTION):
            length=(b-a)*48
            pair=[fades(y,.022,.093) for y in (old[off:off+length],latest[k[0]][a*48:b*48])]
            off+=length
            levels=list(map(level,pair))
            target=min(-17.5,*[r['LUFS']-r['dBTP']-2.45 for r in levels])
            for take,y in enumerate(pair):
                n=2*i+take
                key,version,start,stop=slots[n]
                assert key==k and take==version and N(stop)-N(start)==length
                z=y*float(gain(target-levels[take]['LUFS']))
                reel[N(start):N(stop)]=z
                role='青雉' if k[0]=='K' else '赤犬'
                label='新版' if take else '初版'
                jp,zh=words[k]
                subs.append(f'{n+1}\n{mark(start)} --> {mark(stop)}\n【{role} · {label}】{zh}\n{jp}\n')
        out=OUT/'samples'/'Six-AB.mp3'
        wavfile.write(src,SR,reel)
        encode(src,out,['-metadata','title=第十日的汽笛 · 重配的六句','-metadata','album=初版与新版对照'])
        out.with_suffix('.srt').write_text('\n'.join(subs),encoding='utf-8')
        print(out.name,loudness(out),flush=True)
        result=samples(out)
        assert result.shape==reel.shape
        scores=[level(result[N(a):N(b)]) for k,v,a,b in slots]
        for i,(k,*_) in enumerate(SELECTION):
            first,last=[v['LUFS'] for v in scores[2*i:2*i+2]]
            print(k,first,last,'LUFS',flush=True)
            assert abs(first-last)<=.35 and max(v['dBTP'] for v in scores)<-.97
if __name__=='__main__':
    sheet()
    comparison()
    music_effects()
    readings()
