"""Numerical parity with the frozen XGBoost CPU results on clean and noisy windows."""
from forecast import Forecaster,features,read_window,HERE,CHANNELS
import numpy as np,csv,json

def load_batch(folder,group):
    parts=[]
    for i in range(3):
        with np.load(HERE.parent/folder/f'block_{group:02d}_{i}.npz') as b:parts.append(b['obs'])
    return np.stack(parts,axis=1).reshape(96,5001,4)

def example():
    with np.load(HERE.parent/'set_10_0.npz') as p:trace=p['obs'][0]
    with (HERE/'example.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f);w.writerow(['time',*CHANNELS])
        for j in range(1530,1541):w.writerow([j/10,*trace[j]])
    rows=read_window(HERE/'example.csv')
    np.testing.assert_array_equal(rows,trace[1530:1541])
    for invalid in [rows[1:],rows[:-1]+[[float('nan'),0.,0.,0.]],rows[:-1]+[[1,2,3]]]:
        try:features(invalid)
        except ValueError:pass
        else:raise ValueError('Invalid input accepted')

def check(folder,noise,tag,seed,kind):
    raw=load_batch(folder,0)
    sd=json.loads((HERE.parent/'calibration'/'results.json').read_text())['sd']
    obs=raw+np.random.default_rng(seed).standard_normal(raw.shape)*sd*noise
    f=Forecaster(kind,noise)
    with np.load(HERE.parent/folder/f'{tag}_{round(100*noise):02d}.npz') as z:
        idx=list(z['names']).index('peaks_aug' if kind=='augmented' else 'two_peaks')
        score=z['points'][idx];gate=z['gate']
    tests=np.random.default_rng(238).choice(96*498,size=1000,replace=False)
    err=[];n=0
    for pos in tests:
        i,j=divmod(int(pos),498);t=10*(j+1)
        val=f.decide(obs[i,t-10:t+1].tolist())
        assert val['eligible']==gate[i,j]
        if val['eligible']:err.append(abs(val['score']-score[i,j]))
        assert val['alarm']==bool(gate[i,j] and score[i,j]>f.threshold)
        n+=val['alarm']
    print(kind,noise,len(tests),len(err),n,max(err))
    assert max(err)<1.e-6
    return dict(kind=kind,noise=noise,windows=len(tests),eligible=len(err),alarms=n,max_error=max(err))

if __name__=='__main__':
    example()
    checks=[check('calibration',level,'scores',7000192,'clean') for level in [0.,.01,.05]]
    if (HERE.parent/'noise_training'/'metrics.csv').exists():
        checks.extend(check('noise_training',level,'pred',258192,'augmented') for level in [0.,.01,.05,.10])
    (HERE/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
