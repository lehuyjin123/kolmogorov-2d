"""Independent checks of event labels, causal features and pooled AP."""
from analyze import ROOT, FIT, TEST, read, np, json, features, scores
from repeat import NEW, FINE


def direct_labels(D):
    # Each above-threshold sample maps to the unique integer decision
    # preceding it by a lead time strictly greater than 1 and at most 2.
    result = set()
    last = -1
    for i, value in enumerate(D):
        if value > .2:
            if i-last > 20:
                result.add((i-1)//10 - 1)
            last = i
    return result.intersection(range(1, 499))


def check_set(label, seeds, eps, models, summary):
    examples = []
    for seed in seeds:
        r = read(label, seed, eps)
        x, y = features(r)
        direct = direct_labels(r[:, 0])
        assert direct == set(np.where(y)[0]+1), (label, seed)
        # Replace the last half with zeros, including the full history
        # of the forecast target after t=250. Earlier features must agree.
        cut = r.copy()
        cut[2501:] = 0.
        assert np.array_equal(x[:250], features(cut)[0][:250])
        assert np.isfinite(r).all() and np.min(r[:, :3]) >= 0
        examples.extend((r[t*10, 1], r[t*10-10, 1]**2-r[t*10, 1]**2, t in direct)
                        for t in range(1, 499))
    if label == "fit":
        assert len(examples) == summary["N"] and sum(e[-1] for e in examples) == summary["events"]
        return
    data = np.array(examples)
    assert len(data) == summary["N"] and data[:, -1].sum() == summary["events"]
    for name, m in models.items():
        Z = data[:, :len(m["mu"])]
        b = m["b"]
        direct = b[0] + np.sum((Z-m["mu"])/m["sd"] * b[1:], axis=1)
        np.testing.assert_allclose(direct, scores(data[:, :2], m), atol=1e-12)
        ranked = np.argsort(direct)[::-1]
        positions = np.flatnonzero(data[ranked, -1])+1
        direct_ap = np.mean(np.arange(1, len(positions)+1)/positions)
        reference = summary["AP"][name] if "AP" in summary else summary[name]["AP"]
        if isinstance(reference, list):
            reference = reference[0]
        assert abs(direct_ap-reference) < 1e-12
        pred = direct >= m["threshold_logit"]
        assert int(data[pred, -1].sum()) == summary[name]["hits"]
        assert int(pred.sum()) == summary[name]["hits"] + summary[name]["false_alarms"]


if __name__ == "__main__":
    initial = json.loads((ROOT/"metrics.json").read_text())
    repeat = json.loads((ROOT/"replicate.json").read_text())
    models = initial["fit"]["models"]
    check_set("fit", FIT, 0., models, initial["fit"])
    for eps in (0., .1):
        check_set("test", TEST, eps, models, initial[f"eps_{eps}"])
    check_set("rep", NEW, .1, models, repeat["replicate"])
    check_set("rep", FINE, .1, models, repeat["coarse4"])
    check_set("fine", FINE, .1, models, repeat["fine4"])
    print("All 78 main trajectories passed label, causality and summary checks.")
