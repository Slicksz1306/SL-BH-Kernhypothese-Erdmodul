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
src=(root/"P8_P9_REGRESSION_20261202_01/run_regression.py").read_text()
a='def after():'
assert src.count(a)==1
src=src.replace(a,'''def gw_evidence():
 p=R.parent/"P8_GW_SCALING_20261202_01"
 w=R.parent/"P8_GW_WAVEFORM_20261202_01"
 t=R.parent/"P8_GW_TRANSITION_20261202_01"
 for d in (p,w,t):assert (d/"runner.exitcode").read_text().strip()=="0"
 a=json.loads((p/"report.json").read_bytes());b=json.loads((w/"waveform_report.json").read_bytes());c=json.loads((t/"report.json").read_bytes())
 assert a["status"]==c["status"]=="TECHNICAL_PASS" and b["status"]=="NR_TEMPLATE_SCALED"
 for d,r,n in ((p,a,17),(t,c,14)):
  assert r["tests"]==n and r["scientific_status"]=="PARTIAL"
  for name,h in r["artifact_sha256"].items():assert sha(d/name)==h,name
 assert sha(p/"report.json")==b["prior_report_sha256"]==c["prior_report_sha256"]
 assert sha(w/"waveform_report.json")==c["waveform_report_sha256"]
 assert sha(w/"gwosc_nr_waveform.txt")==b["source_sha256"]
 assert sha(w/"scaled_waveform.csv")==b["scaled_sha256"]
 assert b["samples"]==c["waveform_samples_verified"]==3440
 assert c["independent_solver_crosschecks"]==15 and c["max_relative_event_time_error"]<1e-7
 assert a["paired_cases"]==33 and len(c["thresholds"])==6
 return {"waveform_samples":3440,"solver_crosschecks":15,"prior_pairs":33,"threshold_cases":6,"physical_status":"PARTIAL"}
gate("P8_GW_evidence",gw_evidence)
suite("p8_gw_paired",R.parent/"P8_GW_SCALING_20261202_01",["-m","unittest","-v","test_paired"],17)
suite("p8_gw_transition",R.parent/"P8_GW_TRANSITION_20261202_01",["-m","unittest","-v","test_transition"],14)
'''+a)
p=out/"run_regression.py";p.write_text(src,encoding="utf-8")
exec(compile(src,str(p),"exec"))
