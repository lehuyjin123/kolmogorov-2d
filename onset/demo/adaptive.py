"""A causal, standard-library switch between two frozen forecast models."""
from pathlib import Path
import csv,math,statistics,json,argparse
from forecast import HERE,Forecaster,features,read_window

class Adaptive:
    def __init__(self):
        root=HERE.parent
        self.sd=json.loads((root/'noise_training'/'training.json').read_text())['sd']
        self.models={k:Forecaster(k,0.) for k in ['clean','augmented']}
        with (root/'adaptive'/'cutoffs.csv').open(encoding='utf8') as f:
            self.thresholds=[float(r['threshold']) for r in csv.DictReader(f) if r['method']=='adaptive']
        if len(self.thresholds)!=3:raise ValueError('Missing adaptive cutoffs.')

    def decide(self,rows):
        features(rows)
        d=[abs(rows[t][j]/s-2*(rows[t-1][j]/s)+rows[t-2][j]/s)
           for t in range(2,11) for j,s in enumerate(self.sd)]
        q=statistics.median(d)/(.67448975*math.sqrt(6.))
        level=int(q>=.025)+int(q>=.075)
        model=self.models['clean' if level==0 else 'augmented']
        result=model.decide(rows)
        result.pop('noise')
        cutoff=self.thresholds[level]
        result.update(estimated_scale=q,group=level,threshold=cutoff,
                      alarm=result['eligible'] and result['score']>cutoff)
        return result

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('csv',nargs='?',type=Path,default=HERE/'example.csv')
    args=p.parse_args()
    print(json.dumps(Adaptive().decide(read_window(args.csv)),indent=2,allow_nan=False))
