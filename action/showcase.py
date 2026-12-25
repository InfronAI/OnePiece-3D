"""An offline viewing bundle with independent links to the book and film."""
from pathlib import Path
from html.parser import HTMLParser
from zipfile import ZipFile, ZIP_STORED, ZIP_DEFLATED
import hashlib
R=Path(__file__).resolve().parents[1]
D=R/'release'
ENTRY='观看.html'
files={ENTRY:R/ENTRY}
class Page(HTMLParser):
    def handle_starttag(self,tag,attrs):
        for key,val in attrs:
            if key in ('src','href'):
                path=val.split('#')[0]
                assert not path.startswith('/') and '..' not in path and '://' not in path
                assert (R/path).is_file(),path
                files[path]=R/path
def checksum(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    Page().feed((R/ENTRY).read_text())
    for lang in ('zh','ja','both'):
        for name,target in [('Voices','Cast'),('Cut','Cut')]:
            files[f'out/HalfStep_{name}.{lang}.srt']=R/f'manga/dialogue/HalfStep_{target}.{lang}.srt'
    for file in ['Strait.zh.srt','Strait.ja.srt','Strait_Action.zh.srt','Strait_Action.ja.srt']:
        files['out/'+file]=R/'out'/file
    D.mkdir(exist_ok=True)
    result=D/'Watch.zip'
    temp=D/'Watch.building'
    prefix='Watch/'
    sums={}
    with ZipFile(temp,'w',allowZip64=True) as z:
        for name,p in sorted(files.items()):
            assert p.is_file() and not p.is_symlink(),p
            sums[name]=checksum(p)
            z.write(p,prefix+name,compress_type=ZIP_DEFLATED if p.suffix in {'.html','.srt','.csv'} else ZIP_STORED)
        z.writestr(prefix+'SHA256SUMS',''.join(f'{d}  {p}\n'for p,d in sums.items()))
    with ZipFile(temp) as z:
        assert len(z.namelist())==len(sums)+1
        for name,key in sums.items():
            with z.open(prefix+name) as h:
                assert hashlib.file_digest(h,'sha256').hexdigest()==key
    temp.replace(result)
    print(len(sums),'files verified,',result.stat().st_size,'bytes')
    (D/'Watch.zip.sha256').write_text(checksum(result)+'  Watch.zip\n')
if __name__=='__main__':main()
