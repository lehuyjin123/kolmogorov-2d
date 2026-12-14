"""Independent reconstruction of alarm budgets, measurements and held-out labels."""
from pathlib import Path
import numpy as np,csv,json,hashlib
HERE=Path(__file__).resolve().parent
def main():
    paths=(HERE/'batch.sha256').read_text().splitlines()
    assert len(paths)==18
    for line in paths:
        sha,name=line.split()
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==sha
    info=json.loads((HERE/'training.json').read_text())
    for name,sha in info['hashes'].items():assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==sha
    raw=[]
    for i in range(6):
        batch=[]
        for d in range(3):
            with np.load(HERE/f'block_{i:02d}_{d}.npz') as z:
                first=8000+96*i+d
                assert np.array_equal(z['seeds'],np.arange(first,first+96,3))
                batch.append(z['obs'][:,:,0])
        raw.append(np.stack(batch,axis=1).reshape(96,5001))
    D=np.concatenate(raw)
    y=np.zeros((576,498),dtype=bool)
    for i,row in enumerate(D):
        for k in np.flatnonzero(row>.2):
            if k>=21 and max(row[k-20:k])<=.2:y[i,(k-1)//10-2]=True
    report=json.loads((HERE/'results.json').read_text())
    assert y[:192].sum()==report['cal_events'] and y[192:].sum()==report['test_events']
    noise=np.random.default_rng(258192).standard_normal((576,5001,4))[:,:,0]*info['sd'][0]
    rng=np.random.default_rng(198000)
    a,b=[np.vstack([np.ones(n,dtype=int),rng.multinomial(n,np.ones(n)/n,5000)]) for n in (192,384)]
    rows=list(csv.DictReader((HERE/'metrics.csv').open()))
    assert len(rows)==16
    count=0
    for level in [0.,.01,.05,.10]:
        with np.load(HERE/f'pred_{round(100*level):02d}.npz') as z:
            gate=z['gate'];pts=z['points'];cuts=z['thresholds'];names=list(z['names']);draws=z['draws']
            assert np.array_equal(gate,(D+noise*level)[:,10:-20:10]<=.20)
            assert np.array_equal(z['truth'],y)
        for i in [0,13,99,1262,3237,5000]:
            cal=np.repeat(np.arange(192),a[i])
            val=192+np.repeat(np.arange(384),b[i])
            for j,p in enumerate(pts):
                cut=np.sort(p[cal][gate[cal]&~y[cal]])[-96]
                assert cut==cuts[j,i]
                alarm=gate[val]&(p[val]>cut)
                tp=int((alarm&y[val]).sum())
                fp=int((alarm&~y[val]).sum())
                np.testing.assert_allclose(draws[j,i],[tp,fp,tp/y[val].sum(),100*fp/y[val].size])
                count+=1
                if i==0:
                    row,=[v for v in rows if float(v['noise'])==level and v['model']==names[j]]
                    assert tp==int(row['hits']) and fp==int(row['false'])
        for j,k,tag in [(0,1,'peaks_augmentation'),(2,3,'binary_augmentation'),(0,2,'family_augmented'),(1,3,'family_clean')]:
            for metric,col in [('recall',2),('per100',3)]:
                values=draws[j,:,col]-draws[k,:,col]
                np.testing.assert_allclose([values[0],*np.percentile(values[1:],[2.5,97.5])],report['levels'][str(level)]['effects'][tag][metric])
    print('All gates, labels, intervals and',count,'calibrated alarm counts verified')
if __name__=='__main__':main()
