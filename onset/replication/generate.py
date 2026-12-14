"""Produce 8 disjoint 96-run training sets and 384 paired evaluation trajectories."""
from pathlib import Path
import sys,hashlib,json,concurrent.futures as cf,subprocess,time
HERE=Path(__file__).resolve().parent
SCALE=HERE.parent.parent/'scale'
sys.path[:0]=[str(SCALE),str(SCALE/'refinement')]
import launch as coarse
import launch_fine as fine
from launch import np

def temps():
    return list(map(int,subprocess.check_output(['nvidia-smi','--query-gpu=temperature.gpu','--format=csv,noheader,nounits'],text=True).split()))

def plan(group):
    assert 0<=group<12
    train=group<8
    first=5000+96*group if train else 6000+96*(group-8)
    return first,(0. if train else .1),(64 if train else 96),(.02 if train else .01)
def path(group,device):
    return HERE/f'block_{group:02d}_{device}.npz'
def verify(group,device):
    a,e,n,dt=plan(group)
    with np.load(path(group,device),allow_pickle=False) as z:
        assert np.array_equal(z['seeds'],np.arange(a+device,a+96,3))
        assert (z['n'],z['dt'],z['eps'],z['burn'],z['duration'])==(n,dt,e,150,500)
        raw=z['obs']
    assert np.isfinite(raw).all() and raw.shape==(32,5001,4) and np.min(raw[:,:,:3])>=0
    loss=np.trapezoid(raw[:,:,0],axis=1,dx=.1)
    gain=np.trapezoid(raw[:,:,3],axis=1,dx=.1)
    residual=np.abs(raw[:,-1,2]-raw[:,0,2]+loss-gain)/loss
    assert residual.max()<.005
    return raw,float(residual.max())
def work(device):
    for group in range(12):
        a,e,n,dt=plan(group)
        dest=path(group,device)
        if not dest.exists():
            for attempt in range(20):
                if max(temps())<80:break
                time.sleep(10)
            else:raise RuntimeError('Cooling check failed')
            seeds=np.arange(a+device,a+96,3)
            solver=coarse if n==64 else fine
            raw,meta=solver.integrate(device,seeds,e,150,500)
            tmp=dest.with_suffix('.partial.npz')
            np.savez_compressed(tmp,obs=raw,seeds=seeds,n=n,dt=dt,eps=e,burn=150,duration=500,stats=meta)
            tmp.replace(dest)
        _,r=verify(group,device)
        print(dest.name,'residual',r,'temperatures',temps(),flush=True)
def check(device):
    return [coarse.verify(device),fine.check(device)[0]]
if __name__=='__main__':
    fine.EPS=[.10]
    assert (SCALE/'solver').exists() and (SCALE/'refinement'/'fine').exists()
    with cf.ThreadPoolExecutor(3) as pool:
        err=list(pool.map(check,range(3)))
        print(err,flush=True)
        (HERE/'cpu-check.json').write_text(json.dumps(err))
        list(pool.map(work,range(3)))
    paths=sorted(HERE.glob('block_??_?.npz'))
    assert len(paths)==36
    (HERE/'batch.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in paths))
