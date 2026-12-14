# Confirmation of the model ranking

A post hoc analysis of the 48 replication trajectories suggested that restricting evaluation to D(t) ≤ 0.20 reversed the ranking. We wrote this plan before generating 32 fresh trajectories. Freeze features, thresholds and cohorts before inspecting confirmation results.

- Use one trajectory per seed 500–531, ε = 0.10, Re = 40, 64², step 0.02, burn-in 150, observation length 500 and sampling interval 0.1. Read the frozen coefficients fitted on seeds 100–105 from `metrics.json`.
- Follow [the pilot protocol](protocol.md) for labels and decisions t = 1…498. Evaluate the same scores at all times and at D(t) ≤ 0.20. We expect AP with energy loss minus amplitude-only AP to be positive in the first case and negative in the second.
- Use 2,000 paired whole-trajectory bootstrap draws with NumPy seed 20261215. Pair both methods and scoring rules. Report separate 95% percentile intervals for both gains and their difference (all minus eligible). Require both gain intervals to lie wholly on their predicted sides of zero for a clear reversal. This descriptive criterion lacks multiplicity adjustment.
- Keep the 32 trajectories separate from the earlier 48. Fresh initial states test repeatability within this simulator, forcing family and event rule.

## Amendment before inspecting new data

After simulations started but before anyone read seeds 500–531, reviewers suggested that refitting on eligible decisions might alter the earlier result. Add one secondary control. Recompute means, standard deviations and two-feature coefficients using only eligible decisions on seeds 100–105 with the same penalty. Compare its eligible AP with both frozen models on the 32 new trajectories using the same draws. We expect the feature to help under matched eligibility. Retain the original primary models and reversal criterion.
