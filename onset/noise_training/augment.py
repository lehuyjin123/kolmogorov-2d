"""Weighted noisy histories, clean future targets, fixed model complexity."""
from collect_new import bind,HERE,sim,new_plan
import sys,json,hashlib
sys.path.insert(0,str(HERE.parent))
from fit import np,xgb,PARAMS,C,load,labels,observe,forest,matrix,digest
import assess,csv
N=192
LEVELS=[.05,0.,.01,.10]
METHODS=['peaks_aug','peaks_clean','binary_aug','binary_clean']
def train():
    x,_=load('fit')
    sd=x.std(axis=(0,1))
    _,y,g,u,v=labels(x)
    rng=np.random.default_rng(827005)
    arrays=[];targets=[]
    for factor in [0.,.01,.025,.05]*2:
        noisy=x+sd*factor*rng.standard_normal(x.shape)
        features,names=observe(noisy,'all')
        gate=g&(noisy[:,10:-20:10,0]<=C)
        arrays.append(features[gate])
        targets.append(np.stack([y[gate],u[gate],v[gate]]))
    dm=matrix(np.concatenate(arrays),names)
    all_targets=np.concatenate(targets,axis=1)
    dm.set_weight(np.full(dm.num_row(),.125))
    info=dict(sd=sd.tolist(),events=int(all_targets[0].sum()),n=int(dm.num_row()),hashes={},params=PARAMS)
    for i,name in enumerate(['binary','U','V']):
        dm.set_label(all_targets[i].astype(np.float32))
        model=xgb.train(dict(PARAMS,objective='binary:logistic' if i==0 else 'reg:squarederror'),dm,num_boost_round=240)
        path=HERE/f'aug_{name}.json'
        model.save_model(path)
        info['hashes'][path.name]=digest(path)
        print(name,'ok',flush=True)
    (HERE/'training.json').write_text(json.dumps(info,indent=2)+'\n')

def predict(noisy):
    z,names=observe(noisy,'all')
    dm=matrix(z.reshape(-1,len(names)),names)
    models={}
    for name in ['binary','U','V']:
        m=xgb.Booster()
        m.load_model(HERE/f'aug_{name}.json')
        m.set_param({'nthread':6,'device':'cpu'})
        models['aug',name]=m.predict(dm,output_margin=True).astype(float)
        models['clean',name]=forest(name,'all',dm)
    points=[]
    for key in ['aug','clean']:points.append(np.minimum(C-models[key,'U'],models[key,'V']-C))
    for key in ['aug','clean']:points.append(models[key,'binary'])
    return np.stack(points).reshape(4,len(noisy),498),noisy[:,10:-20:10,0]<=C

def sample():
    rng=np.random.default_rng(198000)
    return [np.vstack([np.ones(n,dtype=int),rng.multinomial(n,np.ones(n)/n,5000)]) for n in [192,384]]
def test():
    bind()
    assess.HERE=HERE;assess.BUDGETS=[.1];assess.bind=bind
    x,y,sd=assess.input_data()
    info=json.loads((HERE/'training.json').read_text())
    np.testing.assert_allclose(info['sd'],sd)
    for name,sha in info['hashes'].items():assert digest(HERE/name)==sha
    noise=np.random.default_rng(258192).standard_normal(x.shape)*sd
    wc,wt=sample()
    result=dict(cal_events=int(y[:N].sum()),test_events=int(y[N:].sum()),levels={})
    rows=[]
    for level in LEVELS:
        pts,g=predict(x+level*noise)
        draws=[];thresholds=[]
        for name,p in zip(METHODS,pts):
            cuts=assess.thresholds(p[:N],y[:N],g[:N],wc)
            v=assess.metric(p[N:],y[N:],g[N:],cuts,wt)[:,0,:]
            assert np.isfinite(v).all()
            draws.append(v);thresholds.append(cuts[:,0])
            hits,fp,r,f=v[0]
            rows.append(dict(noise=level,model=name,threshold=cuts[0,0],hits=int(hits),false=int(fp),
                             recall=r,per100=f,precision=hits/max(1,hits+fp)))
        effects={}
        for i,j,label in [(0,1,'peaks_augmentation'),(2,3,'binary_augmentation'),(0,2,'family_augmented'),(1,3,'family_clean')]:
            d=draws[i]-draws[j]
            effects[label]=dict(recall=assess.summary(d[:,2]),per100=assess.summary(d[:,3]))
        result['levels'][str(level)]=dict(missed_by_gate=int((y[N:]&~g[N:]).sum()),effects=effects)
        np.savez_compressed(HERE/f'pred_{round(100*level):02d}.npz',names=METHODS,points=pts,truth=y,gate=g,
                            draws=draws,thresholds=thresholds)
        print(level,effects['peaks_augmentation'],flush=True)
    (HERE/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    with (HERE/'metrics.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
if __name__=='__main__':
    if sys.argv[1:] == ['--train']:train()
    elif sys.argv[1:] == ['--test']:test()
    else:raise SystemExit('Specify --train or --test')
