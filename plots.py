"""Recreate the two Vietnamese figures from the saved observations and metrics."""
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


def vi(v, n=2):
    return f"{v:.{n}f}".replace(".", ",").replace("-", "−")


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
    fig.text(.05, .915, "Một đợt tiêu tán mạnh bắt đầu lúc nào?", weight="bold", fontsize=19)
    fig.text(.05, .85, "Ví dụ từ quỹ đạo 200 với thành phần lực phụ 10%. Vùng tô là cửa sổ dự báo tại t = 66.", color=GREY)
    sel = (t >= 61) & (t <= 78)
    for j, (a, label, col, limits) in enumerate(zip(
            ax, ["D", "A"], [TEAL, BLUE], [(.10, .34), (.04, .70)])):
        configure(a, "y")
        a.set_xlim(61, 78)
        a.set_ylim(limits)
        a.set_ylabel(label, rotation=0, labelpad=15, weight="bold", color=col)
        a.yaxis.set_major_formatter(FuncFormatter(lambda x, _: vi(x)))
        a.axvspan(67, 68, facecolor="#FFEDD3", zorder=-1)
        a.plot(t[sel], r[sel, j], color=col, lw=2.5)
        a.axvline(66, color=GREY, ls=":", lw=1.3)
        a.scatter(66, r[660, j], c=col, s=36, zorder=5, edgecolor="white")
    ax[0].axhline(.20, color=AMBER, lw=1.2, ls="--")
    ax[0].text(61.15, .208, "Ngưỡng D = 0,20", color=AMBER, fontsize=10)
    ax[0].annotate("Vượt ngưỡng lúc 67,2", (67.2, r[672, 0]), xytext=(62.6, .285),
                   color=AMBER, fontsize=10, arrowprops=dict(arrowstyle="->", color=AMBER))
    for y, label in ((.4, "Mốc tham khảo 0,40"), (cutoff, "Mốc 2% ≈ "+vi(cutoff, 3))):
        ax[1].axhline(y, color=AMBER, ls="--", lw=1.2)
        ax[1].text(61.15, y+.02, label, color=AMBER, fontsize=10)
    ax[1].set_xticks(np.arange(62,79,2))
    ax[1].set_xlabel("Thời gian mô phỏng sau giai đoạn khởi động", labelpad=8)
    fig.text(.05, .042, "D là tốc độ tiêu tán động năng. A là biên độ của thành phần vận tốc Fourier (1,0).",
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
    fig.text(.045, .89, "Thêm mức giảm năng lượng có giúp dự báo sớm?", weight="bold", fontsize=18)
    fig.text(.045, .80, "Chênh lệch AP giữa hai mô hình. Giá trị dương có lợi cho mô hình thêm mức giảm năng lượng.",
             color=GREY, fontsize=10.8)
    configure(ax, "x")
    ax.set_ylim(-.55, 2.55)
    ax.set_yticks([2, 1, 0], ["Lực ban đầu  ·  10 quỹ đạo", "Lực phụ 10%  ·  10 quỹ đạo",
                              "Lực phụ 10%  ·  48 quỹ đạo"])
    ax.axvline(0, color=INK, lw=1.3)
    for y, (mid, lo, hi), col in zip([2, 1, 0], values, [BLUE, TEAL, TEAL]):
        ax.plot([lo, hi], [y, y], lw=3, color=col, solid_capstyle="round")
        ax.scatter(mid, y, s=100, color=col, edgecolor="white", zorder=5)
        ax.text(hi+.002, y, ("+" if mid >= 0 else "")+vi(mid, 4), va="center",
                fontsize=10, color=col, weight="bold")
    ax.set_xlim(min(-.010, min(v[1] for v in values)-.005), max(v[2] for v in values)+.015)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: vi(x)))
    fig.text(.045, .105, "Mỗi thanh biểu diễn khoảng phân vị 95% từ 2.000 lần lấy mẫu lại theo quỹ đạo.", color=GREY, fontsize=10)
    fig.text(.045, .047, "Đợt mới bắt đầu trong khoảng từ hơn 1 đến 2 đơn vị thời gian sau lúc dự báo.", color=GREY, fontsize=10)
    fig.savefig(ROOT/"gain.png", dpi=145)
    plt.close(fig)


def eligibility():
    full = json.loads((ROOT/"replicate.json").read_text())["replicate"]["AP"]
    filtered = json.loads((ROOT/"sensitivity.json").read_text())["replicate"]["AP"]
    c = json.loads((ROOT/"confirmation.json").read_text())
    fixed = c["secondary_control"]["gain_over_A"]
    values = [full["gain"], filtered["gain"], c["all"]["gain"], c["eligible"]["gain"], fixed]
    labels = ["Mọi thời điểm", "Chỉ khi D ≤ 0,20", "Mọi thời điểm", "Chỉ khi D ≤ 0,20",
              "Học và chấm khi D ≤ 0,20"]
    yval = [6, 5, 3, 2, 0]
    fig, ax = plt.subplots(figsize=(11.8, 6.2))
    fig.subplots_adjust(left=.30, right=.96, top=.77, bottom=.21)
    fig.text(.04, .908, "Mức giảm năng lượng có ích ở những thời điểm nào?", weight="bold", fontsize=18)
    fig.text(.04, .839, "Chênh lệch AP so với mô hình chỉ dùng biên độ. Giá trị dương có lợi cho mô hình hai biến.",
             color=GREY, fontsize=11)
    configure(ax, "x")
    ax.set_ylim(-.65, 7.4)
    ax.set_yticks(yval, labels)
    ax.axvline(0, color=INK, lw=1.3)
    for y, text in [(7.05, "48 quỹ đạo  ·  Phân tích bổ sung"), (4.05, "32 quỹ đạo  ·  Kiểm tra mới"),
                    (1., "32 quỹ đạo  ·  Khớp lại trên tập cũ")]:
        ax.text(-.392, y, text, transform=ax.get_yaxis_transform(), weight="bold", fontsize=10.5)
    for y, (mid, lo, hi), col in zip(yval, values, [BLUE, AMBER, BLUE, AMBER, TEAL]):
        ax.plot([lo, hi], [y, y], lw=3, color=col, solid_capstyle="round")
        ax.scatter(mid, y, s=105, color=col, edgecolor="white", zorder=5)
        ax.text(hi+.0025, y, ("+" if mid >= 0 else "")+vi(mid, 4), va="center",
                fontsize=10, color=col, weight="bold", bbox=dict(facecolor="white", edgecolor="none", pad=1.2))
    ax.set_xlim(min(v[1] for v in values)-.008, max(v[2] for v in values)+.026)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: vi(x)))
    fig.text(.04, .089, "D là tốc độ tiêu tán động năng lúc dự báo. Cả hai cách chấm đều giữ nguyên các đợt mới.",
             color=GREY, fontsize=10)
    fig.text(.04, .044, "Khoảng phân vị 95% từ 2.000 lần lấy mẫu lại các quỹ đạo kiểm tra, giữ nguyên tập khớp.",
             color=GREY, fontsize=10)
    fig.savefig(ROOT/"eligibility.png", dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    timeline()
    if (ROOT/"replicate.json").exists():
        compare()
    if (ROOT/"confirmation.json").exists():
        eligibility()
