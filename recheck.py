"""Evaluation on new seeds with model coefficients frozen in metrics.json."""
from analyze import (ROOT, FIT, TEST, np, csv, json, features, read, scores,
                     average_precision, interval)
from repeat import NEW, FINE


def evaluate(label, seeds, models):
    X, y, now, later, records = [], [], [], [], []
    for seed in seeds:
        r = read(label, seed, .1)
        x, onset = features(r)
        high = r[:, 0] > .20
        times = np.arange(10, len(r)-20, 10)
        X.append(x)
        y.append(onset)
        now.append(high[times])
        later.append(high[times[:, None]+np.arange(11, 21)].any(axis=1))
        records.append({"label": label, "seed": seed, "mean_D": r[:, 0].mean(),
                        "events": onset.sum(), "high_in_window": later[-1].sum()})
    X, y, now, later = map(np.stack, (X, y, now, later))
    ns = len(seeds)
    assert y.shape == (ns, 498) and not np.any(y & now)
    draws = np.ones((1, ns), dtype=int)
    if ns == len(NEW):
        rng = np.random.default_rng(20261214)
        draws = np.vstack([draws, rng.multinomial(ns, np.ones(ns)/ns, size=2000)])
    summary = {"N": int(y.size), "events": int(y.sum()), "prevalence": float(y.mean()),
               "mean_D": float(np.mean([j["mean_D"] for j in records])),
               "high_in_window": int(later.sum()), "seeds": ns}
    ap, alerts = {}, {}
    for name, m in models.items():
        s = scores(X, m)
        ap[name] = average_precision(y, s, draws)
        alerts[name] = s >= m["threshold_logit"]
    ap["gain"] = ap["A_change"] - ap["A"]
    assert not np.isnan(ap["gain"]).any()
    summary["AP"] = {name: interval(v) if len(v)>1 else float(v[0]) for name, v in ap.items()}
    alerts["A_lt_0.4"] = X[:, :, 0] < .4
    alerts["A_lt_0.4_D_le_0.2"] = alerts["A_lt_0.4"] & ~now
    for name, z in alerts.items():
        tp, fp = int((z & y).sum()), int((z & ~y).sum())
        summary[name] = {"hits": tp, "false_alarms": fp, "alarms": int(z.sum()),
                         "recall": tp/summary["events"], "false_per_100": 100*fp/y.size,
                         "precision": tp/(tp+fp) if tp+fp else None,
                         "already_high": int((z & now).sum()),
                         "high_in_window": int((z & later).sum())}
        for i, record in enumerate(records):
            record[name+"_hits"] = int((z[i] & y[i]).sum())
            record[name+"_false"] = int((z[i] & ~y[i]).sum())
    return summary, records


def main():
    assert not set(NEW) & (set(FIT) | set(TEST))
    models = json.loads((ROOT / "metrics.json").read_text())["fit"]["models"]
    rep, records = evaluate("rep", NEW, models)
    coarse4, _ = evaluate("rep", FINE, models)
    fine4, fine_records = evaluate("fine", FINE, models)
    out = {"replicate": rep, "coarse4": coarse4, "fine4": fine4}
    with (ROOT / "replicate.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=records[0])
        writer.writeheader()
        writer.writerows(records + fine_records)
    report = json.dumps(out, indent=2, allow_nan=False)
    (ROOT / "replicate.json").write_text(report+"\n", encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
