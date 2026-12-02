import pathlib,json,hashlib,math
import ROOT
ROOT.gROOT.SetBatch(True)
out=pathlib.Path("/out")
old=pathlib.Path("/old")
old_report=json.loads((old/"p4_report.json").read_bytes())
assert old_report["status"]=="TECHNICAL_PASS"
assert (old/"runner.exitcode").read_text().strip()=="0"
assert old_report["merged"]["null_count"]==old_report["merged"]["alt_count"]==125
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for c in iter(lambda:f.read(1024*1024),b""):h.update(c)
 return h.hexdigest()
assert sha(old/"merged.root")==old_report["merged"]["root_sha256"]
for seed,row in old_report["batches"].items():
 files=list((old/f"seed_{seed}").glob("higgsCombine*.root"))
 assert len(files)==1 and sha(files[0])==row["root_sha256"]
assert sha(pathlib.Path("/cause/14000_restored/workspace.root"))==old_report["workspace_sha256"]
seeds=[(456807,84),(456808,83),(456809,83)]
assert not set(map(str,(s for s,n in seeds))) & set(old_report["batches"])
src=(old/"run_p4.py").read_text()
replacements=[
 ("batches=[(456804,42),(456805,42),(456806,41)]","batches="+repr(seeds)),
 ("==125","==250"),
 ("125+125 new toys","250+250 new toys"),
 ('"planned_null":125,"planned_alt":125','"planned_null":250,"planned_alt":250'),
 ('validate(h,125)','validate(h,250)'),
 ('validate(f.Get("merged"),125)','validate(f.Get("merged"),250)')]
for a,b in replacements:
 assert a in src,a
 src=src.replace(a,b)
(out/"run_p4_new.py").write_text(src)
# Compare all historical commands with the unchanged configuration of the new runner.
import ast
def args_template(s):
 tree=ast.parse(s)
 return next(ast.dump(n.value) for n in ast.walk(tree) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="args" for t in n.targets))
assert args_template(src)==args_template((old/"run_p4.py").read_text())
try:exec(compile(src,"/out/run_p4_new.py","exec"),{})
except SystemExit as e:
 if e.code!=0:raise
fresh=json.loads((out/"p4_report.json").read_bytes())
assert fresh["status"]=="TECHNICAL_PASS"
assert fresh["merged"]["null_count"]==fresh["merged"]["alt_count"]==250
def read(p,r,n):
 assert sha(p)==r["root_sha256"]
 f=ROOT.TFile.Open(str(p),"READ");assert f and not f.IsZombie()
 h=f.Get("merged");assert h
 c=h.Clone();assert c;ROOT.SetOwnership(c,True);f.Close()
 assert abs(c.GetTestStatisticData()-r["q_data_raw"])<1e-10
 assert not c.GetPValueIsRightTail()
 assert abs(c.CLs()-r["CLs"])<1e-10
 validate(c,n)
 return c
def validate(h,n):
 q=float(h.GetTestStatisticData())
 counts={}
 for k,d in [("null",h.GetNullDistribution()),("alt",h.GetAltDistribution())]:
  v=[float(x) for x in d.GetSamplingDistribution()]
  weights=[float(x) for x in d.GetSampleWeights()]
  assert len(v)==n and all(math.isfinite(x) and x!=q for x in v)
  assert len(weights) in (0,n) and all(abs(x-1)<1e-12 for x in weights)
  counts[k]=sum(x<q for x in v)
 b=float(h.CLb());s=float(h.CLsplusb());cls=float(h.CLs());err=float(h.CLsError())
 assert all(math.isfinite(x) for x in (b,s,cls,err)) and b>0
 assert abs(b-counts["null"]/n)<1e-10 and abs(s-counts["alt"]/n)<1e-10
 assert abs(cls-s/b)<1e-10
 return {"null_count":n,"alt_count":n,"q_data_raw":q,"right_tail":False,"CLs":cls,"CLsError":err,"CLb":b,"CLsb":s,"tail_counts":{"signal":counts["alt"],"background":counts["null"]},"q_data_residual":-2*(q-.0001)-old_report["reference_q"]}
a=read(old/"merged.root",old_report["merged"],125)
b=read(out/"merged.root",fresh["merged"],250)
assert abs(a.GetTestStatisticData()-b.GetTestStatisticData())<1e-10
a.Append(b)
r=validate(a,375)
assert abs(r["q_data_residual"])<.002
p=out/"merged_750.root"
f=ROOT.TFile.Open(str(p),"CREATE");assert f and not f.IsZombie()
f.WriteObject(a,"merged");f.Close()
f=ROOT.TFile.Open(str(p),"READ");assert f and not f.IsZombie()
assert validate(f.Get("merged"),375)==r
f.Close();r["root_sha256"]=sha(p)
report={"status":"TECHNICAL_PASS","scope":"P4 extension; 500 new toys plus prior 250, pilot excluded","workspace_sha256":old_report["workspace_sha256"],"reference_q":old_report["reference_q"],"planned_null":375,"planned_alt":375,"old_report_sha256":sha(old/"p4_report.json"),"new_report_sha256":sha(out/"p4_report.json"),"batches":{**old_report["batches"],**fresh["batches"]},"merged":r,"scientific_status":"PARTIAL","per_toy_minimizer_gate":"NOT_VALIDATED"}
t=out/"combined.tmp";t.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n");t.replace(out/"combined_report.json")
print("COMBINED_750",json.dumps(r),flush=True)
