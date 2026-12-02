# CMS EXO-24-011: independent collider diagnostic (2026-12-01/02)

Status: TECHNICAL_PASS (reduced local regression); scientific status PARTIAL.
This is a separate research extension, not a change to the frozen A35 snapshot.
It does not establish an Earth-core black hole or a collider production cross section for the SL model.

## Source and execution

CMS Collaboration, EXO-24-011, 13 TeV proton-proton data, 138 fb^-1.
Official record: https://repository.cern/records/wqfww-n3j76 (DOI 10.17181/wqfww-n3j76).
Original package CC BY 4.0: https://creativecommons.org/licenses/by/4.0/.
Publication and model-specific reference values: https://cms-results.web.cern.ch/cms-results/public-results/publications/EXO-24-011/index.html
Table 5: https://cms-results.web.cern.ch/cms-results/public-results/publications/EXO-24-011/CMS-EXO-24-011_Table_005.pdf
arXiv:2603.25458v1, section 7. Archive provenance in source_archive.json.
Combine v10.5.0, ROOT 6.30.11, container digest sha256:8f0a162552d7fdc78d59c2363e0fcad4c680022bcc87d1e6f3248be8b659d13a.
Independent two-hypothesis adapter: x=0 QCD, x=1 QCD+BSM; x confined to [0,1].
The original custom HiggsJPCmodified module is unavailable. The exact CMS pipeline and ADD convention mapping remain unverified.
The selected and restored ADD cards are derived diagnostic variants, not official CMS cards.

## Results and limitations

| Model | Published observed / expected (TeV) | Independent diagnostic |
|---|---|---|
| QBH ADD nED=6 | 8.5 / 9.1 +/- 0.3 | bounded asymptotic observed endpoint bracket 8.5-9; expected 9-9.5 |
| QBH RS1 | 6.3 / 6.8 +/- 0.4 | bounded asymptotic observed bracket 6-6.5; expected 6.5-7 |
| ADD GRW | 13.4 / 14.2 +/- 1.0 | restored asymptotic observed bracket 14-15; corrected observed TEV nominal bracket 13-14; robust bracket OPEN |

These brackets are sampled endpoint CLs comparisons, not interpolated mass limits.
Published benchmarks are model-dependent and must not be interpreted as SL limits.
ADD convention equivalence is OPEN. No interpolation of signal templates was performed.

QBH ADD6 at 8.5 TeV: merged HybridNew 500+500 toys, CLs=0.04545454545 +/- 0.00948254825 (MC error); threshold 0.05 is within uncertainty.
Corrected frequentist fits: 100+100 toys at 8.5 and 10 TeV; free x fit status 98/100 at 10 TeV, 100/100 at 8.5 TeV. The original strict fit gate remains PARTIAL.
Unbounded AsymptoticLimits results beyond x=1 are invalid for this adapter; use bounded endpoint diagnostics instead.
The TEV observed discrepancy was isolated to independent constant NLL offsets; the supported runtime flag --X-rtd REMOVE_CONSTANT_ZERO_POINT=1 restores agreement in all five observed checks (maximum residual 1.3348e-5).
Instrumented aliased POI values showed x=0 and x=1 in the respective fits. This is not a universal proof of correct snapshots.
Product-PDF toggle was not an independent factorization test in frequentist mode.
P3 pilot: 20+20 toys at each of 13, 14, 15 TeV.
P4 reduced: 125+125 new toys at 14 TeV, excluding the pilot; merged CLs=6/109=0.05504587156, reported MC error 0.02200740406.
P5: nominal crossing 13-14 TeV, no robust exclusion bracket. Pointwise conservative 95% MC interval at 14 TeV: [0.016329, 0.139267].
All three simultaneous conservative MC intervals include 0.05. Zero-tail pilot estimates are not zero-uncertainty statements.
Remaining 750 originally planned toys deferred by scope decision. Per-toy minimizer validation OPEN.
P6: 286 tests passed across five suites; 332 frozen artifacts and 64 Git blobs verified.
P6 first environment attempt failed (missing jsonschema); successful rerun used existing pinned dependency prefix.
No exact CMS reproduction, no SL recast, no release of P08-P10, no physical closure. sigma_SL_project=UNDEFINED.
Black-hole merger research is a separate future workstream.

## Evidence and reproduction boundary

The evidence/ tree retains selected run reports, authored scripts, command JSON and available exitcodes, including partial diagnostic results.
The source archive, ROOT inputs/outputs, large logs, and private machine-specific scripts stay local; binary hashes are retained in the reports.
This bundle is an audit record, not a self-contained executable Combine pipeline. Runner scripts refer to their original container mount paths; recreate those mounts and use fresh output directories before rerunning. Never execute scripts from the unreviewed external archive.
The selected files are checked against manifest.json; source_sha256 records the original local bytes. Local account paths in the P6 report are redacted; original report hash retained.
Run python -B verify_bundle.py to check hashes and selected report invariants without network, ROOT or new toys.
CI checks this evidence, not the numerical Combine runs. P6's 286 local tests are not claimed as GitHub CI tests.

Some archived script copies have trailing empty lines removed to satisfy Git whitespace checks; source hashes retain the original bytes.
