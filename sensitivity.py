"""Exploratory evaluation after both experiments. No model refitting."""
from analyze import (ROOT, np, json, TEST, features, read, scores, interval,
                     average_precision)
from repeat import NEW


def subset(label, eps, seeds, models):
    runs = [read(label, k, eps) for k in seeds]
    X, y = [np.stack(items) for items in zip(*map(features, runs))]
    eligible = np.stack([r[10:-20:10, 0] <= .20 for r in runs])
    assert eligible.shape == y.shape and np.all(eligible[y])
    ns = len(seeds)
    rng = np.random.default_rng(20261214 if label == "rep" else 20261213)
    draws = np.vstack([np.ones(ns, dtype=int),
                       rng.multinomial(ns, np.ones(ns)/ns, size=2000)])
    ap = {}
    for name, model in models.items():
        s = scores(X, model)
        ap[name] = average_precision(y, s, draws, eligible=eligible)
        ordered = np.argsort(-s[eligible])
        ranks = np.flatnonzero(y[eligible][ordered])+1
        direct = np.mean(np.arange(1, len(ranks)+1)/ranks)
        assert abs(ap[name][0]-direct) < 1e-12
    ap["gain"] = ap["A_change"]-ap["A"]
    return {"windows": int(eligible.sum()), "events": int(y.sum()),
            "AP": {k: interval(v) for k, v in ap.items()}}


if __name__ == "__main__":
    params = json.loads((ROOT/"metrics.json").read_text())["fit"]["models"]
    report = {f"test_{eps}": subset("test", eps, TEST, params) for eps in (0., .1)}
    report["replicate"] = subset("rep", .1, NEW, params)
    txt = json.dumps(report, indent=2, allow_nan=False)
    (ROOT/"sensitivity.json").write_text(txt+"\n", encoding="utf-8")
    print(txt)
