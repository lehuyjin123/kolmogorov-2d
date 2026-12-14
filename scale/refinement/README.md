# Confirmation at 96² and alarm counts

[Protocol](protocol.md) · [Frozen coefficients](frozen.json) · [Results](results.json) · [Alarms](alarms.csv)

We ran 96 fresh initial states at four secondary forcing strengths, giving 384 trajectories with 498 decisions each. We refined 64² to 96² and reduced the step from 0.02 to 0.01. Coefficients stayed fixed after training at ε = 0 on the coarse grid. Training and scoring require D ≤ 0.20. Intervals use 5,000 test-trajectory bootstrap draws at fixed fits.

| ε | Onsets | AP with A | AP with L added | Difference [95% interval] |
|---|---:|---:|---:|---:|
| **0.10** | 291 | 0.25046 | 0.26187 | **+0.01141 [0.00773, 0.01502]** |
| 0 | 330 | 0.25844 | 0.26351 | +0.00507 [0.00088, 0.00905] |
| 0.20 | 168 | 0.26375 | 0.27373 | +0.00998 [0.00425, 0.01594] |
| 0.30 | 79 | 0.22331 | 0.23624 | +0.01293 [0.00375, 0.02348] |

The primary ε = 0.10 comparison reproduced the coarse-grid result. With all-time training and eligible scoring, adding L gave −0.03977 [−0.06675, −0.00895]. With A, D and change in D already available, adding L gave +0.00031 [−0.00379, 0.00518]. Baseline choice matters. The three secondary rows reuse seeds without multiplicity adjustment. Changing both grid and step tests statistical repeatability but cannot establish convergence order.

## Does better ranking improve decisions?

Each onset has one valid decision more than one and at most two units ahead. Every other alarm counts as false, including near misses. At ε = 0.10, 45,379 of 47,808 decisions permit alarms. The target budget is one false alarm per 100 decision times.

| Cutoff | Inputs | Hits / 291 | False alarms | Recall |
|---|---|---:|---:|---:|
| Retrospective test ranking | A | 222 | 478 | 76.29% |
| Retrospective test ranking | A and L | 227 | 478 | 78.01% |
| Frozen from training | A | 224 | 481 | 76.98% |
| Frozen from training | A and L | 225 | 464 | 77.32% |

The first two rows match false counts retrospectively. At deployable frozen thresholds, L caught one additional onset with 17 fewer false alarms. The 95% intervals for recall change [−2.62, +3.36] percentage points and false-alarm change per 100 [−0.0774, +0.0021] both include zero. **The AP gain alone cannot establish operational benefit at this budget.**

At the same 478 false alarms, A and A with L caught respectively 242 and 240 onsets at ε = 0, 163 and 162 at 0.20 and all 79 each at 0.30. Rankings depend on budget. The CSV covers four budgets, five models and two threshold modes, rank for retrospective analysis and deploy for training cutoffs.

## Reproduction

Run `python -B score.py` here. comparisons.npz stores paired contrasts with the original estimate first and 5,000 resamples below. additional_D measures the gain from L given D. D_A uses D, its change and A.

To reintegrate, run `python3 -B launch_fine.py` in a copy without fine_??_?.npz on the [three-GPU Linux setup](../README.md). The script derives the fine-grid solver from the same CUDA source and checks against CPU before each batch. Original maximum short-term absolute error was below 1.56 × 10⁻¹⁵ and relative energy imbalance below 2.42 × 10⁻⁶.
