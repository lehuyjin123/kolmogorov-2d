"""Local, standard-library reader for the two numeric XGBoost regressors in this study only."""
from pathlib import Path
import json,csv,struct,math,hashlib,argparse
HERE=Path(__file__).resolve().parent
PACK=struct.Struct('<f')
CHANNELS=['D','A','E','P']

def f32(v):
    return PACK.unpack(PACK.pack(v))[0]

def features(rows):
    if len(rows)!=11:raise ValueError('Expected 11 consecutive samples, oldest first.')
    if any(len(r)!=4 or any(type(v) not in (int,float) or not math.isfinite(v) for v in r) for r in rows):
        raise ValueError('Each sample must contain four finite numbers D, A, E, P.')
    now=rows[-1]
    h=max([i-10 for i in range(1,10) if rows[i][0]>.20],default=-10)
    a=max(11,h+21)
    x=[];names=[]
    for k in [0,1,2,5,10]:
        prev=rows[10-k];x.extend(prev)
        names.extend(f'{f}_lag{k}' for f in CHANNELS)
        if k:
            x.extend(v-w for v,w in zip(now,prev))
            names.extend(f'd{f}_lag{k}' for f in CHANNELS)
    x.append(a);names.append('earliest_step')
    return names,[f32(v) for v in x]

class Trees:
    def __init__(self,path,digest):
        blob=path.read_bytes()
        if hashlib.sha256(blob).hexdigest()!=digest:raise ValueError(f'Digest mismatch for {path.name}')
        m=json.loads(blob)['learner']
        if m['objective']['name']!='reg:squarederror':raise ValueError('Expected squared-error regression.')
        self.names=m['feature_names']
        self.base=f32(float(m['learner_model_param']['base_score'].strip('[]')))
        self.trees=[]
        for t in m['gradient_booster']['model']['trees']:
            if any(t['split_type']):raise ValueError('Numeric splits only.')
            tree=list(zip(t['left_children'],t['right_children'],t['split_indices'],map(f32,t['split_conditions'])))
            self.trees.append(tree)
        if len(self.trees)!=240:raise ValueError('Unexpected number of trees.')

    def predict(self,x):
        v=self.base
        for tree in self.trees:
            i=0
            while True:
                left,right,col,cut=tree[i]
                if left<0:
                    v=f32(v+cut)
                    break
                i=left if x[col]<cut else right
        return v

class Forecaster:
    def __init__(self,kind='clean',noise=.01):
        root=HERE.parent
        if kind=='clean':
            meta=json.loads((root/'locked.json').read_text())['files']
            paths=[root/'models'/f'all_{k}.json' for k in ['U','V']]
            metrics=root/'calibration'/'metrics.csv'
            key='two_peaks'
        elif kind=='augmented':
            folder=root/'noise_training'
            meta=json.loads((folder/'training.json').read_text())['hashes']
            paths=[folder/f'aug_{k}.json' for k in ['U','V']]
            metrics=folder/'metrics.csv'
            key='peaks_aug'
        else:raise ValueError('Unknown model.')
        self.u,self.v=[Trees(p,meta[p.name]) for p in paths]
        self.kind=kind;self.noise=noise
        with metrics.open(encoding='utf8') as f:
            choices=[float(r['threshold']) for r in csv.DictReader(f) if r['model']==key and float(r['noise'])==noise
                     and float(r.get('budget','.1'))==.1]
        if len(choices)!=1:raise ValueError('No cutoff for this noise level and model.')
        self.threshold=choices[0]

    def decide(self,rows):
        names,x=features(rows)
        if names!=self.u.names or names!=self.v.names:raise ValueError('Feature order mismatch.')
        eligible=rows[-1][0]<=.20
        result=dict(model=self.kind,noise=self.noise,eligible=eligible,threshold=self.threshold,alarm=False)
        if eligible:
            u=self.u.predict(x);v=self.v.predict(x)
            s=min(.2-u,v-.2)
            result.update(earliest_step=int(x[-1]),predicted_early_max=u,predicted_late_max=v,score=s,alarm=s>self.threshold)
        return result

def read_window(path):
    with path.open(encoding='utf8') as f:
        table=csv.DictReader(f)
        if table.fieldnames!=['time']+CHANNELS:raise ValueError('Expected time,D,A,E,P')
        rows=list(table)
    times=[float(r['time']) for r in rows]
    if len(times)!=11 or not all(math.isfinite(v) for v in times) or any(abs(t-s-.1)>1e-8 for s,t in zip(times,times[1:])):
        raise ValueError('Expected 11 ordered timestamps spaced by 0.1.')
    if abs(times[-1]-round(times[-1]))>1e-8:raise ValueError('End at an integer decision time.')
    return [[float(r[k]) for k in CHANNELS] for r in rows]

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv',nargs='?',type=Path,default=HERE/'example.csv')
    p.add_argument('--model',choices=['clean','augmented'],default='clean')
    p.add_argument('--noise',type=float,default=0.)
    a=p.parse_args()
    f=Forecaster(a.model,a.noise)
    print(json.dumps(f.decide(read_window(a.csv)),indent=2,allow_nan=False))
