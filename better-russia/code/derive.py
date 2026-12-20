"""Independent scoring from date-indexed observations and independently generated paths.
No previous gaps, tables, aggregate levels or test results enter the calculations."""
import csv,math,statistics,itertools,collections
from pathlib import Path
from tables import M,compute
def read(p):
    with open(p,encoding='utf-8-sig',newline='') as h:return list(csv.DictReader(h))
def run(root):
    root=Path(root)
    rows=lambda n:read(root/n)
    price=lambda path:{r['period_end']:float(r['value']) for r in rows(path)}
    prec=price('BR-003/reference/cpi_reference.csv')
    actual=price('BR-004/slices/cpi/2021.csv')
    for s in ['bridge','actual_candidate']:
        actual.update(price('BR-003/reference/isolated/cpi_'+s+'.csv'))
    def quarter(s):return int(s[:4])*4+(int(s[5:7])-1)//3
    qy={quarter(r['period_end']):float(r['index_prior_year_quarter_100']) for r in rows('BR-004.1/latest/GDP_Russia_1999_2021.csv')}
    ql={quarter(r['period']):float(r['value']) for r in rows('BR-003/actual_source/rosstat_const2021.csv') if r['period']<'2026'}
    assert len(ql)==60 and len(qy)==91
    anchors={k:[float(r['level_2021Q3_100']) for r in rows('BR-004.1/'+s+'/basis.csv')] for k,s in [('GDP','latest'),('GDP_2021','reference_2021')]}
    by=collections.defaultdict(list)
    for n in ('forecasts','sensitivity'):
        for r in rows('BR-013/independent/'+n+'.csv'):
            k=(r['panel'],int(r['start'][:4]),int(r['origin'][:4]),r['method'])
            assert int(r['step'])==len(by[k])+1
            by[k].append((r['period_end'],float(r['index'])))
    assert len(by)==108
    z={'ratios':{'CPI':{},'GDP':{}},'external':{},'moments':{},'historical':{p:{m:[] for m in M} for p in ['CPI','GDP']}}
    paths={};runs=collections.defaultdict(dict);sensitivity={};new={};yearly={};width=[]
    for (p,start,o,m),seq in sorted(by.items()):
        dates,indices=zip(*seq)
        g=p!='CPI';main=(p,start) in [('GDP',1999),('CPI',2006)]
        assert len(indices)==(17 if g else 49) and dates[0]==str(o)+'-12-31' and dates[-1]==str(o+4)+'-12-31'
        if not g:
            # Price ratios directly from cumulative log residuals.
            errors=[math.log(actual[t]/idx) for t,idx in seq]
            rat=[math.exp(math.fsum(errors[:i+1])) for i in range(49)]
            annual=rat[::12]
            if main:
                runs[o][m]=rat[1:]
                if o<2021:
                    z['historical'][p][m].append([rat[-1]]*2)
                    alt=list(itertools.accumulate([prec[t]/idx for t,idx in seq],lambda a,b:a*b))
                    new[o,m]=alt
                else:
                    d=[v*100 for v in errors[1:]]
                    mu=statistics.fmean(d);v=[x-mu for x in d]
                    z['moments'][m]={'mean':mu,'centered':[math.fsum(a*b for a,b in zip(v[i:],v)) for i in range(13)]}
                    yearly[m]=[math.fsum(d[j:j+12]) for j in range(0,48,12)]
                    low=math.prod((actual[t]-.005)/b for t,b in seq)
                    width.append(low)
                    assert abs(48*mu-100*math.log(annual[-1]/annual[0]))<1e-10
                    paths[p,m]=rat
                    if m==M[0]:
                        c=[actual[t]/100 for t in dates[1:]]
                        z['price_relative']=[math.prod(c[:k*12]) for k in range(5)]
        else:
            assert list(map(quarter,dates))==list(range(o*4+3,o*4+20))
            # Bounds for missing historical level bases. Chain separately by season.
            if o<2012:
                bands=[]
                for eps in [-.05,.05]:
                    ratios=[math.prod((qy[quarter(t)]+eps)/b for t,b in seq if quarter(t)%4==j) for j in range(4)]
                    bands.append(min(ratios) if eps<0 else max(ratios))
                z['historical'][p][m].append(bands)
                continue
            base=ql[o*4+2]
            truth=[100*ql[i]/base for i in range(o*4-1,o*4+20)]
            seed=truth[:4] if o<2021 else anchors[p]
            def evaluate(initial):
                # Compose the forecast for each quarter from its own season's links.
                forecast=initial+[initial[j%4]*math.prod(indices[j%4:j+1:4])/100**(j//4+1) for j in range(17)]
                ratios=[a/b for a,b in zip(truth,forecast)]
                ann=[math.fsum(truth[k:k+4])/math.fsum(forecast[k:k+4]) for k in range(1,21,4)]
                return ann,ratios[4:]
            annual,rat=evaluate(seed)
            if o<2021:
                z['historical'][p][m].append([annual[-1]]*2)
            elif main:
                a=[math.fsum(truth[k:k+4]) for k in range(1,21,4)]
                z['gdp_relative']=[v/a[0] for v in a];paths[p,m]=rat
        if o==2021:
            if main:z['ratios'][p][m]=annual
            sensitivity[p,start,m]=annual
    for p,start,title in [('GDP',1999,'GDP, 1999'),('GDP_2021',1999,'GDP, 1999 (2021 archive)'),('GDP',2000,'GDP, 2000'),('GDP',2014,'GDP, 2014'),('GDP',2015,'GDP, 2015'),('CPI',2006,'Prices, 2006'),('CPI',2014,'Prices, 2014'),('CPI',2015,'Prices, 2015')]:
        v=[sensitivity[p,start,m] for m in M]
        z.setdefault('starts',[]).append([title,[a[-1]/a[0] for a in v]])
    for p in ['CPI','GDP']:
        vv=[r for r in rows('vintages.csv') if r['series']==p.lower()]
        rel=z['price_relative' if p=='CPI' else 'gdp_relative']
        assert [int(r['year']) for r in vv]==list(range(2022,2026))
        z['external'][p]=[[rel[j+1]/math.prod(1+float(w[k])/100 for w in vv[:j+1]) for k in ('imf','cbr_low','cbr_high') if r[k]] for j,r in enumerate(vv)]
    def longest(a,up):
        w=[all((x>1 if up else x<1) for x in v) for v in zip(*a)]
        return max([sum(g) for k,g in itertools.groupby(w) if k]+[0])
    def lengths(o,alt=False):
        a=[new[o,m][1:] if alt else runs[o][m] for m in M]
        return [longest(a,u) for u in [True,False]]
    def flip(m):
        v=yearly[m]
        return sum(abs(math.fsum(s*t for s,t in zip(x,v)))>=abs(math.fsum(v))-1e-10 for x in itertools.product([-1,1],repeat=4))/16
    checks={'runs':{str(k):lengths(k) for k in sorted(runs)},'alternative_precision':{str(k):lengths(k,True) for k in sorted(runs) if k!=2021},
        'alt_cpi_higher':[sum(new[k,m][-1]<1 for k in runs if k!=2021) for m in M],
        'alt_cpi_as_large':[sum(abs(math.log(new[k,m][-1]))>=abs(math.log(runs[2021][m][-1])) for k in runs if k!=2021) for m in M],
        'block_p':{m:flip(m) for m in M},'rounding_floor':(min(width)-1)*100}
    prev=[paths['CPI',m] for m in M]
    checks['calendar']=[sum(all((a[i]>a[i-1] if up else a[i]<a[i-1]) for a in prev) for i in range(1,49)) for up in (True,False)]
    checks['cpi_source_differences']=sum(actual[t]!=prec[t] for t in sorted(prec) if '2010-12-31'<=t<='2020-12-31')
    return z,paths,sensitivity,checks
