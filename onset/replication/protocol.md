# Varying both training and evaluation data

The initial ε = 0.10 gain was +0.03147 with a 95% interval spanning zero. This plan predates the new simulations and excludes both earlier cohorts from estimation.

- Generate eight disjoint training sets of 96 trajectories each at 64², ε = 0, seeds 5000–5767. Test on 384 fresh trajectories at 96², ε = 0.10, seeds 6000–6383. Keep duration, steps, energy checks and event rule fixed. No outcome-dependent stopping or expansion.
- Keep the [original 37 features and XGBoost settings](../protocol.md). Fit binary classifiers of 240 and 480 trees, 240-tree regressions for U and V and a 240-tree direct margin regression. Save individual predictions, in-sample thresholds and common-test results.
- Pool eligible decisions across 384 trajectories per fit. Rank continuous scores with tied groups. Average eight AP differences between two maxima and the 240-tree classifier. Never average predictions before scoring. Compare secondarily with 480 trees, direct margin and V alone.
- For each of 5,000 two-way draws, independently resample eight training sets and 384 test trajectories with replacement. Share the test draw across all models and fits. Compute paired AP differences before averaging by training-set multiplicity. Report percentiles 2.5 and 97.5. Require a positive lower bound. Report each fit and leave-one-set-out sensitivity. Eight sets may give unstable bounds. These intervals quantify uncertainty in the mean.
- Secondary counts use training cutoffs targeting one false alarm per 100 decisions without independent calibration. Make no equal-cost claim.
