# P20.6–P23 checkpoint (2026-12-02)

TECHNICAL_PASS_P21_P23_SCOPE / SCIENTIFIC_PARTIAL. Append-only checkpoint on the existing P20 research branch. 88 byte-identical source artifacts (including shared P20 inputs for standalone reproduction). Previous archive and main remain untouched.

P20.6: 200 TeV EFT benchmark, sign branches, factorial WET audit, joint covariance and toy calibration. P21: muon lifetime, dispersion, gravitational clocks and identifiability. P22: scalar/vector EFT, anomaly obstruction, Kerr-Newman, conditional dynamics, RGE, CLFV and curvature/state portals. P23: conditional accretion, equilibria, charge/spin stability, heat transport and Earth/Sun comparison.

## Scientific status
No detection of a central black hole. The 200 TeV rest mass and the horizon-matched 664296.8 kg mass are distinct. Minimal SM-only U(1)X fails anomaly checks. H0 and H+ flavor coefficients identical by construction. Reference Bondi continuum gate fails in both environments. Persistent fully thermalized neutral H+ benchmark fails Earth heat budget; solar luminosity comparison is not a survival test. Near-extremal attracting mass root is not a full stable fixed point under charge/spin losses. Physical absorption/emission spectra, formation and microscopic matching remain open. No result validates a general SL hypothesis.

## Reproduction
Use an isolated Python environment with requirements-lock.txt. The exact patched flavio module and MIT notice are in environment/; see the prior P20 archive for details. Original report filenames and SHA256 links are unchanged. Run the portable byte/AST/JSON verification below. Run the historical regression from a writable copy with pinned dependencies; do not overwrite archived reports. P23_6_final_audit.py runs 312 unittest cases; it does not rerun every historical expensive main calculation. 549 earlier checks are historical accounting only. P20 toy vector/score counts are not tests or measured collision events.

    python verify_checkpoint.py

See INVENTORY.json for scope-specific line/byte counts and archived numerical leaf counts (including repeated values, not independent calculations). Original source references preserved as recorded, not independently revalidated in this packaging step. HFLAV dataset CC BY 4.0, attribution and provenance in SOURCES.md. No raw CERN ROOT collision files or venv included.
