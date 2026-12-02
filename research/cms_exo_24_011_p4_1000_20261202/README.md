# ADD TEV P4 final planned scope: 1000 toys (2026-12-02)

Append-only continuation of the 250- and 750-toy evidence bundles, which remain unchanged.
See ../cms_exo_24_011_20261202/README.md for the source archive, workspace, pinned Combine v10.5.0 container, corrected optimized TEV configuration, and model caveats.

- First P4: 125+125 toys, seeds 456804-456806, CLs=0.05504587156 +/- 0.02200740406.
- Expanded P4: 375+375 combined toys, seeds 456804-456809, CLs=0.04702194357 +/- 0.01193914182.
- Final additional P4: 125+125 toys, seeds 456810-456812, CLs=0.05454545455 +/- 0.02180164663.
- Final combined P4: 500+500 toys, nine distinct seeds, pilot excluded. RooStats distributions appended, not CLs averages.
- Final CLs=21/429=0.04895104895104895 +/- 0.010493128624374444 (MC standard error).
- P5: nominal crossing 14-15 TeV; pointwise conservative 95% MC interval at 14 TeV [0.02735087385, 0.08150216525]; simultaneous three-point interval [0.02451144739, 0.08813544054]. All three points inconclusive at threshold 0.05. No robust crossing bracket, no new flank toys, no interpolation.
- P6: 286/286 local tests; 332-artifact frozen snapshot, 64 Git blobs, earlier bundles and final evidence gates verified.

Scientific status PARTIAL. Per-toy minimizer validation NOT_VALIDATED; exact CMS model equivalence, ADD convention mapping, SL physical closure and sigma_SL_project remain unresolved. No physical discovery claim.

Original ROOT files and full logs remain local. Reports retain binary SHA-256 values. P6 JSON local account paths are redacted; the manifest records the original source hash and any trailing-line normalization of script copies. The machine-specific P6 runner is not included.
Run python -B verify_bundle.py for offline evidence consistency. This is not a self-contained Combine pipeline or a rerun of the 286 numerical tests. The two previous bundles must remain adjacent and unchanged.
