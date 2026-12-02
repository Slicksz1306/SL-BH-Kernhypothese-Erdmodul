from pathlib import Path
import json, hashlib, ast
out=Path("/out")
prior=Path("/prior")
base=Path("/base")
# Validate the complete previous 750-toy dataset and both original report links.
old=json.loads((prior/"combined_report.json").read_bytes())
assert old["status"]=="TECHNICAL_PASS"
assert (prior/"runner.exitcode").read_text().strip()=="0"
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for c in iter(lambda:f.read(1024*1024),b""):h.update(c)
 return h.hexdigest()
assert old["old_report_sha256"]==sha(base/"p4_report.json")
assert old["new_report_sha256"]==sha(prior/"p4_report.json")
assert old["merged"]["null_count"]==old["merged"]["alt_count"]==375
assert sha(prior/"merged_750.root")==old["merged"]["root_sha256"]
for seed,row in old["batches"].items():
 folder=base if int(seed)<=456806 else prior
 files=list((folder/f"seed_{seed}").glob("higgsCombine*.root"))
 assert len(files)==1 and sha(files[0])==row["root_sha256"]
 assert (files[0].parent/"fit.exitcode").read_text().strip()=="0"
assert set(old["batches"])=={str(s) for s in range(456804,456810)}
assert sha(Path("/cause/14000_restored/workspace.root"))==old["workspace_sha256"]
src=(base/"run_p4.py").read_text()
assert "batches=[(456804,42),(456805,42),(456806,41)]" in src
src=src.replace("batches=[(456804,42),(456805,42),(456806,41)]","batches=[(456810,42),(456811,42),(456812,41)]")
src=src.replace("P4 reduced independent corrected TEV run","P4 final independent corrected TEV run")
(out/"run_p4_new.py").write_text(src)
try:exec(compile(src,"/out/run_p4_new.py","exec"),{})
except SystemExit as e:
 if e.code!=0:raise
fresh=json.loads((out/"p4_report.json").read_bytes())
assert fresh["status"]=="TECHNICAL_PASS"
assert fresh["workspace_sha256"]==old["workspace_sha256"]
assert set(fresh["batches"])=={"456810","456811","456812"}
# Reuse the previously verified distribution validator; use it for the old,
# new, and combined samples, with the original observed reference statistic.
import ROOT,math
ROOT.gROOT.SetBatch(True)
old_report=old
prev=(prior/"run_extension.py").read_text()
a=prev.index("def read(p,r,n):")
b=prev.index('a=read(old/"merged.root"',a)
exec(compile(prev[a:b],"<previous distribution validator>","exec"))
a=read(prior/"merged_750.root",old["merged"],375)
b=read(out/"merged.root",fresh["merged"],125)
assert abs(a.GetTestStatisticData()-b.GetTestStatisticData())<1e-10
ar=validate(a,375);br=validate(b,125)
a.Append(b)
r=validate(a,500)
for k in ("signal","background"):assert r["tail_counts"][k]==ar["tail_counts"][k]+br["tail_counts"][k]
assert abs(r["q_data_residual"])<.002
p=out/"merged_1000.root"
f=ROOT.TFile.Open(str(p),"CREATE");assert f and not f.IsZombie()
f.WriteObject(a,"merged");f.Close()
f=ROOT.TFile.Open(str(p),"READ");assert f and not f.IsZombie()
assert validate(f.Get("merged"),500)==r
f.Close();r["root_sha256"]=sha(p)
report={"status":"TECHNICAL_PASS","scope":"P4 final extension; 250 new toys plus prior 750, pilot excluded","workspace_sha256":old["workspace_sha256"],"reference_q":old["reference_q"],"planned_null":500,"planned_alt":500,"prior_750_report_sha256":sha(prior/"combined_report.json"),"new_report_sha256":sha(out/"p4_report.json"),"batches":{**old["batches"],**fresh["batches"]},"merged":r,"scientific_status":"PARTIAL","per_toy_minimizer_gate":"NOT_VALIDATED"}
t=out/"combined.tmp";t.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n");t.replace(out/"combined_report.json")
print("COMBINED_1000",json.dumps(r),flush=True)
