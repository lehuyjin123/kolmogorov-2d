# Forecast from the latest 11 samples

Run `python -B forecast.py` here. The program needs only standard Python and local files. Keep the directory structure intact. It verifies the two saved tree models by hash, computes 37 features from 11 samples and applies an independently calibrated threshold.

[The example](example.csv) covers t = 153 to 154 of seed 4000 at ε = 0.10 and 96². The program reads no future values. Predicted early and late maxima of 0.19245 and 0.26152 give 0.00755, above the 0.00262 alarm cutoff. The actual onset was at 155.3. This known example illustrates behavior and cannot estimate accuracy.

```sh
python -B forecast.py example.csv --model clean --noise 0
python -B forecast.py example.csv --model augmented --noise 0.05
```

The noise option selects a cutoff for assumed noise without modifying your data. Use header `time,D,A,E,P` and exactly 11 increasing rows spaced 0.1 apart, ending at an integer time. Match the [simulation normalization](../README.md). The clean model supports 0, 0.01 and 0.05. The augmented model also supports 0.10. Different cutoffs prevent a direct alarm-count comparison in this example. The nominal budget is 0.10 false alarms per 100 decisions. The score is uncalibrated.

[Verification](verify.py) reconstructs windows from saved arrays using NumPy. Run `python -B verify.py` to compare standard Python inference against XGBoost predictions on sampled windows. [Results](checks.json). This research reader supports only these numerical-split regression trees.

## Unknown noise

Run `python -B adaptive.py example.csv`. The [adaptive rule](../adaptive/README.md) estimates noise from 11 samples and selects a model and cutoff. Run `python -B verify_adaptive.py` with NumPy and the saved data to recheck 3,120 windows including 731 alarms. [Verification results](adaptive-check.json).
