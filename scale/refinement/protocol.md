# Fine-grid confirmation and alarm costs

Planned after inspecting 96 coarse-grid test trajectories at ε = 0.10. Freeze both scores from the 96 original-forcing training trajectories at 64². Use A and loss of A² from t and t−1. Score at D(t) ≤ 0.20, comparing matched training with all-time training.

## Before simulation

- Use 96², step 0.01 and sample spacing 0.1. Check all three devices against CPU over the first unit at each forcing level. Reuse fresh seeds 3000–3095 at ε = 0.10 (primary), 0, 0.20 and 0.30 (exploratory). Keep the four dependent groups separate. Retain quality, label, duration and burn-in rules. Avoid long-term pointwise convergence claims.
- Primary outcome is AP with energy loss minus AP with A alone under eligible training at ε = 0.10. Check whether a 95% interval from 5,000 test-trajectory draws at fixed fits lies wholly above zero. Other outcomes are descriptive.
- First compare retrospective ROC recall at a maximum of one false alarm per 100 simulated decision units. With k false alarms allowed, count all hits before false alarm k+1. Then freeze cutoffs at the same training budget and measure realized recall and false alarms on fresh data. Include budgets 0.25, 0.50 and 2. Count consecutive alarms separately and include silent decisions in the denominator of 498 per trajectory. Keep lead times fixed.
- Include the baseline with D, its change and A when D is observable. Avoid claims of novelty or physical causation and avoid selecting models on secondary forcing conditions.
