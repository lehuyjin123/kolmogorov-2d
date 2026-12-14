"""Score frozen coarse classifiers and warning tradeoffs on unseen fine trajectories."""
from pathlib import Path
import sys, json, hashlib, csv
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from evaluate import load, transform, logistic, scores, average_precision, np
from launch_fine import EPS

def read(e):
    parts=[]
    for i in range(3):
        fname=HERE/f'fine_{round(100*e):02d}_{i}.npz'
        with np.load(fname,allow_pickle=False) as z:
            assert np.array_equal(z['seeds'],np.arange(3000+i,3096,3))
            assert (z['n'],z['dt'],z['burn'],z['duration'],z['eps'])==(96,.01,150,500,e)
            assert z['obs'].shape==(32,5001,4)
            parts.append(z['obs'])
    raw=np.stack(parts,axis=1).reshape(96,5001,4)
    assert np.isfinite(raw).all() and raw[:,:,:3].min()>=0
    residual=abs(raw[:,-1,2]-raw[:,0,2]-np.trapezoid(raw[:,:,3]-raw[:,:,0],axis=1,dx=.1))/np.trapezoid(raw[:,:,0],axis=1,dx=.1)
    assert residual.max()<.005
    return transform(raw),float(residual.max())

def rank(y,p,g,weights):
    by=np.argsort(-p.ravel())
    by=by[g.ravel()[by]]
    assert len(np.unique(p[g]))==len(by)
    group=np.array(by//y.shape[1])
    truth=y.ravel()[by]
    pos=np.flatnonzero(truth)
    assert len(pos)>0
    # Columns give each seed's cumulative counts up through a positive rank.
    counts=np.stack([np.cumsum(group==i)[pos] for i in range(len(y))]).astype(float)
    all_results=[]
    for j in range(0,len(weights),256):
        take=weights[j:j+256]
        n=take@counts
        hits=take[:,group[pos]]
        tp=hits.cumsum(axis=1)
        ap=(hits*tp/np.maximum(n,1.)).sum(axis=1)/tp[:,-1]
        all_results.append(ap)
    result=np.concatenate(all_results)
    assert np.isfinite(result).all()
    np.testing.assert_allclose(result[:12],average_precision(y,p,weights[:12],g),rtol=1e-12)
    return result

def cutoff(y,p,g,budget):
    fp=p[g & ~y]
    count=int(np.floor(y.size*budget/100))
    threshold=float(np.sort(fp)[::-1][count])
    assert np.sum((fp>threshold))==count
    return threshold

def operation(y,p,g,t):
    alarm=g & (p>t)
    tp=(alarm&y).sum(axis=1)
    fp=(alarm&~y).sum(axis=1)
    metrics=dict(hits=int(tp.sum()),false=int(fp.sum()),recall=float(tp.sum()/y.sum()),
                 per100=float(100*fp.sum()/y.size),precision=float(tp.sum()/max(1,alarm.sum())))
    return metrics,tp,fp

def summary(x):
    return [float(x[0]),*np.quantile(x[1:],[.025,.975]).tolist()]

def main():
    for row in (HERE/'batch.sha256').read_text().splitlines():
        sha,name=row.split()
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==sha
    err=np.array(json.loads((HERE/'cpu-check.json').read_text()))
    assert err.shape==(3,4) and err.max()<1e-8
    x,y,g=transform(load('fit')[0])
    models={}
    for name,cols in [('A',[0]),('loss',[0,1]),('ungated_fit',[0,1]),('D_A',[2,3,0]),('full',[2,3,0,1])]:
        mask=np.ones_like(g) if name=='ungated_fit' else g
        m=logistic(x[mask][:,cols],y[mask])
        models[name]=(cols,m,scores(x[:,:,cols],m))
    (HERE/'frozen.json').write_text(json.dumps({k:dict(columns=c,model=m) for k,(c,m,_) in models.items()},indent=2)+'\n')
    draws=np.vstack([np.ones(96,dtype=int),np.random.default_rng(2612133000).multinomial(96,np.ones(96)/96,5000)])
    report={};rows=[];boot={}
    for e in EPS:
        (z,v,h),residual=read(e)
        entry=dict(total=v.size,events=int(v.sum()),eligible=int(h.sum()),residual=residual)
        ap={};recall={};false={}
        for name,(cols,m,train) in models.items():
            p=scores(z[:,:,cols],m)
            ap[name]=rank(v,p,h,draws)
            for b in [.25,.50,1.,2.]:
                for mode in ['rank','deploy']:
                    t=cutoff(y,train,g,b) if mode=='deploy' else cutoff(v,p,h,b)
                    metric,tp,fp=operation(v,p,h,t)
                    rows.append(dict(eps=e,model=name,mode=mode,budget=b,events=entry['events'],threshold=t,**metric))
                    if mode=='deploy' and b==1.:
                        recall[name]=(draws@tp)/(draws@v.sum(axis=1))
                        false[name]=(draws@fp)*(100/v.size)
        entry['ap']={k:summary(s) for k,s in ap.items()}
        contrasts={'delta':ap['loss']-ap['A'],'mismatch':ap['ungated_fit']-ap['A'],
                'refit':ap['loss']-ap['ungated_fit'],'additional_D':ap['full']-ap['D_A'],
                'deploy_recall':recall['loss']-recall['A'],'deploy_false':false['loss']-false['A']}
        entry.update({k:summary(s) for k,s in contrasts.items()})
        boot[str(e)]=np.stack(list(contrasts.values()),axis=1)
        print(e,entry['events'],entry['delta'],entry['mismatch'],flush=True)
        report[str(e)]=entry
    np.savez_compressed(HERE/'comparisons.npz',**boot,columns=list(contrasts))
    (HERE/'results.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    with (HERE/'alarms.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
