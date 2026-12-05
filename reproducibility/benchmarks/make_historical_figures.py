"""Render the main-text historical benchmarks from the tagged result directory."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import quantiles

from matplotlib.ticker import NullLocator

from make_figures import names, plt, save, styles


clover_styles = {
    "bitonic": ("#80622A", "o", "--"),
    "warpwise": ("#528398", "s", "-."),
    "hubs": ("#77791C", "*", ":"),
}


def rows(results, filename):
    with (results / filename).open(newline="") as source:
        return [row for row in csv.DictReader(source) if row.get("status", "ok") == "ok"]


def series(ax, backend, points):
    xs = sorted(points)
    lower, times, upper = [], [], []
    for x in xs:
        values = points[x]
        if len(values) == 1:
            q1 = center = q3 = values[0]
        else:
            q1, center, q3 = quantiles(values, n=4, method="inclusive")
        lower.append(center - q1)
        times.append(center)
        upper.append(q3 - center)
    if backend in names:
        label, style = names[backend], styles[backend]
    else:
        label, style = f"CLOVER {backend}", clover_styles[backend]
    color, marker, linestyle = style
    ax.errorbar(xs, times, yerr=(lower, upper) if any(len(v) > 1 for v in points.values()) else None,
                label=label, color=color, marker=marker, linestyle=linestyle, capsize=2,
                linewidth=1.7 if backend == "fgc_pca" else 1.1, markersize=4)
    ax.set_yscale("log")
    ax.yaxis.set_minor_locator(NullLocator())
    ax.grid(axis="y")


def size_axis(ax, sizes):
    ax.set_xscale("log")
    labels = [f"{n // 1000}k" if n < 1_000_000 else f"{n // 1_000_000}M" for n in sizes]
    ax.set_xticks(sizes, labels)
    ax.xaxis.set_minor_locator(NullLocator())


def key(fig, ax, columns):
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, ncols=columns, loc="upper center", fontsize=8,
               handlelength=1.9, columnspacing=1, bbox_to_anchor=(0.52, 1))


def detector(results):
    fig, ax = plt.subplots(figsize=(3.27, 2.65))
    fig.subplots_adjust(left=.16, right=.98, top=.70, bottom=.19)
    for backend in names:
        times = defaultdict(list)
        for r in rows(results, f"gpu_matched_input_{backend}.csv"):
            if int(r["points"]) == 5_000_000 and int(r["k"]) == 40:
                times[int(r["dim"])].append(float(r["time_ms"]) / 1000)
        series(ax, backend, times)
    ax.set(xlabel="Number of stored features ($d$)", ylabel="Build + query (s)", xticks=range(2, 11))
    key(fig, ax, 3)
    save(fig, "historical-dimensions")


def synthetic(results):
    data = defaultdict(list)
    for filename in ("synthetic_pca_benchmark_binA.csv", "synth_gpu_baselines.csv", "synth_ggnn_baseline.csv"):
        for r in rows(results, filename):
            backend = r.get("backend", r.get("variant"))
            if filename == "synthetic_pca_benchmark_binA.csv" and backend != "fgc_pca":
                continue
            if backend == "faiss_gpu":
                backend = "faiss"
            if int(r["k"]) == 40:
                data[backend, int(r["dim"]), int(r["points"])].append((int(r["rep"]), float(r["time_ms"])/1000))

    fig = plt.figure(figsize=(5.85, 4.00))
    grid = fig.add_gridspec(2, 2, left=.11, right=.98, bottom=.12, top=.86, hspace=.78, wspace=.20)
    top = fig.add_subplot(grid[0, :])
    left = fig.add_subplot(grid[1, 0])
    right = fig.add_subplot(grid[1, 1], sharey=left)
    for ax, dim in ((top, None), (left, 3), (right, 8)):
        for backend in names:
            times = {}
            for (method, d, n), records in data.items():
                if method != backend:
                    continue
                if (dim is None and n != 1_000_000) or (dim is not None and d != dim):
                    continue
                # The release records the dimension sweep first, then the size sweeps.
                block = records[:3] if dim is None else records[-3:]
                if [rep for rep, _ in block] != [0, 1, 2]:
                    raise ValueError(f"Incomplete timing block for {method}, d={d}, N={n}")
                times[d if dim is None else n] = [t for _, t in block]
            series(ax, backend, times)
        if dim is None:
            ax.set(xlabel="Dimension ($d$)", xticks=range(2, 11), title="One million points")
        else:
            size_axis(ax, sorted(times))
            ax.set(xlabel="Number of points", title=f"$d={dim}$")
    for ax in (top, left):
        ax.set_ylabel("Time (s)")
    right.tick_params(labelleft=False)
    key(fig, top, 5)
    save(fig, "historical-synthetic")


def memory(results):
    fig, ax = plt.subplots(figsize=(5.6, 2.65))
    fig.subplots_adjust(left=.15, right=.98, bottom=.19, top=.82)
    data = rows(results, "memory_usage_v2.csv")
    for backend in names:
        method = "pca_fgc" if backend == "fgc_pca" else backend
        values = {int(r["points"]): [float(r["end_state_mb"])/1024] for r in data
                  if int(r["dim"]) == 3 and int(r["k"]) == 40 and r["algorithm"] == method}
        series(ax, backend, values)
    size_axis(ax, sorted(values))
    ax.set(xlabel="Number of points", ylabel="Post-call increase\nover baseline (GiB)")
    key(fig, ax, 5)
    save(fig, "historical-memory")


def clover(results):
    data = defaultdict(lambda: defaultdict(list))
    for r in rows(results, "clover_headtohead.csv"):
        dataset = Path(r["filename"]).stem.split("-")[1]
        if int(r["k"]) == 40:
            data[dataset, r["algorithm"]][int(r["n"])].append(float(r["time_ns"])/1e9)
    for r in rows(results, "pca_fgc_clover_headtohead.csv"):
        if r["variant"] == "pca" and int(r["k"]) == 40:
            data[r["dataset"].replace("_", ""), "fgc_pca"][int(r["points"])].append(float(r["time_ms"])/1000)

    fig, axes = plt.subplots(1, 3, figsize=(5.95, 2.32), sharey=True)
    fig.subplots_adjust(left=.09, right=.985, top=.77, bottom=.26, wspace=.13)
    for ax, (dataset, title) in zip(axes, (("hgcal", "Detector features"), ("synthgauss", "Gaussian"), ("synthuniform", "Uniform cube"))):
        for backend in ("fgc_pca", *clover_styles):
            series(ax, backend, data[dataset, backend])
        size_axis(ax, [100_000, 1_000_000, 5_000_000])
        ax.set_title(title)
    axes[0].set_ylabel("Time (s)")
    fig.supxlabel("Number of points", y=.03, fontsize=9.5)
    key(fig, axes[0], 4)
    save(fig, "historical-clover")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path, help="Tagged fgc-performance/reproduction/results directory")
    results = parser.parse_args().results
    detector(results)
    synthetic(results)
    memory(results)
    clover(results)
