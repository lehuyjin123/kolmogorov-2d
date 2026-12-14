"""Fresh calibration and evaluation cohorts for sensor noise tests."""
from pathlib import Path
import sys, concurrent.futures as cf,json,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'replication'))
import generate as sim

def plan(group):
    assert 0<=group<6
    return 7000+96*group,.1,96,.01

def bind():
    sim.HERE=HERE
    sim.plan=plan
    sim.fine.EPS=[.1]
def run(dev):
    import time
    for group in range(6):
        a,e,n,dt=plan(group)
        dest=sim.path(group,dev)
        if not dest.exists():
            for attempt in range(24):
                if max(sim.temps())<79:break
                time.sleep(10)
            else:raise RuntimeError('GPU cooling check failed')
            seeds=sim.np.arange(a+dev,a+96,3)
            raw,meta=sim.fine.integrate(dev,seeds,e,150,500)
            tmp=dest.with_suffix('.partial.npz')
            sim.np.savez_compressed(tmp,obs=raw,seeds=seeds,n=n,dt=dt,eps=e,burn=150,duration=500,stats=meta)
            tmp.replace(dest)
        _,r=sim.verify(group,dev)
        print(dest.name,'residual',r,'temp',sim.temps(),flush=True)
if __name__=='__main__':
    bind()
    with cf.ThreadPoolExecutor(3) as pool:
        errs=list(pool.map(sim.fine.check,range(3)))
        (HERE/'cpu-check.json').write_text(json.dumps(errs))
        list(pool.map(run,range(3)))
    files=sorted(HERE.glob('block_??_?.npz'))
    assert len(files)==18
    (HERE/'batch.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in files))
