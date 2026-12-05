"""Render the fixed-dimension covariance controls from timing and counter exports.

Counter source_file paths are relative to the Falcon revision_results directory.
All eight records use one million seed-42 queries, one segment, d=8, K=40 and
three indexed directions. Job 89304 supplied the 90% counters with a 50% MPS
allocation. Its repeat of the earlier 99% control reproduced both integer
counters on both backends. Only the separate clean runs supply timing ratios.
"""
import csv
from pathlib import Path

from matplotlib.ticker import NullLocator

from make_figures import plt, save, styles


packet = Path(__file__).resolve().parent
conditions = [
    ("anisotropic_0.99", "99% in top three"),
    ("anisotropic_0.90", "90% in top three"),
    ("anisotropic_0.50", "50% in top three"),
    ("gaussian", "Isotropic"),
]


def main():
    with (packet.parent / "validation" / "seed-uncertainty.csv").open(newline="") as file:
        timings = {r["distribution"]: r for r in csv.DictReader(file)
                   if (r["source"], r["transform"], r["dim"], r["points"],
                       r["events"], r["k"], r["baseline"]) ==
                      ("synthetic", "raw", "8", "1000000", "1", "40", "cuvs_bf")}
    with (packet / "data" / "covariance-counters.csv").open(newline="") as file:
        counters = {r["distribution"]: r for r in csv.DictReader(file)
                    if r["backend"] == "fgc_pca" and r["seed"] == "42"}

    fig, (runtime, work) = plt.subplots(1, 2, figsize=(5.7, 2.04), sharey=True)
    fig.subplots_adjust(left=0.205, right=0.985, bottom=0.25, top=0.86, wspace=0.15)
    runtime.set_xscale("log")
    runtime.axvline(1, color="#777777", linewidth=0.85, linestyle="--")
    runtime.set_xlim(0.68, 36)
    runtime.set_xticks([1, 2, 5, 10, 20], ["1", "2", "5", "10", "20"])
    runtime.xaxis.set_minor_locator(NullLocator())
    runtime.set_title("Relative runtime")
    runtime.set_xlabel("cuVS time / FastGraph time")
    runtime.set_yticks(range(len(conditions)), [label for _, label in conditions])
    runtime.set_ylim(len(conditions) - 0.55, -0.55)

    blue = styles["fgc_pca"][0]
    for y, (distribution, _) in enumerate(conditions):
        row = timings[distribution]
        estimate = float(row["geometric_mean_speedup"])
        if row["ci95_low"]:
            low, high = float(row["ci95_low"]), float(row["ci95_high"])
            runtime.errorbar(estimate, y, xerr=[[estimate - low], [high - estimate]],
                             fmt="o", color="#333333", capsize=3)
        else:
            runtime.plot(estimate, y, marker="D", color="#333333", markerfacecolor="white")
        # Put the largest ratio's label on the inside of its plotting range.
        rightmost = estimate > 10
        runtime.annotate(f"{estimate:.2f}×", (estimate, y),
                         xytext=(-6 if rightmost else 6, 0), textcoords="offset points",
                         ha="right" if rightmost else "left", va="center", fontsize=9)

        counter = counters[distribution]
        n = int(counter["queries"])
        fraction = 100 * int(counter["candidate_checks"]) / (n * (n - 1))
        work.barh(y, fraction, height=0.34, color=blue)
        work.annotate(f"{fraction:.2f}%", (fraction, y), xytext=(3, 0),
                      textcoords="offset points", va="center", fontsize=9)

    work.set_title("FastGraph candidate checks")
    work.set_xlim(0, 36)
    work.set_xticks([0, 10, 20, 30], ["0%", "10%", "20%", "30%"])
    work.set_xlabel("Eligible pairs evaluated")
    for ax in (runtime, work):
        ax.spines["left"].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", labelsize=9)
    save(fig, "covariance-controls")


if __name__ == "__main__":
    main()
