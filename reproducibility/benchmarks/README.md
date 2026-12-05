# Benchmark data, figures, and tables

These tables support the GravNet and event-preserving detector benchmarks in
the [paper](../../Paper.pdf). The CSV files are in [data/](data/).

| Aggregate input | Source and measurement |
| --- | --- |
| `covariance-counters.csv` | Seed-42 candidate and bin counts for the four covariance controls, with Falcon case IDs and source filenames. |
| `detector-scaling.csv` | Terminal event-preserving A100 return `a100-real-events-handoff-69437`, frozen plan `4afe1815b700e949ec2c09c0cb43172d953b1bd20764150910ed06b37b362de8`. Paired K=40 cohort ratios and conditional log-ratio intervals. Only the quality-matched axis FGC rows enter the plot. |
| `gravnet-paired.csv` | Job 70192. Per-pileup medians from 99 timed forwards and eight timed training steps. Reconstruction and audit summaries are separate columns. |
| `gravnet-paired-effects.csv` | Job 70192. Matched-event latency reductions computed before aggregation, with the number of faster PCA events and median and inclusive quartiles per pileup and stage. |
| `gravnet-backends.csv` | Job 69550 on `rogue02` and job 70189 on `rogue01`. The latter provides CAGRA PU200 and both CAGRA training endpoints, plus its axis control. Empty cells indicate an unmeasured stage in that allocation. |
| `learned-coordinates.csv` | Job 70192. All tested settings on four identical learned coordinate tensors. Each row summarizes three repeats and 129 sampled FP64-reference queries. |
| `learned-pruning.csv` | Job 70192. Instrumented candidate and bin counts on two events, and median leading-three variance fractions from ten captured events. |
| `gravnet-memory.csv` | Job 70193. Representative independent device-wide NVML peaks, pre-call baselines, and peak increases over baseline. |

The model is the 20,000-step `pu_noise_best.pt` checkpoint from
`hgcal_toy_training` at `c61cef733a7ac499e9a3bf04bc1b1178cb025d79`. Its verified
checkpoint digest is
`9548038b72f1457f614ec27c7fff2ac7a461992e6e2ce45059bd8611fea0f7c9`.
The FastGraph reference library source pin is
`76a869cc8758a8a846b18e93934e2b6078d83279`.

## Protocol details

### GravNet

Each forward used one event from the staged 100-event shard for its
pileup level. The external comparison's median hit counts, in order
from PU40 through PU200, were approximately 92k, 140k, 191k, 233k,
and 284k. The paired ablation's medians were 89k, 138k, 187k, 237k,
and 278k. The CSVs record medians over timed forwards. Model runs used
100 MPS units.

The forward and training timers include fresh external adapters and
indices at each layer, row-split transfer to the host, and device
synchronization. The external adapters sort neighbor rows, check
bounds and uniqueness, put self in slot zero, and recompute squared
distances in PyTorch for differentiation. FAISS creates fresh GPU
resources at each layer. FastGraph returns differentiable distances
directly and runs structural checks during the untimed audit. The
training timer also includes truth transfers, object-condensation
loss, backpropagation, gradient clipping, and the optimizer update.
Each step restores the same checkpoint weights and starts with fresh
AdamW state because the checkpoint contains no optimizer moments.

The external comparison uses NN-Descent with CAGRA's
`itopk_size = 512` and GGNN's query
parameter tau = 0.8 with at most 400 iterations. On the untimed warmup
event, the layer audit compares 33 sampled queries against direct
FP64 distances to all eligible candidates.

Reconstruction includes warmup and totals nine events per level for
the external comparison and 100 for the paired ablation. Clustering
and truth matching are outside the forward timer. Clustering uses
an object threshold of 0.5 (beta > 0.5) and a distance threshold of
0.15. The analysis selects non-pileup signal particles with calorimeter
deposits and true energy between 5 GeV inclusive and 200 GeV exclusive.
A strict match is a mutual best match sharing more than half of both
the particle's and cluster's calorimeter-hit deposits. A loose match
requires the cluster with the largest shared deposit to contain
more than half the particle's deposit. Purity is the shared fraction
of the cluster's deposit, reported as the median over loose matches.

Pre-search tensors were captured from forwards using the axis-aligned
FastGraphCompute control for all four layers on two events per pileup
level. The standalone timing uses layers 1 and 4 from one event each
at PU40 and PU200, with one warmup and three timed repetitions per
tensor. The audit compares 129 sampled queries against direct FP64
distances to all event-local candidates. Adapter and zero-copy view
creation precede timing. One index build is shared across the timed
CAGRA or GGNN search settings within each repetition. Separate passes
count candidate evaluations and bin visits across all four layers
on those two events. An independent NVML process sampled device-wide
peak memory for representative forwards and steps in separate runs
at PU40 and PU200.

### Event feature provenance

File-local feature row splits from the original 35 headers were
rebased to recover 7,000 event segments. Byte-identical prefixes
confirmed the concatenation order. Feature–truth checks covered 173
complete events, including batches crossing file boundaries. The
ten columns are energy, pseudorapidity, track indicator, polar angle,
radial distance from the origin, x, y, z, time, and a hit-size feature
from sensor area. The exact generator revision and physical units
remain unverified. Standardization centers and scales each feature
column within its batch, with separate FP64 reference neighbors for
each metric. FastGraph uses three binning dimensions for the paired
ablation.

### Historical benchmark configuration

The historical timing grid uses the completed serialized
`--gres=mps:100` campaign. Older 50-unit and exclusive-allocation results
are outside that grid. FastGraph and GGNN consume the preloaded Torch
CUDA tensor directly. FAISS uses its Torch bridge. cuVS brute force and
CAGRA use a pointer-identical CuPy DLPack view prepared before timing.
Host-to-device input transfers finish before the clock starts.

CAGRA's default IVF-PQ build raised a RAFT assertion about invalid or
duplicate neighbor nodes at five million points and d ≥ 5. The cause
was not isolated. The reported grid instead uses
`build_algo="nn_descent"`, which completed across d = 2–10. The earlier
default-build recall archive is a separate experiment.

The reported FastGraph binary uses template instantiations for binning
dimensions 2–5 through `max_bin_dims`. The source also contains
experimental 6- and 7-axis dispatches outside the reported grid. Some
7-axis configurations exceed the per-block register budget. Historical
plots summarize successful runs with medians and interquartile ranges.
Supplementary runs use the pinned library and preloaded inputs. The
synthetic controls use one warmup and three synchronized build-plus-query
repetitions. The main K = 40 comparisons use three independent seeds.
Selected K = 10 and 100 comparisons use two. The additional ablation,
equal-trace, segmentation, and detector-prefix controls use one input
unless specified. For sampled audits, each query is checked against all
eligible candidates using direct FP64 coordinate subtraction.

## Regenerate figures and tables

From the repository root, run the following with Python and Matplotlib 3.11.2.

```sh
python reproducibility/benchmarks/make_figures.py
python reproducibility/benchmarks/make_covariance_figure.py
tectonic Paper.tex
```

These commands regenerate six figures in [media/benchmarks/](../../media/benchmarks/)
and four appendix tables. The covariance plot uses [paired timing ratios](../validation/seed-uncertainty.csv)
and [instrumented counts](data/covariance-counters.csv). The six historical figures
use the tagged companion CSVs and separate [regeneration commands](../../REPRODUCIBILITY.md).
