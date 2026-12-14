"""Post hoc benchmarks for the same onset task. Run with python -B baselines/compare.py."""
from __future__ import annotations

import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
from analyze import (FIT, TEST, SAMPLE, np, read, features, logistic, scores,
                     average_precision, interval)
from repeat import NEW
from audit import direct_labels


COLUMNS = ("A", "loss_A2", "D", "rise_D")
MODELS = {"A": (0,), "A_change": (0, 1), "D": (2,), "D_change": (2, 3),
          "D_A": (2, 0), "D_A_change": (2, 0, 1), "D_change_A": (2, 3, 0),
          "full": (2, 3, 0, 1)}
PAIRS = [("A_change", "A"), ("D_change", "D"), ("A_change", "D_change"),
         ("D_A_change", "D_A"), ("full", "D_change_A"), ("full", "D_change"),
         ("D_change_A", "D_change"), ("full", "A_change")]
BOOT = 20261214


def predictors(current, previous):
    """Pure snapshots in D,A order. No series, labels, or future inputs."""
    d, a = current.T
    old_d, old_a = previous.T
    return np.column_stack([a, old_a**2 - a**2, d, d-old_d])


def sample(split, seed, epsilon):
    r = read(split, seed, epsilon)
    assert SAMPLE == .1 and r.shape == (5001, 4) and np.isfinite(r).all()
    times = np.arange(1, 499) * 10
    x = predictors(r[times, :2], r[times-10, :2])
    original, y = features(r)
    np.testing.assert_array_equal(x[:, :2], original)
    assert direct_labels(r[:, 0]) == set(1 + np.flatnonzero(y))
    assert not np.any(y & (x[:, 2] > .20))
    # Repeat at three origins using only a prefix through the forecast instant.
    for k in (1, 250, 498):
        prefix = r[:10*k+1, :2]
        short = predictors(prefix[10::10], prefix[:-10:10])
        np.testing.assert_array_equal(short, x[:k])
    return x, y


def fit_models(eligible_only=False):
    data = [sample("fit", i, 0.) for i in FIT]
    x, y = [np.concatenate(z) for z in zip(*data)]
    reference = json.loads((HERE.parent / "metrics.json").read_text())["fit"]
    assert reference["N"] == len(y) and reference["events"] == y.sum()
    if eligible_only:
        keep = x[:, 2] <= .20
        x, y = x[keep], y[keep]
        assert y.sum() == reference["events"]
    fitted = {}
    for name, cols in MODELS.items():
        z = x[:, cols]
        if not eligible_only and name in ("A", "A_change"):
            # Use coefficients previously frozen for the independent replication.
            m = reference["models"][name]
            rebuilt = logistic(z, y)
            np.testing.assert_allclose(scores(z, m), scores(z, rebuilt), rtol=1e-8, atol=1e-8)
        else:
            m = logistic(z, y)
        fitted[name] = dict(m, columns=[COLUMNS[j] for j in cols])
    return {"seeds": list(FIT), "epsilon": 0., "n": len(y), "events": int(y.sum()),
            "models": fitted}


def paired_ap(y, s, weights, eligible=None):
    """Only positive ranks enter AP. Precompute counts by trajectory up to each hit."""
    assert np.isfinite(s).all() and np.unique(s).size == s.size and y.shape == s.shape
    order = np.argsort(-s.ravel())
    if eligible is not None:
        assert eligible.shape == y.shape and not np.any(y & ~eligible)
        order = order[eligible.ravel()[order]]
    traj = order // y.shape[1]
    hits = np.flatnonzero(y.ravel()[order])
    # Row j represents all ranks strictly after hit j-1 and through hit j.
    bins = np.searchsorted(hits, np.arange(len(traj)), side="left")
    delta = np.zeros((len(hits)+1, len(y)), dtype=int)
    np.add.at(delta, (bins, traj), 1)
    ranked = weights @ np.cumsum(delta[:-1], axis=0).T
    hit_weights = weights[:, traj[hits]]
    tp = np.cumsum(hit_weights, axis=1)
    assert np.all(tp[:, -1] > 0)
    ap = (hit_weights * (tp / np.maximum(ranked, 1))).sum(axis=1) / tp[:, -1]
    # Compare to main implementation, including repetitions and omissions of seeds.
    check = np.array([0, 1, 3, 137, 2000])
    reference = s if eligible is None else demote_high(s, eligible)
    np.testing.assert_allclose(ap[check], average_precision(y, reference, weights[check]),
                               atol=1e-14, rtol=0)
    return ap


def demote_high(logit, eligible):
    # Skip no windows. Each eligible logit ranks higher than every ineligible logit.
    # This transform depends only on the current measurement and fitted score.
    return eligible.astype(float) + np.arctan(logit)/np.pi


def main():
    assert FIT == tuple(range(100, 106)) and NEW == tuple(range(300, 348))
    assert not set(NEW).intersection(FIT + TEST)
    fit = fit_models()
    restricted = fit_models(eligible_only=True)
    rep = [sample("rep", seed, .1) for seed in NEW]
    x, y = [np.stack(z) for z in zip(*rep)]
    n = len(NEW)
    assert y.shape == (48, 498)
    rng = np.random.default_rng(BOOT)
    weights = np.vstack([np.ones(n, dtype=int), rng.multinomial(n, np.ones(n)/n, size=2000)])
    eligible = x[:, :, 2] <= .20
    out = {"post_hoc": True, "fit": fit, "fit_eligible": restricted,
           "test": {"seeds": list(NEW), "epsilon": .1,
           "n": int(y.size), "events": int(y.sum()), "prevalence": float(y.mean()),
           "eligible_n": int(eligible.sum()), "eligible_prevalence": float(y[eligible].mean()),
           "above_threshold_at_prediction": int((x[:, :, 2] > .2).sum())},
           "bootstrap": {"seed": BOOT, "draws": 2000, "unit": "trajectory",
                         "fields": ["AP_or_difference", "p025", "p975"]}}
    fixed = {}
    for mode in ("raw", "demote_high", "refit_eligible"):
        fitted = restricted if mode == "refit_eligible" else fit
        ap = {}
        for name, cols in MODELS.items():
            s = scores(x[:, :, cols], fitted["models"][name])
            if mode == "raw":
                ap[name] = paired_ap(y, s, weights)
            else:
                # Restrict the ranked list, retaining the original trajectory IDs.
                ap[name] = paired_ap(y, s, weights, eligible)
                # Demotion and filtering must agree, including each bootstrap draw.
                demoted = paired_ap(y, demote_high(s, eligible), weights)
                np.testing.assert_array_equal(ap[name], demoted)
        if mode == "demote_high":
            fixed = ap
        elif mode == "refit_eligible":
            np.testing.assert_array_equal(fixed["A"], ap["A"])
            out["eligible_refit_minus_frozen"] = {
                name: interval(ap[name] - fixed[name]) for name in MODELS
            }
        out[mode] = {"AP": {k: interval(v) for k, v in ap.items()},
                     "differences": {a+" - "+b: interval(ap[a]-ap[b]) for a, b in PAIRS}}
    ref = json.loads((HERE.parent / "replicate.json").read_text())["replicate"]
    assert y.size == ref["N"] and y.sum() == ref["events"]
    for name in ("A", "A_change"):
        np.testing.assert_allclose(out["raw"]["AP"][name], ref["AP"][name], atol=1e-14, rtol=0)
    np.testing.assert_allclose(out["raw"]["differences"]["A_change - A"], ref["AP"]["gain"],
                               atol=1e-14, rtol=0)
    (HERE / "results.json").write_text(json.dumps(out, indent=2, allow_nan=False)+"\n",
                                       encoding="utf-8")
    print(out["test"])
    print("eligible fit:", restricted["n"], restricted["events"])
    for mode in ("raw", "demote_high", "refit_eligible"):
        print(mode)
        for group in ("AP", "differences"):
            for name, values in out[mode][group].items():
                print(f"{name:<22}", " ".join(f"{v:+.6f}" for v in values))


if __name__ == "__main__":
    main()
