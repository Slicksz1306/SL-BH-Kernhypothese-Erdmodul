# Test accounting

- Prior P12–P19.1 archive: 521/521 full local regression, 16 suites/gates. Portable archive: 162 tests.
- P20.1: 19/19 reported separately. 540 is arithmetic, not a fresh unified regression.
- P20.5.7b/d/f: 108/30/20 direct matching checks.
- P20.5.7g: 14 scenarios, 7,000,000 simulated vectors, 70,000,000 model scores, 126 conditional model-point comparisons.
- P20.5.7h: 32 audited local inputs, 15 reports, 216 coefficients reconstructed, 120 scores recomputed; max score error 5.3291e-15.
- This archive adds a small portable evidence consistency gate. Report its actual unittest output separately; do not aggregate with earlier totals without deduplication.
