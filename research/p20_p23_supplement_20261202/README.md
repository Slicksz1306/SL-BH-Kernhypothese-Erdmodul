# Public reproduction supplement — 2026-12-02

Start with the [canonical P20.6–P23 checkpoint](../p20_6_p23_20261202/README.md), [inventory](../p20_6_p23_20261202/INVENTORY.json), [integrity manifest](../p20_6_p23_20261202/CHECKPOINT_MANIFEST.json) and [P20 source attribution](../p20_flavor_eft_20261202/SOURCES.md).

This supplement preserves additional accessible historical phase files not present in the canonical checkpoint. They are **not** replacement results: exploratory and superseded calculations are kept for transparency. Do not mix their counts with the validated ledger. See HISTORICAL_MANIFEST.json. DATA_INDEX.json lists data-like paths already tracked at the parent commit; the index is not evidence that every external dataset is available locally or analyzed.

## External data and reproduction

* CERN Open Data: https://opendata.cern.ch/ ; terms: https://opendata.cern.ch/docs/terms-of-use (datasets and metadata CC0; other content may have separate rights). Cite the precise record and DOI when used.
* HEPData: https://www.hepdata.net/ ; see individual record/table version, license and provenance in the existing phase reports.
* Existing CERN catalogues, normalized values and acquisition receipts: ../../outputs/a35_cern_layer/data/cern_lhc_snapshot_2026_10_07/
* Existing CMS analysis archives: ../cms_exo_24_011_20261202/ and related directories.
* Existing P8–P19 checkpoints: ../p8_p10_gw150914_20261202/ and ../p12_p19_1_20261202/.
* HFLAV archive and pinned Python environment: ../p20_6_p23_20261202/ (source and license notices preserved).

No full CERN collision-event files were found in the accessible EFT directory or tracked in the parent tree under common ROOT/Parquet/HDF5/NPZ extensions. This is not a claim about other drives or inaccessible directories. Do not download the entire public CERN catalogue indiscriminately: use cited record-specific inputs. Large files should remain in their authoritative data repositories or an appropriate research-data archive. GitHub normal Git blocks files over 100 MiB: https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github.

The canonical archive records Monte Carlo counts and scripts; individual scores not retained on disk cannot be uploaded retroactively. A pinned dependency environment and exact source artifacts are preferable to redistributing a machine-specific virtual environment or caches. No credentials or private machine paths belong in the public archive.

## Scientific status

Technical regression PASS does not demonstrate a black hole in Earth or Sun. The scientific status is PARTIAL. The 200 TeV mediator scale is not a measured collision energy or the rest mass of the horizon-matched black-hole benchmark. See the canonical P23.6 report for model exclusions and remaining open physics.

The original P20_5_7a_provenance.py contains an indentation error and is stored as .py.txt, byte-identical, for historical inspection only. The canonical v2 remains the runnable version.
