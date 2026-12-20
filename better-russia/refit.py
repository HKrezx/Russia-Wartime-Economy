"""BR-013 independent reconstruction. Python 3 standard library + base R; no network."""
from pathlib import Path
from datetime import date
import calendar,csv,hashlib,io,json,math,os,platform,subprocess,sys,tempfile
if not __debug__: raise RuntimeError('Assertions must be enabled')
initial=Path.cwd()
os.umask(0o077)
ROOT=Path('../..')
CPI_YEARS=(*range(2010,2017),2021)
GDP_YEARS=(*range(2005,2017),2021)
METHODS=['mean4','median4','ridge','huber']
CPI={y:'slices/cpi/'+str(y)+'.csv' for y in CPI_YEARS}
GDP={'GDP':'latest/GDP_Russia_1999_2021.csv','GDP_2021':'reference_2021/GDP_Russia_1999_2021.csv'}
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(f):return sha(Path(f).read_bytes())
def read(f):
    with open(ROOT/f,encoding='utf-8',newline='') as h:return list(csv.DictReader(h))
def period(s,y,j):
    y1,k=divmod(j, s)
    m=(k+1)*(12//s)
    return date(y+y1,m,calendar.monthrange(y+y1,m)[1]).isoformat()
def jobs():
    for y in CPI_YEARS:yield ('CPI',2006,y)
    for y in GDP_YEARS:yield ('GDP',1999,y)
    for t in (2014,2015):yield ('CPI',t,2021)
    for t in (2000,2014,2015):yield ('GDP',t,2021)
    yield ('GDP_2021',1999,2021)
def training(panel,start,origin):
    s=12 if panel=='CPI' else 4
    first=period(s,start,0)
    cutoff=period(s,origin,s-2)
    asof=period(s,origin,s-1)
    if panel=='CPI':
        rows=read('BR-004/'+CPI[origin])
        assert all(r['series_id']=='CPI_M' and r['role']=='history' and r['status']=='verified'
                   and r['unit']=='prev_month_100' and r['adjustment']=='NSA' and r['territory']=='RU'
                   and all(r['period_end']<=r[k]<=asof for k in ('published_on','available_on','version_on')) for r in rows)
        key='value'
        issue=max(r['available_on'] for r in rows)
    else:
        rows=read('BR-004.1/'+GDP[panel])
        assert len(rows)==91 and rows[-1]['period_end']=='2021-09-30'
        key='index_prior_year_quarter_100'
        issue='fixed_2021' if panel=='GDP_2021' else 'fixed_revised'
    part=[r for r in rows if first<=r['period_end']<=cutoff]
    n=s*(origin-start+1)-1
    assert [r['period_end'] for r in part]==[period(s,start,j) for j in range(n)]
    assert all(r['period_end']<asof for r in part)
    if panel!='CPI':
        assert all(abs(float(r[key])-100-float(r['real_gdp_yoy_pct']))<1e-8 for r in part)
    assert all(0<float(r[key])<math.inf for r in part)
    vector=''.join(r[key]+'\n' for r in part).encode('ascii')
    return s,first,asof,cutoff,issue,n,vector

def run_r(source, s, vec):
    """Use a fresh working directory and retain Windows process essentials."""
    import shutil
    exe = shutil.which('Rscript')
    if not exe:
        raise SystemExit('Install base R and put Rscript on PATH for a refit.')
    # R requires its temporary directory to be free of spaces even when
    # the checkout and the data folder have spaces in their names.
    with tempfile.TemporaryDirectory(prefix='br_fit_') as folder:
        (Path(folder) / 'models.R').write_bytes(source)
        env = {k: os.environ[k] for k in ('PATH', 'SystemRoot', 'WINDIR', 'COMSPEC', 'PATHEXT')
               if k in os.environ}
        temp = folder
        if os.name == 'nt' and ' ' in temp:
            import ctypes
            short = ctypes.create_unicode_buffer(32768)
            n = ctypes.windll.kernel32.GetShortPathNameW(temp, short, len(short))
            if 0 < n < len(short):
                temp = short.value
        if ' ' in temp:
            raise SystemExit('For R use a temporary directory without spaces. Set TEMP and TMP or TMPDIR before running Python.')
        env.update(LC_ALL='C', TZ='UTC', HOME=temp, TMPDIR=temp, TEMP=temp, TMP=temp)
        task = subprocess.run([exe, '--vanilla', 'models.R', str(s)], cwd=folder,
                              input=vec, capture_output=True, env=env, timeout=100)
        if task.returncode or task.stderr:
            raise RuntimeError(task.stderr.decode(errors='replace'))
    return list(csv.reader(task.stdout.decode('ascii').splitlines()))


def self_test():
    """Exercise all four methods at both frequencies with invented observations."""
    source = Path('code/models.R').read_bytes()
    checks = 0
    for s in (4, 12):
        history = [100 + 0.3 * math.sin(i) + (i % 5) * 0.02 for i in range(8*s - 1)]
        vec = ''.join(f'{x:.15g}\n' for x in history).encode('ascii')
        stats, *rows = run_r(source, s, vec)
        assert len(stats) == 4 and len(rows) == 4*s+1
        for index, row in enumerate(rows):
            assert len(row) == 4 and all(math.isfinite(float(x)) and float(x)>0 for x in row)
            slot = (len(history) + index) % s
            last = history[slot::s][-4:]
            expected = 100 * math.exp(sum(math.log(x/100) for x in last)/4)
            assert abs(float(row[0])-expected) < 1e-9
            checks += len(row)
    print(f'PASS | R interface, quarterly and monthly, {checks} synthetic forecast values')


def fitall():
    # Keep evaluation files out of the model's working directory. Recreate
    # a temporary working directory for each forecast origin and start date.
    pred={};states=[];source=Path('code/models.R').read_bytes()
    for panel,start,origin in jobs():
        s,first,asof,last,issue,n,vec=training(panel,start,origin)
        stats,*matrix=run_r(source,s,vec)
        assert len(stats)==4 and len(matrix)==4*s+1 and all(len(r)==4 for r in matrix)
        states.append([panel,first,asof,last,issue,n,sha(vec),*stats])
        for i,col in enumerate(METHODS):
            for j,row in enumerate(matrix,1):
                key=(panel,first,asof,col,j,period(s,origin,s-2+j))
                assert key not in pred and 0<float(row[i])<math.inf
                pred[key]=row[i]
    return pred,states

def prepared_inputs(source, destination):
    """Use one full project or one completed owner run. Never mix the two."""
    with open('inputs.csv', encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len({row['target'] for row in rows}) == len({row['path'] for row in rows}) == 17
    if not source.is_dir():
        raise SystemExit('Input directory not found. See docs/replication.md.')
    source = source.resolve()
    if any((source / row['path']).is_file() for row in rows):
        roots = [source]
    else:
        roots = [source / 'input', source / 'results']
    for row in rows:
        rel = row['path']
        options = [root / rel for root in roots if (root / rel).is_file()]
        if len(options) != 1:
            raise SystemExit(f'Expected exactly one copy of {rel}. Pass the project root or the parent of input/ and results/.')
        src, dst = options[0], destination / row['target']
        if not (src.resolve() == src and src.is_relative_to(source) and
                dst.resolve() == dst and dst.is_relative_to(destination)):
            raise SystemExit(f'Unsafe input path for {rel}')
        if digest(src) != row['sha256']:
            raise SystemExit(f'Checksum mismatch for {rel}. Check the archived input version.')
        yield src, dst, row['sha256']


def main():
    if len(sys.argv)!=2:raise SystemExit('Pass the project root containing the prepared snapshots.')
    home=Path(__file__).resolve().parent
    os.chdir(home)
    source=Path(sys.argv[1]).resolve() if Path(sys.argv[1]).is_absolute() else initial/Path(sys.argv[1])
    sys.dont_write_bytecode=True
    sys.path.insert(0,str(home))
    import verify
    verify.main()
    if sys.argv[1]=="--self-test":return self_test()
    import derive,tables,shutil,zipfile
    global ROOT
    if not shutil.which("Rscript"):raise SystemExit("Install base R and put Rscript on PATH for a refit.")
    with tempfile.TemporaryDirectory() as td:
        ROOT=Path(td)/'Better Russia'
        ROOT=ROOT.resolve()
        for src, dst, checksum in prepared_inputs(source, ROOT):
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            assert digest(dst) == checksum
        pred,states=fitall()
        assert len(pred)==3116 and len(states)==27
        d=ROOT/'BR-013'/'independent';d.mkdir(parents=True)
        for primary,name in [(True,'forecasts'),(False,'sensitivity')]:
            with (d/(name+'.csv')).open('w',newline='') as h:
                w=csv.writer(h);w.writerow('panel start origin method step period_end index'.split())
                for key,val in sorted(pred.items()):
                    if ((key[0],key[1]) in [('CPI','2006-01-31'),('GDP','1999-03-31')])==primary:w.writerow([*key,val])
        z,paths,sensitivity,diagnostics=derive.run(ROOT)
        verify.compare(z,json.loads(Path('results/statistics.json').read_bytes()))
        tabs,_=tables.compute(z)
        with zipfile.ZipFile('paper/Better_Russia_v0.2_LaTeX.zip') as archive:
            for k,t in tabs.items():assert t.encode()==archive.read(k+'.tex'),k
        assert diagnostics['calendar']==[20,15] and diagnostics['runs']['2021']==[46,0]
        print('Better Russia 0.2 | PASS | 108 independent paths, 3116 indices, 7 tables refitted')
if __name__=='__main__':main()
