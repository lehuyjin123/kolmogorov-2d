"""Read-only prediction on the paired held-out seeds, tie-aware weighted AP."""
from fit import HERE,FOLDER,C,MODELS,digest,labels, predictions,scores,np,json
from sklearn.metrics import average_precision_score
import csv
EPS=[.1,0.,.25]

def load_new(e):
    parts=[]
    for i in range(3):
        with np.load(HERE/f'set_{round(e*100):02d}_{i}.npz') as z:
            assert np.array_equal(z['seeds'],np.arange(4000+i,4096,3))
            assert z['eps']==e and z['n']==96 and z['dt']==.01 and z['duration']==500 and z['burn']==150
            parts.append(z['obs'])
    x=np.stack(parts,axis=1).reshape(96,5001,4)
    assert np.isfinite(x).all() and np.min(x[:,:,:3])>=0
    integral=np.trapezoid(x[:,:,3]-x[:,:,0],axis=1,dx=.1)
    residual=np.abs(x[:,-1,2]-x[:,0,2]-integral)/np.trapezoid(x[:,:,0],axis=1,dx=.1)
    assert residual.max()<.005
    return x,float(residual.max())

def weighted_ap(y,p,group,w):
    assert np.isfinite(p).all()
    idx=np.argsort(-p,kind='stable')
    s=p[idx];truth=y[idx];grp=group[idx]
    # Evaluate cumulative counts at the end of each positive tie block.
    end=np.r_[np.flatnonzero(s[1:]!=s[:-1]),len(y)-1]
    pos_blocks=np.flatnonzero(np.diff(np.r_[0,np.cumsum(truth)[end]])>0)
    last=end[pos_blocks]
    total=np.stack([np.cumsum(grp==i)[last] for i in range(w.shape[1])]).astype(float)
    hits=np.stack([np.cumsum((grp==i)&truth)[last] for i in range(w.shape[1])]).astype(float)
    out=[]
    for k in range(0,len(w),200):
        n=w[k:k+200]@total
        tp=w[k:k+200]@hits
        v=(np.diff(tp,axis=1,prepend=0)*tp/np.maximum(n,1)).sum(axis=1)/tp[:,-1]
        out.extend(v.tolist())
    assert np.isfinite(out).all()
    for i in [0,1,len(w)-1]:
        ref=average_precision_score(y,p,sample_weight=w[i,group])
        np.testing.assert_allclose(ref,out[i],atol=1e-13)
    return np.array(out)

def interval(v):return [float(v[0]),*np.quantile(v[1:],[.025,.975]).tolist()]

def main():
    for row in (HERE/'batch.sha256').read_text().splitlines():
        sha,name=row.split()
        assert digest(HERE/name)==sha
    errors=np.array(json.loads((HERE/'cpu-check.json').read_text()))
    assert errors.shape==(3,3) and errors.max()<1.e-8
    info=json.loads((HERE/'locked.json').read_text())
    for k,h in info['files'].items():assert digest(FOLDER/k)==h
    for k,h in info['train_files'].items():assert digest(HERE.parent/'scale'/k)==h
    draws=np.vstack([np.ones(96,dtype=int),np.random.default_rng(2612134000).multinomial(96,np.ones(96)/96,5000)])
    report={};records=[];boot={}
    for e in EPS:
        raw,residual=load_new(e)
        X,y,g,u,v=labels(raw)
        group,time=np.where(g)
        out=dict(linear=scores(X[g],info['linear']))
        stats=dict(eligible=int(g.sum()),events=int(y.sum()),residual=residual,rmse={})
        arrays=dict(group=group,time=time+1,labels=y[g],u=u[g],v=v[g])
        for mode in ['all','D']:
            pred,names=predictions(mode,raw,g)
            assert info['features'][mode]==names
            for name in MODELS:out[mode+'_'+name]=pred[name]
            for name,target in [('U',u[g]),('V',v[g])]:
                stats['rmse'][mode+'_'+name]=float(np.sqrt(np.mean((pred[name]-target)**2)))
                arrays[mode+'_'+name]=pred[name]
        vals={}
        for name,p in out.items():
            threshold=info['thresholds'][name]
            alarm=p>threshold
            n=int(alarm.sum());tp=int((alarm&y[g]).sum())
            vals[name]=weighted_ap(y[g],p,group,draws)
            records.append(dict(eps=e,model=name,events=int(y.sum()),ap=vals[name][0],
                    lo=interval(vals[name])[1],hi=interval(vals[name])[2],threshold=threshold,
                    hits=tp,false=n-tp,recall=tp/int(y.sum()),per100=(n-tp)*100/y.size,
                    precision=tp/max(n,1),distinct_scores=len(np.unique(p))))
        main=vals['all_two_peaks']
        stats['versus']={k:interval(main-m) for k,m in vals.items() if k!='all_two_peaks'}
        stats['D_only_contrast']=interval(vals['D_two_peaks']-vals['D_binary'])
        stats['ap']=interval(main)
        report[str(e)]=stats
        boot[str(e)]=np.array(list(vals.values())).T
        np.savez_compressed(HERE/f'pred_{round(e*100):02d}.npz',**arrays,**out)
        print(e,stats['events'],stats['ap'],stats['versus']['all_binary'],flush=True)
    (HERE/'results.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    np.savez_compressed(HERE/'ap_draws.npz',columns=list(vals),**boot)
    with (HERE/'metrics.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=records[0])
        w.writeheader();w.writerows(records)
if __name__=='__main__': main()
