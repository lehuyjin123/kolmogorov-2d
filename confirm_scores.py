"""Paired evaluation on seed 500--531 only. No tuning on these trajectories."""
from analyze import (ROOT, np, json, FIT, TEST, read, features, logistic, scores,
                     average_precision, interval)
from audit import direct_labels
from confirm import CONFIRM
from repeat import NEW


def subset_training_model():
    x_rows, y_rows = [], []
    for seed in FIT:
        a = read("fit", seed, 0.)
        x, y = features(a)
        use = a[10:-20:10, 0] <= .20
        x_rows.append(x[use])
        y_rows.append(y[use])
    X = np.concatenate(x_rows)
    y = np.concatenate(y_rows)
    model = logistic(X, y)
    model.pop("threshold_logit")  # Only AP is evaluated for this separate control.
    return dict(N=len(y), events=int(y.sum()), model=model)


def main():
    assert not set(CONFIRM) & set(NEW + FIT + TEST)
    params = json.loads((ROOT/"metrics.json").read_text())["fit"]["models"]
    train = subset_training_model()
    trajectories = [read("confirm", k, .1) for k in CONFIRM]
    X, y = (np.stack(v) for v in zip(*map(features, trajectories)))
    for rows, x0, y0 in zip(trajectories, X, y):
        assert direct_labels(rows[:, 0]) == set(np.where(y0)[0]+1)
        cut = rows.copy()
        cut[2501:] = 0.
        assert np.array_equal(features(cut)[0][:250], x0[:250])
    ns = len(CONFIRM)
    eligible = np.stack([r[10:-20:10, 0] <= .20 for r in trajectories])
    assert eligible.shape == y.shape == (ns, 498)
    assert np.all(eligible[y])
    rng = np.random.default_rng(20261215)
    draws = np.vstack([np.ones(ns, dtype=int),
                       rng.multinomial(ns, np.ones(ns)/ns, size=2000)])

    def compute(model, mask):
        s = scores(X, model)
        ap = average_precision(y, s, draws, eligible=mask)
        direct = y[mask][np.argsort(-s[mask])]
        ranks = np.flatnonzero(direct)+1
        assert abs(np.mean(np.arange(1, len(ranks)+1)/ranks)-ap[0]) < 1e-12
        assert np.isfinite(ap).all()
        return ap

    report = {"seeds": ns, "events": int(y.sum()), "AP_fields": ["estimate", "p025", "p975"]}
    gain = {}
    for name, use in [("all", np.ones_like(y)), ("eligible", eligible)]:
        vals = {k: compute(m, use) for k, m in params.items()}
        gain[name] = vals["A_change"] - vals["A"]
        report[name] = {"N": int(use.sum()), **{k: interval(v) for k, v in vals.items()},
                        "gain": interval(gain[name])}
        if name == "eligible":
            extra = compute(train["model"], use)
            report["secondary_control"] = {
                "training": train,
                "AP": interval(extra),
                "gain_over_A": interval(extra-vals["A"]),
                "gain_over_frozen_A_change": interval(extra-vals["A_change"])}
    report["paired_difference_in_gain"] = interval(gain["all"]-gain["eligible"])
    report["reversal_criterion_met"] = bool(report["all"]["gain"][1] > 0
                                             and report["eligible"]["gain"][2] < 0)
    txt = json.dumps(report, indent=2, allow_nan=False)
    (ROOT / "confirmation.json").write_text(txt+"\n", encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
