"""Calibrate alarm cutoffs on separate trajectories with matching sensor noise."""
from collect import HERE,sim,bind
import sys,json,csv,time
sys.path.insert(0,str(HERE.parent))
from fit import np,labels,observe,load,forest,matrix,digest,FOLDER,C
BUDGETS=[.05,.10,.25,.50,1.]
LEVELS=[0.,.01,.05]
NAMES=['two_peaks','binary','binary480']
N=192
D=498

def input_data():
    bind()
    for row in (HERE/'batch.sha256').read_text().splitlines():
        sha,name=row.split()
        assert digest(HERE/name)==sha
    assert np.max(json.loads((HERE/'cpu-check.json').read_text()))<1.e-8
    info=json.loads((HERE.parent/'locked.json').read_text())
    for name,sha in info['files'].items():assert digest(FOLDER/name)==sha
    raw=np.concatenate([np.stack([sim.verify(group,i)[0] for i in range(3)],axis=1).reshape(96,5001,4) for group in range(6)])
    _,truth,_,_,_=labels(raw)
    sd=load('fit')[0].std(axis=(0,1))
    return raw,truth,sd

def predict(noisy):
    z,names=observe(noisy,'all')
    dm=matrix(z.reshape(-1,z.shape[-1]),names)
    p={k:forest(k,'all',dm).reshape(len(z),-1) for k in ['U','V','binary','binary480']}
    out=np.stack([np.minimum(C-p['U'],p['V']-C),p['binary'],p['binary480']])
    allowed=noisy[:,10:-20:10,0]<=C
    assert np.isfinite(out).all() and out.shape==(3,576,D)
    return out,allowed

def thresholds(p,truth,eligible,w):
    # Only a prefix is needed for the low budgets, but never assume the prefix suffices.
    use=eligible&~truth
    values=p[use]
    ids=np.where(use)[0]
    order=np.argsort(-values)
    values=values[order];ids=ids[order]
    targets=(np.array(BUDGETS)*truth.size/100).astype(int)+1
    result=np.empty((len(w),len(BUDGETS)))
    for start in range(0,len(w),256):
        take=w[start:start+256]
        length=min(3000,len(values))
        while True:
            counts=np.cumsum(take[:,ids[:length]],axis=1)
            if np.all(counts[:,-1]>=max(targets)):break
            assert length<len(values)
            length=min(len(values),length*2)
        for i,row in enumerate(counts,start):
            result[i]=values[np.searchsorted(row,targets)]
    return result

def metric(s,truth,gate,t,w):
    # All cutoffs and bootstrap samples scored without materializing repeated trajectories.
    def count(mask):
        result=np.zeros_like(t,dtype=float)
        for i,keep in enumerate(mask):
            ordered=np.sort(s[i,keep])
            if ordered.size:
                result+=w[:,i,None]*(ordered.size-np.searchsorted(ordered,t,side='right'))
        return result
    hits=count(gate&truth)
    fp=count(gate&~truth)
    recall=hits/(w@truth.sum(axis=1))[:,None]
    false=100*fp/truth.size
    return np.stack((hits,fp,recall,false),axis=2)

def sample_weights():
    rng=np.random.default_rng(137000)
    return [np.vstack([np.ones(n,dtype=int),rng.multinomial(n,np.ones(n)/n,5000)]) for n in [N,384]]

def summary(s):
    assert np.isfinite(s).all()
    return [float(s[0]),*np.quantile(s[1:],[.025,.975]).tolist()]

def main():
    raw,y,sd=input_data()
    rng=np.random.default_rng(7000192)
    noise=rng.standard_normal(raw.shape)*sd
    wc,wt=sample_weights()
    report=dict(sd=sd.tolist(),calibration_events=int(y[:N].sum()),test_events=int(y[N:].sum()),levels={})
    rows=[]
    for level in LEVELS:
        start=time.time()
        pts,gate=predict(raw+noise*level)
        vals=[];threshold_list=[]
        for name,p in zip(NAMES,pts):
            cuts=thresholds(p[:N],y[:N],gate[:N],wc)
            v=metric(p[N:],y[N:],gate[N:],cuts,wt)
            vals.append(v);threshold_list.append(cuts)
            for i,b in enumerate(BUDGETS):
                tp,fp,r,f=v[0,i]
                assert fp==np.sum(gate[N:]&~y[N:]&(p[N:]>cuts[0,i]))
                assert tp==np.sum(gate[N:]&y[N:]&(p[N:]>cuts[0,i]))
                rows.append(dict(noise=level,budget=b,model=name,threshold=cuts[0,i],hits=int(tp),false=int(fp),
                                 recall=r,per100=f,precision=tp/max(1,tp+fp)))
        comparisons={}
        for j,name in enumerate(NAMES[1:],1):
            comparisons[name]={}
            for i,b in enumerate(BUDGETS):
                dif=vals[0][:,i,:]-vals[j][:,i,:]
                comparisons[name][str(b)]=dict(recall=summary(dif[:,2]),per100=summary(dif[:,3]))
        report['levels'][str(level)]=dict(missed_by_gate=int((y[N:]&~gate[N:]).sum()),comparisons=comparisons)
        np.savez_compressed(HERE/f'scores_{round(100*level):02d}.npz',points=pts,truth=y,gate=gate,names=NAMES,
                    budgets=BUDGETS,thresholds=np.stack(threshold_list),draws=np.stack(vals))
        print(level,comparisons['binary']['0.1'],round(time.time()-start,1),flush=True)
    (HERE/'results.json').write_text(json.dumps(report,allow_nan=False,indent=2)+'\n')
    with (HERE/'metrics.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)

if __name__=='__main__':main()
