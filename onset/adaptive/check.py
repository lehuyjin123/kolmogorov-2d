"""Independent replay of blind stratification, exposure budgets and reported effects."""
from pathlib import Path
import json,hashlib,csv
import numpy as np
HERE=Path(__file__).resolve().parent

def main():
    digests=(HERE/'batch.sha256').read_text().splitlines()
    assert len(digests)==18
    for line in digests:
        sha,name=line.split()
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==sha
    groups=[]
    for i in range(6):
        batch=[]
        for d in range(3):
            with np.load(HERE/f'block_{i:02d}_{d}.npz') as z:
                first=9000+96*i+d
                assert np.array_equal(z['seeds'],np.arange(first,first+96,3))
                batch.append(z['obs'])
        groups.append(np.stack(batch,axis=1).reshape(96,5001,4))
    clean=np.concatenate(groups)
    with np.load(HERE/'measurements.npz') as z:
        y=z['truth'];gate=z['gate'];sd=z['sd'];actual=z['scale'];estimated=z['quality'];order=z['order']
        scores={k:z[k] for k in ['augmented','clean']}
    rng=np.random.default_rng(149000)
    assert np.array_equal(np.stack([rng.permutation([0.,.01,.05,.1]) for _ in range(576)]),order)
    levels=np.concatenate([np.repeat(order,1250,axis=1),order[:,3:4]],axis=1)
    obs=clean+rng.standard_normal(clean.shape)*sd*levels[:,:,None]
    assert np.array_equal(levels[:,10:-20:10],actual)
    assert np.array_equal(obs[:,10:-20:10,0]<=.20,gate)
    truth=np.zeros_like(y)
    for i,d in enumerate(clean[:,:,0]):
        for j in np.where(d>.2)[0]:
            if j>=21 and max(d[j-20:j])<=.2:truth[i,(j-1)//10-2]=1
    assert np.array_equal(truth,y)
    for i in range(498):
        t=10*i+10
        x=obs[:,t-10:t+1,:]
        a=np.abs(x[:,2:]-2*x[:,1:-1]+x[:,:-2])/sd
        noise=np.median(a,axis=(1,2))/(.67448975*np.sqrt(6.))
        np.testing.assert_allclose(noise,estimated[:,i],atol=1.e-12)
    blind=(estimated>=.025).astype(int)+(estimated>=.075)
    oracle=(actual>=.025).astype(int)+(actual>=.075)
    cls=dict(adaptive=blind,all_aug=blind,all_clean=blind,fixed_aug=blind*0,fixed_clean=blind*0,known_level=oracle)
    cuts=list(csv.DictReader((HERE/'cutoffs.csv').open()))
    with np.load(HERE/'decisions.npz') as z:
        names=list(z['methods']);alarms=z['alarms'];draws=z['draws']
    rng=np.random.default_rng(9192192)
    wc,wt=[np.vstack([np.ones(n,dtype=int),rng.multinomial(n,np.ones(n)/n,5000)]) for n in [192,384]]
    count=0
    for pos in [0,55,904,4790,5000]:
        i=np.repeat(np.arange(192),wc[pos]);j=192+np.repeat(np.arange(384),wt[pos])
        for m,method in enumerate(names):
            alarm=np.zeros_like(y[j])
            for item in (c for c in cuts if c['method']==method):
                label=int(item['group'])
                p=scores[item['model']]
                mask=cls[method]==label
                k=int(mask[i].sum())//1000
                t=np.sort(p[i][mask[i]&gate[i]&~y[i]])[-k-1]
                alarm|=mask[j]&gate[j]&(p[j]>t)
                if not pos:assert t==float(item['threshold'])
                count+=1
            tp=(alarm&y[j]).sum();fp=(alarm&~y[j]).sum()
            if not pos:assert np.array_equal(alarms[m],alarm)
            np.testing.assert_allclose(draws[m,pos],[tp,fp,tp/y[j].sum(),100*fp/y[j].size])
    report=json.loads((HERE/'results.json').read_text())
    for i,name in enumerate(names[1:],1):
        diff=draws[0]-draws[i]
        for k,metric in [(2,'recall'),(3,'per100')]:
            np.testing.assert_allclose([diff[0,k],*np.percentile(diff[1:,k],[2.5,97.5])],report['comparisons'][name][metric])
    print('All estimates, decisions and intervals plus',count,'cutoffs verified')
if __name__=='__main__':main()
