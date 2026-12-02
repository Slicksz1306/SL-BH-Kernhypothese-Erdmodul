import pathlib,sys
root=pathlib.Path(r"C:\Users\LOCAL_USER\Documents\Codex")
deps=root/"2026-10-07/files-pasted-by-the-user-sl/work/schema-prefix/Lib/site-packages"
repo=root/"bh-hpair-20261019"
sys.path.append(str(deps))
import importlib.metadata as md
for line in (repo/"outputs/a35_cern_layer/requirements-collider.lock.txt").read_text().splitlines():
 if not line or line.startswith("#"):continue
 name,version=line.split()[0].split("==")
 assert md.version(name)==version,(name,md.version(name),version)
import numpy,jsonschema
assert numpy.__version__=="2.5.2"
out=pathlib.Path(__file__).parent
src=(root/"P12_REGRESSION_20261202_01/run_regression.py").read_text()
a='def after():'
assert src.count(a)==1
src=src.replace(a,'''def eft_evidence():
 p=R.parent/"P13_EFFECTIVE_INTERACTION_20261202_01"
 r=json.loads((p/"report.json").read_bytes())
 assert r["status"]=="TECHNICAL_PASS" and r["scientific_status"]=="PARTIAL" and r["tests"]==32
 assert (p/"runner.exitcode").read_text().strip()=="0"
 for n,h in r["artifact_sha256"].items():assert sha(p/n)==h,n
 assert sha(R.parent/"P12_PHYSICAL_MATCHING_20261202_01/report.json")==r["prior_P12_report_sha256"]
 assert sha(R.parent/"P12_REGRESSION_20261202_01/p6_report.json")==r["prior_regression_sha256"]
 assert r["base_commit"]==report["head"] and r["repo_unchanged"]
 assert r["SL_specific_matching"]==r["sigma_SL_project"]==r["SL_exclusion"]=="UNDEFINED"
 assert r["fixture_purpose"]=="TEST_FIXTURE" and r["ordered_matrix_rank"]==1 and r["hermiticity_residual"]<1e-15
 assert r["valid_parton_cases"]==15 and len(r["parton_cases"])==18 and r["trace_crosschecks"]==105
 assert r["max_trace_relative_error"]<1e-12 and r["max_propagator_quadrature_error"]<1e-13
 assert all(v["physical_SL_sigma_fb"] is None for v in r["parton_cases"] if v["status"]=="TEST_FIXTURE")
 assert all(v["SL_match"] is None for v in r["H0_Hplus"])
 return {"P13_report_sha256":sha(p/"report.json"),"trace_crosschecks":105,"physical_status":"PARTIAL"}
gate("P13_EFT_evidence",eft_evidence)
suite("p13_eft",R.parent/"P13_EFFECTIVE_INTERACTION_20261202_01",["-m","unittest","-v","test_eft"],32)
'''+a)
p=out/"run_regression.py";p.write_text(src,encoding="utf-8")
exec(compile(src,str(p),"exec"))
