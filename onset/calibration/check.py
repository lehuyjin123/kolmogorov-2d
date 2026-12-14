"""Independent matched resampling check with literal sets of copied trajectories."""
from pathlib import Path
import numpy as np,json,csv,hashlib
HERE=Path(__file__).resolve().parent

def verify():
    for row in (HERE/'batch.sha256').read_text().splitlines():
        sha,name=row.split()
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==sha
    out=json.loads((HERE/'results.json').read_text())
    rows=list(csv.DictReader((HERE/'metrics.csv').open()))
    assert len(rows)==45
    rng=np.random.default_rng(137000)
    a,b=[np.vstack([np.ones(n,dtype=int),rng.multinomial(n,np.ones(n)/n,5000)]) for n in (192,384)]
    blocks=[]
    for i in range(6):
        d=[]
        for dev in range(3):
            with np.load(HERE/f'block_{i:02d}_{dev}.npz') as fs:
                first=7000+i*96+dev
                assert np.array_equal(fs['seeds'],np.arange(first,first+96,3))
                d.append(fs['obs'][:,:,0])
        blocks.append(np.stack(d,axis=1).reshape(96,5001))
    D=np.concatenate(blocks)
    y=np.zeros((576,498),dtype=bool)
    for j,trace in enumerate(D):
        for k in np.flatnonzero(trace>.2):
            if k>=21 and max(trace[k-20:k])<=.2:
                y[j,(k-1)//10-2]=True
    assert y[:192].sum()==out['calibration_events'] and y[192:].sum()==out['test_events']
    checks=0
    for level in [0,.01,.05]:
        with np.load(HERE/f'scores_{round(100*level):02d}.npz') as f:
            points=f['points'];gate=f['gate'];draws=f['draws'];cuts=f['thresholds']
            budgets=f['budgets'];names=list(f['names'])
            np.testing.assert_array_equal(y,f['truth'])
            if level==0:np.testing.assert_array_equal(gate,D[:,10:-20:10]<=.2)
        for draw in [0,20,981,3372,5000]:
            ix=np.repeat(np.arange(192),a[draw]);jx=192+np.repeat(np.arange(384),b[draw])
            for m,p in enumerate(points):
                neg=np.sort(p[ix][~y[ix]&gate[ix]])[::-1]
                for k,budget in enumerate(budgets):
                    t=neg[int(np.floor(192*498*budget/100))]
                    assert t==cuts[m,draw,k]
                    alarm=(p[jx]>t)&gate[jx]
                    tp=(alarm&y[jx]).sum()
                    fp=(alarm&~y[jx]).sum()
                    np.testing.assert_allclose(draws[m,draw,k],[tp,fp,tp/y[jx].sum(),100*fp/y[jx].size])
                    if not draw:
                        r,=[v for v in rows if float(v['noise'])==level and float(v['budget'])==budget and v['model']==names[m]]
                        assert (int(r['hits']),int(r['false']))==(tp,fp)
                    checks+=1
        for m in [1,2]:
            for k,budget in enumerate(budgets):
                gap=draws[0,:,k]-draws[m,:,k]
                for i,metric in [(2,'recall'),(3,'per100')]:
                    ref=out['levels'][str(float(level))]['comparisons'][names[m]][str(budget)][metric]
                    np.testing.assert_allclose(ref,[gap[0,i],*np.quantile(gap[1:,i],[.025,.975])])
    print(checks,'reconstructed cutoffs, alarm counts and all intervals verified')
if __name__=='__main__':verify()
