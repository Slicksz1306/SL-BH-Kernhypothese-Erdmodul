# P20 flavor EFT research archive — 2026-12-02

**TECHNICAL_PASS / SCIENTIFIC_PARTIAL.** This append-only research checkpoint is based on P12–P19.1 commit `578238fa2ab89050a5bedf017382faf136865e4e`. No physical SL/BH detection is claimed. H0 = without Hawking radiation; H+ = with Hawking radiation. SM versus synthetic P13 mediator is a different comparison.

## Contents and provenance

- 34 exact-byte source artifacts: 32 inputs verified in P20.5.7h plus its script and report. Original filenames and relative layout are preserved so the scripts can find their pinned inputs.
- P20.5.2–P20.5.7h: 24 SMEFT coefficients, one-loop matching, CKM/hadronic uncertainty diagnostics, nine frozen complex coupling points, rare and semileptonic decays, common covariance, fixed-point toy calibration, final audit.
- P20.5.7f corrected report supersedes the earlier signal-definition diagnostic; both retained. P20.5.6c is the selected positive-cosine branch; other coupling-sign solutions are not ruled out.
- P20.1 66-table result and 19 additional tests are historical reported results, not archived original table files in this bundle. Earlier failed/superseded exploratory scripts outside the final audit manifest remain local. No CERN ROOT event files or virtual environment included.
- HFLAV original JSON is included with its own CC BY 4.0 attribution (see SOURCES.md). Flavio source excerpts and the Windows-patched module retain upstream MIT licensing.
- Full previous local regression: 521/521, then reported 19/19 P20.1 separately (540 arithmetic, not a unified 540-test run). Numerical checks and 70 million scores are not software tests.

## Reproduction

Run `python -m unittest -v verify_archive` from this directory; this portable standard-library gate verifies byte integrity, JSON/AST syntax and selected stored invariants. It is not a rerun of the full physics suite.

For exact physics reproduction, use Python 3.12.10 and the pinned dependency versions in requirements-lock.txt (UTF-8 BOM preserved). Create a separate virtual environment. The original Windows run used a locally modified Flavio 2.7.1 functions.py with multiprocessing.get_context().Pool; the exact file and MIT notice are in environment/. Apply only to an isolated reproduction environment after reviewing the diff. The historical scripts pin the patched module hash and their inputs. Executing scripts may produce new timestamped reports; use a writable copy. External downloads depend on source availability.

## Status

See SCIENTIFIC_STATUS.md, TEST_STATUS.md, SOURCES.md, ROADMAP.md and SHA256SUMS. No change to the original V1.0 publication. No merge to main implied.
