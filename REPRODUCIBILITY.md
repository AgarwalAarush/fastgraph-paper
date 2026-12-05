# Reproducibility Guide

## Release Identity

The historical library, performance harness, plotting code, manuscript, and
CLOVER fork are pinned by the `pca-fgc-paper-v1.3.4` tags. For the manuscript
in this checkout, use [Paper.tex](Paper.tex) and [Paper.pdf](Paper.pdf).
The later experiments use the source pins recorded with their results.

## GravNet and detector benchmarks

The [benchmark directory](reproducibility/benchmarks/README.md) contains the
aggregate CSVs and the Python commands that regenerate six figures and four
appendix tables. The supplied figures and tables suffice to compile the paper.

## Supplementary validation

The [validation directory](reproducibility/validation/README.md) preserves the
November 11 controls and their original source archive. To verify the validation
artifacts, run `shasum -a 256 -c CHECKSUMS.sha256` inside that directory.
The [original manifest](https://github.com/AgarwalAarush/fastgraph-paper/blob/8aee95e4c98a3fe77da9fa40aa7c25d149a7be76/submission/reviewer-evidence-2026-11-11/CHECKSUMS.sha256)
also records the manuscript and PDF from that snapshot.

The original campaigns used frozen harnesses `8265bfd` and `b0ba36f`;
the separate matched-case FAISS repair uses `b72fa54`, which also adds the
seed-uncertainty analysis and CPU regression tests. All use the same pinned
FastGraph library `76a869cc8758a8a846b18e93934e2b6078d83279` on A100.
The repair preserves prior successes/failures and repeats whole affected
cases; its rows are not silently pooled across changed harnesses.

Three timing repetitions per fixed input measure timing variability.
Three independent data seeds support the principal K=40 synthetic
comparisons. The exploratory confidence intervals use Student-t intervals
on paired seed log-speedups, not the timing repetitions as independent
datasets. One-input controls have no across-input CI. See the packet's
`UNCERTAINTY.md` for assumptions and scope.

## Regenerate the historical figures with repository access

Check out `pca-fgc-paper-v1.3.4` in the access-controlled `fgc-performance`
repository. From its `reproduction/results/` directory, run
`shasum -a 256 -c CHECKSUMS.sha256` to verify the input CSVs. Then run the
following from the manuscript root with Python 3.11+ and Matplotlib 3.11.2.
Set the results path to the location of your tagged checkout.

```sh
results=/path/to/fgc-performance/reproduction/results
python reproducibility/benchmarks/make_historical_figures.py "$results"
python reproducibility/benchmarks/make_historical_sweeps.py "$results"
```

The first script renders the four historical main-text figures. The second
renders both Appendix C figures. The original artwork can be regenerated with
`reproduction/plots/make_paper_plots.py` in the historical checkout.

The historical FP32 check is in `reproduction/verification/pca_correctness.py` in the same tagged harness.

## Re-run The HGCAL Campaign

Collaborators with access set `SHAREDDATA_DIR` to the separately held recHit
input directory, then run `prepare_matched_input_queues.sh` and
`submit_matched_input_campaign.sh` from `fgc-performance/reproduction/scripts/`.
The campaign is serialized at `--gres=mps:100`, uses the same preloaded
GPU-resident input for every backend, and writes into a fresh `run/` directory.

## Synthetic Reproduction

`fgc-performance/reproduction/synthetic/` contains the seeded synthetic
benchmark generators. These examples need companion-repository access and
run without CMS data.

## Source data and access

The historical harness, result CSVs, and plotting code are in the private
`AgarwalAarush/fgc-performance` repository. Repeating the detector benchmarks
also requires the converted recHit matrix. The authors retain that matrix and
the learned-coordinate tensors captured from GravNet. Contact the corresponding
author about access to the harness and these derived inputs.

The upstream [feature schema](https://github.com/shahrukhqasim/HGCalML/blob/05ec54ac41610904f66fb72f3d820f2636249400/modules/datastructures/TrainData_NanoML.py)
and [trained weights](https://github.com/shahrukhqasim/hgcal_toy_training/blob/c61cef733a7ac499e9a3bf04bc1b1178cb025d79/weights/pu_noise_best.pt)
identify the detector columns and the GravNet checkpoint. The model evaluation
uses a separate [pileup scan](https://cernbox.cern.ch/files/link/public/tdqy98YH6wKKTS1).
