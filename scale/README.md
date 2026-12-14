# When should a warning model train?

**An extra feature can hurt ranking if training includes times when the system could never issue a useful alarm.** We changed training eligibility while holding test decisions fixed to separate sampling effects from the effect of the new signal.

[Protocol](protocol.md) · [Full results](results.json) · [Independent audit](audit.json) · [Fine-grid confirmation](refinement/README.md)

## Design and primary outcome

Fit two L²-penalized logistic models on 96 original-forcing trajectories. Both use amplitude A of mode (1,0). The second adds L = A²(t−1) − A²(t), the energy loss of that mode pair. L can be negative and describes only part of the flow energy.

Each trajectory has 498 decisions. A positive requires an onset in (t+1, t+2], defined by D > 0.20 after 20 consecutive samples at or below 0.20 spaced 0.1 apart. Current D > 0.20 rules out a positive. Observing D permits real-time filtering without future data. Training has 298 onsets in 47,808 decisions, with 45,440 eligible.

At ε = 0.10 the 96 new test trajectories have 261 onsets and 45,446 eligible decisions out of 47,808. The final row is primary.

| Fit | Score | AP with A | AP with A and L | AP gain [95% interval] |
|---|---|---:|---:|---:|
| All | All | 0.04910 | 0.07346 | +0.02435 [0.01665, 0.04198] |
| All | D ≤ 0.20 | 0.24911 | 0.20207 | −0.04704 [−0.07311, −0.01648] |
| D ≤ 0.20 | D ≤ 0.20 | 0.24911 | 0.25936 | **+0.01025 [0.00445, 0.01605]** |

AP averages precision at positive ranks in descending risk order. It cannot directly measure additional detections. Row one uses different negatives. The last two rows share test decisions. Refitting the two-feature model alone raised AP by **0.05729** [0.02744, 0.08077] in a secondary comparison.

Each interval uses 2,000 paired whole-trajectory draws with replacement, resampling training and test cohorts and refitting the models. [Bootstrap data](bootstrap.npz) contain six columns named in labels. Repeated trajectories contribute a single precision–recall step weighted by multiplicity at each tied score.

## Interpretation

Logistic monotonicity permits ranking by −A + cL. In original units c changes from 4.842 with all-time training to 0.470 with eligible training, a more than tenfold difference in relative weight. Both single-feature models rank smaller A first. These coefficients describe rankings without identifying physical mechanisms.

- The same 96 test seeds under original forcing yielded 312 onsets. Eligible training and scoring gave +0.00497 [0.00107, 0.00821]. Filtering only at scoring gave −0.06507 [−0.08810, −0.03944].
- Adding L to A, D and D(t) − D(t−1) changed AP by +0.00284 at ε = 0.10 and −0.00220 at ε = 0.
- Reusing the six original CPU training trajectories separately gave +0.00755 at ε = 0.10 with filtering at both stages.
- Resampling covers random initial states under this equation. It excludes physical model error, feature and threshold selection and changes in flow regime.

## Reproduction

Two P100s and one V100 processed nine batches of 32 trajectories using double-precision cuFFT, grid 64² and step 0.02. We discarded 150 units and recorded 500. On each device D, A, E and P agreed with CPU values within 1.37 × 10⁻¹⁵ over four seeds, two forcing levels and the first 11 samples. Maximum integrated energy-balance discrepancy was below 4.85 × 10⁻⁶. Short agreement cannot guarantee long chaotic trajectories will coincide.

Use Python, NumPy ≥ 2.0 and SciPy here. The first two lines check archived data. The final two repeat the bootstrap and verify intervals.

```sh
python -B evaluate.py --verify-only
python -B audit_scale.py
python -B evaluate.py --workers 14
python -B audit_scale.py
```

[The audit](audit_scale.py) reconstructs labels, compares four features and refits by Newton steps with a loss-decreasing line search. Across 30 AP values, maximum discrepancy from BFGS and the report's scoring routine was at most 1.12 × 10⁻¹⁶.

To regenerate observations, work in a copy without fit_?.npz, test_?.npz or base_?.npz. Retain the six training files in ../runs. Run from scale on Linux with three GPUs and a suitable toolkit. Adapt architecture and device indices to your hardware. Floating-point differences can change long trajectories. Generate fresh checksums.

```sh
nvcc -O3 -gencode arch=compute_60,code=sm_60 -gencode arch=compute_70,code=sm_70 solver.cu -lcufft -o solver
python3 -B launch.py
sha256sum fit_?.npz test_?.npz base_?.npz > batch.sha256
python3 -B evaluate.py --workers 14
```
