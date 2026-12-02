#!/usr/bin/env python3
"""Fail-closed structural and ROOT checks for the CMS QBH datacards.

Run inside the pinned Combine image, where PyROOT is available. Input files are
read-only. A JSON receipt is written to the output directory.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path

EXPECTED = {
    "QBH_ADD6_8000": ("QBH_ADD", "chi_datacard13TeV10_QBH_ADD6_8000_run2.txt",
                      "datacard_shapelimit13TeV_GENnp-CP5-run2-QBH_ADD6_8000_chi.root"),
    "QBH_ADD6_8500": ("QBH_ADD", "chi_datacard13TeV10_QBH_ADD6_8500_run2.txt",
                      "datacard_shapelimit13TeV_GENnp-CP5-run2-QBH_ADD6_8500_chi.root"),
    "QBH_RS1_6000": ("QBH_RS", "chi_datacard13TeV11_QBH_RS1_6000_run2.txt",
                     "datacard_shapelimit13TeV_GENnp-CP5-run2-QBH_RS1_6000_chi.root"),
    "QBH_RS1_6500": ("QBH_RS", "chi_datacard13TeV11_QBH_RS1_6500_run2.txt",
                     "datacard_shapelimit13TeV_GENnp-CP5-run2-QBH_RS1_6500_chi.root"),
}
NUISANCE_TYPES = {"lnN", "shape", "shapeN2", "gmN", "param", "rateParam", "extArg", "discrete", "flatParam"}


def parse_card(path: Path) -> dict:
    rows = [s.split() for s in path.read_text(encoding="utf-8").splitlines()
            if s.strip() and not s.lstrip().startswith("#")]
    result = {"shapes": [], "process": [], "ids": [], "rates": [], "nuisances": 0,
              "imax": None, "jmax": None, "kmax": None}
    for row in rows:
        if row[0] in {"imax", "jmax", "kmax"}:
            result[row[0]] = int(row[1])
        elif row[0] == "shapes":
            result["shapes"].append(row)
        elif row[0] == "process":
            if len(row) > 1 and re.fullmatch(r"-?\d+", row[1]):
                result["ids"] = list(map(int, row[1:]))
            else:
                result["process"] = row[1:]
        elif row[0] == "rate":
            result["rates"] = [float(x) for x in row[1:]]
        elif len(row) >= 2 and row[1] in NUISANCE_TYPES:
            result["nuisances"] += 1
    return result


def validate_card(card: dict, model: str) -> list[str]:
    errors = []
    if (card["imax"], card["jmax"], card["kmax"]) != (8, 2, 149):
        errors.append("card dimensions are not imax=8, jmax=2, kmax=149")
    if card["nuisances"] != 149:
        errors.append(f"found {card['nuisances']} nuisance declarations, expected 149")
    if card["ids"] != [-1, 0, 1] * 8 or len(card["rates"]) != 24:
        errors.append("process IDs/rates differ from (-1, 0, 1) across eight bins")
    if len(card["process"]) != 24 or card["process"][0] != model or card["process"][1] != model + "_ALT":
        errors.append("hypothesis inversion: process -1 must be nominal QCD+BSM and process 0 ALT/QCD")
    if card["rates"] and any(not math.isfinite(x) or x < 0 for x in card["rates"]):
        errors.append("invalid nonfinite or negative rate")
    if card["rates"] and any(card["rates"][3*i+2] > max(card["rates"][3*i:3*i+2]) * 1e-12 for i in range(8)):
        errors.append("QCD dummy background is not negligible")
    by_bin = {}
    for row in card["shapes"]:
        if len(row) >= 5 and row[1] in {model, model + "_ALT"}:
            by_bin.setdefault(row[2], {})[row[1]] = row[4]
    for i in range(8):
        pair = by_bin.get(f"bin{i}", {})
        if model not in pair or model + "_ALT" not in pair:
            errors.append(f"missing nominal/ALT shape declaration in bin{i}")
        elif i < 4 and pair[model] != pair[model + "_ALT"]:
            errors.append(f"bin{i}: both hypotheses must reference ALT")
        elif i >= 4 and (pair[model].split("#")[0].endswith("_ALT")
                         or not pair[model + "_ALT"].split("#")[0].endswith("_ALT")):
            errors.append(f"bin{i}: expected nominal QBH and alternative ALT")
    return errors


def values(hist) -> list[float]:
    return [float(hist.GetBinContent(i)) for i in range(hist.GetNbinsX() + 2)]


def compare_values(a: list[float], b: list[float], atol=1e-9, rtol=1e-10) -> dict:
    equal = len(a) == len(b) and all(math.isclose(x, y, abs_tol=atol, rel_tol=rtol)
                                     for x, y in zip(a, b))
    return {"equal": equal, "bins_left": len(a), "bins_right": len(b),
            "max_abs_delta": max((abs(x-y) for x, y in zip(a, b)), default=None),
            "sum_left": math.fsum(a), "sum_right": math.fsum(b)}


def active_cycle(cycles: list[dict]) -> dict:
    """ROOT Get(name) without an explicit cycle resolves the newest on disk."""
    return max(cycles, key=lambda item: item["cycle"])


def validate_endpoints(x_min: float, x_max: float) -> list[str]:
    """Require the model POI to represent both named physical hypotheses."""
    errors = []
    if not math.isfinite(x_min) or not math.isfinite(x_max):
        return ["POI range is nonfinite"]
    if x_min > 0 or x_max < 1:
        errors.append(f"POI range [{x_min}, {x_max}] does not include x=0 and x=1")
    return errors


def validate_cls_value(value: float) -> list[str]:
    if not math.isfinite(value) or value < 0 or value > 1:
        return [f"invalid CLs value {value}"]
    return []


def validate_limit_endpoint(limit: float, rmax: float, tolerance: float = 1e-4) -> list[str]:
    if not math.isfinite(limit) or limit <= 0 or not math.isfinite(rmax) or rmax <= 0:
        return ["invalid limit or scan boundary"]
    if limit >= rmax * (1.0 - tolerance):
        return [f"limit saturated at configured upper boundary {rmax}"]
    return []


def run(data_root: Path, report_path: Path) -> int:
    import ROOT
    ROOT.gROOT.SetBatch(True)
    cards_dir = data_root / "datacards"
    records, errors, objects = {}, [], {}
    historical_cycle_differences = {}
    for model, (family, card_name, root_name) in EXPECTED.items():
        card_path, root_path = cards_dir / family / card_name, cards_dir / family / root_name
        if not card_path.is_file() or not root_path.is_file():
            errors.append(f"missing input pair: {model}")
            continue
        card = parse_card(card_path)
        errors.extend(f"{model}: {e}" for e in validate_card(card, model))
        f = ROOT.TFile.Open(str(root_path), "READ")
        if not f or f.IsZombie():
            errors.append(f"{model}: ROOT file cannot be opened")
            continue
        keys = {}
        root_key_count = int(f.GetListOfKeys().GetEntries())
        if root_key_count != 19142:
            errors.append(f"{model}: found {root_key_count} ROOT key cycles, expected 19142")
        for key in f.GetListOfKeys():
            obj = key.ReadObj()
            item = {"cycle": int(key.GetCycle()), "class": obj.ClassName()}
            if obj.InheritsFrom("TH1"):
                item["values"] = values(obj)
                item["edges"] = [float(obj.GetXaxis().GetBinLowEdge(i))
                                 for i in range(1, obj.GetNbinsX()+1)]
                item["edges"].append(float(obj.GetXaxis().GetBinUpEdge(obj.GetNbinsX())))
            keys.setdefault(key.GetName(), []).append(item)
        f.Close()
        historical_cycle_differences[model] = []
        for name, cycles in keys.items():
            cycles.sort(key=lambda x: x["cycle"])
            if len(cycles) > 1 and any(x.get("values") != cycles[-1].get("values") for x in cycles[:-1]):
                historical_cycle_differences[model].append(name)
        # Cards without explicit cycle qualifiers use ROOT's newest key.
        # Older cycles remain preserved in the audit report, not release failures.
        for row in card["shapes"]:
            if any(re.search(r";\d+(?:$|_)", token) for token in row[4:]):
                errors.append(f"{model}: explicit ROOT cycle in shape reference: {row}")
        records[model] = {"datacard": card_name, "root": root_name,
                          "nuisances": card["nuisances"], "root_key_cycles": root_key_count,
                          "root_key_names": len(keys), "objects": keys}
        objects[model] = keys

    comparisons = []
    models = list(objects)
    if len(models) != 4:
        errors.append("all four ROOT files are required for cross-point reference checks")
    for i, left in enumerate(models):
        for right in models[i+1:]:
            lk, rk = objects[left], objects[right]
            def canonical(name, model):
                return name.replace(model, "<QBH>").replace(model + "_ALT", "<QBH>_ALT")
            lmap = {canonical(name, left): name for name in lk}
            rmap = {canonical(name, right): name for name in rk}
            for norm in sorted(set(lmap) & set(rmap)):
                lname, rname = lmap[norm], rmap[norm]
                for a in (active_cycle(lk[lname]),):
                    for b in (active_cycle(rk[rname]),):
                        if not a["class"].startswith("TH1") or a["class"] != b["class"]:
                            continue
                        comp = compare_values(a["values"], b["values"])
                        comp["edges_equal"] = a.get("edges") == b.get("edges")
                        is_reference = norm.startswith("QCD#") or "<QBH>_ALT#" in norm
                        comparisons.append({"left": left, "right": right, "key": norm,
                                            "left_key": lname, "right_key": rname,
                                            "cycle_left": a["cycle"], "cycle_right": b["cycle"],
                                            "reference_required_equal": is_reference, **comp})
                        if is_reference and (not comp["equal"] or not comp["edges_equal"]):
                            errors.append(f"reference mismatch {left}/{right}:{norm} cycles {a['cycle']}/{b['cycle']}")
    result = {"status": "PASS" if not errors else "FAIL", "scientific_status": "PARTIAL",
              "records": records, "comparisons": comparisons, "errors": errors,
              "root_cycle_policy": "latest cycle for unqualified Get(name); historical differences retained for audit",
              "historical_cycle_differences": historical_cycle_differences,
              "hypothesis_contract": {"x0": "QCD/ALT (process ID 0)", "x1": "QCD+BSM/nominal (process ID -1)",
                "physics_model": "qbh_two_hypothesis.py:qcdPlusBSMAtOne (tested endpoint inversion adapter)",
                "source": "official README plus card process/template mapping"},
              "runtime_gates": {"endpoint_fits": "NOT_RUN", "null_toys": "NOT_RUN",
                "cls_x1": "NOT_RUN", "limit_saturation": "NOT_RUN"}}
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "errors": len(errors),
                      "comparisons": len(comparisons), "report": str(report_path)}))
    return 0 if not errors else 2


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    sys.exit(run(args.data_root, args.report))
