# ADD TEV P4 extension: 750 toys (2026-12-02)

This append-only research bundle supersedes the earlier *nominal* 250-toy P5 boundary assessment while preserving it as an independent comparison.
The source archive, workspace, Combine v10.5.0 container digest, corrected optimized TEV configuration, and model caveats remain those in ../cms_exo_24_011_20261202/README.md.

- Previous P4: 125+125 toys, seeds 456804-456806, CLs=0.05504587156 +/- 0.02200740406.
- Additional P4: 250+250 toys, seeds 456807-456809, CLs=0.04285714286 +/- 0.01407601189.
- Combined P4: 375+375 toys, six distinct seeds; pilot excluded; RooStats distributions appended (not an average of CLs).
- Combined CLs=15/319=0.04702194357 +/- 0.01193914182 (reported MC standard error).
- P5: nominal crossing 14-15 TeV, versus 13-14 TeV before extension. Pointwise conservative 95% MC interval at 14 TeV: [0.02322834891, 0.08575716403]; simultaneous three-point interval: [0.02030321031, 0.09383262071]. All points inconclusive at threshold 0.05.
- No new flank toys, no interpolation, no statistically robust crossing bracket. Per-toy minimizer validation remains OPEN.
- P6: 286/286 local tests, frozen 332-artifact snapshot and 64 Git blobs verified; prior and expanded evidence gates passed.

Scientific status PARTIAL. Exact CMS model equivalence, ADD convention mapping, physical SL closure and sigma_SL_project remain unresolved. No physical discovery claim.

Original ROOT files and large logs remain local. Reports preserve binary SHA-256 values. The P6 JSON has local account paths redacted; the manifest records the original source hash and any trailing-line normalization of script copies. The P6 runner uses machine-specific paths and is not included in this portable evidence bundle.
Run python -B verify_bundle.py for offline evidence consistency. This is not a self-contained Combine pipeline or a rerun of the 286 numerical tests. The old bundle must remain adjacent and unchanged.
