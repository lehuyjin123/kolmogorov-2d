# Does energy loss help when current dissipation is known?

In this post hoc analysis of 48 trajectories with secondary forcing, adding energy loss to A and D changed AP by **−0.0011** across all decisions and **+0.0042** with eligible-only training and evaluation. The first interval includes zero. The small second gain needs independent confirmation.

## Decision eligibility

Under the [original protocol](../protocol.md), D must exceed 0.20 in (t+1, t+2] after 20 consecutive quiet samples spaced 0.1 units apart. Every candidate onset includes t among its preceding 20 samples. D(t) > 0.20 therefore rules out a positive label at decision time.

All comparisons retain 118 onsets on seeds 300–347 at ε = 0.10.

1. **All times** uses 2,988 training cases and 23,904 test decisions (0.494% positive).
2. **Filter at prediction** keeps coefficients fixed and ranks 23,065 eligible decisions (0.512% positive). Moving all 839 excluded negatives to the bottom yields identical AP.
3. **Filter both** removes 177 high-D training cases, refits on 2,811 cases with all 28 training onsets and evaluates the same 23,065 decisions.

Both filtered columns require D(t), even for scores using only A. Compare those columns to isolate refitting.

## Ranking results

A is the (1,0) velocity Fourier amplitude. L = A²(t−1) − A²(t) is positive when the mode pair loses energy. ΔD = D(t) − D(t−1). Plus signs list logistic inputs.

| Inputs | AP, all times | AP, filter at prediction | AP, filter both |
| --- | ---: | ---: | ---: |
| A | 0.0622 | 0.2525 | 0.2525 |
| A + L | 0.0840 | 0.2055 | 0.2641 |
| D | 0.0395 | 0.1014 | 0.1014 |
| D + ΔD | 0.0416 | 0.1214 | 0.1187 |
| D + A | 0.1177 | 0.2338 | 0.2579 |
| D + A + L | 0.1166 | 0.2170 | 0.2621 |
| D + ΔD + A | 0.1167 | 0.2275 | 0.2581 |
| D + ΔD + A + L | 0.1166 | 0.2172 | 0.2626 |

Adding L gives these AP changes and 95% bootstrap percentile intervals.

| Original inputs | All times | Filter at prediction | Filter both |
| --- | ---: | ---: | ---: |
| A | +0.0218 [0.0118 to 0.0389] | −0.0471 [−0.0782 to −0.0137] | +0.0115 [0.0070 to 0.0155] |
| D + A | −0.0011 [−0.0087 to 0.0079] | −0.0168 [−0.0286 to −0.0066] | +0.0042 [0.0005 to 0.0072] |
| D + ΔD + A | −0.0001 [−0.0084 to 0.0093] | −0.0103 [−0.0261 to 0.0037] | +0.0045 [0.0004 to 0.0080] |

Refitting A + L on eligible training data raised AP by 0.0586 [0.0279, 0.0871] on the same 23,065 decisions. Omitting intercepts, the original-scale score changed from −7.65 A + 34.14 L to −20.11 A + 5.87 L. The relative weight of L fell sharply. A alone retained a negative coefficient and the same ranking. These fitted weights cannot identify an energy-transfer mechanism.

## Verification

Seeds 100–105 at ε = 0 supply standardization and fitting with the [original loss and L² penalty](../analyze.py). Unfiltered training reuses the two original fits. Features use t and t−1. The script truncates data at three times per trajectory to check inputs and independently reconstructs labels.

Pool scored decisions for AP. Share 2,000 paired bootstrap draws of 48 whole test trajectories with replacement across models and contrasts, preserving different eligible counts. Each draw checks that filtering and demotion agree. Intervals condition on the fits and omit uncertainty from 28 training events, post hoc selection, multiple comparisons and simulation error. They cannot identify the best method at a fixed false-alarm budget.

Run `python -B baselines/compare.py` from the repository root with the saved simulations, metrics.json and replicate.json. [The single-threaded CPU script](compare.py) writes only [results](results.json) here. The columns correspond to `raw`, `demote_high` and `refit_eligible`. Differences precede rounding.
