"""Build the high-resolution variant from the same solver and save paired batches."""
from pathlib import Path
import json, sys, subprocess, tempfile, concurrent.futures, hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent.parent))
from flow import Flow,np

EPS=[.10,0.,.2,.3]
def compile_solver():
    s=(HERE.parent/'solver.cu').read_text()
    for a,b in [('h=0.02, N=64','h=0.01, N=96'),('n=64, w=33','n=96, w=49'),('h=.02','h=.01'),
                ('burn*50','burn*100'),('duration*50','duration*100'),('i%5','i%10'),('i/5','i/10')]:
        assert s.count(a)==(2 if a=='duration*50' else 1)
        s=s.replace(a,b)
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        source=Path(tmp)/'fine.cu';source.write_text(s)
        subprocess.run(['nvcc','-O3','-gencode','arch=compute_60,code=sm_60','-gencode','arch=compute_70,code=sm_70',
                        str(source),'-lcufft','-o',str(HERE/'fine')],check=True)

def integrate(dev,seeds,eps,burn,duration):
    model=Flow(96,.01,eps)
    with tempfile.TemporaryDirectory(dir=HERE) as tmp:
        src,dst=Path(tmp)/'start.bin',Path(tmp)/'end.bin'
        np.stack([model.initial(int(s)) for s in seeds]).astype('<c16').tofile(src)
        msg=subprocess.check_output([str(HERE/'fine'),str(dev),str(len(seeds)),str(eps),str(burn),str(duration),str(src),str(dst)],text=True).strip()
        result=np.fromfile(dst,dtype='<f8').reshape(duration*10+1,len(seeds),4).transpose(1,0,2)
    assert np.isfinite(result).all()
    print(msg,flush=True)
    return result,msg

def check(dev):
    errors=[]
    for e in EPS:
        seeds=[88,89,90,91]
        data,_=integrate(dev,seeds,e,0,1)
        f=Flow(96,.01,e)
        maxerr=0.
        for i,seed in enumerate(seeds):
            w=f.initial(seed)
            for j in range(11):
                maxerr=max(maxerr,float(np.max(abs(f.observe(w)-data[i,j]))))
                for _ in range(10): w=f.step(w)
        assert maxerr<1e-8
        errors.append(maxerr)
    return errors

def batch(dev):
    seeds=np.arange(3000+dev,3096,3)
    for e in EPS:
        dest=HERE/f"fine_{round(e*100):02d}_{dev}.npz"
        if dest.exists():
            with np.load(dest) as z:
                assert np.array_equal(z['seeds'],seeds) and z['eps']==e
                assert z['obs'].shape==(32,5001,4) and z['residual'].max()<.005
            continue
        data,msg=integrate(dev,seeds,e,150,500)
        balance=np.trapezoid(data[:,:,3]-data[:,:,0],axis=1,dx=.1)
        residual=abs(data[:,-1,2]-data[:,0,2]-balance)/np.trapezoid(data[:,:,0],axis=1,dx=.1)
        assert residual.max()<.005
        tmp=dest.with_suffix('.partial.npz')
        np.savez_compressed(tmp,obs=data,seeds=seeds,eps=e,residual=residual,stats=msg,n=96,dt=.01,burn=150,duration=500)
        tmp.replace(dest)
        print(dest.name,residual.max(),flush=True)

if __name__=='__main__':
    compile_solver()
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        errors=list(pool.map(check,range(3)))
        (HERE/'cpu-check.json').write_text(json.dumps(errors))
        print(errors,flush=True)
        list(pool.map(batch,range(3)))
    paths=sorted(HERE.glob('fine_??_?.npz'))
    assert len(paths)==12
    (HERE/'batch.sha256').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n' for p in paths))
