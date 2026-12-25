"""Export UTF-8 tab-separated region labels for direct import into audio editors."""
from balloons import BASE
import json,csv
D=BASE/'dialogue'
def export():
    for src,prefix in [('cast','HalfStep_Cast'),('book','HalfStep_JP')]:
        book=json.loads((D/f'{src}.json').read_text(encoding='utf-8'))
        pages,words=book['pages'],book['words']
        p=[(x['a'],x['b'],f"{x['no']:02d}　{x['day']}　{x['title']}") for x in pages]
        w=[(x['start'],x['end'],f"{k}　{x['who']}　{x['zh']}　{x['ja']}") for k,x in sorted(words.items(),key=lambda i:i[1]['start'])]
        for track,rows in [('pages',p),('lines',w)]:
            file=D/f'{prefix}.{track}.txt'
            file.write_text(''.join(f'{a:.6f}\t{b:.6f}\t{s}\n' for a,b,s in rows),encoding='utf-8')
            with file.open(encoding='utf-8') as f:
                for (a,b,c),(x,y,s) in zip(rows,csv.reader(f,delimiter='\t'),strict=True):
                    assert (a,b,c)==(float(x),float(y),s)
if __name__=='__main__': export()
