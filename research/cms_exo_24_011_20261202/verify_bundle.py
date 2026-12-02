"""Offline integrity and scientific-scope checks for the archived CMS diagnostic."""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def load(path):
    return json.loads((ROOT / path).read_bytes())

def verify():
    manifest = load("manifest.json")
    files = manifest["files"]
    require(len(files) == len(set(files)), "duplicate paths")
    actual = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
              if p.is_file() and p.name != "manifest.json" and "__pycache__" not in p.parts}
    require(actual == set(files), "unexpected or missing files")
    for name, entry in files.items():
        p = ROOT / name
        require(p.resolve().is_relative_to(ROOT) and not p.is_symlink(), name)
        require(hashlib.sha256(p.read_bytes()).hexdigest() == entry["sha256"], name)
    def report(run, filename):
        return load("evidence/" + run + "/" + filename)
    reg = report("add-tev-regression-20261202-01", "regression_report.json")
    require(reg["status"] == "TECHNICAL_PASS" and len(reg["points"]) == 5, "TEV gate")
    for row in reg["points"].values():
        require(row["valid_output"] and row["consistent"], "TEV result")
        residual = row["corrected_tev"] - row["reference_q"]
        require(math.isclose(residual, row["residual"], abs_tol=1e-12)
                and abs(residual) < reg["tolerance_absolute"], "TEV residual")
    p4 = report("add-tev-p4-250-20261202-01", "p4_report.json")
    merged = p4["merged"]
    require(p4["status"] == "TECHNICAL_PASS" and len(p4["batches"]) == 3, "P4 gate")
    for side in ("null_count", "alt_count"):
        require(merged[side] == sum(v[side] for v in p4["batches"].values()) == 125, side)
    p5 = report("add-tev-p5-reduced-20261202-02", "p5_report.json")
    require(p5["status"] == "P5_REDUCED_SCOPE_COMPLETE"
            and p5["robust_crossing_bracket_GeV"] is None
            and p5["nominal_crossing_bracket_GeV"] == [13000, 14000], "P5 scope")
    row = p5["points"]["14000_restored"]
    require(row["tail_counts"] == {"signal": 6, "background": 109}, "tail counts")
    require(math.isclose(row["CLs"], 6/109, abs_tol=1e-12)
            and math.isclose(merged["CLs"], row["CLs"], abs_tol=1e-12), "CLs")
    for row in p5["points"].values():
        lo, hi = row["simultaneous_three_points_MC_95_bonferroni"]["CLs_interval"]
        require(lo <= .05 <= hi and row["classification"] == "INCONCLUSIVE_MC", "MC scope")
    for name, run, file in [
        ("p4", "add-tev-p4-250-20261202-01", "p4_report.json"),
        ("pilot", "add-tev-cls-pilot-20261202-01", "pilot_report.json"),
        ("cause", "add-cause-diagnostics-20261202-01", "cause_report.json"),
        ("regression", "add-tev-regression-20261202-01", "regression_report.json")]:
        require(files["evidence/"+run+"/"+file]["source_sha256"] == p5["inputs"][name], name)
    p6 = report("p6-regression-20261202-03", "p6_report.json")
    require(p6["status"] == "TECHNICAL_PASS" and p6["total_tests"] == 286, "P6")
    require(sum(s["count"] for s in p6["suites"].values()) == 286
            and all(s["status"] == "PASS" for s in p6["suites"].values()), "suite counts")
    require(p6["gates"]["snapshot"]["artifact_count"] == 332
            and p6["gates"]["snapshot"]["snapshot_status"] == "FROZEN_PARTIAL", "snapshot")
    require(manifest["scientific_status"] == "PARTIAL"
            and manifest["sigma_SL_project"] == "UNDEFINED", "scientific scope")
    print(f"PASS: {len(files)} archived files; report consistency only, not a new physics calculation.")

if __name__ == "__main__":
    verify()
