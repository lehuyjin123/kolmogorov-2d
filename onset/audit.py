"""Reconstruct held-out cases, check every threshold and rank, and repeat crossed sums independently."""
from pathlib import Path
import os
for k in ['MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','OMP_NUM_THREADS']:os.environ[k]='1'
import hashlib,csv,json
import numpy as np
from sklearn.metrics import average_precision_score
ROOT=Path(__file__).resolve().parent
REP=ROOT/'replication'

def data(d,stem,first):
    batches=[]
    for i in range(3):
        with np.load(d/f'{stem}_{i}.npz') as z:
            np.testing.assert_array_equal(z['seeds'],np.arange(first+i,first+96,3))
            batches.append(z['obs'])
    return np.stack(batches,axis=1).reshape(96,5001,4)

def review(raw,first):
    seed=[];time=[];truth=[];u=[];v=[]
    for s,sample in enumerate(raw,first):
        d=sample[:,0]
        onsets=np.array([i for i in np.flatnonzero(d>.20) if i>=20 and max(d[i-20:i])<=.20])
        valid=set([int((i-1)//10-1) for i in onsets if 21<=i<=5000])
        for k in range(1,499):
            a=k*10
            if d[a]>.2:
                assert k not in valid
                continue
            seed.append(s);time.append(k);truth.append(k in valid)
            start=a+11
            while np.any(d[start-20:a+1]>.2):start+=1
            assert a+11<=start<=a+20
            u.append(max(d[a+1:start]));v.append(max(d[start:a+21]))
    values=[np.array(x) for x in [seed,time,truth,u,v]]
    assert np.array_equal(values[2],(values[3]<=.20)&(values[4]>.20))
    return values

def metrics(d):
    with (d/'metrics.csv').open() as f:return list(csv.DictReader(f))
def audit_files(d):
    hashes=(d/'batch.sha256').read_text().splitlines()
    assert len(hashes)==(36 if d==REP else 9)
    for rec in hashes:
        sha,name=rec.split()
        assert hashlib.sha256((d/name).read_bytes()).hexdigest()==sha

def performance(v,y,row):
    t=float(row['threshold'])
    assert np.isfinite(v).all()
    assert int(row['hits'])==int(np.sum((v>t)&y))
    assert int(row['false'])==int(np.sum((v>t)&~y))
    return abs(average_precision_score(y,v)-float(row['ap']))

def main():
    for d in [ROOT,REP]:audit_files(d)
    errors=[]
    for eps in [10,0,25]:
        raw=data(ROOT,f'set_{eps:02d}',4000)
        ids,t,y,u,v=review(raw,4000)
        with np.load(ROOT/f'pred_{eps:02d}.npz') as f:
            for x,expected in zip([f['group']+4000,f['time'],f['labels'],f['u'],f['v']],[ids,t,y,u,v]):
                np.testing.assert_array_equal(x,expected)
            for mode in ['all','D']:
                np.testing.assert_array_equal(f[mode+'_two_peaks'],np.minimum(.2-f[mode+'_U'],f[mode+'_V']-.2))
            for r in metrics(ROOT):
                if round(float(r['eps'])*100)==eps:errors.append(performance(f[r['model']],y,r))
    print('Original cohort verified',flush=True)
    raw=np.concatenate([data(REP,f'block_{g:02d}',6000+(g-8)*96) for g in range(8,12)])
    ids,t,y,_,_=review(raw,6000)
    trainsets=[set(range(5000+96*i,5096+96*i)) for i in range(8)]
    assert len(set.union(*trainsets))==768 and not set.union(*trainsets).intersection(set(ids))
    rng=np.random.default_rng(2612136000)
    train=rng.multinomial(8,np.ones(8)/8,5000)
    test=rng.multinomial(384,np.ones(384)/384,5000)
    report=json.loads((REP/'results.json').read_text())
    with np.load(REP/'crossed.npz') as z:
        boot=z['ap'];names=list(z['models'])
        avg=z['combined']
    assert boot.shape==(8,5,5001)
    expected=np.stack([np.average(boot[:,:,i],axis=0,weights=w) for i,w in enumerate(train,1)])
    np.testing.assert_allclose(avg[1:],expected,rtol=1e-13)
    np.testing.assert_allclose(avg[0],np.mean(boot[:,:,0],axis=0),rtol=1e-13)
    for j,name in enumerate(names):
        if name=='two_peaks':continue
        effects=avg[:,names.index('two_peaks')]-avg[:,j]
        np.testing.assert_allclose([effects[0],*np.percentile(effects[1:],[2.5,97.5])],report['contrasts'][name]['delta'])
    for i in range(8):
        with np.load(REP/f'predictions_{i}.npz') as f:
            assert np.array_equal(f['seed'],ids) and np.array_equal(f['decision'],t)
            assert np.array_equal(f['truth'],y) and list(f['tags'])==names
            for j,name in enumerate(names):
                row,=[r for r in metrics(REP) if int(r['group'])==i and r['model']==name]
                pred=f['scores'][j]
                errors.append(performance(pred,y,row))
                assert abs(boot[i,j,0]-float(row['ap']))<1.e-14
                q=2193+i*43+j
                ref=average_precision_score(y,pred,sample_weight=test[q,ids-6000])
                errors.append(abs(ref-boot[i,j,q+1]))
    assert len(errors)==113 and max(errors)<1.e-12
    print('Crossed scores and independent label checks passed',max(errors))
    audit=dict(unweighted_AP=73,weighted_AP=40,max_error=max(errors),events=int(y.sum()),eligible=int(len(y)))
    (ROOT/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
if __name__=='__main__':main()
