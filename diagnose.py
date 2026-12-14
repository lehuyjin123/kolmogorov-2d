"""Post-hoc distinction between forecasting high D and a *new* onset."""
from analyze import ROOT, TEST, FORCING, np, json, csv, read, features, scores


def main():
    models = json.loads((ROOT / "metrics.json").read_text())["fit"]["models"]
    output = []
    for eps in FORCING:
        data = []
        for seed in TEST:
            r = read("test", seed, eps)
            X, onset = features(r)
            t = np.arange(10, len(r)-20, 10)
            high = r[:, 0] > .20
            future = high[t[:, None] + np.arange(11, 21)].any(axis=1)
            data.append((X, high[t], future, onset))
        X, now, future, onset = (np.concatenate(a) for a in zip(*data))
        alarms = {name: scores(X, m) >= m["threshold_logit"] for name, m in models.items()}
        alarms["A_lt_0.4"] = X[:, 0] < .4
        for name, z in alarms.items():
            assert not (z & now & onset).any()
            output.append(dict(epsilon=eps, model=name, windows=len(now),
                               high_in_window=future.sum(), onsets=onset.sum(),
                               alarms=z.sum(), already_high=(z & now).sum(),
                               hit_high_in_window=(z & future).sum(),
                               hit_onset=(z & onset).sum()))
    with (ROOT / "diagnostic.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=output[0])
        writer.writeheader()
        writer.writerows(output)


if __name__ == "__main__":
    main()
