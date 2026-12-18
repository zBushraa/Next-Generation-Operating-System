#!/usr/bin/env python3
"""
make_figures.py - regenerates Fig. 7 and Fig. 8 of the paper from sim.py.

Requires: matplotlib (tested with 3.11). Run in the same folder as sim.py:
    python3 make_figures.py            # writes fig7_results.png/.pdf and fig8_sensitivity.png/.pdf
Figures: serif font, 300 dpi, 7.16 in wide, embeddable Type-42 fonts in the PDF files.
Same seeds as sim.py (0-29 for Fig. 7, 0-19 for Fig. 8).
"""
import statistics
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import sim

matplotlib.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Liberation Serif", "Times New Roman", "DejaVu Serif"],
    "pdf.fonttype": 42, "ps.fonttype": 42,
    "font.size": 8, "axes.titlesize": 8.5, "axes.titleweight": "bold",
    "axes.linewidth": 0.8, "xtick.direction": "in", "ytick.direction": "in",
})
GRAY, ORANGE, TEAL, PURPLE, RED = "#9AA5B1", "#F28E2B", "#1B9AAA", "#7B5EA7", "#D64550"
LOAD, TICKS, W = 0.9, 20000, 200


def stats(rows, key):
    v = [r[key] for r in rows]
    return statistics.fmean(v), statistics.stdev(v)


def fig7(outdir):
    names = ["RR", "Learned", "Learned\n+ envelope"]
    rows = {p: sim.experiment(p, range(30), TICKS, LOAD, W) for p in ("rr", "learned", "guarded")}
    fig, axes = plt.subplots(1, 3, figsize=(7.16, 2.4))
    specs = [("short_resp", "(a) Short jobs: mean response (ticks)", False, "{:.1f}"),
             ("long_resp", "(b) Long jobs: mean response (ticks)", False, "{:.0f}"),
             ("max_gap", "(c) Max waiting gap (ticks, log)", True, "{:,.0f}")]
    for ax, (key, title, log, fmt) in zip(axes, specs):
        ms = [stats(rows[p], key) for p in ("rr", "learned", "guarded")]
        bars = ax.bar(names, [m for m, _ in ms], width=0.6, color=[GRAY, ORANGE, TEAL],
                      edgecolor="black", linewidth=0.8, hatch="")
        for b, h in zip(bars, ("//", "xx", "..")):
            b.set_hatch(h)
        ax.errorbar(range(3), [m for m, _ in ms], yerr=[s for _, s in ms], fmt="none",
                    ecolor="black", capsize=3, linewidth=0.8)
        ax.set_title(title)
        ax.grid(axis="y", color="#DDDDDD", linewidth=0.5); ax.set_axisbelow(True)
        if log:
            ax.set_yscale("log"); ax.set_ylim(30, 3e4)
            ax.axhline(W, color=RED, linestyle="--", linewidth=1.0)
            ax.text(-0.42, W * 1.12, "W = 200", color=RED, ha="left", va="bottom", fontsize=7)
        top = max(m + s for m, s in ms)
        for i, (m, s) in enumerate(ms):
            y = (m + s) * (1.25 if log else 1.0) + (0 if log else top * 0.02)
            ax.text(i, y, fmt.format(m), ha="center", va="bottom", fontweight="bold", fontsize=8)
        if not log:
            ax.set_ylim(0, top * 1.18)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(f"{outdir}/fig7_results.{ext}", dpi=300)
    plt.close(fig)


def fig8(outdir):
    ws = (25, 50, 100, 200, 400, 800)
    data = {w: sim.experiment("guarded", range(20), TICKS, LOAD, w) for w in ws}
    gap = [stats(data[w], "max_gap") for w in ws]
    short = [stats(data[w], "short_resp") for w in ws]
    long_ = [stats(data[w], "long_resp") for w in ws]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.16, 2.5))
    a.plot(ws, ws, "k--", linewidth=1.0, label="Reference: gap = W")
    a.errorbar(ws, [m for m, _ in gap], yerr=[s for _, s in gap], color=TEAL, marker="o",
               linewidth=1.5, capsize=3, label="Measured max gap")
    a.set_xscale("log"); a.set_yscale("log")
    a.set_xticks(ws); a.set_xticklabels([str(w) for w in ws])
    a.set_yticks([30, 100, 300, 800]); a.set_yticklabels(["30", "100", "300", "800"])
    a.minorticks_off()
    a.set_xlabel("Envelope window W (ticks)"); a.set_ylabel("Max waiting gap (ticks)")
    a.set_title("(a) Max waiting gap tracks the window W")
    a.grid(color="#DDDDDD", linewidth=0.5); a.legend(frameon=False, loc="upper left", fontsize=7)
    b.errorbar(range(6), [m for m, _ in short], yerr=[s for _, s in short], color=ORANGE,
               marker="s", linewidth=1.5, capsize=3)
    b.set_xticks(range(6)); b.set_xticklabels([str(w) for w in ws])
    b.set_xlabel("Envelope window W (ticks)")
    b.set_ylabel("Short-job mean response (ticks)", color=ORANGE)
    b.set_title("(b) Cost of a tighter envelope (error bars: s.d., short jobs)")
    b.grid(color="#DDDDDD", linewidth=0.5)
    c = b.twinx()
    c.plot(range(6), [m for m, _ in long_], color=PURPLE, marker="^", linestyle="-.", linewidth=1.5)
    c.set_ylabel("Long-job mean response (ticks)", color=PURPLE)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(f"{outdir}/fig8_sensitivity.{ext}", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    fig7(out); fig8(out)
    print("wrote fig7_results and fig8_sensitivity (.png, .pdf) to", out)
