"""Independent logistic Newton solver, direct event matching and resampling checks."""
from pathlib import Path
import json
from evaluate import np,HERE,load,transform,expit
from scipy.stats import rankdata
from scipy.special import logit

def newton(x,y):
    avg=x.mean(axis=0)
    sd=x.std(axis=0)
    X=np.column_stack([np.ones(len(y)),(x-avg)/sd])
    penalty=np.eye(X.shape[1]);penalty[0,0]=0.
    coef=np.zeros(X.shape[1]);coef[0]=logit(y.mean())
    for i in range(50):
        p=expit(X@coef)
        grad=X.T@(p-y)+penalty@coef
        if np.max(abs(grad))<1e-9:break
        hess=(X.T*(p*(1-p)))@X+penalty
        step=np.linalg.solve(hess,grad)
        def loss(b):
            z=X@b
            return np.sum(np.logaddexp(0,z)-y*z)+.5*b@penalty@b
        for _ in range(40):
            if loss(coef-step)<=loss(coef)+1.e-10:break
            step*=.5
        coef-=step
    assert np.max(abs(grad))<1e-8
    return coef[1:]/sd

def event_check(raw,report):
    x,y,g=transform(raw)
    for one,features,truth in zip(raw,x,y):
        times=np.arange(1,499)
        check=np.array([any(one[k,0]>.2 and max(one[k-20:k,0])<=.2 for k in range(10*t+11,10*t+21)) for t in times])
        assert np.array_equal(truth,check)
        A=one[:,1];D=one[:,0];t=times*10
        np.testing.assert_allclose(features,np.array([A[t],A[t-10]**2-A[t]**2,D[t],D[t]-D[t-10]]).T,atol=1e-12)
    return x,y,g

def ap(score,truth):
    r=rankdata(-score,method='average')
    t=np.sort(r[truth])
    return float(np.mean(np.arange(1,len(t)+1)/t))

def main():
    summary=json.loads((HERE/'results.json').read_text())
    bank={name:event_check(load(name)[0],summary) for name in ['fit','test','base']}
    x,y,g=bank['fit']
    table={};errors=[]
    for name,h in [('whole',np.ones_like(g)),('eligible',g)]:
        table[name]={}
        for tag,cols in [('A',[0]),('A_loss',[0,1]),('D_dD',[2,3]),('D_dD_A',[2,3,0]),('full',[2,3,0,1])]:
            c=newton(x[h][:,cols],y[h])
            table[name][tag]=c.tolist()
            for group in ['test','base']:
                z,q,u=bank[group]
                for mode,mask in ([('whole',np.ones_like(u)),('filtered',u)] if name=='whole' else [('eligible',u)]):
                    val=ap(z[mask][:,cols]@c,q[mask])
                    errors.append(abs(val-summary[group][mode][tag]))
        a,b=table[name]['A_loss']
        assert a<0
        table[name]['coefficient_relative_to_negative_amplitude']=b/abs(a)
    assert max(errors)<1e-6,max(errors)
    with np.load(HERE/'bootstrap.npz') as z:
        assert z['values'].shape==(2000,6)
        draws=z['values']
        for d,(key,name) in zip(draws.T,z['labels']):
            np.testing.assert_allclose(np.quantile(d,[.025,.975]),summary[key][name]['CI'])
        for group,i,j in [('test',0,2),('base',1,4)]:
            table[group+"_fit_effect"]=[summary[group]['eligible']['A_loss']-summary[group]['filtered']['A_loss'],
                                        *np.quantile(draws[:,i]-draws[:,j],[.025,.975]).tolist()]
    table['max_ap_error']=max(errors)
    (HERE/'audit.json').write_text(json.dumps(table,indent=2)+'\n')
    print('Checked',len(errors),'independent AP scores, max error',max(errors))
    print('fit effect',table['test_fit_effect'])
if __name__=='__main__': main()
