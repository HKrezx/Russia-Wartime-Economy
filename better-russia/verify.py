"""Verify the sealed inventory and rederive all seven printed tables, offline."""
import hashlib,sys,json,math,io
from pathlib import Path
from zipfile import ZipFile
ROOT=Path(__file__).resolve().parent
def check(ok,what):
    if not ok:raise ValueError(what)
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def compare(a,b):
    if isinstance(a,dict):
        check(isinstance(b,dict) and set(a)==set(b),'dictionary mismatch')
        for k in a:compare(a[k],b[k])
    elif isinstance(a,list):
        check(isinstance(b,list) and len(a)==len(b),'list mismatch')
        for x,y in zip(a,b):compare(x,y)
    elif isinstance(a,(int,float)):check(abs(a-b)<1e-8,'numeric mismatch')
    else:check(a==b,'label mismatch')
def main():
    files={}
    for s in (ROOT/'SHA256SUMS').read_text(encoding='ascii').splitlines():
        h,f=s.split('  ',1)
        check(f not in files and not Path(f).is_absolute() and '..' not in Path(f).parts,'file map')
        files[f]=h
    got=set()
    for path in ROOT.rglob('*'):
        check(not path.is_symlink(),'symlink')
        if path.is_file():got.add(path.relative_to(ROOT).as_posix())
    check(got==set(files)|{'SHA256SUMS'},'unexpected or absent file')
    for f,h in files.items():check(digest(ROOT/f)==h,f)
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(ROOT/'code'))
    import tables
    z=json.loads((ROOT/'results/statistics.json').read_bytes())
    import figure
    check((ROOT/'results/gaps.svg').read_bytes()==figure.render(z).encode('utf-8'),'Table 6 chart')
    pieces,res=tables.compute(z)
    check(len(pieces)==7,'seven tables required')
    with ZipFile(ROOT/'paper/Better_Russia_v0.2_LaTeX.zip') as archive:
        check(archive.testzip() is None and len(archive.namelist())==12,'source archive')
        for k,rows in pieces.items():check(archive.read(k+'.tex')==rows.encode(),k+' table')
        manuscript=archive.read('main.tex').decode()
        check(manuscript.count('\\tabletitle{')==7 and manuscript.count('\\graph{')==3,'exhibit count')
    for m in tables.M:
        r=z['ratios']['CPI'][m]
        check(abs(res[m,12][0]*48-100*math.log(r[-1]/r[0]))<1e-8,'log identity')
    check(min(z['starts'][5][1])>1 and sum(v>1 for v in z['starts'][0][1])==2,'main signs')
    check(sum(len(t.splitlines()) for t in pieces.values())==32,'row count')
    print('Better Russia 0.2 | PASS | 7 tables, 32 rows from derived statistics | no model refit')
if __name__=='__main__':main()
