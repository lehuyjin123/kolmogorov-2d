# Increasing the training sample

Internal plan recorded before simulating fresh seeds. After the six-trajectory pilot, does adding energy loss to amplitude still improve AP for new onsets when D ≤ 0.20?

- Retain the equation, step 0.02, grid 64², burn-in 150 and observation length 500. Use double-precision CUDA and cuFFT. Compare D, A, E and P with CPU output through t = 1 before proceeding. Require maximum absolute error ≤ 10⁻⁸. Check finiteness and energy balance on every long trajectory.
- Train on 96 seeds 1000–1095 under original forcing. Test seeds 2000–2095 at ε = 0.10 primarily and under original forcing secondarily. Keep feature and cutoff choices independent of these data. Balance training and test batches across three GPUs.
- Fit the original L²-penalized logistic models using A alone or with A²(t−1) − A²(t). Score integers 1…498. A positive requires crossing 0.20 after 20 quiet samples in (t+1, t+2]. The primary contrast is two-feature AP minus single-feature AP with D(t) ≤ 0.20 at both stages.
- Also examine all-time fitting, adding D and its change, all-time scoring and reusing the original training set. Distinguish filtered and full populations.
- Pair models across 2,000 bootstrap draws resampling 96 training and 96 test trajectories. Only a wholly positive 95% percentile interval supports improvement. Report any sign or overlap with zero. Resampling adds no new physical data.
