# Controlling false alarms under measurement noise

The eight-fit AP result motivates an operational test. Freeze the [original models](../locked.json) for two maxima and the 240- and 480-tree classifiers. Exclude test trajectories from fitting and avoid model selection on secondary results.

- Simulate 576 trajectories at 96², ε = 0.10. Calibrate on two batches with seeds 7000–7191 and evaluate on four batches with seeds 7192–7575. Retain [replication](../replication/protocol.md) duration, step, labels and physics checks. Estimate channel standard deviations from old training data only.
- Add Gaussian errors at 0%, 1% and 5% of each training channel standard deviation for D, A, E and P. Draw independently by sample and channel. Share standard normal draws across methods, levels and overlapping windows for a trajectory. Avoid clipping and retraining.
- Build features and eligibility (observed D ≤ 0.20) from noisy measurements. Keep all 498 decisions in counts. Clean D defines truth even if noise blocks a warning.
- Calibrate separately by model and noise at matching grid, forcing and noise. Set K = floor(decision count × budget / 100). Use the (K+1)th highest eligible negative score as cutoff. Trigger strictly above it. Count each alarm separately and freeze cutoffs before evaluation.
- Primary contrast is two-maxima recall minus 240-tree binary recall at 1% noise and **0.10 false alarms per 100 decisions**. Require a wholly positive 95% percentile interval. Report realized false alarms and rate differences without assuming equal costs. Secondary budgets are 0.05, 0.25, 0.50 and 1.00. Secondary controls include 480 trees, clean observations and 5% noise.
- Resample calibration and test trajectories independently in 5,000 draws paired across methods. Recalibrate each draw with fixed models and one noise realization per trajectory. The budget is a target. Noise fractions refer to channel standard deviations rather than instantaneous amplitudes.
