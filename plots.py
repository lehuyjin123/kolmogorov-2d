"""Recreate the three figures from the saved observations and metrics."""
from analyze import ROOT, SAMPLE, read, np, json
import os
import tempfile

# Keep Matplotlib's transient cache project-local.
_tempdir = tempfile.TemporaryDirectory(dir=ROOT)
os.environ["MPLCONFIGDIR"] = _tempdir.name
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

INK, GREY, GRID, TEAL, AMBER, BLUE = "#162F44", "#526B7D", "#DCE6EC", "#008777", "#AC5118", "#265DAB"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK,
                     "axes.labelcolor": GREY, "xtick.color": GREY, "ytick.color": GREY})


def format_number(v, n=2):
    return f"{v:.{n}f}".replace("-", "−")


def configure(ax, axis):
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=8)
    ax.grid(axis=axis, color=GRID, lw=.8)
    ax.set_axisbelow(True)


def timeline():
    r = read("test", 200, .1)
    t = np.arange(len(r))*SAMPLE
    metrics = json.loads((ROOT / "metrics.json").read_text())
    m = metrics["fit"]["models"]["A"]
    cutoff = m["mu"][0] + m["sd"][0]*(m["threshold_logit"] - m["b"][0])/m["b"][1]
    fig, ax = plt.subplots(2, 1, figsize=(10.7, 5.65), sharex=True)
    fig.subplots_adjust(left=.10, right=.962, top=.78, bottom=.20, hspace=.30)
    fig.text(.05, .915, "When does a dissipation burst start?", weight="bold", fontsize=19)
    fig.text(.05, .85, "Trajectory 200 with 10% secondary forcing. Shading marks the forecast window at t = 66.", color=GREY)
    sel = (t >= 61) & (t <= 78)
    for j, (a, label, col, limits) in enumerate(zip(
            ax, ["D", "A"], [TEAL, BLUE], [(.10, .34), (.04, .70)])):
        configure(a, "y")
        a.set_xlim(61, 78)
        a.set_ylim(limits)
        a.set_ylabel(label, rotation=0, labelpad=15, weight="bold", color=col)
        a.yaxis.set_major_formatter(FuncFormatter(lambda x, _: format_number(x)))
        a.axvspan(67, 68, facecolor="#FFEDD3", zorder=-1)
        a.plot(t[sel], r[sel, j], color=col, lw=2.5)
        a.axvline(66, color=GREY, ls=":", lw=1.3)
        a.scatter(66, r[660, j], c=col, s=36, zorder=5, edgecolor="white")
    ax[0].axhline(.20, color=AMBER, lw=1.2, ls="--")
    ax[0].text(61.15, .208, "Threshold D = 0.20", color=AMBER, fontsize=10)
    ax[0].annotate("Crossing at 67.2", (67.2, r[672, 0]), xytext=(62.6, .285),
                   color=AMBER, fontsize=10, arrowprops=dict(arrowstyle="->", color=AMBER))
    for y, label in ((.4, "Reference 0.40"), (cutoff, "Top 2% ≈ "+format_number(cutoff, 3))):
        ax[1].axhline(y, color=AMBER, ls="--", lw=1.2)
        ax[1].text(61.15, y+.02, label, color=AMBER, fontsize=10)
    ax[1].set_xticks(np.arange(62,79,2))
    ax[1].set_xlabel("Simulation time after burn-in", labelpad=8)
    fig.text(.05, .042, "D is the kinetic energy dissipation rate. A is the amplitude of velocity Fourier mode (1,0).",
             color=GREY, fontsize=10)
    fig.savefig(ROOT/"timeline.png", dpi=145)
    plt.close(fig)


def compare():
    m = json.loads((ROOT/"metrics.json").read_text())
    r = json.loads((ROOT/"replicate.json").read_text())
    data = [m["eps_0.0"], m["eps_0.1"], r["replicate"]]
    values = [d.get("AP", d)["gain"] for d in data]
    fig, ax = plt.subplots(figsize=(10.7, 4.55))
    fig.subplots_adjust(left=.30, right=.94, top=.72, bottom=.28)
    fig.text(.045, .89, "Does energy loss improve early warnings?", weight="bold", fontsize=18)
    fig.text(.045, .80, "Positive differences in average precision favor the model with energy loss.",
             color=GREY, fontsize=10.8)
    configure(ax, "x")
    ax.set_ylim(-.55, 2.55)
    ax.set_yticks([2, 1, 0], ["Original forcing · 10 runs", "10% secondary · 10 runs",
                              "10% secondary · 48 runs"])
    ax.axvline(0, color=INK, lw=1.3)
    for y, (mid, lo, hi), col in zip([2, 1, 0], values, [BLUE, TEAL, TEAL]):
        ax.plot([lo, hi], [y, y], lw=3, color=col, solid_capstyle="round")
        ax.scatter(mid, y, s=100, color=col, edgecolor="white", zorder=5)
        ax.text(hi+.002, y, ("+" if mid >= 0 else "")+format_number(mid, 4), va="center",
                fontsize=10, color=col, weight="bold")
    ax.set_xlim(min(-.010, min(v[1] for v in values)-.005), max(v[2] for v in values)+.015)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: format_number(x)))
    fig.text(.045, .105, "Bars show 95% percentile intervals from 2,000 whole-trajectory bootstrap draws.", color=GREY, fontsize=10)
    fig.text(.045, .047, "The target is a new onset more than one and at most two time units after the decision.", color=GREY, fontsize=10)
    fig.savefig(ROOT/"gain.png", dpi=145)
    plt.close(fig)


def eligibility():
    full = json.loads((ROOT/"replicate.json").read_text())["replicate"]["AP"]
    filtered = json.loads((ROOT/"sensitivity.json").read_text())["replicate"]["AP"]
    c = json.loads((ROOT/"confirmation.json").read_text())
    fixed = c["secondary_control"]["gain_over_A"]
    values = [full["gain"], filtered["gain"], c["all"]["gain"], c["eligible"]["gain"], fixed]
    labels = ["All decisions", "Only D ≤ 0.20", "All decisions", "Only D ≤ 0.20",
              "Fit and test at D ≤ 0.20"]
    yval = [6, 5, 3, 2, 0]
    fig, ax = plt.subplots(figsize=(11.8, 6.2))
    fig.subplots_adjust(left=.30, right=.96, top=.77, bottom=.21)
    fig.text(.04, .908, "When does energy loss help?", weight="bold", fontsize=18)
    fig.text(.04, .839, "AP difference relative to amplitude alone. Positive values favor the two-feature model.",
             color=GREY, fontsize=11)
    configure(ax, "x")
    ax.set_ylim(-.65, 7.4)
    ax.set_yticks(yval, labels)
    ax.axvline(0, color=INK, lw=1.3)
    for y, text in [(7.05, "48 runs · Post hoc analysis"), (4.05, "32 runs · Confirmation"),
                    (1., "32 runs · Refit on original training data")]:
        ax.text(-.392, y, text, transform=ax.get_yaxis_transform(), weight="bold", fontsize=10.5)
    for y, (mid, lo, hi), col in zip(yval, values, [BLUE, AMBER, BLUE, AMBER, TEAL]):
        ax.plot([lo, hi], [y, y], lw=3, color=col, solid_capstyle="round")
        ax.scatter(mid, y, s=105, color=col, edgecolor="white", zorder=5)
        ax.text(hi+.0025, y, ("+" if mid >= 0 else "")+format_number(mid, 4), va="center",
                fontsize=10, color=col, weight="bold", bbox=dict(facecolor="white", edgecolor="none", pad=1.2))
    ax.set_xlim(min(v[1] for v in values)-.008, max(v[2] for v in values)+.026)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: format_number(x)))
    fig.text(.04, .089, "D is dissipation at decision time. Both scoring rules retain all target onsets.",
             color=GREY, fontsize=10)
    fig.text(.04, .044, "95% intervals use 2,000 bootstrap draws of test trajectories with fixed training data.",
             color=GREY, fontsize=10)
    fig.savefig(ROOT/"eligibility.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    timeline()
    if (ROOT/"replicate.json").exists():
        compare()
    if (ROOT/"confirmation.json").exists():
        eligibility()
