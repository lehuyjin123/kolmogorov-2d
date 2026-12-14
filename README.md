# Forecasting dissipation bursts in two-dimensional Kolmogorov flow

[Tiếng Việt](README.vi.md) · [Two-maxima model](onset/README.md) · [Reproduction guide](onset/REPRODUCE.md) · [Working paper (PDF)](onset/Forecasting-burst-onset.pdf) · [Forecast example](onset/demo/README.md)

A forecast of high energy dissipation can be accurate and still arrive too late to warn of a burst. We study how to predict **when a new burst starts** in simulations of the two-dimensional Navier–Stokes equations under a small change in forcing.

## Main result

The [two-maxima model](onset/README.md) estimates how high dissipation will rise during two successive intervals. The flow must stay quiet in the first and cross the threshold in the second. Across [eight independent fits](onset/replication/results.json) and 1,090 held-out onsets, mean average precision (AP) reached **0.8047**, compared with **0.7614** for a classifier trained directly on binary labels using the same four observation histories.

![Average precision by method and training set](onset/replication.png)

The earlier experiments below explain how we defined a useful warning. They ask whether tracking the energy lost by a large-scale velocity mode improves on its current amplitude alone.

## Why the timing matters

[Farazmand and Sapsis (2017)](https://doi.org/10.1126/sciadv.1701533) identified the amplitude A of velocity Fourier mode (1,0) as a precursor of high dissipation D in a future interval. A [2019 follow-up](https://doi.org/10.1103/PhysRevE.100.033110) used D = 0.20 and a lead time of roughly 1–2 units at Re = 40.

Here a new burst starts at the first sample above 0.20 after at least 20 consecutive samples at or below that threshold. Each trajectory has 498 decision times. A positive label requires an onset **more than one and at most two simulation time units ahead**. Each burst counts once. These units have no specified conversion to seconds.

![Dissipation and amplitude on trajectory 200 with secondary forcing](timeline.png)

At t = 66, D ≈ 0.175 and A ≈ 0.315. D crosses the threshold at 67.2. The rule A < 0.4 could warn at 66. A stricter rule, A < 0.215, first warns at 67, too late for the required lead time. We selected this example after inspecting the data.

On the first ten trajectories with secondary forcing, all 80 strict amplitude alarms correctly anticipated high D, yet D was already high at 77 alarms. None anticipated a new onset. Adding energy loss caught 1 of 23 onsets with 66 false alarms. We set the strict cutoff by score percentile without optimizing onset detection.

## Early CPU experiments

AP measures ranking quality. Sort decisions by decreasing score, calculate precision up to each positive decision and average those precisions. Higher is better. Event prevalence affects AP, so compare methods on the same test set. Differences between forcing levels alone cannot establish a physical mechanism.

| Test set | Onsets / decisions | AP with A | AP with A and energy loss | AP difference [95% bootstrap interval] |
|---|---:|---:|---:|---:|
| Original forcing, 10 trajectories | 44 / 4,980 | 0.0702 | 0.1002 | +0.0300 [0.0175, 0.0656] |
| 10% secondary forcing, 10 trajectories | 23 / 4,980 | 0.0459 | 0.0576 | +0.0116 [−0.0012, 0.0268] |
| Independent replication at 10%, 48 trajectories | 118 / 23,904 | 0.0622 | 0.0840 | +0.0218 [0.0118, 0.0389] |

![AP differences and uncertainty](gain.png)

### Which decisions should we score?

Many times the amplitude model ranks highly fall inside an ongoing burst. When D is available in real time we can exclude decisions with D > 0.20. This preserves all target onsets because each requires two quiet time units beforehand.

In a [post hoc analysis](sensitivity.json) of the 48 trajectories, removing 839 high-D decisions kept all 118 onsets. AP was 0.2525 for amplitude alone and 0.2055 with energy loss. The gain changed from +0.0218 to **−0.0471 [−0.0782, −0.0137]** with the same fitted scores.

![How eligibility changes the comparison](eligibility.png)

### Confirmation on 32 fresh trajectories

The [confirmation plan](confirmation.md) specified both scoring rules in advance and kept both models fixed. The new data contained 65 onsets. We added the last row as a secondary control after starting the simulations but before inspecting their output. It refits the two-feature model on the 2,811 eligible decisions from the original six training trajectories.

| Training → evaluation | Decisions | AP with A | AP with A and energy loss | AP difference [95% bootstrap interval] |
|---|---:|---:|---:|---:|
| All → all | 15,936 | 0.04995 | 0.08377 | +0.03383 [0.01997, 0.05252] |
| All → D ≤ 0.20 | 15,344 | 0.26526 | 0.26000 | −0.00526 [−0.06617, 0.04710] |
| D ≤ 0.20 → D ≤ 0.20 | 15,344 | 0.26526 | 0.27600 | +0.01074 [0.00446, 0.01655] |

The second interval includes zero, so the proposed reversal **failed the confirmation criterion**. The difference between the gains in rows 1 and 2 was +0.03908 [−0.00040, 0.08978]. Matching training eligibility to evaluation may help, but comparing the two-feature models in rows 3 and 2 gave +0.01600 [−0.03312, 0.07296].

These intervals resample the test set only. [Resampling training trajectories too](refit/README.md) on the earlier 48-trajectory study widened the eligible-fit, eligible-test interval to [−0.0259, 0.0274]. This motivated larger training sets. When current D is observable, [adding it to the baseline](baselines/README.md) also changes the comparison. Adding energy loss to A and D changed all-time AP by −0.0011 on those 48 trajectories. The +0.0218 gain applies to the A-only baseline.

### Alarm counts on 48 fresh trajectories

The first two rules use the top 2% of training scores. We chose the other two after the initial analysis and before replication. A < 0.4 comes from the 2017 paper. We count each false alarm separately, including successive alarms associated with one burst.

| Rule | Alarms | D high at decision | D high in forecast window | Onsets caught / 118 | False onset alarms |
|---|---:|---:|---:|---:|---:|
| A only, top 2% | 314 | 310 | 314 | 0 | 314 |
| A and energy loss, top 2% | 261 | 187 | 244 | 15 | 246 |
| A < 0.4 | 1,064 | 736 | 912 | 101 | 963 |
| A < 0.4 and D ≤ 0.20 | 328 | 0 | 225 | 101 | 227 |

The strict two-feature rule missed 103 onsets. Filtering the reference rule removed 736 alarms while preserving all 101 hits by definition. The filtered rule caught **85.6% of onsets** with **30.8% precision**. It uses current D and a different cutoff, so this comparison does not hold the false-alarm budget fixed.

## Larger workstation experiments

We simulated [288 trajectories at 64²](scale/README.md) and [384 at 96²](scale/refinement/README.md). With 96 training trajectories and 96 test trajectories at ε = 0.10, scoring only when D ≤ 0.20, adding energy loss reduced AP by 0.04704 after all-time training and increased AP by 0.01025 after eligible-only training. On the finer grid the differences were −0.03977 and +0.01141. At cutoffs fixed from training, detections rose from 224 to 225 of 291. A ranking gain can translate into very few additional warnings.

## Experimental design

- The incompressible flow occupies a periodic square of side 2π with viscosity ν = 1/40. Horizontal forcing is `[sin(4y) + ε sin(5y)] / √(1 + ε²)` with ε = 0 or 0.10. Normalization fixes RMS forcing, while the power input can vary.
- We solve the vorticity equation with a Fourier pseudospectral method, a two-thirds cutoff and third-order integrating-factor Runge–Kutta steps. The main grid is 64 × 64 with step 0.02. Random initial states share the same kinetic energy. We discard 150 time units and sample the next 500 every 0.1 units.
- D is ν times spatial mean squared vorticity. A is the magnitude of the (1,0) velocity Fourier coefficient. Its conjugate pair contributes A² to kinetic energy. The feature `A²(t−1) − A²(t)` is positive when that pair loses energy. It cannot tell us where the energy goes.
- Both logistic regressions use the same six original-forcing trajectories with 28 onsets in 2,988 windows. Each cutoff is the 98th percentile of that model's training scores. Alarm and false-alarm rates can change on new data. AP uses the full ranking independently of this cutoff.
- We wrote the [pilot protocol](protocol.md) after a separate trial trajectory and before analyzing the main runs. Ten other initial states were each tested at both forcing levels. The [replication plan](replication.md) followed the initial results. Coefficients and cutoffs stayed fixed for 48 unused initial states at 10% secondary forcing. Both plans were internal records.
- We report the 2.5th and 97.5th percentiles of 2,000 bootstrap draws of whole trajectories, pairing model predictions. Nearby windows can be strongly dependent. These intervals reflect variation across initial conditions for fixed coefficients. They exclude refitting, simulation error and hypothesis selection.

## Numerical checks and limits

[Independent checks](checks.json) gave maximum errors of 4.11 × 10⁻¹⁵ for a forced parallel-flow solution and 8.44 × 10⁻¹⁵ for analytic advection. The advective energy residual was below 10⁻¹⁶. Across six short cases at t = 1, refining 64² to 96² and step 0.02 to 0.005 gave a maximum relative L² vorticity difference of 0.083%. Time refinement alone at 64² gave approximately third-order convergence.

For long runs 300–303, mean D was 0.11284 at 64² and 0.11224 at 96² with half the time step. The grids produced 10 and 9 onsets and AP gains of 0.0384 and 0.0379. Four trajectories per resolution cannot establish convergence of rare-event statistics. Label, future-leakage and metric checks passed on 78 main trajectories, excluding the pilot. A [three-GPU CUDA cross-check](gpu/README.md) with 200,000 resamples per comparison preserved the signs and uncertainty conclusions on the 32 new trajectories.

These simulations cover one family of 2D forcing. They establish no result about 3D singularities, field forecasting or scientific priority. Further checks could vary secondary wavelength and phase, increase fine-grid sample sizes and match false-alarm budgets.

## Reproduce the CPU analysis

The [runs directory](runs/) stores compressed NumPy observations and metadata. Each `rows` array has columns D, A, kinetic energy E and forcing power P. The analysis used Python 3.12.10 and [these dependencies](requirements.txt). From the repository root, use the saved observations to recompute and check the reports.

```powershell
python -B verify.py
python -B analyze.py
python -B diagnose.py
python -B recheck.py
python -B audit.py
python -B sensitivity.py
python -B confirm_scores.py
python -B plots.py
```

To regenerate the observations, run these commands **before** the block above. They overwrite matching files. Work in a copy to retain the original runs. Small differences in CPU or FFT implementations can lead to divergent long chaotic trajectories.

```powershell
python -B simulate.py --workers 2
python -B repeat.py --workers 2
python -B confirm.py --workers 2
```

- [Metrics](metrics.json) and [trajectory data](trajectories.csv) contain fitted coefficients, initial test results and individual runs.
- [Diagnostics](diagnostic.csv) separate high-D forecasts from onset warnings.
- [Replication results](replicate.json) and [individual runs](replicate.csv) include the resolution comparison.
- [Sensitivity](sensitivity.json) and [confirmation](confirmation.json) cover the additional analysis and the [32-trajectory plan](confirmation.md).
- [The audit](audit.py) independently recomputes labels and AP and checks that changing future data leaves past features unchanged.
