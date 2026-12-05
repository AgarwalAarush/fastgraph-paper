"""Render the appendix sweeps from the tagged historical benchmark CSVs."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import quantiles

from matplotlib.ticker import NullLocator

from make_figures import names, plt, save, styles


def draw_sweep(data, panels, x_values, group_key, xlabel):
    fig, axes = plt.subplots(1, len(panels), figsize=(6, 1.72), sharey=True)
    fig.subplots_adjust(left=0.105, right=0.985, top=0.70, bottom=0.25, wspace=0.10)
    for (title, panel), ax in zip(panels, axes):
        for backend, label in names.items():
            centers, lower, upper = [], [], []
            for x in x_values:
                values = data[backend, *group_key(panel, x)]
                expected = 3 if backend == "cagra_nnd" else 7
                if len(values) != expected:
                    raise ValueError(f"{backend}, {panel}, {x}: expected {expected} repetitions")
                q1, center, q3 = quantiles(values, n=4, method="inclusive")
                centers.append(center)
                lower.append(center - q1)
                upper.append(q3 - center)
            color, marker, linestyle = styles[backend]
            ax.errorbar(x_values, centers, yerr=[lower, upper], label=label, color=color,
                        marker=marker, linestyle=linestyle, capsize=1.7, markersize=3.5)
        ax.set_title(title, fontsize=9, pad=2)
        ax.set_yscale("log")
        ax.yaxis.set_minor_locator(NullLocator())
        ax.grid(axis="y")
        ax.tick_params(labelsize=8, pad=2)
    axes[0].set_ylabel("Build + query (s)", fontsize=9)
    fig.supxlabel(xlabel, fontsize=9, y=0.015)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, ncols=5, loc="upper center", bbox_to_anchor=(0.53, 1.02),
               fontsize=8, handlelength=1.8, columnspacing=1.1)
    return fig, axes


def main(results):
    data = defaultdict(list)
    for backend in names:
        with (results / f"gpu_matched_input_{backend}.csv").open(newline="") as source:
            for row in csv.DictReader(source):
                if row["status"] == "ok":
                    key = (backend, int(row["points"]), int(row["dim"]), int(row["k"]))
                    data[key].append(float(row["time_ms"]) / 1000)

    sizes = [100_000, 500_000, 1_000_000, 2_000_000, 5_000_000]
    fig, axes = draw_sweep(data, [("$d=3$", 3), ("$d=8$", 8)], sizes,
                           lambda d, n: (n, d, 40), "Number of points")
    for ax in axes:
        ax.set_xscale("log")
        ax.set_xticks(sizes, ["100k", "500k", "1M", "2M", "5M"])
        ax.xaxis.set_minor_locator(NullLocator())
    save(fig, "historical-size")

    panels = [(f"$K={k}$", k) for k in (10, 40, 100)]
    fig, axes = draw_sweep(data, panels, range(2, 11), lambda k, d: (1_000_000, d, k),
                           "Number of stored features ($d$)")
    for ax in axes:
        ax.set_xticks([2, 4, 6, 8, 10])
    save(fig, "historical-neighbors")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path, help="fgc-performance/reproduction/results directory")
    main(parser.parse_args().results)
