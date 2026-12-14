"""Post hoc training-set sensitivity. Only fit 100–105 and rep 300–347."""
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
from analyze import FIT, np, features, read, logistic, scores, average_precision
from repeat import NEW

SEED, DRAWS = 20261217, 2000


def load(group, ids, eps):
    rows = [read(group, i, eps) for i in ids]
    x, y = (np.stack(v) for v in zip(*map(features, rows)))
    eligible = np.stack([r[10:-20:10, 0] <= .20 for r in rows])
    assert eligible.shape == y.shape == (len(ids), 498)
    assert np.all(eligible[y]) and np.isfinite(x).all()
    return x, y, eligible


def resample(rng, n):
    return rng.multinomial(n, np.ones(n)/n, size=DRAWS)


def fit(train, counts, gate):
    x, y, eligible = train
    # Repeat whole trajectories, then select usable forecast times. Recompute
    # both means and scales on this sample inside each call to logistic().
    ids = np.repeat(np.arange(len(counts)), counts)
    use = eligible[ids] if gate else np.ones_like(y[ids])
    z, outcome = x[ids][use], y[ids][use]
    assert 0 < outcome.sum() < len(outcome)
    return [logistic(z[:, :k], outcome) for k in (1, 2)]


def weighted_ap_check(y, s, weight, eligible):
    # Independent check at the score cutoff of each true event. A repeated
    # trajectory contributes all its copies together, including tied hits.
    w = np.broadcast_to(weight[:, None], y.shape)
    valid = eligible if eligible is not None else np.ones_like(y)
    total = 0.
    for cutoff, copies in zip(s[y], w[y]):
        if copies:
            prefix = (s >= cutoff) & valid
            total += copies*w[prefix & y].sum()/w[prefix].sum()
    return total/w[y].sum()


def bounds(x):
    assert np.isfinite(x).all()
    return np.quantile(x, [.025, .975]).tolist()


def compare(train, test, train_draws, test_draws, fit_gate, score_gate):
    x, y, eligible = test
    keep = eligible if score_gate else None
    unit = np.ones(len(FIT), dtype=int)
    fitted = fit(train, unit, fit_gate)
    fixed_draws = np.vstack([np.ones(len(NEW), dtype=int), test_draws])
    fixed = []
    for m in fitted:
        s = scores(x, m)
        ap = average_precision(y, s, fixed_draws, keep)
        for j in (0, 1, 2, DRAWS):
            expected = weighted_ap_check(y, s, fixed_draws[j], keep)
            np.testing.assert_allclose(ap[j], expected, atol=1e-12, rtol=0)
        fixed.append(ap)
    fixed_gain = fixed[1] - fixed[0]

    # Group repeated training samples by multiplicity. This changes no draws.
    counts, group = np.unique(train_draws, axis=0, return_inverse=True)
    gains = np.full(DRAWS, np.nan)
    coefficients = np.full(DRAWS, np.nan)
    for i, w in enumerate(counts):
        select = group == i
        models = fit(train, w, fit_gate)
        ap = [average_precision(y, scores(x, m), test_draws[select], keep) for m in models]
        gains[select] = ap[1] - ap[0]
        coefficients[select] = models[1]["b"][2]
    return {
        "fit_eligible_only": fit_gate, "score_eligible_only": score_gate,
        "fit_windows": int(train[2].sum() if fit_gate else train[1].size),
        "score_windows": int(eligible.sum() if score_gate else y.size),
        "AP_A": float(fixed[0][0]), "AP_A_change": float(fixed[1][0]),
        "AP_gain": float(fixed_gain[0]),
        "fixed_fit_gain_p025_p975": bounds(fixed_gain[1:]),
        "refit_gain_p025_p975": bounds(gains),
        "change_standardized_coefficient": fitted[1]["b"][2],
        "refit_coefficient_p025_p975": bounds(coefficients),
    }


def main():
    assert FIT == tuple(range(100, 106)) and NEW == tuple(range(300, 348))
    train, test = load("fit", FIT, 0.), load("rep", NEW, .1)
    assert train[1].sum() == 28 and test[1].sum() == 118
    rng = np.random.default_rng(SEED)
    train_draws = resample(rng, len(FIT))
    test_draws = resample(rng, len(NEW))
    results = {
        "post_hoc": True, "rng_seed": SEED, "draws": DRAWS,
        "unique_training_multiplicities": int(len(np.unique(train_draws, axis=0))),
        "train_events": int(train[1].sum()), "test_events": int(test[1].sum()),
    }
    for key, gates in {"all_all": (False, False), "all_eligible": (False, True),
                       "eligible_eligible": (True, True)}.items():
        results[key] = compare(train, test, train_draws, test_draws, *gates)
    assert results["all_all"]["change_standardized_coefficient"] == results[
        "all_eligible"]["change_standardized_coefficient"]
    text = json.dumps(results, indent=2, allow_nan=False)
    (HERE / "results.json").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
