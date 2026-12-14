"""Blind, causal quality estimates and stratified budget calibration."""
from collect_mixed import HERE,bind,sim
import sys,json,csv
sys.path.insert(0,str(HERE.parent/'noise_training'))
import augment,assess
from augment import np,digest,N
LEVELS=np.array([0.,.01,.05,.1])
BIN=[.025,.075]
D=498
def quality(x,sd):
    # Forward differences anchored to the end of each historical 11-sample block.
    d2=np.diff(x/sd,axis=1,n=2)
    end=np.arange(10,4990,10)
    delta=d2[:,end[:,None]+np.arange(-10,-1)]
    return np.median(abs(delta),axis=(2,3))/(.67448975*np.sqrt(6.))

def simulate():
    assess.HERE=HERE;assess.bind=bind
    raw,y,sd=assess.input_data()
    info=json.loads((HERE.parent/'noise_training'/'training.json').read_text())
    for name,sha in info['hashes'].items():assert digest(HERE.parent/'noise_training'/name)==sha
    rng=np.random.default_rng(149000)
    order=np.stack([rng.permutation(LEVELS) for _ in range(576)])
    scale=order[:,np.minimum(np.arange(5001)//1250,3)]
    x=raw+sd*rng.standard_normal(raw.shape)*scale[:,:,None]
    actual=scale[:,10:-20:10]
    q=quality(x,sd)
    alt=x[:1].copy();alt[:,2501:]=0.
    np.testing.assert_array_equal(quality(alt,sd)[0,:250],q[0,:250])
    scores,gate=augment.predict(x)
    p=scores[:2]
    assert q.shape==actual.shape==y.shape==gate.shape
    assert np.isfinite(p).all() and np.isfinite(q).all()
    np.savez_compressed(HERE/'measurements.npz',quality=q,order=order,scale=actual,truth=y,gate=gate,
        augmented=p[0],clean=p[1],sd=sd)
    print('Data checked',int(y[:N].sum()),int(y[N:].sum()),flush=True)

def draw_weights():
    rng=np.random.default_rng(9192192)
    return [np.vstack([np.ones(n,dtype=int),rng.multinomial(n,np.ones(n)/n,5000)]) for n in (192,384)]

def cutoff(p,y,g,mask,w):
    neg=~y&g&mask
    order=np.argsort(-p[neg])
    vals=p[neg][order];ids=np.where(neg)[0][order]
    k=(w@mask.sum(axis=1))//1000
    assert min(k)>0
    n=1024
    while n<=len(order):
        cumulative=np.cumsum(w[:,ids[:n]],axis=1)
        if np.all(cumulative[:,-1]>k):break
        n*=2
    assert n<=len(order)
    idx=np.array([np.searchsorted(row,num,side='right') for row,num in zip(cumulative,k)])
    return vals[idx]

def counts(p,y,g,mask,t,w):
    def count(allowed):
        v=np.zeros(len(w),dtype='int64')
        for i,m in enumerate(allowed):
            s=np.sort(p[i,m])
            if len(s)>0:v+=w[:,i]*(len(s)-np.searchsorted(s,t,side='right'))
        return v
    return count(y&mask&g),count(~y&mask&g)

def score():
    with np.load(HERE/'measurements.npz') as z:
        y=z['truth'];gate=z['gate'];actual=z['scale'];q=z['quality']
        points=dict(augmented=z['augmented'],clean=z['clean'])
    labels=dict(blind=np.digitize(q,BIN),oracle=np.digitize(actual,BIN),single=np.zeros_like(y,dtype=int))
    groups={'adaptive':('blind',['clean','augmented','augmented']),
            'all_aug':('blind',['augmented']*3),'all_clean':('blind',['clean']*3),
            'fixed_aug':('single',['augmented']),'fixed_clean':('single',['clean']),
            'known_level':('oracle',['clean','augmented','augmented'])}
    wc,wt=draw_weights()
    den=wt@y[N:].sum(axis=1)
    cache={};rows=[];cuts=[];draws=[];alarms=[];detail=[]
    for name,(label,models) in groups.items():
        tp=np.zeros(len(wt));fp=np.zeros(len(wt))
        decisions=np.zeros_like(y[N:])
        for j,model in enumerate(models):
            key=(label,j,model)
            mask=labels[label]==j
            p=points[model]
            if key not in cache:
                t=cutoff(p[:N],y[:N],gate[:N],mask[:N],wc)
                hits,false=counts(p[N:],y[N:],gate[N:],mask[N:],t,wt)
                cache[key]=(t,hits,false)
            t,hits,false=cache[key]
            cuts.append(dict(method=name,group=j,model=model,threshold=t[0],calibration=int(mask[:N].sum()),evaluation=int(mask[N:].sum())))
            decisions|=mask[N:]&gate[N:]&(p[N:]>t[0])
            tp+=hits;fp+=false
        alarms.append(decisions)
        assert tp[0]==np.sum(decisions&y[N:]) and fp[0]==np.sum(decisions&~y[N:])
        curves=np.stack((tp,fp,tp/den,100*fp/y[N:].size),axis=1)
        draws.append(curves)
        rows.append(dict(method=name,hits=int(tp[0]),false=int(fp[0]),recall=curves[0,2],per100=curves[0,3]))
        for level in LEVELS:
            keep=actual[N:]==level
            detail.append(dict(method=name,level=level,events=int(np.sum(keep&y[N:])),
                            hits=int(np.sum(keep&y[N:]&decisions)),false=int(np.sum(keep&~y[N:]&decisions))))
    confusion=[]
    for lev in LEVELS:
        t=labels['blind'][N:][actual[N:]==lev]
        confusion.append(np.bincount(t,minlength=3).tolist())
    result=dict(calibration=int(y[:N].sum()),evaluation=int(y[N:].sum()),confusion=confusion,comparisons={})
    for j,tag in enumerate(groups):
        if not j:continue
        d=draws[0]-draws[j]
        result['comparisons'][tag]=dict(recall=assess.summary(d[:,2]),per100=assess.summary(d[:,3]))
    (HERE/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    for name,table in [('metrics',rows),('cutoffs',cuts),('detail',detail)]:
        with (HERE/f'{name}.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=table[0]);w.writeheader();w.writerows(table)
    np.savez_compressed(HERE/'decisions.npz',methods=list(groups),draws=draws,alarms=alarms)
    print(result['comparisons']['all_aug'],flush=True)

if __name__=='__main__':
    if '--score-only' not in sys.argv:simulate()
    score()
