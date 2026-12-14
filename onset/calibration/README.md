# Targeting one false alarm per 1,000 decisions

[Protocol](protocol.md) · [Metrics by cutoff](metrics.csv) · [Intervals](results.json)

We retained the original models trained on 96 trajectories, excluding the eight replication fits. We simulated 576 new trajectories at ε = 0.10 and 96². Of these, 192 with 567 onsets served only for calibration and 384 with 1,053 onsets only for evaluation. None contributed to fitting.

Independent Gaussian noise scales with each channel's training standard deviation. At 1%, the D noise standard deviation is approximately 0.000379. Features and eligibility use noisy measurements. Clean traces define labels.

## Budget of 0.10 false alarms per 100 decisions

| Noise | Model | Hits / 1,053 | False alarms / 191,232 decisions | Recall | False / 100 |
|---|---|---:|---:|---:|---:|
| 0% | Binary, 240 trees | 579 | 175 | 54.99% | 0.0915 |
| 0% | Two maxima | 652 | 201 | 61.92% | 0.1051 |
| 1% | Binary, 240 trees | 557 | 177 | 52.90% | 0.0926 |
| 1% | Two maxima | 630 | 196 | 59.83% | 0.1025 |
| 5% | Binary, 240 trees | 332 | 141 | 31.53% | 0.0737 |
| 5% | Two maxima | 328 | 156 | 31.15% | 0.0816 |

**At the prespecified 1% level**, two maxima caught 73 additional onsets with 19 extra false alarms. Recall changed by +6.93 percentage points [1.65, 11.05]. False alarms per 100 changed by +0.00994 [−0.01307, 0.03556]. The nominal budget cannot guarantee equal realized costs or a future ceiling.

**At 5%**, recall changed by −0.38 points [−5.57, 4.73]. Erroneously high observed D blocked three positive decisions, explaining only a small share of misses. This secondary comparison uses the same trajectories and rescaled standard normal draws as the other levels.

The primary cutoff is the 96th-highest eligible negative calibration score. Trigger only strictly above it. Each of 5,000 draws resamples both cohorts independently and recalibrates before scoring. Models share weights within draws. Intervals condition on fixed fits.

## Reproduction

Run `python -B check.py` to reconstruct labels, 225 cutoff cases and all intervals. Run `python3 -B assess.py` for fresh predictions with stored models in the [documented environment](../REPRODUCE.md). After building fine, run `python3 -B collect.py` in a copy without block_??_?.npz to regenerate observations.

In scores_??.npz, points stores scores before filtering, gate stores eligibility and truth stores clean labels. draws has dimensions model × draw × budget × metric. Metrics are hits, false alarms, recall and false alarms per 100 decisions. Row zero holds original results. names and budgets give the order.
