"""Render vector figures and the appendix tables from the staged evidence CSVs."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullLocator

packet = Path(__file__).resolve().parent
figures = packet.parents[1] / "media" / "benchmarks"
names = {
    "fgc_pca": "FastGraph",
    "cuvs_bf": "cuVS brute force",
    "faiss": "FAISS FlatL2",
    "cagra_nnd": "CAGRA",
    "ggnn": "GGNN",
}
styles = {
    "fgc_pca": ("#0072B2", "^", "-"),
    "cuvs_bf": ("#00866A", "v", "-."),
    "faiss": ("#A4498C", "D", "--"),
    "cagra_nnd": ("#B34700", "P", (0, (5, 2))),
    "ggnn": ("#626262", "X", ":"),
}
pileups = (40, 80, 120, 160, 200)

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["STIXGeneral", "DejaVu Serif"],
    "mathtext.fontset": "stix",
    "font.size": 9.5,
    "axes.titlesize": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#444444",
    "axes.linewidth": 0.6,
    "axes.axisbelow": True,
    "grid.color": "#D9D9D9",
    "grid.linewidth": 0.5,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "legend.frameon": False,
    "legend.fontsize": 8.5,
    "pdf.fonttype": 42,
    "lines.linewidth": 1.1,
    "lines.markersize": 4.3,
})


def read(name):
    with (packet / "data" / f"{name}.csv").open(newline="") as file:
        return list(csv.DictReader(file))


def save(figure, name):
    figure.savefig(figures / f"{name}.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(figure)


def line(axis, x, y, series, label):
    color, marker, linestyle = styles[series]
    return axis.plot(x, y, color=color, marker=marker, linestyle=linestyle, linewidth=1.7 if series == "fgc_pca" else 1.1, label=label)[0]


def change(before, after):
    return 100 * (after / before - 1)


def plot_model_gain():
    rows = {(int(r["pileup"]), r["mode"]): r for r in read("gravnet-paired-effects")}
    fig, ax = plt.subplots(figsize=(5.4, 2.1))
    fig.subplots_adjust(left=0.16, right=0.985, top=0.83, bottom=0.2)
    for mode, label, marker, color in (("timing", "Full forward", "o", "#262626"),
                                       ("training", "Training step", "s", "#686868")):
        cells = [rows[p, mode] for p in pileups]
        centers = [float(r["median_reduction_pct"]) for r in cells]
        lower = [v - float(r["q1_reduction_pct"]) for v, r in zip(centers, cells)]
        upper = [float(r["q3_reduction_pct"]) - v for v, r in zip(centers, cells)]
        ax.errorbar(pileups, centers, yerr=(lower, upper), color=color, marker=marker,
                    linestyle="-" if mode == "timing" else "--", capsize=2,
                    markerfacecolor=color if mode == "timing" else "white",
                    elinewidth=0.8, label=label)
    ax.set(xlabel="Pileup", xticks=pileups, ylabel="Paired latency reduction (%)",
           xlim=(31, 209), ylim=(0, 25), yticks=[0, 5, 10, 15, 20, 25])
    ax.grid(axis="y")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncols=2)
    save(fig, "gravnet-paired-reduction")


def plot_detector_scaling():
    rows = {(int(r["dim"]), r["transform"], int(r["events"])): r
            for r in read("detector-scaling") if r["baseline"] == "fgc_axis"}
    events = (1, 4, 16)
    fig, axes = plt.subplots(1, 3, figsize=(5.4, 2.35), sharey=True)
    fig.subplots_adjust(left=0.13, right=0.99, top=0.76, bottom=0.21, wspace=0.17)
    for dimension, ax in zip((4, 8, 10), axes):
        for transform, color, marker, style, offset in (
            ("raw", "#262626", "o", "-", -0.055),
            ("standardized", "#686868", "s", "--", 0.055),
        ):
            cells = [rows[dimension, transform, n] for n in events]
            centers = [float(r["geometric_mean_ratio"]) for r in cells]
            low = [y - float(r["exploratory_ci95_low"]) for y, r in zip(centers, cells)]
            high = [float(r["exploratory_ci95_high"]) - y for y, r in zip(centers, cells)]
            ax.errorbar([i + offset for i in range(3)], centers, yerr=(low, high),
                        color=color, marker=marker, linestyle=style, capsize=2.0,
                        markerfacecolor=color if transform == "raw" else "white",
                        elinewidth=0.8, label=transform.capitalize(), zorder=3)
        ax.set(xlim=(-0.28, 2.28), xticks=range(3), xticklabels=events,
               yscale="log", ylim=(0.13, 140), title=rf"$d={dimension}$")
        ax.set_yticks([0.2, 1, 10, 100], labels=["0.2", "1", "10", "100"])
        ax.yaxis.set_minor_locator(NullLocator())
        ax.axhline(1, color="#666666", linestyle=":", linewidth=0.9)
        ax.grid(axis="y")
        ax.tick_params(labelleft=(dimension == 4), left=(dimension == 4))
    axes[0].set_ylabel("Axis / FastGraph time")
    axes[1].set_xlabel("Whole events per batch")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, ncols=2, loc="upper center", bbox_to_anchor=(0.55, 0.99))
    save(fig, "detector-event-scaling")


def plot_backends():
    rows = read("gravnet-backends")
    fig, ax = plt.subplots(figsize=(5.4, 3.0))
    fig.subplots_adjust(left=0.15, right=0.98, top=0.75, bottom=0.15)
    handles = []
    for backend, label in names.items():
        cells = [r for r in rows if r["backend"] == backend and r["job"] == "69550"]
        handles.append(line(ax, [int(r["pileup"]) for r in cells],
                            [float(r["forward_ms"]) / 1000 for r in cells], backend, label))
    followup = next(r for r in rows if r["job"] == "70189"
                    and r["backend"] == "cagra_nnd" and r["pileup"] == "200")
    handles.append(ax.plot(200, float(followup["forward_ms"]) / 1000, linestyle="none",
                           marker="s", fillstyle="none", markersize=5,
                           color=styles["cagra_nnd"][0], label="CAGRA follow-up", zorder=5)[0])
    ax.set(xlabel="Pileup", ylabel="Median forward time (s)", xticks=pileups,
           xlim=(31, 209), ylim=(0.10, 125), yscale="log")
    ax.set_yticks([0.1, 1, 10, 100], labels=["0.1", "1", "10", "100"])
    ax.yaxis.set_minor_locator(NullLocator())
    ax.grid(axis="y")
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 1.02),
              ncols=3, handlelength=2.0, columnspacing=1.2)
    save(fig, "gravnet-backend-forward")


def plot_learned():
    rows = [r for r in read("learned-coordinates") if r["pileup"] == "200" and r["layer"] == "1"]
    fastest = [min((r for r in rows if r["backend"] == backend), key=lambda r: float(r["total_ms"]))
               for backend in names]
    fastest.sort(key=lambda r: float(r["total_ms"]))
    fig, ax = plt.subplots(figsize=(5.4, 2.25))
    fig.subplots_adjust(left=0.245, right=0.8, top=0.88, bottom=0.19)
    for y, row in enumerate(fastest):
        color, marker, _ = styles[row["backend"]]
        latency = float(row["total_ms"])
        ax.plot(latency, y, color=color, marker=marker, linestyle="none")
        recall = float(row["distance_recall"])
        ax.text(1.04, y, f"{recall:.3%}",
                transform=ax.get_yaxis_transform(), va="center", fontsize=9)
    ax.text(1.04, 1.025, "Recall", transform=ax.transAxes, fontsize=9)
    ax.set(yticks=range(len(fastest)), yticklabels=[names[r["backend"]] for r in fastest],
           ylim=(len(fastest) - 0.45, -0.6), xscale="log", xlim=(45, 25000),
           xlabel="Fresh build + query time (ms)")
    ax.set_xticks([100, 1000, 10000], labels=["100", "1,000", "10,000"])
    ax.xaxis.set_minor_locator(NullLocator())
    ax.tick_params(axis="y", length=0, pad=5)
    ax.grid(axis="x")
    save(fig, "gravnet-learned-build-query")


def plot_pruning():
    rows = {(int(r["pileup"]), int(r["layer"]), r["backend"]): r for r in read("learned-pruning")}
    layers = range(1, 5)
    fig, ax = plt.subplots(figsize=(5.4, 2.1))
    fig.subplots_adjust(left=0.16, right=0.985, top=0.83, bottom=0.2)
    for pileup, color, hatch, offset in ((40, "#555555", "", -0.16), (200, "#EEEEEE", "////", 0.16)):
        ratio = [change(*(float(rows[pileup, layer, backend]["candidates_per_query"])
                          for backend in ("fgc_axis", "fgc_pca"))) for layer in layers]
        ax.bar([layer + offset for layer in layers], ratio, width=0.27,
               color=color, hatch=hatch, edgecolor=color if not hatch else "#383838",
               linewidth=0.55, label=f"PU{pileup}")
    ax.axhline(0, color="#555555", linewidth=0.7)
    ax.set(xticks=list(layers), xlabel="GravNet layer", ylabel="Candidate checks / query\nchange vs. Axis (%)",
           xlim=(0.6, 4.4), ylim=(-44, 15), yticks=[-40, -30, -20, -10, 0, 10])
    ax.grid(axis="y")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), ncols=2)
    save(fig, "gravnet-pruning")


def latex_rows(filename, rows):
    body = "".join(" & ".join(row) + r" \\" + "\n" for row in rows)
    (packet / filename).write_text(body + "\\bottomrule\n")


def write_tables():
    paired = {(int(r["pileup"]), r["backend"]): r for r in read("gravnet-paired")}
    effects = {(int(r["pileup"]), r["mode"]): r for r in read("gravnet-paired-effects")}
    paired_rows = []
    for pileup in pileups:
        row = [str(pileup)]
        for mode, key in (("timing", "forward_ms"), ("training", "step_ms")):
            row.extend(f'{float(paired[pileup, backend][key]):.1f}'
                       for backend in ("fgc_axis", "fgc_pca"))
            effect = effects[pileup, mode]
            center, q1, q3 = [float(effect[f"{stat}_reduction_pct"])
                              for stat in ("median", "q1", "q3")]
            row.append(f"{center:.1f} [{q1:.1f}, {q3:.1f}]")
        paired_rows.append(row)
    latex_rows("paired-table.tex", paired_rows)

    rows = {(r["backend"], int(r["pileup"]), r["job"]): r for r in read("gravnet-backends")}
    broad = []
    for backend, label in names.items():
        counts = []
        for key, levels in (("forward_ms", pileups), ("step_ms", (40, 200))):
            for pileup in levels:
                followup = backend == "cagra_nnd" and (key == "step_ms" or pileup == 200)
                record = rows.get((backend, pileup, "70189" if followup else "69550"), {})
                value = record.get(key)
                counts.append(f"{float(value) / 1000:.3f}" + (r"${}^{*}$" if followup else "")
                              if value else "---")
        recalls = [float(r["min_layer_recall"]) for (b, _, _), r in rows.items()
                   if b == backend and r["min_layer_recall"]]
        broad.append([label, *counts, f"{100 * min(recalls):.2f}"])
    latex_rows("backend-table.tex", broad)

    ordered = [(40, 1), (40, 4), (200, 1), (200, 4)]
    all_rows = {(int(r["pileup"]), int(r["layer"]), r["backend"], r["setting"]): r
                for r in read("learned-coordinates")}
    settings = {
        "cagra_nnd": [(f"itopk_size={i}", str(i)) for i in (64, 128, 256, 512)],
        "ggnn": [(f"max_iterations=400; tau_query={q}", str(q)) for q in (0.3, 0.64, 0.8, 1.0)],
    }
    learned = []
    table_names = {**names, "fgc_axis": "Axis control"}
    for method, label in table_names.items():
        for index, (setting, setting_label) in enumerate(settings.get(method, [("", "---")])):
            cells = [all_rows[p, layer, method, setting] for p, layer in ordered]
            timings = [f'{float(r["total_ms"]):,.3f}' for r in cells]
            learned.append([label if index == 0 else "", setting_label, *timings])
    latex_rows("learned-table.tex", learned)

    memory = {(r["backend"], int(r["pileup"]), r["mode"]): r
              for r in read("gravnet-memory")}
    memory_rows = []
    for backend, label in table_names.items():
        cells = [memory[backend, p, mode]
                 for p in (40, 200) for mode in ("forward", "training")]
        values = [f'{int(r["peak_bytes"]) / 2**30:.3f} ({int(r["peak_delta_bytes"]) / 2**20:,.0f})'
                  for r in cells]
        memory_rows.append([label, *values])
    latex_rows("memory-table.tex", memory_rows)


if __name__ == "__main__":
    figures.mkdir(exist_ok=True, parents=True)
    plot_model_gain()
    plot_detector_scaling()
    plot_backends()
    plot_learned()
    plot_pruning()
    write_tables()
