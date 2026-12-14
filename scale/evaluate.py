"""GPU scale-up, frozen classifiers and paired train + evaluation bootstrap."""
from pathlib import Path
import json, os, sys, hashlib, argparse, time
from concurrent.futures import ProcessPoolExecutor
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
for key in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[key]="1"
from analyze import features, np, logistic, scores, average_precision, read
from audit import direct_labels
from scipy.special import expit


def load(group):
    pieces=[]
    for i in range(3):
        path=HERE/f"{group}_{i}.npz"
        first=1000 if group=="fit" else 2000
        with np.load(path,allow_pickle=False) as z:
            assert z["eps"]==(.1 if group=="test" else 0.)
            assert np.array_equal(z["seeds"], np.arange(first+i,first+96,3))
            pieces.append(z["obs"])
    raw=np.stack(pieces,axis=1).reshape(96,5001,4)
    assert np.isfinite(raw).all()
    loss=np.trapezoid(raw[:,:,0],axis=1,dx=.1)
    gain=np.trapezoid(raw[:,:,3],axis=1,dx=.1)
    residual=np.abs(raw[:,-1,2]-raw[:,0,2]+loss-gain)/loss
    assert residual.max()<.005
    return raw,float(residual.max())


def transform(raw):
    X,y=(np.stack(item) for item in zip(*map(features,raw)))
    D=raw[:,10:-20:10,0]
    X=np.concatenate((X,D[:,:,None],(D-raw[:,:-30:10,0])[:,:,None]),axis=2)
    assert X.shape==(*y.shape,4) and y.shape[1]==498
    gate=D<=.20
    for obs,v in zip(raw,y):
        assert set(np.flatnonzero(v)+1)==direct_labels(obs[:,0])
    assert np.all(gate[y])
    return X,y,gate


def frozen(train,test):
    X,y,g=train
    Z,w,e=test
    result={}
    for name,i,j in (("whole",False,False),("filtered",False,True),("eligible",True,True)):
        train_mask=g if i else np.ones_like(g)
        test_mask=e if j else np.ones_like(e)
        values={}
        for tag,cols in (("A",[0]),("A_loss",[0,1]),("D_dD",[2,3]),("D_dD_A",[2,3,0]),("full",[2,3,0,1])):
            model=logistic(X[train_mask][:,cols],y[train_mask])
            preds=scores(Z[:,:,cols],model)
            ap=average_precision(w,preds,np.ones((1,len(w)),dtype=int),test_mask)[0]
            labels=w[test_mask][np.argsort(-preds[test_mask])]
            hits=np.flatnonzero(labels)+1
            np.testing.assert_allclose(np.mean(np.arange(1,len(hits)+1)/hits),ap,rtol=1e-11)
            values[tag]=float(ap)
        values["delta"]=values["A_loss"]-values["A"]
        values["delta_given_D"]=values["full"]-values["D_dD_A"]
        result[name]=values
    return result


def setup():
    global bank
    bank={k:transform(load(k)[0]) for k in ("fit","test","base")}


def draw(item):
    tw,vw=item
    x,y,gate=bank["fit"]
    ids=np.repeat(np.arange(len(tw)),tw)
    tx=x[ids];ty=y[ids];tg=gate[ids]
    results=[]
    for mask in (tg,np.ones_like(tg)):
        fitted=[logistic(tx[mask][:,:i],ty[mask]) for i in (1,2)]
        for key in ("test","base"):
            z,l,g=bank[key]
            pred=[scores(z,m) for m in fitted]
            filters=[g] if mask is tg else [g,None]
            for evaluation in filters:
                a,b=[float(average_precision(l,p,vw[None,:],evaluation)[0]) for p in pred]
                results.append(b-a)
    return results


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=2)
    parser.add_argument("--verify-only",action="store_true")
    args=parser.parse_args()
    assert max(json.loads((HERE/"cpu-check.json").read_text()))<1e-8
    for row in (HERE/"batch.sha256").read_text().splitlines():
        digest,name=row.split()
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==digest
    setup()
    result={"counts":{}}
    for name,(_,y,g) in bank.items():
        result["counts"][name]=dict(events=int(y.sum()),eligible=int(g.sum()),total=y.size,
            max_relative_residual=load(name)[1])
    original=transform(np.stack([read("fit",i,0.) for i in range(100,106)]))
    for test in ("test","base"):
        result[test]=frozen(bank["fit"],bank[test])
        result[test+"_old"]=frozen(original,bank[test])
    print(result["counts"],result["test"]["eligible"],flush=True)
    if args.verify_only:
        if (HERE/"results.json").exists():
            other=json.loads((HERE/"results.json").read_text())
            for group in ("test","base","test_old","base_old"):
                for mode in result[group]:
                    for k,val in result[group][mode].items():
                        if abs(val-other[group][mode][k])>1e-7:raise ValueError((group,mode,k))
        return
    labels=(("test","eligible"),("base","eligible"),("test","filtered"),("test","whole"),
            ("base","filtered"),("base","whole"))
    rng=np.random.default_rng(26121396)
    weights=rng.multinomial(96,np.ones(96)/96,size=(2000,2))
    start=time.time()
    with ProcessPoolExecutor(args.workers,initializer=setup) as pool:
        values=[]
        for i,r in enumerate(pool.map(draw,weights,chunksize=8)):
            values.append(r)
            if i%200==199: print(i+1,round(time.time()-start,1),flush=True)
    v=np.array(values)
    assert np.isfinite(v).all() and v.shape==(2000,6)
    for (name,mode),d in zip(labels,v.T):
        result[name][mode]["CI"]=np.quantile(d,[.025,.975]).tolist()
    (HERE/"results.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    np.savez_compressed(HERE/"bootstrap.npz",values=v,labels=labels)
    print("complete",result["test"]["eligible"],flush=True)


if __name__=="__main__":main()
