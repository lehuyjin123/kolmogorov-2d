# Forecasting burst onset from two future maxima

Across 384 independent test trajectories with 1,090 onsets, predicting two dissipation maxima improved warning rankings over direct binary classification. Mean average precision (AP) rose from 0.7614 to 0.8047 across eight training sets. The difference was **+0.0433 [0.0307, 0.0558]** with a 95% bootstrap interval. All eight fits improved. The result concerns a specific equation, event rule and model family.

[Initial protocol](protocol.md) · [Replication plan](replication/protocol.md) · [Individual fits](replication/metrics.csv) · [Audit](audit.json) · [Reproduction](REPRODUCE.md) · [Working paper](Forecasting-burst-onset.pdf)

![Ranking results across eight independent training sets](replication.png)

## Why predict two values?

Dissipation D must cross 0.20 after 20 consecutive samples at or below the threshold. We sample every 0.1 units and require a lead time in (1, 2]. A correct forecast of high D at a lead of 1.5 can arrive too late if the burst starts only 0.3 units ahead.

At ε = 0.10, seed 4000 shows an onset at 155.3. A decision at 154 gives 1.3 units of warning. At 155 no sample has yet crossed, but the warning is already late. The retrospective plot shades the required quiet interval in yellow and the crossing interval in green.

![One onset viewed from two decisions](example.png)

## Exact discrete-time rule

Consider eligible decisions with D(t) ≤ c = 0.20. Index samples relative to t. Let h be the latest index with D > c among −9…−1, or −10 if none. The earliest feasible index a = max(11, h + 21) is known at t. Define U as maximum D over 1…a−1 and V over a…20.

**An onset occurs in the target window exactly when U ≤ c and V > c.** An onset at j must satisfy a ≤ j ≤ 20. All samples from 1 through j−1 lie in the required quiet period, so none can exceed c. Conversely, if the inequalities hold, take the first exceedance j from a onward. Samples 1…j−1 are quiet and the last known earlier exceedance is at least 21 steps away. This guarantees 20 quiet samples. If none of the previous nine exceeded c, older samples cannot matter because j ≥ 11.

The true maxima give training targets. At decision time two regressions estimate Û and V̂ from available observations. The score min(c−Û, V̂−c) is the smaller signed margin along the two axes. It has no probability calibration. U = c and V > c gives a positive label even though the true margin is zero. Compute labels with the inequalities directly.

## Data and models

We generated training data with the [periodic 2D solver](../README.md) at ε = 0, grid 64² and step 0.02. Primary testing uses ε = 0.10, grid 96² and step 0.01. This comparison changes forcing and resolution together. Discard 150 units, observe 500 and score integer t = 1…498. Exclude D(t) > 0.20 from fitting and scoring because these decisions are always negative.

The four observations are dissipation D, mode (1,0) amplitude A, kinetic energy E and forcing power P. Use current values and lags 0.1, 0.2, 0.5 and 1.0, 16 differences from current values, and a from the previous nine D samples. These 37 features assume exact observations without sensor noise or transmission delay.

CPU XGBoost uses depth 4, learning rate 0.06, 256 histogram bins and L2 = 1. The two squared-error regressions use 240 trees each. Compare with logistic classifiers of 240 and 480 trees, direct regression on min(c−U,V−c) and ranking by V̂ alone. Primary comparisons share the inputs. We did no hyperparameter search on test data.

## Initial fit

Training used seeds 1000–1095. Testing reused fresh seeds 4000–4095 across forcing levels. Intervals use 5,000 test-trajectory draws at fixed fits.

| ε | Onsets | Classifier AP | Two-maxima AP | Difference [95% interval] |
|---|---:|---:|---:|---:|
| 0.10 (primary) | 302 | 0.7811 | 0.8125 | +0.0315 [−0.0058, 0.0663] |
| 0 | 309 | 0.7644 | 0.7770 | +0.0126 [−0.0319, 0.0568] |
| 0.25 | 124 | 0.7089 | 0.8021 | +0.0933 [0.0160, 0.1697] |

The primary result was inconclusive. The ε = 0.25 finding remains secondary. With D history alone at ε = 0.10, two-maxima AP fell to 0.3216, below binary AP of 0.3425. Model choice depends on available observations. [Initial metrics](metrics.csv)

## Eight independent fits

Split 768 fresh training trajectories into eight sets of 96. All fits share 384 new test trajectories with 182,961 eligible decisions out of 191,232, retaining all 1,090 onsets. Compute AP per fit before averaging. The eight fits share the same events.

| Method | Mean AP | Two-maxima AP advantage | Mean hits | Mean false alarms |
|---|---:|---:|---:|---:|
| Binary, 240 trees | 0.7614 | +0.0433 [0.0307, 0.0558] | 1,041.6 | 1,730.6 |
| Binary, 480 trees | 0.7706 | +0.0341 [0.0217, 0.0466] | 1,046.1 | 1,748.4 |
| Direct margin regression | 0.7789 | +0.0258 [0.0120, 0.0408] | 1,038.5 | 1,618.6 |
| V̂ alone | 0.2837 | +0.5210 [0.5018, 0.5401] | 932.0 | 1,592.8 |
| Two maxima | **0.8047** | — | 1,045.8 | 1,626.5 |

The last columns use separate in-sample cutoffs targeting one false alarm per 100 decisions. Realized counts vary. Relative to 240-tree classification, two maxima averaged 104.1 fewer false alarms and 4.1 additional hits. Against 480 trees it caught 0.4 fewer onsets on average. These descriptive comparisons depend on the threshold.

Each bootstrap draw independently resamples eight training sets and 384 test trajectories with replacement. All fits and models share the test draw. Group ties, recompute weighted AP and average by training-set multiplicity. Intervals describe the mean difference. An individual new fit may vary more. With only eight training sets, leaving out one set at a time gave gains from 0.04228 to 0.04403. [Details](replication/results.json)

## Independent alarm calibration and noise

- [Calibration on 576 trajectories](calibration/README.md) reused the first fit at three noise levels. At noise equal to 1% of each channel's standard deviation, two maxima caught 73 more of 1,053 onsets with 19 extra false alarms. At 5% the recall change was −0.38 percentage points with an interval spanning zero.
- [Noise augmentation](noise_training/README.md) used 96 earlier training trajectories and 576 new trajectories. Recall rose 20.44 percentage points at 5% noise and fell 5.00 points on clean inputs. Classification also benefited from noisy training. [Try the standard-library demo](demo/README.md).
- [Adaptive switching](adaptive/README.md) used second differences of 11 samples on another 576 trajectories. Relative to always using the augmented model, it detected 29 additional onsets among 1,076 with five additional false alarms. The 2.70-point gain had a lower bound of 0.18 points. Correlated errors remain untested.

## Scope

[Farazmand and Sapsis](https://pmc.ncbi.nlm.nih.gov/articles/PMC5609843/) studied precursors of strong dissipation. [Prior machine-learning work](https://www.mdpi.com/1099-4300/21/10/925) examined evaluation on this system. [A 2019 study](https://link.aps.org/pdf/10.1103/PhysRevE.100.033110) used future dissipation maxima. Here we separate avoiding early crossings from crossing on time, prove the 20-sample rule and evaluate it on new simulations. Scientific priority remains unverified.

The forcing, threshold, initial states, resolution and window are specific to these 2D simulations. We have no laboratory validation. The results imply no universal model superiority, solution of 3D Navier–Stokes regularity or evidence of AI self-improvement.
