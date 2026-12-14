# Sensitivity to the six training trajectories

With refitting, **only the all-time comparison retains a wholly positive AP difference interval**. At D(t) ≤ 0.20 the data cannot establish a consistent benefit or harm from energy loss.

This exploratory analysis uses training seeds 100–105 (ε = 0) and replication seeds 300–347 (ε = 0.10), excluding confirmation data. All rows retain 28 training and 118 evaluation onsets. Eligibility removes only negatives.

| Training → evaluation | AP with A | AP with energy loss | Difference | Fixed-fit 95% interval | Refit 95% interval |
|---|---:|---:|---:|---:|---:|
| All → all | 0.0622 | 0.0840 | +0.0218 | [+0.0119, +0.0410] | [+0.0114, +0.0534] |
| All → eligible | 0.2525 | 0.2055 | −0.0471 | [−0.0835, −0.0122] | [−0.0911, +0.0074] |
| Eligible → eligible | 0.2525 | 0.2641 | +0.0115 | [+0.0068, +0.0155] | [−0.0259, +0.0274] |

Compare within rows because filtering changes the test population. The final two rows use the same 23,065 decisions. Restricting training to 2,811 of 2,988 decisions reduces the standardized energy-loss coefficient from 1.117 to 0.191, each on its own training scale. This demonstrates sampling sensitivity. The energy-transfer mechanism remains unknown.

## Verification

Independently resample six training and 48 evaluation trajectories with replacement in each of 2,000 draws. Share draws across both models and all three comparisons. The fixed-fit column varies evaluation only. The final column also restandardizes and refits both logistic models. Both report the 2.5th and 97.5th percentiles of paired AP differences.

Seed 20261217 differs from the main report, so fixed-fit endpoints may differ slightly. Only 397 distinct training multiplicity patterns occurred. More independent training trajectories are needed to assess generalization.

Run `python -B refit/bootstrap_refit.py` from the repository root to recompute [results](results.json). [The script](bootstrap_refit.py) uses the original fitting routine and checks AP by independently counting at each event threshold.
