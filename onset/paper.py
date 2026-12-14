"""Generate the English working paper from frozen result files using ReportLab."""
from pathlib import Path
import sys,os,json,csv
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
sys.path.insert(0,str(ROOT/'agent-memory'/'.runtime'/'pdf'))
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
import numpy as np
import pypdf
W,H=A4;L=51;R=W-L;CW=R-L
DIR=ROOT/'output'/'pdf';DIR.mkdir(exist_ok=True,parents=True)
PDF=DIR/'Forecasting-burst-onset.pdf'
fonts=Path(os.getenv('WINDIR','C:/Windows'))/'Fonts'
for alias,face in [('S','calibri'),('B','calibrib'),('T','georgia'),('I','georgiai'),('M','consola')]:
    pdfmetrics.registerFont(TTFont(alias,str(fonts/(face+'.ttf'))))
pdfmetrics.registerFontFamily('S',normal='S',bold='B',italic='I',boldItalic='B')
ink='#18373b';muted='#476067';green='#006d64';light='#e8f4f1';grid='#d1dfdf';rust='#994523';blue='#3d5788'
c=Canvas(str(PDF),pagesize=A4,pageCompression=1,invariant=1)
c.setTitle('Forecasting burst onset from two future maxima')
c.setAuthor('Homelab research notebook')
c.setSubject('Working paper / two-dimensional Kolmogorov flow')
def txt(x,y,t,f='S',size=11,col=ink,align='left'):
    c.setFont(f,size);c.setFillColor(HexColor(col))
    width=pdfmetrics.stringWidth(str(t),f,size)
    left=x if align=='left' else x-width if align=='right' else x-width/2
    assert left>=0 and left+width<W+1,(t,left,width)
    c.drawString(left,H-y,str(t))
def line(x1,y1,x2,y2,col=grid,w=.65):
    c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x1,H-y1,x2,H-y2)
def rect(x,y,w,h,col):
    c.setFillColor(HexColor(col));c.rect(x,H-y-h,w,h,stroke=0,fill=1)
def point(x,y,r,col):
    c.setFillColor(HexColor(col));c.circle(x,H-y,r,stroke=0,fill=1)
def body(y,s,size=11.4,leading=15.3,x=L,width=CW,color=ink):
    style=ParagraphStyle('p',fontName='S',fontSize=size,leading=leading,textColor=HexColor(color),splitLongWords=False)
    p=Paragraph(s,style)
    _,a=p.wrap(width,H)
    p.drawOn(c,x,H-y-a)
    assert y+a<787,(s[:40],y+a)
    return y+a
def section(y,t):
    txt(L,y,t,'B',14.2,green)
    return y+9
def page(i,title):
    txt(L,36,'HOMELAB    /    COMPUTATIONAL FLUID DYNAMICS','B',9.2,green)
    txt(R,36,'WORKING PAPER     01     /     2026','B',9.2,muted,'right')
    line(L,47,R,47,ink,.9)
    line(L,797,R,797)
    txt(L,813,'Two-dimensional Kolmogorov flow     /     Simulation study     /     Unreviewed draft','S',9,muted)
    txt(R,813,f'{i}   /   8','B',9.4,green,'right')
    c.bookmarkPage('s'+str(i));c.addOutlineEntry(title,'s'+str(i))
    if i>1:txt(L,89,title,'T',22)
def done(end):
    print(c.getPageNumber(),round(end))
    assert end<784
    c.showPage()
def table(y,heads,rows,cols,highlight=-1,step=24):
    rect(L,y,CW,22,ink)
    for i,(t,x) in enumerate(zip(heads,cols)):txt(L+x,y+14.5,t,'B',9.5,'#ffffff','left' if i==0 else 'right')
    y+=22
    for j,row in enumerate(rows):
        if j==highlight:rect(L,y,CW,step,light)
        for i,(t,x) in enumerate(zip(row,cols)):
            f='B' if j==highlight else 'S'
            txt(L+x,y+step*.66,t,f,10.8,ink,'left' if i==0 else 'right')
        y+=step;line(L,y,R,y)
    return y

def read(path):return json.loads((HERE/path).read_text(encoding='utf8'))
def csvrows(path):
    with (HERE/path).open(encoding='utf8') as f:return list(csv.DictReader(f))
def ci(v,digits=4):
    return f'[{v[1]:.{digits}f}, {v[2]:.{digits}f}]'
first=read('results.json');rep=read('replication/results.json');cal=read('calibration/results.json')
primary=rep['contrasts']['binary']['delta']
assert round(primary[0],4)==.0433 and rep['events']==1090
page(1,'Forecasting burst onset')
txt(L,94,'Forecasting burst onset from','T',28)
txt(L,130,'two future maxima','T',28)
txt(L,159,'A controlled comparison in forced two-dimensional flow','S',15,muted)
txt(L,188,'Research note   /   December 2026     •     Computational experiments and AI-assisted analysis','S',10.4,muted)
y=section(225,'Abstract')
y=body(y,'A warning of high dissipation can arrive too late to warn of the onset of a burst. We study a strict timing target in simulated Kolmogorov flow. Each decision asks whether a new burst will start more than one and at most two time units later. The label requires 20 quiet samples before an upcrossing. We derive an equivalent pair of inequalities for two future maxima and use two regression tree ensembles to estimate those maxima from recent observations.')
y=body(y+8,'We compare the resulting score against a binary classifier with the same inputs. An initial test on 302 onsets was inconclusive. In a separate experiment we refitted each method on eight disjoint training sets and evaluated all fits on 384 new trajectories. Across 1,090 onsets, mean average precision (AP) increased from 0.7614 to 0.8047. The paired difference was 0.0433, with a two-way bootstrap interval of [0.0307, 0.0558]. The advantage was smaller against a classifier with twice as many trees. With dissipation history alone, the ordering reversed in the initial test.')
y+=26
rect(L,y,CW,90,light)
for i,(v,label) in enumerate([('384','test trajectories'),('1,090','eligible onsets'),('+0.0433','mean AP difference')]):
    x=L+20+i*161
    txt(x,y+39,v,'T',22,green);txt(x,y+62,label,'S',11,muted)
y=section(y+126,'Scope of the result')
y=body(y,'The result concerns the ranking of warning times for one specified event rule. A change in AP does not specify how many bursts an operator can detect at a fixed false-alarm budget. We therefore also test preselected cutoffs on separate calibration and evaluation trajectories under simulated sensor noise.')
y=body(y+9,'The simulations use idealized two-dimensional dynamics. The study changes both the forcing and numerical resolution between training and testing. It does not establish a causal mechanism, a bound on predictability, or a result about three-dimensional regularity.')
y=body(y+16,'<b>Reading guide.</b> Page 2 gives the exact event rule. Pages 3 and 4 describe the design and replication. Page 5 tests alarm cutoffs. Page 6 tests training with noise. Page 7 tests a causal switching policy. Page 8 provides verification details, limitations and literature.',10.5,14,color=muted)
done(y)

page(2,'When a high value is already too late')
y=body(110,'Let D be the dissipation sampled every 0.1 time units. At each integer decision time t, define D<sub>j</sub> = D(t + 0.1j) and use a threshold c = 0.20. An onset is a sample above c preceded by 20 consecutive samples at or below c. The target is an onset at any j from 11 through 20. A current value D<sub>0</sub> above c precludes a positive label.')
with np.load(HERE/'set_10_0.npz') as z: D=z['obs'][0,:,0]
assert D[1553]>.2 and D[1533:1553].max()<=.2
y+=19
for j in range(2):
    x=L+21+253*j;w=211;h=100
    t=154+j
    txt(x,y+10,'Decision at t = '+str(t),'B',11.7)
    txt(x+w,y+10,['On time','Too late'][j],'B',10.6,[green,rust][j],'right')
    Y=lambda d:y+26+h*(.33-d)/.18
    X=lambda q:x+(q+10)*w/30
    rect(X(0),y+26,w/3,h,'#f9eddf');rect(X(10),y+26,w/3,h,light)
    for val in [.2,.3]:
        line(x,Y(val),x+w,Y(val),muted if val==.2 else grid,.65)
        txt(x-5,Y(val)+3,f'{val:.1f}','S',8.7,muted,'right')
    for k in range(-10,20):line(X(k),Y(D[t*10+k]),X(k+1),Y(D[t*10+k+1]),ink,1.45)
    point(X(1553-t*10),Y(D[1553]),3.5,[green,rust][j])
    for q in [-10,0,10,20]:txt(X(q),y+139,f'{q/10:g}','S',9,muted,'center')
    txt(x+w/2,y+154,'Time relative to decision','S',9,muted,'center')
y=body(y+166,'<b>Figure 1.</b> One simulated onset at 155.3, viewed from two decision times (seed 4000). Vertical axes show dissipation D. Both green intervals contain high dissipation. Only the left panel stays below the threshold in the preceding tan interval. Lines connect samples. The filled point marks the first upcrossing.',10,13.2,color=muted)
y=section(y+31,'An exact reduction for eligible decisions')
y=body(y,'For D<sub>0</sub> at or below c, let h be the last index above c among samples -9 through -1. Set h = -10 when there is none. The earliest feasible onset index is a = max(11, h + 21). All of this information is available at the time of the decision. Define U as the maximum from 1 through a - 1, and V as the maximum from a through 20.')
y+=12;rect(L,y,CW,39,light)
txt(W/2,y+25,'The target is positive exactly when U ≤ c and V > c.','B',13,green,'center')
y=body(y+51,'<b>Proof.</b> If an onset occurs at j, it must satisfy j ≥ a. Every earlier positive index from 1 to j - 1 lies within its required quiet interval. Thus U ≤ c and V > c. Conversely, take the first exceedance at or after a when the inequalities hold. There are no earlier exceedances after t. The previous exceedance before t is at least 21 samples away, so all 20 preceding samples are quiet. This proves the equivalence.')
y=body(y+10,'<b>Prediction.</b> Estimate each maximum with a regression ensemble and rank by the smaller of the two predicted margins, c minus the early maximum and the late maximum minus c. This score is a heuristic. Replacing true maxima by conditional means does not preserve the exact event probability. The proof applies to the true labels only.')
done(y)

page(3,'Simulation and inference design')
y=section(126,'Numerical experiment')
y=body(y,'We simulate incompressible two-dimensional flow on a periodic square of side 2π with viscosity 1/40. Horizontal forcing is [sin(4y) + ε sin(5y)] divided by the square root of 1 + ε². The Fourier pseudospectral vorticity solver uses a two-thirds cutoff and a third-order integrating-factor scheme. Initial vorticity is random in modes with wave number 1 through 5 and normalized to kinetic energy 0.5.')
y=body(y+8,'Training uses ε = 0 on a 64 × 64 grid with a step of 0.02. Primary testing uses ε = 0.10 on a 96 × 96 grid with a step of 0.01. We discard 150 time units, retain another 500, then evaluate 498 integer decisions per trajectory. The first decision needs a full unit of history and the last needs two units of future data for scoring.')
y=section(y+29,'Predictors and controls')
y=body(y,'At each eligible decision, we observe dissipation D, the magnitude A of vorticity mode (1,0), kinetic energy E and forcing power P. Inputs include all four observables at the decision time and at lags of 0.1, 0.2, 0.5 and 1.0, plus 16 changes from lagged values to the present and the earliest possible onset index a. That gives 37 inputs. Future values supply training targets only.')
y=body(y+8,'All tree models use XGBoost [4] version 3.2.0 on CPU, depth 4, learning rate 0.06, L2 penalty 1 and 256 histogram bins. We compare two 240-tree squared-error regressions against logistic classification with 240 trees. Controls use 480 classification trees, direct regression of the smaller true margin, and the late maximum alone. Equal tree counts do not imply equal computation.')
y=section(y+29,'Initial test with a fixed training sample')
y=body(y,'Training used 96 trajectories with 298 onsets. We reused the same 96 new initial conditions across the three evaluation settings. Each row compares the two methods on identical decisions. Intervals resample evaluation trajectories only.')
rows=[]
for key in ['0.1','0.0','0.25']:
    z=first[key];a=z['ap'][0];diff=z['versus']['all_binary']
    rows.append([f'{float(key):.2f}'+(' (primary)' if key=='0.1' else ''),str(z['events']),f'{a-diff[0]:.4f}',f'{a:.4f}',f'{diff[0]:+.4f}',ci(diff)])
y=table(y+12,['Forcing ε','Onsets','Binary AP','Two maxima','Gain','95% interval'],rows,[8,137,213,293,357,482],0)
y=body(y+13,'The prespecified primary interval crossed zero. The finding at ε = 0.25 was secondary. We retained the original test and defined a new replication with fresh data. In a reduced observation setting using only dissipation history, the two-maxima score reached 0.3216 AP versus 0.3425 for classification at ε = 0.10. Access to richer observations matters.',10.8,14.5)
done(y)

page(4,'Replication across training samples')
y=body(109,'The replication used eight disjoint sets of 96 training trajectories and one shared set of 384 new evaluation trajectories. Of 191,232 decisions, 182,961 were eligible. The event count was 1,090. We computed AP for each fit separately and then averaged the eight AP values. Averaging the predictions first would instead evaluate an ensemble.')
y+=25
fits=csvrows('replication/metrics.csv')
txt(L,y,'Average precision across eight training sets','B',12.2)
txt(R,y,'Binary 240     /     Two maxima','S',10,muted,'right')
y+=13
X=lambda x:L+67+(x-.73)*358/.10
for value in [.74,.76,.78,.80,.82]:
    x=X(value);line(x,y,x,y+151,grid)
    txt(x,y+165,f'{value:.2f}','S',9,muted,'center')
for j in range(8):
    yy=y+10+j*19
    a,b=[float(next(row['ap'] for row in fits if int(row['group'])==j and row['model']==key)) for key in ['binary','two_peaks']]
    txt(L,yy+3,'Set '+str(j+1),'S',10.5)
    line(X(a),yy,X(b),yy,'#b4c8c5',1.6)
    rect(X(a)-2.8,yy-2.8,5.6,5.6,blue);point(X(b),yy,3.3,green)
    txt(R,yy+3,f'{b-a:+.4f}','M',9.5,ink,'right')
y=body(y+180,'<b>Figure 2.</b> Squares show the 240-tree classifier. Circles show the two-maxima score. Each difference uses the same holdout set. Dropping any one training set left a mean gain between 0.0423 and 0.0440.',10,13.2,color=muted)
y=section(y+30,'Paired estimates')
rows=[]
for tag,label in [('binary','Binary, 240 trees'),('binary480','Binary, 480 trees'),('margin','Direct margin'),('late_only','Late maximum only'),('two_peaks','Two maxima')]:
    z=rep['models'][tag];v=rep['contrasts'].get(tag,{}).get('delta')
    rows.append([label,f"{z['ap'][0]:.4f}",f'{v[0]:+.4f}' if v else 'ref.',ci(v) if v else '',f"{z['hits']:,.1f}",f"{z['false']:,.1f}"])
y=table(y+3,['Method','AP','Gain','95% interval','Hits','False alarms'],rows,[8,172,230,350,405,484],4)
y=body(y+10,'Gain is the AP of the two-maxima score minus the AP of each comparator. AP integrates precision across recall increments, grouping ties. The final two columns are mean alarm counts at separate thresholds set on training scores, targeting one false alarm per 100 decision times.',10.2,13.4,color=muted)
y=body(y+10,'For each of 5,000 bootstrap draws, we independently resampled eight training sets and 384 test trajectories with replacement. Every model shared the same test weights. After recomputing AP, we averaged paired differences with the sampled training weights. The central 95% interval describes the mean contrast, conditional on the design. Eight training sets give limited resolution for between-fit uncertainty.',10.9,14.3)
done(y)

page(5,'Alarm thresholds under sensor noise')
y=body(109,'We froze the original models trained on 96 trajectories. We then generated 192 new trajectories to select thresholds and 384 more for evaluation. All used the fine grid and ε = 0.10. Calibration contained 567 onsets and evaluation contained 1,053. No trajectory from either cohort was used for training.')
y=section(y+29,'Separate calibration at each noise level')
y=body(y,'We added independent Gaussian noise to every channel and time sample. The scale is a fraction of each channel’s training standard deviation. For example, a 1% noise level adds a standard deviation of 0.000379 to D. The same noise realization is shared across models, with rescaling across levels. Features and eligibility use noisy measurements. Onsets are always defined from clean data.')
y=body(y+8,'The target was 0.10 false alarms per 100 decision times. We set a separate cutoff for each model on the calibration cohort. We chose the 96th highest eligible negative score and issued an alarm only above this cutoff. The realized false-alarm rates on new trajectories can differ. We count all 498 times per trajectory, including silent decisions.')
data=csvrows('calibration/metrics.csv')
def sel(n,b,m):
    return next(r for r in data if float(r['noise'])==n and float(r['budget'])==b and r['model']==m)
rows=[]
for n in [0.,.01,.05]:
    for m,label in [('binary','Binary, 240'),('two_peaks','Two maxima')]:
        r=sel(n,.1,m)
        rows.append([f'{100*n:.0f}%',label,r['hits'],f"{100*float(r['recall']):.1f}%",r['false'],f"{float(r['per100']):.4f}"])
y=table(y+14,['Noise','Model','Hits','Recall','False alarms','False / 100'],rows,[8,172,226,297,395,483],3,22.5)
y=section(y+31,'Primary operating point')
y=body(y,'At 1% noise, the two-maxima method detected 630 of 1,053 onsets, compared with 557 for the classifier. The gain was 6.93 percentage points, with a paired 95% interval of [1.65, 11.05] percentage points. The gain came with 19 more false alarms. The difference in false alarms per 100 decisions was 0.0099, with interval [-0.0131, 0.0356]. This comparison holds the nominal budget fixed. The observed costs were unequal.')
y=body(y+9,'The intervals use 5,000 paired bootstrap draws of both calibration and evaluation trajectories. We recomputed thresholds on every calibration draw. The trained models remain fixed. At 5% noise, recall dropped to roughly 31% for both methods. The difference was -0.38 percentage points with interval [-5.57, 4.73].')
y=body(y+14,'<b>Robustness limit.</b> The experiment uses additive errors with no drift, delay or correlation across channels. It gives no guarantee of a false-alarm ceiling. A larger measurement error can erase the observed detection advantage.',10.7,14.4,color=muted)
done(y)

page(6,'Training with noisy observations')
y=body(108,'After the loss of sensitivity at 5% noise, we asked whether a training intervention could restore it. We reused the original 96 clean training trajectories. Each produced eight histories, two at each of four noise scales (0%, 1%, 2.5% and 5%). We assigned a weight of one eighth to each copy. Clean targets stayed fixed. Augmented training retained decisions eligible under both clean and observed dissipation.')
y=body(y+10,'We generated 576 fresh trajectories for this follow-up. The first 192, with 538 onsets, supplied cutoffs. The remaining 384 contained 1,081 onsets. We preserved the nominal false-alarm budget from page 5. Separate calibration for each model and noise level uses the noise distribution expected at evaluation.')
y=section(y+28,'Detection at four measurement noise levels')
data=csvrows('noise_training/metrics.csv')
rows=[]
for level in [.05,0.,.01,.10]:
    base=next(r for r in data if r['model']=='peaks_clean' and float(r['noise'])==level)
    alt=next(r for r in data if r['model']=='peaks_aug' and float(r['noise'])==level)
    effect=read('noise_training/results.json')['levels'][str(level)]['effects']['peaks_augmentation']['recall']
    rows.append([f'{level*100:.0f}%',base['hits'],alt['hits'],base['false']+' / '+alt['false'],f'{effect[0]*100:+.2f}',ci([v*100 for v in effect],2)])
y=table(y+4,['Noise','Clean hits','Aug. hits','False alarms','Gain (pp)','95% interval (pp)'],rows,[8,115,184,275,349,483],0)
y=body(y+10,'Both methods estimate the two maxima. Clean and augmented refer to training, while the first column sets the test noise. False alarms appear in clean / augmented order. Gains are recall differences in percentage points. The 5% row was designated as primary before generating this cohort.',10.2,13.4,color=muted)
y=section(y+29,'More detections with noisy sensors, fewer on clean inputs')
y=body(y,'At 5% noise, augmentation raised recall from 34.32% to 54.76%, an additional 221 onsets. False alarms dropped by 13 in this sample. The difference per 100 decisions had an interval of [-0.0439, 0.0277], so a reduction in false alarms remains uncertain. At zero noise, the augmented model detected 54 fewer onsets. The 10% condition extrapolates beyond the noise seen in training.')
y=body(y+10,'The binary classifier also benefited from noisy training at 5% noise. Its detection count rose from 427 to 612, with 214 false alarms after augmentation. Comparing both augmented models, the two-maxima score detected 20 fewer onsets with 21 fewer false alarms. The recall difference was -1.85 percentage points with interval [-7.30, 3.94]. These data support noise-aware training more clearly than a preference for either model at this noise level.')
y=body(y+12,'Intervals again use 5,000 paired draws from the calibration and evaluation cohorts. Training is fixed. Changes in row count, filtering and histogram cut points can contribute to the intervention effect.',10.6,14.1,color=muted)
done(y)

page(7,'Switching models without a noise label')
y=body(110,'A final follow-up removed advance knowledge of sensor quality. Each new trajectory contained four 125-unit segments. We randomly permuted noise scales of 0%, 1%, 5% and 10% across the segments of each trajectory. We kept the measurement history across boundaries. Calibration used 192 fresh trajectories with 581 onsets. Evaluation used another 384 with 1,076 onsets.')
y=section(y+30,'An estimate using only recent measurements')
y=body(y,'Normalize each of the four channels by its training standard deviation. For each channel take the nine second differences of the 11 most recent samples, including the decision time. Let q equal the median absolute value of these 36 differences divided by 0.67448975 times the square root of six. The factor comes from the absolute median of a zero-mean Gaussian and the variance of the second difference of independent errors.')
y=body(y+9,'For q below 0.025 we use the clean model. Otherwise we use the augmented model. We calibrate a separate cutoff in each of three bins split at 0.025 and 0.075. Each bin targets 0.10 false alarms per 100 decisions. The reference baseline uses the augmented model everywhere and the same three bins for cutoff calibration.')
y=section(y+29,'Results on 191,232 evaluation times')
a=csvrows('adaptive/metrics.csv')
rows=[]
for tag,label in [('adaptive','Switch on estimated noise'),('all_aug','Augmented, three cutoffs'),('all_clean','Clean, three cutoffs'),('fixed_aug','Augmented, one cutoff'),('fixed_clean','Clean, one cutoff'),('known_level','Switch on true noise')]:
    item=next(r for r in a if r['method']==tag)
    rows.append([label,item['hits'],item['false'],f"{100*float(item['recall']):.2f}%",f"{float(item['per100']):.4f}"])
y=table(y+6,['Policy','Hits','False alarms','Recall','False / 100'],rows,[8,250,331,404,481],0,22.5)
y=body(y+14,'The primary contrast was 29 additional detected onsets and five additional false alarms. The recall difference was 2.70 percentage points [0.18, 6.43]. The false-alarm difference per 100 decision times was 0.0026 [-0.0089, 0.0173]. The 5,000 paired bootstrap draws recalibrated the bin exposures and cutoffs as well as resampling evaluation trajectories.')
y=body(y+9,'The lower recall bound is close to zero. Real signal curvature can mimic noise, and successive second differences share samples. The reference using true noise levels is a fixed policy with its own cutoffs, so a slightly higher measured recall for the adaptive policy implies no advantage over a theoretically optimal rule.')
y=body(y+11,'<b>Local replay.</b> Run python -B demo/adaptive.py for one 11-sample forecast, or python -B adaptive/check.py to audit the recorded experiment. The replay uses no future samples.',10.4,13.8,color=muted)
done(y)

page(8,'Verification, limitations and provenance')
y=section(122,'Independent checks')
y=body(y,'The solver uses double-precision cuFFT on one V100 and two P100 GPUs. For four initial states on each device, the four observables agreed with a SciPy CPU implementation to within 10<super>-8</super> over the first time unit. Every archived trajectory passed the relative energy-balance check. Agreement over a short interval does not imply pointwise agreement after long chaotic evolution.')
y=body(y+8,'We checked 2,310 synthetic timing cases, including ties at the threshold. An independent scan reconstructed onsets and eligible decisions from raw dissipation. Replacing the future with an extreme constant left earlier input features unchanged. An independent ranking implementation checked 73 full-sample AP values and 40 weighted replicates. The largest absolute discrepancy was below 10<super>-12</super>. For the separate alarm study, we verified 225 cutoff and alarm calculations by explicitly duplicating trajectories.')
y=section(y+28,'Interpretation and limits')
y=body(y,'Prior work identified precursors of extreme dissipation in Kolmogorov flow [1], considered maxima over a future interval [2], and studied machine learning for extreme-event prediction [3]. Our comparison uses a specific requirement for a quiet history and a bounded lead time. The decomposition is elementary. Its measured value depends on the ranking task, available observations, resolution and model family. We make no claim of priority or universal performance.')
y=body(y+8,'Protocols were recorded locally before their respective simulations. They were not registered with an independent repository. Controls and multiple noise levels are secondary. The uncertainty intervals do not cover model selection or structural error in the simulator. The scripts, simulated observations and predictions remain available for independent checks.')
y=section(y+28,'Reproduction from the companion archive')
y=body(y,'From the onset directory, run the checks below. The first reads the original and replication cohorts. The next two check the fixed-noise experiments. Use REPRODUCE.md for the exact folder layout, resampling seeds, dependencies and GPU generation steps.',10.7,14.1)
rect(L,y+8,CW,56,light)
txt(L+11,y+25,'python -B audit.py','M',10,ink)
txt(L+11,y+40,'python -B calibration/check.py','M',10,ink)
txt(L+11,y+54,'python -B noise_training/check.py','M',10,ink)
y=section(y+92,'Selected references')
refs=[
('M. Farazmand and T. P. Sapsis (2017). A variational approach to probing extreme events in turbulent dynamical systems. Science Advances 3, e1701533.','https://doi.org/10.1126/sciadv.1701533'),
('M. Farazmand and T. P. Sapsis (2019). Closed-loop adaptive control of extreme events in a turbulent flow. Physical Review E 100, 033110.','https://doi.org/10.1103/PhysRevE.100.033110'),
('S. Guth and T. P. Sapsis (2019). Machine learning predictors of extreme events occurring in complex dynamical systems. Entropy 21, 925.','https://doi.org/10.3390/e21100925'),
('T. Chen and C. Guestrin (2016). A scalable tree boosting system (XGBoost). arXiv 1603.02754.','https://arxiv.org/abs/1603.02754')]
for i,(t,link) in enumerate(refs,1):
    y=body(y,f'<a href="{link}" color="{green}">[{i}] {t}</a>',9.7,12.1)+4
done(y)
c.save()
doc=pypdf.PdfReader(str(PDF))
assert len(doc.pages)==8
for j,p in enumerate(doc.pages):
    text=p.extract_text()
    assert len(text)>950 and 'HOMELAB' in text
    print(j+1,len(text))
assert '0.0433' in doc.pages[0].extract_text()
print(PDF,PDF.stat().st_size)

