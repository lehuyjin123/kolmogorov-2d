"""Crossed evaluation with independent training cohorts and one common holdout."""
from pathlib import Path
import sys, json, csv, argparse, time, os
from concurrent.futures import ProcessPoolExecutor
from generate import HERE,verify,np
sys.path.insert(0,str(HERE.parent))
from fit import labels,observe,PARAMS,xgb,cutoff,C,matrix,digest
from test_new import weighted_ap,interval
TAGS=['binary','binary480','two_peaks','margin','late_only']

def raw(group):
    return np.stack([verify(group,i)[0] for i in range(3)],axis=1).reshape(96,5001,4)

def process(group):
    start=time.time()
    train=raw(group)
    _,y,g,u,v=labels(train)
    x,names=observe(train,'all')
    assert len(names)==37
    dm=matrix(x[g],names)
    targets={'binary':y,'binary480':y,'U':u,'V':v,'margin':np.minimum(C-u,v-C)}
    models={};train_scores={}
    for key,target in targets.items():
        p=dict(PARAMS,objective='binary:logistic' if key.startswith('binary') else 'reg:squarederror')
        dm.set_label(target[g].astype(np.float32))
        models[key]=xgb.train(p,dm,num_boost_round=480 if key=='binary480' else 240)
        train_scores[key]=models[key].predict(dm,output_margin=True).astype(float)
    train_scores['two_peaks']=np.minimum(C-train_scores['U'],train_scores['V']-C)
    train_scores['late_only']=train_scores['V']
    thresholds=[cutoff(train_scores[tag],y[g],y.size) for tag in TAGS]
    print(group,'trained',int(y.sum()),round(time.time()-start,1),flush=True)
    scores=[];gr=[];t=[];ys=[]
    for index in range(8,12):
        d=raw(index)
        _,w,ok,_,_=labels(d)
        z,n=observe(d,'all')
        assert n==names
        mat=matrix(z[ok],n)
        pred={k:m.predict(mat,output_margin=True).astype(float) for k,m in models.items()}
        pred['two_peaks']=np.minimum(C-pred['U'],pred['V']-C)
        pred['late_only']=pred['V']
        scores.append(np.stack([pred[tag] for tag in TAGS]))
        ii,jj=np.where(ok);gr.append(ii+(index-8)*96);t.append(jj+1);ys.append(w[ok])
    p=np.concatenate(scores,axis=1)
    ytrue=np.concatenate(ys)
    ids=np.concatenate(gr)
    assert np.array_equal(np.unique(ids),np.arange(384))
    np.savez_compressed(HERE/f'predictions_{group}.npz',tags=TAGS,train_events=int(y.sum()),
            seed=ids+6000,decision=np.concatenate(t),scores=p,truth=ytrue,thresholds=thresholds)
    print(group,'predicted',int(ytrue.sum()),round(time.time()-start,1),flush=True)

def score(group):
    with np.load(HERE/f'predictions_{group}.npz') as z:
        p=z['scores'];y=z['truth'];ids=z['seed']-6000;cuts=z['thresholds'];n=int(z['train_events'])
        assert list(z['tags'])==TAGS and np.isfinite(p).all()
    _,weights=draws()
    curves=[]
    logs=[]
    for name,score,cut in zip(TAGS,p,cuts):
        ap=weighted_ap(y,score,ids,weights)
        curves.append(ap)
        alarm=score>cut
        hits=int((alarm&y).sum())
        fp=int(alarm.sum())-hits
        logs.append(dict(group=group,train_events=n,model=name,events=int(y.sum()),ap=float(ap[0]),
                         threshold=float(cut),hits=hits,false=fp,recall=hits/int(y.sum()),per100=100*fp/(384*498)))
    print(group,'scored',flush=True)
    return np.stack(curves),logs

def draws():
    rng=np.random.default_rng(2612136000)
    train=np.vstack([np.ones(8,dtype=int),rng.multinomial(8,np.ones(8)/8,5000)])
    test=np.vstack([np.ones(384,dtype=int),rng.multinomial(384,np.ones(384)/384,5000)])
    return train,test

def aggregate(results):
    data=np.stack([x[0] for x in results])
    rows=sum([x[1] for x in results],[])
    train,test=draws()
    assert data.shape==(8,5,5001)
    avg=np.einsum('ij,jki->ik',train,data)/8
    stats=dict(models={},contrasts={},n_eligible=None,events=rows[0]['events'],version=xgb.__version__,train_events=[])
    with np.load(HERE/'predictions_0.npz') as z:
        first=[z[k] for k in ['seed','decision','truth']]
    stats['n_eligible']=len(first[0])
    for group in range(8):
        with np.load(HERE/f'predictions_{group}.npz') as z:
            assert all(np.array_equal(z[k],x) for k,x in zip(['seed','decision','truth'],first))
            stats['train_events'].append(int(z['train_events']))
    for i,tag in enumerate(TAGS):
        sub=[r for r in rows if r['model']==tag]
        stats['models'][tag]=dict(ap=interval(avg[:,i]),hits=np.mean([r['hits'] for r in sub]),
                     false=np.mean([r['false'] for r in sub]))
        if tag=='two_peaks':continue
        original=data[:,2,0]-data[:,i,0]
        leave=(original.sum()-original)/7
        stats['contrasts'][tag]=dict(delta=interval(avg[:,2]-avg[:,i]),individual=original.tolist(),
                    leave_one_out=leave.tolist(),conditional_on_training=interval((data[:,2]-data[:,i]).mean(axis=0)))
    np.savez_compressed(HERE/'crossed.npz',ap=data,models=TAGS,combined=avg)
    (HERE/'results.json').write_text(json.dumps(stats,indent=2,allow_nan=False)+'\n')
    with (HERE/'metrics.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print('primary',stats['contrasts']['binary']['delta'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--workers',type=int,default=4)
    p.add_argument('--score-only',action='store_true')
    a=p.parse_args()
    for row in (HERE/'batch.sha256').read_text().splitlines():
        sha,name=row.split()
        assert digest(HERE/name)==sha
    err=np.array(json.loads((HERE/'cpu-check.json').read_text()))
    assert err.shape==(3,2) and err.max()<1.e-8
    if not a.score_only:
        with ProcessPoolExecutor(a.workers) as pool:list(pool.map(process,range(8)))
    with ProcessPoolExecutor(a.workers) as pool:aggregate(list(pool.map(score,range(8))))
