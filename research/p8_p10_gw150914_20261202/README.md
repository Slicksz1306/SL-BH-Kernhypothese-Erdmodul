# P8-P10 research evidence (2026-12-02)

Append-only archive on the research branch; the frozen CERN snapshot and the three previous CMS evidence bundles are unchanged.

- P8 classical Kerr bounds: 5,376 parameter combinations, 17 tests.
- P8/P9 conditional capture, inspiral, recoil and LHCb reference: 84 capture cases, 25 tests; 8-row falsification matrix.
- P8.7 GW150914: 33 paired H0/H+ cases, 17 tests. Constant-f blackbody Hawking term, not full greybody physics.
- P8.8: six conditional transition cases, 15 solver crosschecks, 14 tests; maximum relative time discrepancy 1.805e-12. The 71.679 fm boundary for f=1 separates reaching the weak-field cutoff from reaching the half-mass stop, not merger from evaporation.
- 328-test intermediate and 359-test final local regression reports and logs.
- Scientific status PARTIAL. H0 is a phenomenological switch; full physical closure, Earth merger rate, H+ strong-field evolution, full LHCb article/likelihood, and sigma_SL_project remain unresolved. No physical discovery claim.

## Waveform attribution and limits

Source: LIGO Scientific Collaboration and Virgo Collaboration, GWOSC GW150914 data release, DOI https://doi.org/10.7935/K5MW2F23 , https://gwosc.org/events/GW150914/ . Figure 2 numerical-relativity data, https://gwosc.org/GW150914data/P150914/fig2-unfiltered-waveform-H.txt . GWOSC data license: CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ . Original waveform is archived byte-for-byte; scaled_waveform.csv is our derived normalized shape and rescaled time axis. The original source column is strain times 1e21, not absolute dimensionless strain as stored; normalization cancels this factor.

This is a projected NR template, not raw detector strain or a new likelihood fit. The earlier waveform scale uses the updated marginal median masses and redshift as a detector-frame mass proxy. The exact mass/spin normalization of this specific Fig. 2 template is not independently established here; those marginal medians are not a joint posterior or exact template metadata. The separate GWOSC tutorial waveform has its own normalization and is not substituted for Fig. 2. Numerical consistency of scaling does not establish physical precision or a microscopic observation.

## Reproduction and integrity

Run python -B verify_bundle.py (NumPy required). It checks all file hashes, links to original report hashes, 3,440 waveform points and archived 359 local test results, then executes 73 portable unit tests. CI also runs the pre-existing workflow checks; it does not rerun all 359 tests or download external datasets.

All seven research directories' explicitly allowed files are included. Local machine paths in runners and reports are anonymized, and script/text trailing whitespace is normalized where needed; originals and original SHA-256 values are preserved locally and in manifest provenance. Original source hashes are distinct from archived hashes after transformations. Machine-specific study and regression runners are archival references, not promised portable execution entrypoints. Prior reports are preserved in substance, including the initial TLS download failure; the later waveform report documents the successful secure alternative. No raw CERN ROOT files are newly copied.
