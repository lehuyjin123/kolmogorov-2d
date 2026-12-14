"""Test the standard-library switch against held-out sensor trajectories."""
from adaptive import Adaptive,HERE
from verify import load_batch
import numpy as np,json

def run():
    model=Adaptive()
    rng=np.random.default_rng(149000)
    levels=np.array([0.,.01,.05,.10])
    order=np.stack([rng.permutation(levels) for _ in range(576)])
    noise=rng.standard_normal((576,5001,4))
    folder=HERE.parent/'adaptive'
    with np.load(folder/'measurements.npz') as data:
        quality=data['quality'];gate=data['gate'];clean=data['clean'];aug=data['augmented']
    with np.load(folder/'decisions.npz') as z:
        assert z['methods'][0]=='adaptive'
        alarms=z['alarms'][0]
    count=hits=0;err=0.;groups=[0,0,0]
    for k in range(2,6):
        x=load_batch('adaptive',k)
        start=k*96
        ids=np.arange(start,start+96)
        sig=order[ids][:,np.minimum(np.arange(5001)//1250,3)]
        obs=x+np.array(model.sd)*noise[ids]*sig[:,:,None]
        positions=set(np.flatnonzero(alarms[start-192:start-96].ravel()).tolist())
        positions.update(np.random.default_rng(93+k).choice(96*498,600,replace=False).tolist())
        for pos in positions:
            i,j=divmod(pos,498);r=start+i;t=(j+1)*10
            ans=model.decide(obs[i,t-10:t+1].tolist())
            err=max(err,abs(quality[r,j]-ans['estimated_scale']))
            assert ans['eligible']==gate[r,j] and ans['alarm']==alarms[r-192,j]
            if ans['eligible']:
                assert ans['score']==(clean if ans['group']==0 else aug)[r,j]
            count+=1;hits+=int(ans['alarm']);groups[ans['group']]+=1
    assert err<1.e-12 and hits==int(alarms.sum())
    out=dict(windows=count,all_alarms=hits,max_quality_error=err,groups=groups)
    (HERE/'adaptive-check.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
if __name__=='__main__':run()
