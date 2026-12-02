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
src=(root/"P14_REGRESSION_20261202_01/run_regression.py").read_text()
a='def after():'
assert src.count(a)==1
src=src.replace(a,'''def gr_evidence():
 p=R.parent/"P15_GR_MATCHING_20261202_03"
 r=json.loads((p/"report.json").read_bytes())
 assert r["status"]=="TECHNICAL_PASS" and r["scientific_status"]=="PARTIAL" and r["tests"]==18
 assert (p/"runner.exitcode").read_text().strip()=="0"
 for n,h in r["artifact_sha256"].items():assert sha(p/n)==h,n
 assert sha(R.parent/"P14_QCD_RUNNING_20261202_01/report.json")==r["prior_P14_report_sha256"]
 assert sha(R.parent/"P14_REGRESSION_20261202_01/p6_report.json")==r["prior_regression_sha256"]
 assert sha(R/"THEORIE.md")==r["theory_sha256"]
 assert r["base_commit"]==report["head"] and r["repo_unchanged"]
 assert r["SL_specific_matching"]==r["sigma_SL_project"]==r["SL_exclusion"]=="UNDEFINED"
 assert len(r["thermal_cases"])==r["thermal_cases_count"]==9 and r["max_series_relative_error"]<1e-10
 assert all(v["H0"]["Hawking_term_kg_s"]==0 and v["Hplus"]["prior_BB_mass_loss_kg_s"]<0 and v["Hplus"]["physical_vector_emission_kg_s"] is None and v["SL_matching"] is None for v in r["thermal_cases"])
 return {"P15_report_sha256":sha(p/"report.json"),"thermal_cases":9,"physical_status":"PARTIAL"}
gate("P15_GR_matching_evidence",gr_evidence)
suite("p15_gr",R.parent/"P15_GR_MATCHING_20261202_03",["-m","unittest","-v","test_matching_gr"],18)
'''+a)
p=out/"run_regression.py";p.write_text(src,encoding="utf-8")
exec(compile(src,str(p),"exec"))
