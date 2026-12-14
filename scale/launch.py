"""Use three free GPUs concurrently and check the short-run CPU reference first."""
from pathlib import Path
import concurrent.futures as cf
import os, sys, json, subprocess, tempfile, argparse, time
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from flow import np, Flow

def integrate(dev,seeds,eps,burn,duration):
    model = Flow(64,.02,eps)
    initial = np.stack([model.initial(int(s)) for s in seeds])
    with tempfile.TemporaryDirectory(dir=HERE) as temp:
        src, dst = Path(temp)/"start.bin", Path(temp)/"end.bin"
        initial.astype("<c16").tofile(src)
        stats=subprocess.check_output([str(HERE/"solver"), str(dev), str(len(seeds)),
            str(eps), str(burn), str(duration), str(src), str(dst)],text=True).strip()
        result=np.fromfile(dst,dtype="<f8").reshape(duration*10+1,len(seeds),4).transpose(1,0,2)
    assert np.isfinite(result).all()
    print(stats,flush=True)
    return result,stats

def verify(dev):
    largest=0.
    for eps in (0.,.10):
        seeds=[71,72,73,74]
        result,_=integrate(dev,seeds,eps,0,1)
        f=Flow(64,.02,eps)
        for i,seed in enumerate(seeds):
            w=f.initial(seed)
            for j in range(11):
                error=np.max(abs(f.observe(w)-result[i,j]))
                largest=max(largest,float(error))
                for _ in range(5):w=f.step(w)
    assert largest<1.e-8,largest
    return largest

def work(dev):
    for label,first,eps in (("fit",1000,0.), ("test",2000,.10), ("base",2000,0.)):
        path=HERE/f"{label}_{dev}.npz"
        if path.exists():
            with np.load(path) as d:
                assert np.array_equal(d["seeds"],np.arange(first+dev,first+96,3))
                assert d["obs"].shape==(32,5001,4) and d["eps"]==eps
            continue
        seeds=np.arange(first+dev,first+96,3)
        data,stats=integrate(dev,seeds,eps,150,500)
        balance=np.trapezoid(data[:,:,3]-data[:,:,0],axis=1,dx=.1)
        residual=abs(data[:,-1,2]-data[:,0,2]-balance)/np.trapezoid(data[:,:,0],axis=1,dx=.1)
        assert residual.max()<.005
        temp=path.with_suffix(".incomplete.npz")
        np.savez_compressed(temp,obs=data,eps=eps,seeds=seeds,residual=residual,stats=stats)
        temp.replace(path)
        print(path.name, "energy residual max", residual.max(),flush=True)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--check-only", action="store_true")
    options=parser.parse_args()
    with cf.ThreadPoolExecutor(3) as pool:
        errors=list(pool.map(verify,range(3)))
        print("max errors",errors,flush=True)
        (HERE/"cpu-check.json").write_text(json.dumps(errors))
        if not options.check_only:
            list(pool.map(work,range(3)))
