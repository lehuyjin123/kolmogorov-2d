# Clean accuracy and robustness to noise

[Protocol](protocol.md) · [Full table](metrics.csv) · [95% intervals](results.json) · [Forecast demo](../demo/README.md)

Recalibrating cutoffs alone previously failed to restore detection under noise. Here both model families train with eight copies per original trajectory, two at each of 0%, 1%, 2.5% and 5% of each channel's standard deviation. Each copy weighs 1/8. The training set still has 96 independent initial states.

Calibrate separately for each method and noise level on 192 fresh trajectories with 538 onsets. Evaluate on another 384 with 1,081 onsets. The nominal budget is 0.10 false alarms per 100 decisions across 191,232 times. The table compares two versions of the same two-maxima architecture.

| Test noise | Clean training hits | Augmented hits | False alarms, clean → augmented | Recall change, percentage points |
|---|---:|---:|---:|---:|
| **5%** | 371 | 592 | 206 → 193 | **+20.44 [14.53, 26.78]** |
| 0% | 720 | 666 | 201 → 192 | −5.00 [−8.79, −2.62] |
| 1% | 677 | 664 | 209 → 188 | −1.20 [−5.70, 2.97] |
| 10% | 259 | 491 | 197 → 190 | +21.46 [14.78, 25.94] |

**Primary result at 5%.** Recall rose from 34.32% to 54.76%, giving 221 extra hits with 13 fewer false alarms. The interval for false-alarm change per 100 [−0.04393, 0.02772] includes zero. A reduction remains uncertain. On clean measurements augmentation lost 54 hits. Levels share trajectories and rescaled standard normal draws.

**Classifier control.** At 5%, augmenting the 240-tree classifier raised hits from 427 to 612 and reduced false alarms from 226 to 214. Comparing augmented models, two maxima caught 20 fewer onsets with 21 fewer false alarms. The recall difference interval [−7.30, 3.94] percentage points supports no clear preference. The evidence for training with noise is stronger.

Intervals use 5,000 whole-trajectory draws of calibration and evaluation cohorts with fixed models. XGBoost refitting changes row count, measurement noise and the requirement for both clean and observed D to be eligible. Their effects remain entangled. Temporal correlation, delay and systematic bias remain untested.

## Reproduction

Run `python -B check.py` here to verify arrays, labels, observed-D eligibility, intervals and 96 cutoff cases. In a copy with the [specified data and environment](../REPRODUCE.md), run `python3 -B augment.py --train` followed by `python3 -B augment.py --test`. To regenerate trajectories, run `python3 -B collect_new.py` in a copy with fine and without block_??_?.npz.

pred_??.npz stores raw scores, labels, eligibility, cutoffs and bootstrap results. The first draw is the original estimate. [Standard Python inference](../demo/forecast.py) reads aug_U.json and aug_V.json.
