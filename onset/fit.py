"""Learn risk using past observations only, on the original 96 training seeds."""
from pathlib import Path
import sys, json, os, hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'scale'))
from evaluate import load,transform,logistic,scores,np
import xgboost as xgb
C=.20
PARAMS=dict(tree_method='hist',max_bin=256,max_depth=4,learning_rate=.06,min_child_weight=1.,
            reg_lambda=1.,subsample=1.,colsample_bytree=1.,nthread=6,device='cpu',seed=1213)
MODELS=['binary','binary480','two_peaks','margin','late_only']
FOLDER=HERE/'models'

def earliest(last9):
    high=last9>C
    h=np.where(high,np.arange(-9,0),-10).max(axis=-1)
    return np.maximum(11,h+21)

def split_label(a,future):
    steps=np.arange(1,21)
    mask=steps<a[...,None]
    u=np.where(mask,future,-np.inf).max(axis=-1)
    v=np.where(~mask,future,-np.inf).max(axis=-1)
    return u,v

def observe(x,mode):
    # Only read t or earlier, irrespective of labels.
    t=np.arange(10,4990,10)
    a=earliest(x[:,t[:,None]+np.arange(-9,0),0])
    fields=['D','A','E','P'] if mode=='all' else ['D']
    rows=[];names=[]
    for lag in [0,1,2,5,10]:
        before=x[:,t-lag,:len(fields)]
        rows.append(before)
        names.extend(f'{f}_lag{lag}' for f in fields)
        if lag:
            rows.append(x[:,t,:len(fields)]-before)
            names.extend(f'd{f}_lag{lag}' for f in fields)
    return np.concatenate(rows+[a[...,None]],axis=-1),names+['earliest_step']

def labels(x):
    t=np.arange(10,4990,10)
    X,y,g=transform(x)
    a=earliest(x[:,t[:,None]+np.arange(-9,0),0])
    u,v=split_label(a,x[:,t[:,None]+np.arange(1,21),0])
    assert np.array_equal(y,(u<=C)&(v>C)&g)
    return X,y,g,u,v

def tests():
    for h in range(-10,0):
        past=np.full(10,.15)
        if h!=-10:past[9+h]=.21
        # Every first exceedance and every possible second exceedance.
        for j in range(1,22):
            for k in range(j,22):
                future=np.full(20,.20)
                if j<=20:future[j-1]=.201
                if k<=20:future[k-1]=.202
                a=earliest(past[:9])
                u,v=split_label(a,future)
                allD=np.r_[past,future]
                direct=any(allD[q]>.2 and np.max(allD[q-20:q])<=.2 for q in range(20,30))
                assert direct==bool((u<=C)&(v>C)),(h,j,k,a)
    print('2,310 boundary cases passed')

def cutoff(score,y,total):
    # Strict exceedance gives no more than the requested number of false positives, ties allowed.
    k=total//100
    return float(np.sort(score[~y])[::-1][k])

def matrix(x,names):
    return xgb.DMatrix(x,feature_names=names,nthread=6)

def forest(kind,mode,dm,truth=None):
    model=FOLDER/f'{mode}_{kind}.json'
    if truth is not None:
        goal='binary:logistic' if kind.startswith('binary') else 'reg:squarederror'
        dm.set_label(truth.astype(np.float32))
        est=xgb.train(dict(PARAMS,objective=goal),dm,num_boost_round=480 if kind=='binary480' else 240)
        est.save_model(model)
    est=xgb.Booster()
    est.load_model(model)
    est.set_param({'nthread':6,'device':'cpu'})
    return est.predict(dm,output_margin=kind.startswith('binary')).astype(float)

def predictions(mode,obs,g,targets=None):
    x,names=observe(obs,mode)
    dm=matrix(x[g],names)
    d={}
    for kind in ['binary','binary480','U','V','margin']:
        truth=None if targets is None else targets[kind][g]
        d[kind]=forest(kind,mode,dm,truth)
    d['two_peaks']=np.minimum(C-d['U'],d['V']-C)
    d['late_only']=d['V']
    return d,names

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def train():
    tests()
    FOLDER.mkdir(exist_ok=True)
    raw,res=load('fit')
    X,y,g,u,v=labels(raw)
    info=dict(version=xgb.__version__,params=PARAMS,n=int(g.sum()),events=int(y.sum()),thresholds={},features={})
    info['linear']=logistic(X[g][:,:2],y[g])
    info['thresholds']['linear']=cutoff(scores(X[g],info['linear']),y[g],y.size)
    targets=dict(binary=y,binary480=y,U=u,V=v,margin=np.minimum(C-u,v-C))
    for mode in ['all','D']:
        copy=raw[:2].copy();copy[:,2501:]=999.
        np.testing.assert_array_equal(observe(copy,mode)[0][:,:250],observe(raw[:2],mode)[0][:,:250])
        d,names=predictions(mode,raw,g,targets)
        info['features'][mode]=names
        for name in MODELS:
            info['thresholds'][mode+'_'+name]=cutoff(d[name],y[g],y.size)
        print(mode,len(names),'features',flush=True)
    info['files']={p.name:digest(p) for p in sorted(FOLDER.glob('*.json'))}
    info['train_files']={p.name:digest(p) for p in sorted((HERE.parent/'scale').glob('fit_?.npz'))}
    (HERE/'locked.json').write_text(json.dumps(info,indent=2,allow_nan=False)+'\n')
    print('Locked models',digest(HERE/'locked.json'))

if __name__=='__main__':train()
