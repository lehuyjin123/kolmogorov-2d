# Independent replication plan

We wrote this internal plan after analyzing the first 26 trajectories and before running fresh seeds. It addresses uncertainty due to sparse events. We did not register it publicly.

- At ε = 0.10 run 48 new seeds, 300–347. Keep Re, grid 64², step, burn-in, duration, labels and the fit from 100–105 fixed. Read coefficients and thresholds from `metrics.json`. Keep results separate from 200–209. The primary outcome remains the AP gain from adding loss of A² to A, with 2,000 whole-trajectory bootstrap draws. Report onset hits and false alarms at the original top 2% cutoffs.
- Given late alarms in the first study, also test A(t) < 0.4 from the 2017 paper, with and without D(t) ≤ 0.20. Count hits, false alarms, alarms with current high D and alarms with future high D. The two-unit quiet rule guarantees that filtering preserves hits. Measure alarms removed and alarms per onset.
- Repeat seeds 300–303 at 96² with Δt = 0.01 and compare with the matching 64² runs. Report mean D, onset count and AP. Avoid pointwise long-run comparisons. Four seeds provide a small sensitivity check only.
