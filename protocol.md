# Pilot design

We inspected one trial trajectory (seed 7, 120 time units) for code and cost checks. We excluded it from fitting and testing. We recorded this internal plan before analyzing the main trajectories, without external registration.

1. Simulate Re = 40 on [0,2π)² with periodic boundaries and horizontal forcing (sin(4y) + ε sin(5y)) / √(1+ε²), ε = 0 or 0.10. Use 64², Δt = 0.02, discard 150 units and sample 500 more every 0.1. Fit on seeds 100–105 at ε = 0. Test seeds 200–209 in pairs at both forcing levels.
2. D denotes spatial mean kinetic energy dissipation and A the magnitude of velocity Fourier coefficient (1,0). Define onset by D > 0.20 after two consecutive time units at or below 0.20, using the threshold from Farazmand and Sapsis (2019). At integer t = 1…498, label a decision positive for onset in (t+1, t+2]. Target windows are disjoint. Keep negative windows regardless of future data.
3. Compare logistic regressions using A(t) alone and with the one-unit energy loss A²(t−1) − A²(t). Standardize on training data. Minimize summed log loss plus half the squared coefficient norm excluding the intercept. Freeze coefficients across ε. We expect better ranking with energy loss at ε = 0.10.
4. Primary outcome is the extended model's average precision (AP) minus baseline AP over all test windows at ε = 0.10. Also report the contrast at ε = 0, changes across forcing levels, prevalence, hits and false alarms at each model's top 2% training cutoff.
5. Draw 2,000 bootstrap samples of whole seeds with replacement, pairing both models and forcing levels. Report the 2.5th and 97.5th percentiles. Ten seeds give only descriptive uncertainty. Check analytic solutions, energy balance and grid refinement over short runs. Long-term convergence remains open.
