# FastGraph

[Read the paper](Paper.pdf) · [LaTeX source](Paper.tex) · [Reproducibility guide](REPRODUCIBILITY.md)

FastGraph uses a PCA-oriented grid to accelerate repeated GPU neighbor searches
in GravNet. The paper compares full-model and standalone performance with
external GPU libraries and measures the effect of PCA orientation.

| Location | Contents |
| --- | --- |
| [Paper.tex](Paper.tex) and [references.bib](references.bib) | Manuscript and bibliography |
| [media/](media/) | Figures used in the paper |
| [reproducibility/benchmarks/](reproducibility/benchmarks/README.md) | GravNet and detector results, figure code, and appendix tables |
| [reproducibility/validation/](reproducibility/validation/README.md) | Supplementary controls, numerical checks, and uncertainty estimates |
| [submission/](submission/) | Archived journal and arXiv submissions |

## Build the paper

From the repository root, run `tectonic Paper.tex`. The figure PDFs and appendix
tables are included, so building the manuscript requires no benchmark data.

The historical benchmark release is tagged `pca-fgc-paper-v1.3.4`. The
[reproducibility guide](REPRODUCIBILITY.md) identifies the software, inputs,
and access requirements for repeating those experiments.
