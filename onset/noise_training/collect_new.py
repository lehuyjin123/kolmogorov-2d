"""Separate paired calibration and test trajectories for the noise-training intervention."""
from pathlib import Path
import sys,concurrent.futures as cf,json,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'calibration'))
import collect
from collect import sim
def new_plan(group):
    assert 0<=group<6
    return 8000+96*group,.10,96,.01
def bind():
    collect.plan=new_plan
    collect.HERE=HERE
    collect.bind()
if __name__=='__main__':
    bind()
    with cf.ThreadPoolExecutor(3) as pool:
        errs=list(pool.map(sim.fine.check,range(3)))
        (HERE/'cpu-check.json').write_text(json.dumps(errs))
        list(pool.map(collect.run,range(3)))
    files=sorted(HERE.glob('block_??_?.npz'))
    assert len(files)==18
    (HERE/'batch.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in files))
