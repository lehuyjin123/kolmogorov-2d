# Verification and reproduction

Start each block in onset unless directed otherwise. Retain an original copy before reintegration. NPZ archives contain arrays and metadata readable with `allow_pickle=False`. Rescoring saved results requires no GPU.

## Quick verification

```sh
python -B audit.py
python -B figures.py
```

[The audit](audit.py) reads both stages, verifies SHA-256, reconstructs crossings from D and checks decision times, U, V, labels and alarm counts. It compares 73 AP values and 40 weighted AP values with scikit-learn, independently reconstructs both bootstrap weight dimensions and checks each result. Figures use the arrays and CSV tables. [Audit results](audit.json) include maximum error.

## Rescoring

The Linux workstation used Python 3, NumPy 2.2.6, SciPy 1.15.3, scikit-learn 1.7.2 and XGBoost 3.2.0. Use separate environments for other versions. Libraries can introduce numerical variation in the solver and trees. The independent scikit-learn check also ran on Windows. Plotting requires Matplotlib.

```sh
python3 -B test_new.py
cd replication
python3 -B repeat_fit.py --score-only --workers 4
```

To refit, run `python3 -B fit.py` before test_new.py and omit --score-only from repeat_fit.py. Training runs on CPU. [Initial models](models/) have hashes in [locked.json](locked.json). The eight refits store individual predictions in place of 40 more models. Rescoring overwrites the corresponding tables.

## Regenerate simulations

Work in a copy without the files to be regenerated. Compile solver using the [64² instructions](../scale/README.md). Generate or retain the three original fit batches. Use Linux with one V100 and two P100s or adjust CUDA architectures and device indices. From onset, follow this order. simulate_new.py compiles fine for reuse by generate.py, which calls nvidia-smi to check temperatures between batches.

```sh
python3 -B simulate_new.py
python3 -B fit.py
python3 -B test_new.py
cd replication
python3 -B generate.py
python3 -B repeat_fit.py --workers 4
cd ..
python3 -B audit.py
python3 -B figures.py
```

## Data layout

- `set_EE_i.npz` holds one initial test batch. EE equals ε × 100 and i identifies a GPU. In replication, `block_gg_i.npz` covers training groups 00–07 and test groups 08–11. seeds lists initial states in order. obs has shape [32,5001,4] with D, A, E, P sampled every 0.1.
- `pred_EE.npz` stores integer t, group 0–95 (seed 4000 + group), labels, true U and V and model scores. all uses four channels, D only dissipation history. binary stores logits.
- `replication/predictions_i.npz` contains training set i predictions at all eligible times. seed is absolute. tags indexes scores and thresholds. An alarm requires a score strictly above threshold. replication/metrics.csv numbers groups from zero and figures from one.
- `replication/crossed.npz` stores ap as training set × model × draw and combined as draw × model. Row zero contains original estimates followed by 5,000 draws. [The draws function](replication/repeat_fit.py) uses seed 2612136000.
- JSON triples give the estimate and percentiles 2.5 and 97.5 in order. Intervals depend on these sampling and simulation assumptions.

## Further checks

- [Threshold calibration](calibration/README.md), 576 additional trajectories. Run `python -B calibration/check.py`.
- [Noise augmentation](noise_training/README.md), 576 additional trajectories. Run `python -B noise_training/check.py`.
- [Demo](demo/README.md) uses standard Python. Verification with `python -B demo/verify.py` requires NumPy.
- [The working paper](Forecasting-burst-onset.pdf) uses [paper.py](paper.py), ReportLab 5.1.3 and pypdf 7.3.1 on Windows with Calibri, Georgia and Consolas. Run `python -B paper.py` with the full tree. The script writes to ../../output/pdf. Its narrative numbers describe the original run and need review for any new data.
