from pathlib import Path
import json
src=Path("/prior/run_p5.py").read_text()
src=src.replace('"/p4/p4_report.json"','"/p4/combined_report.json"').replace('"/p4/merged.root"','"/p4/merged_750.root"')
src=src.replace("P5 reduced scope, observed TEV only; no new toys, no interpolation of signal templates, P4 pilot excluded from primary 14 TeV point","P5 expanded to 750 P4 toys, observed TEV only; pilot excluded from primary 14 TeV point; no new toys or signal interpolation")
src=src.replace('assert p4["workspace_sha256"]==rg["workspace_sha256"]','assert p4["workspace_sha256"]==rg["workspace_sha256"]\n   assert p4["merged"]["null_count"]==p4["merged"]["alt_count"]==375')
src=src.replace('report["nominal_crossing_bracket_GeV"]=[13000,14000]\n assert report["points"]["13000_restored"]["CLs"]<.05<report["points"]["14000_restored"]["CLs"]','report["nominal_crossing_bracket_GeV"]=[14000,15000]\n assert report["points"]["14000_restored"]["CLs"]<.05<report["points"]["15000_restored"]["CLs"]')
src=src.replace("P5_REDUCED_SCOPE_COMPLETE","P5_EXPANDED_SCOPE_COMPLETE")
src=src.replace('report["robust_crossing_bracket_GeV"]=None','assert all(v["classification"]=="INCONCLUSIVE_MC" for v in report["points"].values())\n report["robust_crossing_bracket_GeV"]=None')
assert 'merged_750.root' in src and '[14000,15000]' in src and 'P5_EXPANDED_SCOPE_COMPLETE' in src
Path("/out/run_p5.py").write_text(src)
exec(compile(src,"/out/run_p5.py","exec"))
