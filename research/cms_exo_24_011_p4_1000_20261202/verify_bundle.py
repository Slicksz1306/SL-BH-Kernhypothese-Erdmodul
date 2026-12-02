"""Offline integrity checks for the 1000-toy final extension, not a new physics run."""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLD = ROOT.parent / "cms_exo_24_011_20261202"
PREV = ROOT.parent / "cms_exo_24_011_p4_750_20261202"

def require(ok, label):
    if not ok:
        raise RuntimeError(label)

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def load(p):
    return json.loads(p.read_bytes())

def verify():
    m = load(ROOT / "manifest.json")
    actual = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*")
              if p.is_file() and p != ROOT / "manifest.json" and "__pycache__" not in p.parts}
    require(actual == set(m["files"]), "file set")
    for rel, entry in m["files"].items():
        p = ROOT / rel
        require(p.resolve().is_relative_to(ROOT) and not p.is_symlink(), rel)
        require(sha(p) == entry["sha256"] and p.stat().st_size == entry["bytes"], rel)
    require(sha(OLD / "manifest.json") == m["previous_manifest_sha256"], "previous manifest")
    require(sha(PREV / "manifest.json") == m["previous_750_manifest_sha256"], "750 manifest")
    a_path = PREV / "evidence/add-tev-p4-plus500-20261202-01/combined_report.json"
    n_path = ROOT / "evidence/add-tev-p4-final250-20261202-01/p4_report.json"
    c_path = n_path.with_name("combined_report.json")
    a, n, c = map(load, (a_path, n_path, c_path))
    require(a["status"] == n["status"] == c["status"] == "TECHNICAL_PASS", "P4 status")
    require(c["prior_750_report_sha256"] == sha(a_path) and c["new_report_sha256"] == sha(n_path), "P4 provenance")
    require(a["workspace_sha256"] == n["workspace_sha256"] == c["workspace_sha256"], "workspace")
    require(set(a["batches"]) == {str(s) for s in range(456804,456810)}, "old seeds")
    require(set(n["batches"]) == {"456810","456811","456812"}, "new seeds")
    require(c["batches"] == {**a["batches"], **n["batches"]}, "batch provenance")
    for side in ("null_count", "alt_count"):
        require(a["merged"][side] == 375 and n["merged"][side] == 125, side)
        require(c["merged"][side] == sum(v[side] for v in c["batches"].values()) == 500, side)
    for row in c["batches"].values():
        require(row["valid_output"] and row["null_count"] == row["alt_count"] == row["planned_per_hypothesis"], "batch gate")
        require(abs(row["q_data_residual"]) < .002 and not row["right_tail"], "statistic")
    r = c["merged"]
    require(r["tail_counts"] == {"signal":21,"background":429}, "tail counts")
    require(math.isclose(r["CLs"], 21/429, abs_tol=1e-12), "CLs")
    require(math.isclose(r["CLb"], 429/500, abs_tol=1e-12) and math.isclose(r["CLsb"], 21/500, abs_tol=1e-12), "tail fractions")
    for folder in ("add-tev-p4-final250-20261202-01","add-tev-p5-1000-20261202-01","p6-regression-1000-20261202-01"):
        require((ROOT/"evidence"/folder/"runner.exitcode").read_text().strip()=="0", folder)
    for seed in n["batches"]:
        require((n_path.parent/("seed_"+seed)/"fit.exitcode").read_text().strip()=="0", seed)
    p5_path = ROOT / "evidence/add-tev-p5-1000-20261202-01/p5_report.json"
    p5 = load(p5_path)
    require(p5["inputs"]["p4"] == sha(c_path), "P5 provenance")
    for key, rel in (
        ("pilot","add-tev-cls-pilot-20261202-01/pilot_report.json"),
        ("cause","add-cause-diagnostics-20261202-01/cause_report.json"),
        ("regression","add-tev-regression-20261202-01/regression_report.json")):
        require(p5["inputs"][key] == sha(OLD / "evidence" / rel), key)
    require(p5["status"] == "P5_FULL_PLANNED_SCOPE_COMPLETE", "P5 status")
    require(p5["nominal_crossing_bracket_GeV"] == [14000,15000] and p5["robust_crossing_bracket_GeV"] is None, "bracket")
    require(p5["nominal_crossing_brackets_GeV"] == [[14000,15000]] and p5["robust_crossing_brackets_GeV"] == [], "crossings")
    row = p5["points"]["14000_restored"]
    require(row["n_per_hypothesis"] == 500, "P5 sample size")
    for key in ("CLs","CLsError","CLb","CLsb","tail_counts","q_data_raw"):
        require(row[key] == r[key], key)
    for point in p5["points"].values():
        lo, hi = point["simultaneous_three_points_MC_95_bonferroni"]["CLs_interval"]
        require(lo <= .05 <= hi and point["classification"] == "INCONCLUSIVE_MC", "MC scope")
    p6 = load(ROOT / "evidence/p6-regression-1000-20261202-01/p6_report.json")
    require(p6["status"] == "TECHNICAL_PASS" and p6["total_tests"] == 286, "P6 status")
    require(sum(s["count"] for s in p6["suites"].values()) == 286 and all(s["status"] == "PASS" for s in p6["suites"].values()), "suite counts")
    require(all(g["status"] == "PASS" for g in p6["gates"].values()), "P6 gates")
    require(p6["gates"]["final_ADD_evidence"]["p4_combined_sha256"] == sha(c_path), "P6 P4 hash")
    require(p6["gates"]["final_ADD_evidence"]["p5_report_sha256"] == sha(p5_path), "P6 P5 hash")
    require(p6["gates"]["snapshot"]["artifact_count"] == 332 and p6["gates"]["snapshot"]["snapshot_status"] == "FROZEN_PARTIAL", "snapshot")
    require(c["per_toy_minimizer_gate"] == p5["per_toy_minimizer_gate"] == "NOT_VALIDATED", "minimizer scope")
    require(p6["head"] == m["base_commit"] and p6["gates"]["repo_unchanged"]["worktree_clean"], "P6 base")
    require(p6["gates"]["final_ADD_evidence"]["p4_toys"] == 1000, "P6 sample count")
    require(m["scientific_status"] == "PARTIAL" and m["sigma_SL_project"] == "UNDEFINED", "scientific scope")
    print(f"PASS: {len(actual)} extension files, P4 1000 toys, P5 inconclusive MC boundary, P6 286 archived tests.")

if __name__ == "__main__":
    verify()
