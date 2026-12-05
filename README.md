# FastGraph: PCA-Subspace Exact GPU kNN

This is the manuscript repository for FastGraph. The working Array revision
for ARRAY-D-26-06536 is in `Paper.tex`. It compares FastGraph with external GPU libraries inside GravNet and on
learned-coordinate tensors, and adds event-preserving detector controls.
A dedicated ablation measures the contribution of FastGraph's PCA index.

The [Array evidence packet](submission/array-revision-2026-11-28/README.md)
contains the aggregate inputs and figure regeneration command. The
[November 11 packet](submission/reviewer-evidence-2026-11-11/README.md)
records the earlier supplementary controls. The [October CPC package](submission/cpc-resubmission-2026-10-24/README.md),
historical Array submission, and arXiv bundles remain archived.

## Release Entry Point

Use the immutable `pca-fgc-paper-v1.3.4` tag for the experimental artifacts.
The working manuscript builds on the historical releases and keeps their
figures and data protocols identifiable.
The earlier `v1.0.1` release remains intact as the original submission audit
record.

| Repository | Role |
|---|---|
| `AgarwalAarush/FastGraphCompute` | CUDA/PyTorch library and tests |
| `AgarwalAarush/fgc-performance` | Canonical results, scripts, and plotting |
| `AgarwalAarush/fastgraph-paper` | This manuscript, PDF, figures, and guide |
| `AgarwalAarush/clover-knn` | Pinned third-party d=3 comparison fork |

Read [REPRODUCIBILITY.md](REPRODUCIBILITY.md) before using the benchmark
artifacts. The historical result CSVs and synthetic benchmark harness
require companion-repository access.

## Building The Paper

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error Paper.tex
```

`Paper.pdf` is the compiled release artifact from the base revision.
Build `Paper.tex` to render the working Array draft. `media/` contains
the figures referenced by the source.

## Archived arXiv Upload

The `arxiv-preprint-v1.0.0` tag preserves the preprint with the updated
typography, checked float placement, and lowercase author emails.

Use [submission/arxiv/FastGraph-arXiv-source.zip](submission/arxiv/FastGraph-arXiv-source.zip)
with `Paper.tex` as the main file and pdfLaTeX / TeX Live 2023. The bundle
contains the October 22 preprint, its compiled BibTeX bibliography, the `.bib`
source, and only the eight referenced PDF figures. Review arXiv's generated
PDF before completing submission. See [the bundle notes](submission/arxiv/README.md).
