"""New paired holdout, same 96² solver, no threshold or model search."""
from pathlib import Path
import sys, hashlib, concurrent.futures as cf, json
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'scale'/'refinement'))
import launch_fine as solver
from launch_fine import np

EPS=[.10,0.,.25]
def group(dev):
    seeds=np.arange(4000+dev,4096,3)
    for e in EPS:
        p=HERE/f'set_{round(100*e):02d}_{dev}.npz'
        if p.exists():
            with np.load(p) as f:
                assert np.array_equal(f['seeds'],seeds) and f['eps']==e and f['obs'].shape==(32,5001,4)
            continue
        x,msg=solver.integrate(dev,seeds,e,150,500)
        integral=np.trapezoid(x[:,:,3]-x[:,:,0],dx=.1,axis=1)
        residual=np.abs(x[:,-1,2]-x[:,0,2]-integral)/np.trapezoid(x[:,:,0],dx=.1,axis=1)
        assert residual.max()<.005 and np.isfinite(x).all()
        tmp=p.with_suffix('.partial.npz')
        np.savez_compressed(tmp,obs=x,seeds=seeds,eps=e,residual=residual,n=96,dt=.01,burn=150,duration=500,stats=msg)
        tmp.replace(p)
        print(p.name,residual.max(),flush=True)
if __name__=='__main__':
    solver.EPS=EPS
    solver.compile_solver()
    with cf.ThreadPoolExecutor(3) as pool:
        errs=list(pool.map(solver.check,range(3)))
        (HERE/'cpu-check.json').write_text(json.dumps(errs))
        print(errs,flush=True)
        list(pool.map(group,range(3)))
    files=sorted(HERE.glob('set_??_?.npz'))
    assert len(files)==9
    (HERE/'batch.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in files))
