# Two future maxima versus a rare binary label

This follow-up retains the [large study's event definition](../scale/protocol.md). We designed it after the logistic results and before examining the new test data. Freeze hyperparameters before testing.

## Labels

Sample every 0.1 units. At D(t) ≤ c = 0.20 let h be the latest relative index above c in the previous nine samples, default −10. Set a = max(11, h + 21). Define U as maximum D over 1…a−1 and V over a…20. Onset occurs exactly when U ≤ c and V > c. Check every label with an independent scan and boundary cases. Exclude both future maxima and all future values from inputs.

## Comparisons

- Keep 96 original-forcing 64² training trajectories from scale. Filter the 498 decisions per trajectory at D(t) ≤ c. Use D, A, E and P at t and lags 0.1, 0.2, 0.5 and 1, differences from current values and a. Also test D history and a alone. Assume ideal sensors. Exclude seed and ε.
- CPU XGBoost uses depth 4, rate 0.06, 240 rounds, L2 = 1, min_child_weight = 1, hist with 256 bins, full rows and columns and no early stopping. Compare separate U and V regression scored by min(c−Û,V̂−c) against 240-round binary logistic boosting. Add 480-round classification, direct margin regression, V̂ alone and linear logistic regression on A and loss of A². Matching tree count need not match compute. Never select thresholds on test data.
- Test seeds 4000–4095 at 96², step 0.01 and ε = 0.10. Reuse these seeds separately at ε = 0 and 0.25. Follow [fine-grid checks](../scale/refinement/protocol.md), discard 150 units and observe 500. Save models and settings before scoring.
- Primary outcome is four-channel AP with two maxima minus 240-round classification at ε = 0.10. Group ties. Draw 5,000 paired whole test-trajectory samples at fixed training. Require the full 95% percentile interval above zero and report unfavorable results too. Also report recall and false alarms at in-sample cutoffs targeting one false alarm per 100 decisions. These cutoffs can overfit.
- Synthetic testing evaluates the chosen settings. It cannot establish real-world performance, optimality or priority.
