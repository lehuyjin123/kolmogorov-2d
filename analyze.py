"""Fixed protocol for out-of-sample warning scores and paired uncertainty."""
from flow import ROOT, SAMPLE, np
from simulate import BURN, DURATION, FIT, TEST, FORCING
from scipy.optimize import minimize
from scipy.special import expit
from numpy.lib.stride_tricks import sliding_window_view
import json
import csv


def read(label, seed, eps):
    filename = ROOT / "runs" / f"{label}_{seed}_e{round(100*eps):02d}.npz"
    n, dt = (96, .01) if label == "fine" else (64, .02)
    with np.load(filename, allow_pickle=False) as f:
        for k, v in dict(n=n, dt=dt, seed=seed, eps=eps, sample=SAMPLE,
                         burn=BURN, duration=DURATION).items():
            assert f[k].item() == v, (filename, k, v)
        return f["rows"]


def features(rows):
    D, A = rows[:, :2].T
    assert SAMPLE == .1
    t = np.arange(10, len(rows)-20, 10)
    X = np.column_stack([A[t], A[t-10]**2 - A[t]**2])
    # Events are threshold upcrossings with 20 preceding quiet samples.
    high = D > .20
    onset = np.zeros_like(high)
    onset[20:] = high[20:] & ~sliding_window_view(high[:-1], 20).any(axis=1)
    y = onset[t[:, None] + np.arange(11, 21)].any(axis=1)
    assert y.sum() == onset[21:t[-1]+21].sum()
    return X, y


def logistic(X, y):
    mu, sd = X.mean(axis=0), X.std(axis=0)
    Z = np.column_stack([np.ones(len(y)), (X-mu)/sd])

    def value(b):
        s = Z @ b
        return (np.logaddexp(0, s) - y*s).sum() + .5*(b[1:]@b[1:])

    def grad(b):
        return Z.T @ (expit(Z @ b)-y) + np.r_[0., b[1:]]

    result = minimize(value, np.zeros(Z.shape[1]), jac=grad, method="BFGS")
    assert np.linalg.norm(result.jac) < .0001, result
    b = result.x
    threshold = np.quantile(Z @ b, .98)
    return {"mu": mu.tolist(), "sd": sd.tolist(), "b": b.tolist(),
            "threshold_logit": float(threshold)}


def scores(X, model):
    b = np.array(model["b"])
    return b[0] + ((X[..., :len(b)-1]-model["mu"])/model["sd"]) @ b[1:]


def average_precision(y, s, draws, eligible=None):
    # The base data have no ties. Identical scores from resampled copies
    # of a trajectory share a single weighted precision-recall step.
    assert np.unique(s).size == s.size
    idx = np.argsort(-s.ravel())
    if eligible is not None:
        idx = idx[eligible.ravel()[idx]]
    seed = idx // y.shape[1]
    pos = y.ravel()[idx]
    hits = np.flatnonzero(pos)
    assert len(hits) > 0
    values = []
    for count in draws:
        w = count[seed]
        n = np.cumsum(w)[hits]
        tp = np.cumsum(w[hits])
        precision = tp / np.maximum(n, 1)
        values.append((w[hits] @ precision)/tp[-1] if tp[-1] else np.nan)
    return np.asarray(values)


def interval(v):
    return [float(v[0]), *np.nanquantile(v[1:], [.025, .975]).tolist()]


def test_labels():
    rows = np.zeros((71, 4))
    rows[[20, 21, 41, 62], 0] = .21
    # t=2.0 is outside the first window. t=2.1 and 4.1 lack 20 quiet samples.
    # t=6.2 follows exactly 20 quiet samples and is predicted at t=5.
    assert features(rows)[1].tolist() == [False]*4 + [True]
    rows[:, 0] = 0
    rows[[30, 51], 0] = .21
    assert features(rows)[1].tolist() == [True, False, False, True, False]
    y = np.array([[False, True], [True, False]])
    s = np.array([[4, 3], [2, 1]])
    ap = average_precision(y, s, np.array([[1, 1], [2, 0], [0, 2]]))
    np.testing.assert_allclose(ap, [(.5+2/3)/2, .5, 1.])


def main():
    test_labels()
    assert not set(FIT) & set(TEST)
    train = [features(read("fit", seed, 0.)) for seed in FIT]
    Xfit, yfit = (np.concatenate(v) for v in zip(*train))
    models = {name: logistic(Xfit[:, :i], yfit)
              for i, name in enumerate(["A", "A_change"], start=1)}
    out = {"fit": {"N": len(yfit), "events": int(yfit.sum()), "models": models},
           "AP_fields": ["estimate", "bootstrap_p025", "bootstrap_p975"]}
    random = np.random.default_rng(20261213)
    draws = np.vstack([np.ones(len(TEST), dtype=int),
                       random.multinomial(len(TEST), np.ones(len(TEST))/len(TEST), size=2000)])
    all_ap = []
    summaries = []
    for eps in FORCING:
        trajectories = [read("test", seed, eps) for seed in TEST]
        X, y = (np.stack(v) for v in zip(*(features(a) for a in trajectories)))
        assert y.shape == (len(TEST), 498)
        ss = {k: scores(X, m) for k, m in models.items()}
        stats = {"N": int(y.size), "events": int(y.sum()), "prevalence": float(y.mean())}
        aps = {}
        for name, s in ss.items():
            pred = s >= models[name]["threshold_logit"]
            aps[name] = average_precision(y, s, draws)
            tp, fp = int((pred & y).sum()), int((pred & ~y).sum())
            stats[name] = {"AP": interval(aps[name]), "hits": tp, "false_alarms": fp,
                           "recall": tp / stats["events"], "false_per_100": 100*fp/y.size}
        aps["gain"] = aps["A_change"] - aps["A"]
        stats["gain"] = interval(aps["gain"])
        stats["undefined_bootstrap_samples"] = int(np.isnan(aps["gain"]).sum())
        all_ap.append(aps)
        for i, (seed, arr) in enumerate(zip(TEST, trajectories)):
            D, _, E, P = arr.T
            budget = abs(E[-1]-E[0]-np.trapezoid(P-D, dx=SAMPLE))/np.trapezoid(D, dx=SAMPLE)
            item = dict(seed=seed, epsilon=eps, mean_D=D.mean(), std_D=D.std(),
                        rel_energy_residual=budget, events=y[i].sum())
            for name, s in ss.items():
                alarms = s[i] >= models[name]["threshold_logit"]
                item[name+"_hits"] = (alarms & y[i]).sum()
                item[name+"_false"] = (alarms & ~y[i]).sum()
                item[name+"_AP"] = (average_precision(y[i:i+1], s[i:i+1],
                                    np.ones((1, 1), dtype=int))[0] if y[i].any() else "")
            summaries.append(item)
        out[f"eps_{eps}"] = stats
    out["change_with_forcing"] = {k: interval(all_ap[1][k]-all_ap[0][k]) for k in all_ap[0]}
    out["max_rel_energy_residual_test"] = float(max(r["rel_energy_residual"] for r in summaries))
    with (ROOT / "trajectories.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=summaries[0])
        writer.writeheader()
        writer.writerows(summaries)
    txt = json.dumps(out, indent=2, allow_nan=False)
    (ROOT / "metrics.json").write_text(txt + "\n", encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
