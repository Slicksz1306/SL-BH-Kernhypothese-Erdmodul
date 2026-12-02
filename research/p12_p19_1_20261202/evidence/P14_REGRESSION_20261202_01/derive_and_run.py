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
src=(root/"P13_REGRESSION_20261202_01/run_regression.py").read_text()
a='def after():'
assert src.count(a)==1
src=src.replace(a,'''def qcd_evidence():
 p=R.parent/"P14_QCD_RUNNING_20261202_01"
 r=json.loads((p/"report.json").read_bytes())
 assert r["status"]=="TECHNICAL_PASS" and r["scientific_status"]=="PARTIAL" and r["tests"]==18
 assert (p/"runner.exitcode").read_text().strip()=="0"
 for n,h in r["artifact_sha256"].items():assert sha(p/n)==h,n
 assert sha(R.parent/"P13_EFFECTIVE_INTERACTION_20261202_01/report.json")==r["prior_P13_report_sha256"]
 assert sha(R.parent/"P13_REGRESSION_20261202_01/p6_report.json")==r["prior_regression_sha256"]
 assert r["base_commit"]==report["head"] and r["repo_unchanged"]
 assert r["SL_specific_matching"]==r["sigma_SL_project"]==r["SL_exclusion"]=="UNDEFINED"
 assert len(r["solver_crosschecks"])==6 and max(v["relative_error"] for v in r["solver_crosschecks"])<1e-10
 assert len(r["cases"])==6 and all(v["official_model_limit"] is None for v in r["cases"])
 h0,hp=r["H0_Hplus"]
 assert h0["variant"]=="H0" and hp["variant"]=="H+" and h0["Hawking_mass_loss_kg_s"]==0 and hp["Hawking_mass_loss_kg_s"]<0
 assert h0["mixing_reference_at_50_TeV"]==hp["mixing_reference_at_50_TeV"]
 return {"P14_report_sha256":sha(p/"report.json"),"solver_crosschecks":6,"physical_status":"PARTIAL"}
gate("P14_QCD_evidence",qcd_evidence)
suite("p14_qcd",R.parent/"P14_QCD_RUNNING_20261202_01",["-m","unittest","-v","test_running"],18)
'''+a)
p=out/"run_regression.py";p.write_text(src,encoding="utf-8")
exec(compile(src,str(p),"exec"))
