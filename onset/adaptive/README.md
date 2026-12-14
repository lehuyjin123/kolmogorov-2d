# Selecting a model from the latest 11 samples

[Design](protocol.md) · [All policies](metrics.csv) · [Cutoffs](cutoffs.csv) · [Noise levels](detail.csv) · [Demo](../demo/adaptive.py)

Each trajectory contains four consecutive segments with noise scales of 0%, 1%, 5% and 10% of each channel's training standard deviation in random order. The forecaster cannot see the order and retains history across boundaries. We calibrated on 192 trajectories with 581 onsets and evaluated another 384 with 1,076 onsets.

## Decision rule for unknown noise

Divide each channel by its training standard deviation. Across four channels and the latest 11 samples, compute 36 absolute second differences of the form x(t) − 2x(t−0.1) + x(t−0.2). Divide their median by 0.67448975 × √6. With linear underlying signals and independent equal-scale Gaussian errors, second differences have six times the noise variance. Signal curvature and overlapping windows make this an approximation.

Below 0.025 use the clean model. Otherwise use the augmented model. Calibrate separate cutoffs in three bins split at 0.025 and 0.075, targeting 0.10 false alarms per 100 decisions in each. Evaluation uses only 11 observations through the present, without access to future or clean data.

| Policy | Hits / 1,076 | False alarms | Recall |
|---|---:|---:|---:|
| Adaptive, three cutoffs | 567 | 164 | 52.70% |
| Always augmented, same bins | 538 | 159 | 50.00% |
| Always clean, same bins | 461 | 165 | 42.84% |
| Always augmented, one cutoff | 539 | 159 | 50.09% |
| Always clean, one cutoff | 420 | 146 | 39.03% |
| Three bins using true noise | 563 | 164 | 52.32% |

The primary comparison between the first two rows gave **29 more hits and five more false alarms** over 191,232 decisions. Recall increased 2.70 percentage points [0.18, 6.43], with a lower bound close to zero. False alarms per 100 changed by +0.00261 [−0.00889, 0.01726]. Intervals use 5,000 draws from both cohorts with fixed models. The true-noise policy applies a fixed rule and gives no theoretical upper bound.

Relative to always using augmentation, switching gained 20 hits at 0%, gained 10 at 1%, lost one at 5% and tied at 10%. The [classification matrix](results.json) lists true levels in that order and estimated low, medium and high bins across columns. Correlated noise, sensor drift and stronger signal curvature remain untested.

## Reproduction

Run `python -B check.py` to reconstruct labels, signals, noise estimates, intervals, decisions and 70 cutoff cases. Run `python -B ../demo/verify_adaptive.py` to compare the standard Python implementation on 3,120 windows including all 731 alarms. Recompute with `python3 -B switch.py` in the [simulation environment](../REPRODUCE.md). Regenerate in a copy without block data using `python3 -B collect_mixed.py` with the fine solver.

measurements.npz records segment order, true and estimated scales, both scores, labels and alarm eligibility. decisions.npz records decisions and bootstrap results. Row zero holds original estimates.
