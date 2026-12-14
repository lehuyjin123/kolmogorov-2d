"""Prepare paired AP sufficient counts for the 32 confirmation trajectories."""
from pathlib import Path
import sys, json
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from analyze import read,features,scores
from confirm import CONFIRM

rows=[read("confirm",k,.1) for k in CONFIRM]
X,y=(np.stack(t) for t in zip(*map(features,rows)))
M=json.loads((HERE.parent/"metrics.json").read_text())["fit"]["models"]
ref=json.loads((HERE.parent/"confirmation.json").read_text())
gate=np.stack([r[10:-20:10,0]<=.2 for r in rows])
assert y.shape==(32,498) and y.sum()==65 and np.all(gate[y])

def compact(score, mask):
    assert np.unique(score).size==score.size
    v=score[y]
    p=np.nonzero(y)[0]
    tests=(score[None,:,:]>=v[:,None,None]) & mask
    mat=np.column_stack((p,(tests & y).sum(axis=2),tests.sum(axis=2))).astype("<u2")
    return mat

for j in range(3):
    mask=gate if j else np.ones_like(gate)
    extra=M["A_change"] if j!=2 else ref["secondary_control"]["training"]["model"]
    v=np.stack([compact(scores(X,m),mask) for m in (M["A"],extra)])
    z=(v[:,:,1:33].sum(2)/v[:,:,33:].sum(2)).mean(1)
    expected=[ref["all"]["gain"][0],ref["eligible"]["gain"][0],ref["secondary_control"]["gain_over_A"][0]][j]
    assert abs(z[1]-z[0]-expected)<1e-10
    v.tofile(HERE/f"counts{j}.bin")
    print(j,z[1]-z[0])
