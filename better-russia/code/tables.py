"""Assemble the article tables from unrounded derived statistics. Python stdlib only."""
import math,itertools,statistics
from pathlib import Path
M=('mean4','median4','ridge','huber')
LABEL=('Seasonal mean','Seasonal median','Ridge','Huber')
def f(v,n=2):
    if not math.isfinite(v):raise ValueError("Nonfinite value")
    return ('$-$' if v<0 else '')+format(abs(v),'.%df'%n)
def diff(r):return 100*(r-1)
def rng(v):
    a,b=min(v),max(v)
    return str(a) if a==b else '%s--%s'%(a,b)
def gapcount(bounds,threshold):
    under=[0,0];large=[0,0]
    for l,h in bounds:
        if not (0<l<=h):raise ValueError("Invalid bounds")
        under[0]+=h<1;under[1]+=l<1
        a,b=sorted([abs(math.log(l)),abs(math.log(h))])
        if l<=1<=h:a=0
        large[0]+=a+1e-12>=threshold;large[1]+=b+1e-12>=threshold
    return [rng(under),rng(large)]
def compute(z):
    tabs={k:[] for k in ['cpi','gdp','output','external','historical','monthly','sensitivity']}
    results={}
    for p in ('CPI','GDP'):
        for m,label in zip(M,LABEL):
            path=z['ratios'][p][m]
            tabs[p.lower()].append([label]+[f(diff(x/path[0])) for x in path[1:]]+[f(diff(path[-1]))])
    for i in range(1,5):
        g=z['gdp_relative'];v=list(z['ratios']['GDP'].values())
        gaps=[diff(r[i]) for r in v]
        tabs['output'].append([str(2021+i),f(diff(g[i]/g[i-1])),f(diff(g[i])),f(min(gaps)),f(max(gaps)),
              str(sum(x>0 for x in gaps)),str(sum(r[i]>r[0] for r in v))])
        row=[str(2021+i)]
        for p in ('CPI','GDP'):
            u=z['external'][p][i-1]
            row.extend([f(diff(u[0])),(' to '.join(f(diff(x)) for x in sorted(u[1:]))) if i<4 else '---'])
        tabs['external'].append(row)
    for m,label in zip(M,LABEL):
        r=[label]
        for p in ('CPI','GDP'):
            r+=gapcount(z['historical'][p][m],abs(math.log(z['ratios'][p][m][-1])))
        tabs['historical'].append(r)
    for lag in (3,6,12):
        raw=[]
        for m in M:
            v=z['moments'][m]
            # Covariances stored as sums of products about the sample mean.
            se=math.sqrt(sum(t*((2*(lag+1-i)/(lag+1)) if i else 1) for i,t in enumerate(v['centered'][:lag+1]))/(48*47))
            p=math.erfc(abs(v['mean']/se)/math.sqrt(2))
            raw.append((p,m,v['mean'],se))
        prev=0
        for rank,(p,m,mu,se) in enumerate(sorted(raw)):
            prev=max(prev,min(1,p*(len(M)-rank)))
            results[m,lag]=(mu,se,p,prev)
    for m,label in zip(M,LABEL):
        tabs['monthly'].append([label]+[f(x,3) for x in (*results[m,12],results[m,3][2],results[m,6][2])])
    for title,values in z['starts']:
        tabs['sensitivity'].append([title]+[f(diff(x)) for x in values])
    return {name:''.join(' & '.join(r)+r' \\'+'\n' for r in lines) for name,lines in tabs.items()},results
def verify(d,folder):
    tabs,res=compute(d)
    for k,data in tabs.items():
        if data!=(Path(folder)/(k+'.tex')).read_text(encoding='utf-8'):raise ValueError(k+' table mismatch')
    return sum(len(t.splitlines()) for t in tabs.values())
